# CS 공통 용어

CS 기초 과목 여러 곳에서 함께 쓰는 말이다. 정하는 기준과 적용하는 과목은 [용어집 안내](README.md)에 있다.

**참고한 문서**: [Operating Systems: Three Easy Pieces 한국어판](https://pages.cs.wisc.edu/~remzi/OSTEP/Korean/)(저자 사이트 공개본, 아래에서는 OSTEP), [Microsoft Learn 한국어 문서](https://learn.microsoft.com/ko-kr/), [MDN 한국어 문서](https://developer.mozilla.org/ko/), [PostgreSQL 한국어 매뉴얼](https://www.postgresql.kr/docs/current/). Microsoft Learn에는 기계 번역이 섞여 있어 다른 문서와 함께 본다.

## 쓰는 말과 쓰지 않는 말

`tools/check_note.py`가 이 표의 마지막 칸을 읽어 검사한다. 쉼표로 나눠 적는다.

| **쓰는 말** | **영어** | **쓰지 않는 말** |
| --- | --- | --- |
| **교착 상태** | deadlock | 데드락, 교착상태 |
| **락** | lock | 로크 |
| **스레드** | thread | 쓰레드 |
| **동시성** | concurrency | 병행성 |
| **해시 테이블** | hash table | 해시테이블, 해쉬 테이블 |
| **해시 값** | hash value | 해시값, 해쉬값 |
| **연결 리스트** | linked list | 연결리스트, 링크드 리스트 |
| **스케일 아웃** | scale out | 수평 확장 |
| **스케일 업** | scale up | 수직 확장 |
| **장애 조치** | failover | 페일오버, 페일 오버 |
| **히트율** | hit ratio | 적중률 |
| **오버플로** | overflow | 오버플로우 |
| **체크섬** | checksum | 검사합 |
| **무상태** | stateless | 스테이트리스, 상태 비저장 |
| **리다이렉트** | redirect | 리디렉션, 리다이렉션 |
| **리버스 프록시** | reverse proxy | 역방향 프록시, 역 프록시 |
| **대칭 키** | symmetric key | 대칭키 |
| **비대칭 키** | asymmetric key | 비대칭키 |
| **공개 키** | public key | 공개키 |
| **개인 키** | private key | 개인키 |
| **비밀 키** | secret key | 비밀키 |
| **디지털 서명** | digital signature | 전자서명, 전자 서명 |
| **인증 기관** | certificate authority | 인증기관 |
| **액세스 토큰** | access token | 접근 토큰 |
| **리프레시 토큰** | refresh token | 갱신 토큰, 새로 고침 토큰 |
| **다단계 인증** | multi-factor authentication | 다중 인증, 다중 요소 인증 |
| **심층 방어** | defense in depth | 다층 방어, 다계층 방어 |
| **허용 목록** | allowlist | 화이트리스트, 화이트 리스트 |
| **차단 목록** | blocklist | 블랙리스트, 블랙 리스트 |
| **취약점** | vulnerability | 취약성 |
| **메서드** | method | 메소드 |
| **애플리케이션** | application | 어플리케이션 |
| **알고리즘** | algorithm | 알고리듬 |
| **최댓값** | maximum | 최대값 |
| **최솟값** | minimum | 최소값 |

그대로 쓰는 말: 처리량, 타임아웃, 캐시 히트, 캐시 미스, 스냅샷, 클라이언트, 페이로드, 세션, 쿠키

## 뜻을 구분해서 쓰는 말

| **말** | **쓰는 때** |
| --- | --- |
| **지연 시간 / 대기 시간 / 응답 시간** | 요청이 오가는 데 걸리는 시간(latency)은 지연 시간, 차례를 기다리는 시간(waiting time)은 대기 시간, 요청부터 첫 응답까지는 응답 시간 |
| **동시성 / 병렬성** | 여러 작업이 번갈아 진행되는 것은 동시성(concurrency), 실제로 같은 순간에 실행되는 것은 병렬성(parallelism) |
| **락 / 잠금** | 장치의 이름은 락(공유 락, 갭 락), 거는 동작은 "락을 걸다"나 "잠그다". MySQL의 locking read는 잠금 읽기 |
| **매개변수 / 인자 / 파라미터** | 함수를 정의할 때 이름은 매개변수, 호출할 때 넘기는 값은 인자. HTTP 요청과 SQL 바인딩에서는 쿼리 파라미터, 파라미터 바인딩처럼 쓴다 |
| **무상태 / 상태 유지** | 서버가 이전 요청을 기억하지 않으면 무상태(stateless), 기억하면 상태 유지(stateful). 방화벽의 stateful은 상태 기반 |
| **비밀 키 / 개인 키** | 양쪽이 함께 갖는 키는 비밀 키(HMAC, 대칭 키 암호), 공개 키와 짝을 이루는 키는 개인 키 |

## 공식 문서만으로 정하기 어려웠던 말

| **고른 말** | **공식 문서에서 쓰는 말** | **고른 이유** |
| --- | --- | --- |
| **교착 상태** | OSTEP 교착 상태, Microsoft 교착 상태, Python 교착 상태 | 확인한 문서에서 데드락은 쓰지 않는다. 현업과 면접에서는 데드락도 널리 쓰므로 처음에 **교착 상태**(Deadlock, 데드락)로 함께 적는다 |
| **락** | OSTEP 락, Microsoft·Python 잠금, PostgreSQL 잠금과 락 | 갭 락, 스핀 락처럼 다른 말과 붙여 쓰기 쉽고, 동작을 뜻하는 잠그다와 구분된다 |
| **스레드** | OSTEP 쓰레드, Microsoft·Python 스레드 | 외래어 표기법에 맞다 |
| **동시성** | OSTEP 병행성, PostgreSQL·Microsoft 동시성 | DB와 언어 문서까지 함께 보면 동시성이 더 넓게 쓰인다 |
| **히트율** | OSTEP 히트율 | 캐시 히트, 캐시 미스와 짝이 맞는다 |
| **스케일 아웃 / 스케일 업** | 확인한 문서에 거의 나오지 않는다 | 수평 확장은 샤딩이나 파티셔닝의 수평 분할과 헷갈릴 수 있다 |
| **디지털 서명** | MDN 디지털 서명 | 전자서명은 법률에서 더 넓은 뜻으로 쓴다 |

2027-01-02에 확인한 것이다. 공식 문서의 번역이 바뀌면 다시 확인한다.
