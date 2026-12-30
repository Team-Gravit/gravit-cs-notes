## 스트림과 백프레셔

**스트림(Stream)**은 데이터를 한 번에 메모리에 올리지 않고 **작은 조각(chunk)** 단위로 흘려보내며 처리하는 추상화다. 수 GB 파일이나 대용량 HTTP 응답을 다룰 때 메모리를 일정하게 유지하는 핵심 도구이며, 생산 속도와 소비 속도가 다를 때 이를 조절하는 **백프레셔(Backpressure)**를 이해하지 못하면 메모리 폭증으로 이어진다.

<br>

### 1. 왜 스트림인가

```javascript
const fs = require('node:fs');

// 안티패턴: 파일 전체를 메모리에 올린 뒤 응답 → 동시 요청 수 × 파일 크기만큼 메모리 사용
app.get('/video', async (req, res) => {
  const buf = await fs.promises.readFile('movie.mp4'); // 2GB 파일이면 2GB 버퍼
  res.end(buf);
});

// 개선: 청크 단위로 읽어 곧바로 전송 → 메모리 사용량은 버퍼 크기(수십 KB) 수준
app.get('/video', (req, res) => {
  fs.createReadStream('movie.mp4').pipe(res); // 에러·연결 끊김 처리는 5절
});
```

| **방식**         | **처리 시작**               | **메모리 사용량**       |
| ---------------- | --------------------------- | ----------------------- |
| **전체 로딩**    | 파일 끝까지 읽은 뒤         | 데이터 크기에 비례      |
| **스트림**       | 첫 청크가 도착하는 즉시     | 버퍼 크기로 고정        |

- HTTP 요청·응답, 소켓, `process.stdin/stdout`, `zlib`, 파일 등 Node.js의 I/O 객체 대부분이 스트림임

<br>

### 2. 스트림의 네 가지 종류

| **종류**        | **역할**                                          | **예시**                                |
| --------------- | ------------------------------------------------- | --------------------------------------- |
| **Readable**    | 데이터를 **읽어오는** 원천 (`read()`, `pipe()`)    | `fs.createReadStream`, HTTP 요청(`req`)  |
| **Writable**    | 데이터를 **써 넣는** 목적지 (`write()`, `end()`)   | `fs.createWriteStream`, HTTP 응답(`res`) |
| **Duplex**      | 읽기·쓰기가 **독립적으로** 모두 가능              | TCP 소켓(`net.Socket`)                   |
| **Transform**   | 입력을 **변환**해 출력하는 Duplex (`_transform`)   | `zlib.createGzip`, 암호화, CSV 파서      |

- 모든 스트림은 `EventEmitter`를 상속하므로 `'data'`, `'end'`, `'error'`, `'finish'`, `'close'` 이벤트로 상태를 알림
- 기본 청크는 `Buffer`·문자열이며, `objectMode: true`면 임의의 JS 객체를 청크로 흘릴 수 있음

<br>

### 3. Readable의 두 가지 모드와 highWaterMark

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit05/readable-modes.png" width="100%">

그림에서 볼 것은 두 가지다. 모든 Readable은 **paused로 시작**하고, 소비 방식을 정하는 순간 flowing으로 바뀐다. 두 모드 모두 같은 내부 버퍼에서 데이터를 꺼낸다.

- **paused**: 소비자가 `read()`를 호출할 때만 데이터를 내어줌. 버퍼가 `highWaterMark`에 도달하면 원천에서 더 읽지 않음 (`'readable'` 리스너를 달아도 이 방식으로 소비함)
- **flowing**: `'data'` 리스너 등록, `pipe()` 호출, `resume()` 호출 중 하나가 일어나면 전환되며, 데이터가 도착하는 대로 `'data'` 이벤트로 밀어냄. `'data'` 리스너만 단 경우 소비자가 느려도 멈추지 않으므로 **백프레셔를 직접 처리해야 함**. `pipe()`는 이를 자동으로 처리함
- **highWaterMark**: 버퍼의 목표 상한. 바이트 스트림 기본값은 **Node 22.0.0부터 64KiB**(Windows는 16KiB), objectMode는 객체 16개. 하드 리밋이 아니라 "이 이상 쌓이면 멈추라"는 기준선임

> 💡 `highWaterMark`를 키우면 시스템 콜 횟수가 줄어 처리량이 오르지만, 스트림 하나당 메모리 사용량이 그만큼 커진다. 동시 연결이 수천 개인 서버라면 곱셈 효과를 감안해야 한다.

<br>

### 4. 백프레셔: 소비 속도 불균형 다루기

**백프레셔**는 소비자(Writable)가 처리하지 못하는 속도로 생산자가 데이터를 밀어 넣을 때, 소비자가 "잠시 멈춰라"는 신호를 되돌려 보내는 메커니즘이다. 디스크 읽기(수백 MB/s)와 네트워크 전송(수 MB/s)처럼 속도 차가 큰 구간에서 필요하다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit05/backpressure-timeline.png" width="100%">

②에서 버퍼가 차면 `write()`가 `false`를 돌려주고(③), 버퍼가 비어 `'drain'`이 발생해야(④) 생산자가 다시 쓴다. 신호는 **`write()`의 반환값 → `'drain'` 이벤트** 한 쌍뿐이다.

`highWaterMark`가 16KiB(16384바이트)이고 10000바이트 청크를 쓴다고 하면 값은 이렇게 움직인다.

```
write(10000B)  버퍼 10000 < 16384        → true   (계속 써도 됨)
write(10000B)  버퍼 20000 ≥ 16384        → false  (여기서 멈춰야 함)
소비자가 데이터를 처리해 버퍼가 0으로 비워짐 → 'drain' 발생 → 쓰기 재개
```

- `false`를 무시하고 계속 `write()`해도 오류는 나지 않음. 대신 **버퍼가 계속 자라** 메모리가 폭증함 (공식 문서: 최대 메모리 사용량에 이를 때까지 버퍼링하다가 무조건 중단됨)
- `pipe()`와 `pipeline()`은 이 pause/drain 연동을 **자동으로** 처리함

```javascript
// 안티패턴: write() 반환값 무시 → 소비자가 느리면 메모리에 데이터가 계속 쌓임
for (let i = 0; i < 1e7; i++) {
  writable.write(`line ${i}\n`);
}

// 개선: false를 받으면 'drain'까지 대기
async function writeAll(writable, count) {
  for (let i = 0; i < count; i++) {
    if (!writable.write(`line ${i}\n`)) {
      await new Promise((resolve) => writable.once('drain', resolve));
    }
  }
  writable.end();
}
```

> ⚠️ "스트림을 쓰고 있으니 메모리는 안전하다"는 착각이 흔하다. `on('data')` 안에서 `res.write()`를 호출하고 반환값을 무시하면 스트림을 쓰고도 파일 전체를 메모리에 올린 것과 같아진다. 직접 연결할 때는 항상 `pipeline()`을 쓰거나 `write()` 반환값을 확인해야 한다.

<br>

### 5. pipe vs pipeline

| **항목**          | **`pipe()`**                                  | **`pipeline()`**                                    |
| ----------------- | --------------------------------------------- | --------------------------------------------------- |
| **백프레셔**      | 자동 처리                                     | 자동 처리                                           |
| **에러 전파**     | **전파되지 않음** — 스트림마다 핸들러 필요    | 어느 스트림에서 나든 콜백·reject로 전달              |
| **리소스 정리**   | 에러 시 목적지가 자동으로 닫히지 않고 원천 정리도 직접 해야 함  | 끝나지 않은 모든 스트림에 `destroy(err)` 호출        |
| **Promise 지원**  | 없음                                          | `node:stream/promises`의 `pipeline`                  |

`pipe()`는 Readable이 에러를 내도 Writable 목적지를 자동으로 닫지 않는다(공식 문서가 메모리 누수를 경고하는 부분). 반대로 목적지 스트림이 에러를 내면 `pipe()`는 연결을 끊을(`unpipe`) 뿐이며, 원천 스트림의 정리는 직접 해야 한다. `pipeline()`은 이 문제를 풀려고 **Node 10**에서 도입됐다.

```javascript
const { pipeline } = require('node:stream/promises');
const zlib = require('node:zlib');

// 파일 읽기 → gzip 압축 → 파일 쓰기. 어느 단계가 실패해도 전부 정리되고 예외로 전달됨
async function compress(src, dest) {
  await pipeline(fs.createReadStream(src), zlib.createGzip(), fs.createWriteStream(dest));
}
```

**클라이언트가 다운로드 도중 연결을 끊으면**: `res`가 `'finish'` 없이 닫히므로 `pipeline()`은 이를 중단으로 보고 파일 읽기 스트림을 `destroy()`한다. 파일 디스크립터가 풀리고, 프로미스는 `ERR_STREAM_PREMATURE_CLOSE`로 reject된다. 이 에러는 정상적인 중단이므로 로그만 남기고 넘기는 경우가 많다.

```javascript
app.get('/video', async (req, res) => {
  try {
    await pipeline(fs.createReadStream('movie.mp4'), res);
  } catch (err) {
    if (err.code !== 'ERR_STREAM_PREMATURE_CLOSE') throw err; // 연결 끊김은 무시
  }
});
```

<br>

### 6. Transform과 for await

가공 로직은 `Transform`으로 작성하면 파이프라인 중간에 끼워 넣을 수 있다. `callback`은 **(에러, 출력 청크)** 형태로 호출하며(`callback(null, chunk.toString().toUpperCase())`), 호출하기 전까지 다음 청크가 들어오지 않으므로 Transform 자체가 백프레셔에 참여한다. 출력이 여러 개이거나 없을 수 있으면 `this.push()`를 쓰고 `callback()`만 호출한다(7절 `LineSplitter`). Readable은 **async iterable**이기도 해서 `for await`로 소비할 수 있다.

| **항목**        | **`'data'` 이벤트**                     | **`for await...of`**                               |
| --------------- | --------------------------------------- | -------------------------------------------------- |
| **백프레셔**    | 직접 `pause()`/`resume()` 해야 함       | 루프 본문이 `await` 하는 동안 읽기가 멈춤           |
| **에러 처리**   | `'error'` 리스너                        | 루프가 throw → `try/catch`                         |
| **조기 종료**   | 직접 `destroy()`                        | `break`·`return`·`throw` 시 스트림이 **자동 destroy** |

```javascript
async function countLines(path) {
  let lines = 0;
  try {
    for await (const chunk of fs.createReadStream(path, { encoding: 'utf8' })) {
      lines += chunk.split('\n').length - 1; // 줄바꿈 문자 개수는 청크 경계와 무관하게 정확함
    }
  } catch (err) {
    console.error('읽기 실패', err); // 스트림 에러가 여기서 잡힘
  }
  return lines;
}
```

- `await` 중에도 내부 버퍼는 `highWaterMark`까지 미리 채워지므로, 읽기가 완전히 멈추는 것이 아니라 버퍼 상한에서 멈추는 것임
- 루프를 `break`해도 스트림이 자동으로 닫히는 것이 장점이지만, 같은 스트림을 **나중에 다시 읽으려면** `iterator({ destroyOnReturn: false })`로 꺼야 함
- 청크는 줄·레코드 단위가 아니므로, 줄 내용을 다루려면 7절처럼 경계를 직접 이어 붙여야 함
- `stream.Readable.from(iterable)`로 배열·제너레이터를 스트림으로 바꿀 수 있음

<br>

### 7. 청크 경계와 CSV 대용량 적재

청크는 읽기 편한 크기로 잘릴 뿐 줄 경계와 상관이 없다. 줄을 `split('\n')`로 곧바로 나누면 경계에 걸린 줄이 둘로 쪼개진다.

```
청크1: "id,name\n1,ka"      →  split: ["id,name", "1,ka"]
청크2: "ng\n2,lee\n3,pa"    →  split: ["ng", "2,lee", "3,pa"]     ← "1,ka"와 "ng"가 다른 줄로 오인됨
청크3: "rk\n"               →  split: ["rk", ""]
```

해결은 **마지막 조각을 보관했다가 다음 청크 앞에 붙이는 것**이다. 끝까지 읽고 남은 조각은 `_flush`에서 내보낸다. 이 변환기는 입력은 바이트, 출력은 줄(문자열) 객체이므로 `readableObjectMode`를 켠다.

```javascript
const { Transform, Writable } = require('node:stream');
const { StringDecoder } = require('node:string_decoder');

class LineSplitter extends Transform {
  constructor() {
    super({ readableObjectMode: true });
    this.decoder = new StringDecoder('utf8'); // 청크 경계에서 잘린 한글(멀티바이트) 보호
    this.rest = '';
  }
  _transform(chunk, enc, cb) {
    const lines = (this.rest + this.decoder.write(chunk)).split('\n');
    this.rest = lines.pop(); // 마지막 조각은 아직 줄이 끝나지 않았을 수 있음
    for (const line of lines) this.push(line);
    cb();
  }
  _flush(cb) {
    const last = this.rest + this.decoder.end();
    if (last) this.push(last); // 마지막 줄에 개행이 없는 경우
    cb();
  }
}
```

단순히 줄만 읽는다면 `readline.createInterface({ input })`이 같은 일을 해 준다. DB 적재처럼 **N건씩 묶는** 단계는 Transform으로 직접 만든다.

```javascript
class Batcher extends Transform {
  constructor(size) {
    super({ objectMode: true });
    this.size = size;
    this.buf = [];
  }
  _transform(line, enc, cb) {
    this.buf.push(line);
    if (this.buf.length >= this.size) { this.push(this.buf); this.buf = []; }
    cb();
  }
  _flush(cb) {
    if (this.buf.length) this.push(this.buf); // 남은 잔여분
    cb();
  }
}

const dbWriter = new Writable({
  objectMode: true,
  highWaterMark: 4, // 객체(배치) 4개까지만 대기
  write(batch, enc, cb) {
    insertMany(batch).then(() => cb(), cb); // 끝나야 다음 배치를 받음 → 백프레셔
  },
});

await pipeline(fs.createReadStream('big.csv'), new LineSplitter(), new Batcher(1000), dbWriter);
```

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/be-nodejs/unit05/csv-pipeline-pace.png" width="100%">

전체 속도는 **가장 느린 단계**가 정하고, 앞 단계는 백프레셔로 그 속도에 맞춰진다. 병목 후보는 이렇다.

| **단계**         | **병목이 되는 경우**                                 | **대응**                                  |
| ---------------- | ---------------------------------------------------- | ----------------------------------------- |
| **파일 읽기**    | 보통 가장 빠른 단계                                  | 대개 손대지 않음                          |
| **줄 파싱·변환** | 변환이 CPU를 오래 잡으면 이벤트 루프가 막힘          | 워커 스레드로 분리 (unit03 참고)          |
| **DB 적재**      | 건별 `INSERT`는 왕복 횟수가 많아 가장 느려짐         | 배치 insert, 필요하면 커넥션 풀로 병렬화 (database unit19 참고) |

> 💡 위 `dbWriter`는 배치를 한 번에 하나씩 처리한다. 배치 크기를 키우거나 병렬 적재를 늘릴수록 빨라지지만, 실패 시 재시도 단위와 DB 부하도 함께 커지므로 크기는 측정해서 정한다.

<br>

### 8. 실무 함정 체크리스트

| **함정**                                | **결과**                                   | **대응**                                          |
| --------------------------------------- | ------------------------------------------ | ------------------------------------------------- |
| `'error'` 리스너 미등록                 | 에러가 throw되어 프로세스 종료 (unit08 참고) | `pipeline()` 사용 또는 모든 스트림에 에러 핸들러  |
| `write()` 반환값 무시                   | 메모리 폭증                                | `drain` 대기 또는 `pipeline()`                    |
| `pipe()` 체인의 에러                    | 스트림 정리 누락(누수 가능)                | `pipeline()`으로 교체                             |
| 청크 경계를 레코드 경계로 착각          | 줄·JSON이 청크 중간에서 잘림               | 7절의 조각 보관 방식 또는 `readline`              |
| objectMode 스트림에 큰 객체 16개        | 예상보다 많은 메모리                       | `highWaterMark`를 객체 크기에 맞게 조정           |
| 스트림을 소비하지 않고 방치             | 원천이 paused로 멈춰 요청이 끝나지 않음    | 사용하지 않는 `req` 본문은 `resume()`·`destroy()` |

> 💡 HTTP 파일 업로드에서 `req`를 스트림으로 바로 S3 등 저장소에 `pipeline`으로 넘기면 파일 전체를 서버 메모리나 디스크에 저장하지 않는다(메모리에는 버퍼 크기만큼만 머문다). 반대로 `multer`처럼 메모리 스토리지에 모으는 방식은 파일 크기 × 동시 업로드 수만큼 메모리를 쓰므로 크기 제한이 필수다.

<br>

### 9. 정리

- 스트림은 데이터를 **청크 단위로 흘려** 메모리 사용량을 고정하고 처리 시작을 앞당김. 4종류는 Readable · Writable · Duplex · Transform
- Readable은 paused로 시작하고, `highWaterMark`(바이트 기준 Node 22부터 64KiB, Windows 제외)가 버퍼 기준선
- **백프레셔**: `write()`가 `false`면 `'drain'`까지 멈춰야 하며, 무시하면 메모리가 폭증함
- 실무 표준은 **`pipeline()`**: 에러 전파, 연결 끊김 시 원천 정리, Promise 지원
- `for await`는 백프레셔·에러(try/catch)·조기 종료 정리가 자동이며, 청크 경계는 직접 이어 붙여야 함
- 여러 단계 파이프라인은 가장 느린 단계가 속도를 정하므로 그 단계(대개 DB 쓰기)를 배치로 줄임
