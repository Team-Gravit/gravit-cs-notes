## 네트워크 계층

안드로이드 앱의 HTTP 통신은 사실상 **OkHttp + Retrofit** 조합이다. 둘은 역할이 다르고, **인터셉터(Interceptor)**로 인증·로깅·재시도를 어디에 끼울지, 네트워크 오류를 UI까지 어떻게 전달할지가 실무 품질을 가른다.

<br>

### 1. 계층 구조와 역할 분담

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit08/layer-stack.png" width="100%">

| **항목** | **OkHttp** | **Retrofit** |
| --- | --- | --- |
| **위치** | 실제 전송을 맡는 HTTP 클라이언트 | OkHttp 위의 타입 안전 REST 어댑터 |
| **맡는 일** | 커넥션 풀, TLS, HTTP/2, 캐시, 타임아웃, 인터셉터 | 메서드 ↔ URL·파라미터 매핑, JSON 직렬화, 코루틴 지원 |
| **입출력 단위** | `Request` / `Response` (바이트·헤더) | 코틀린 함수 호출 / 데이터 클래스 |
| **없으면?** | Retrofit이 동작 불가 (Retrofit은 OkHttp에 의존) | OkHttp만으로도 통신은 가능하지만 보일러플레이트가 급증한다 |
| **설정할 것** | 인증 헤더, 로깅, 재시도, 캐시, 인증서 고정 | Base URL, 컨버터(Moshi·Kotlinx Serialization·Gson), 호출 어댑터 |

그림 맨 위의 **Repository**는 도메인 모델 변환, 캐시 정책, 오류의 도메인 오류 매핑을 담당한다 (unit09 참고).

Retrofit은 호출을 `okhttp3.Call.Factory`로 만든다. `client(okHttpClient)`는 이 값을 설정하는 편의 메서드이고, 아무것도 지정하지 않으면 기본 `OkHttpClient`가 쓰인다. 그래서 타임아웃·인터셉터 같은 통신 설정은 전부 OkHttp 쪽에 둔다.

<br>

### 2. 기본 구성

```kotlin
interface UserApi {
    @GET("users/{id}")
    suspend fun getUser(@Path("id") id: Long): UserDto

    @POST("users")
    suspend fun createUser(@Body b: CreateUserRequest): Response<UserDto>
}

val okHttpClient = OkHttpClient.Builder()
    .connectTimeout(10, TimeUnit.SECONDS)
    .readTimeout(30, TimeUnit.SECONDS)
    .addInterceptor(AuthInterceptor(tokenStore))     // 앱 인터셉터
    .authenticator(TokenAuthenticator(tokenStore))   // 3-1
    .addInterceptor(HttpLoggingInterceptor().apply {
        level = if (BuildConfig.DEBUG) Level.BODY else Level.NONE
    })
    .build()

val retrofit = Retrofit.Builder()
    .baseUrl("https://api.example.com/v1/")          // '/' 아니면 예외
    .client(okHttpClient)
    .addConverterFactory(MoshiConverterFactory.create())
    .build()
```

- `OkHttpClient`와 `Retrofit`은 **앱 전체에서 하나만** 만들어 공유한다. 커넥션 풀·스레드 풀은 클라이언트 단위라, 요청마다 새로 만들면 연결 재사용이 사라진다
- OkHttp 타임아웃 기본값은 연결·읽기·쓰기 **각 10초**, 호출 전체 제한인 `callTimeout`은 **0(제한 없음)**이다
- `suspend` 함수는 Retrofit 2.6 이상에서 지원한다. `Dispatchers.IO`로 전환되는 것은 아니고, Retrofit이 내부에서 `Call.enqueue`로 OkHttp 스레드에 요청을 맡기고 코루틴을 중단했다가 재개한다. 그래서 메인 스레드에서 불러도 막히지 않고, 호출 측에서 `withContext`로 감쌀 필요도 없다

| **반환 타입** | **4xx·5xx 응답** | **연결 실패·타임아웃** |
| --- | --- | --- |
| **`T`** (`UserDto`) | `HttpException` 던짐 | `IOException` 던짐 |
| **`Response<T>`** | 값으로 받음 (`isSuccessful`, `errorBody()`) | `IOException` 던짐 |

<br>

### 3. 인터셉터 체인

인증 헤더를 인터셉터 없이 처리하면 모든 API 메서드에 `@Header("Authorization")` 파라미터를 붙이고, 토큰 만료(401) 처리도 호출부마다 반복해야 한다. **인터셉터**는 요청·응답 경로 한곳에서 이를 처리하는 훅이다. 요청을 수정·관찰·재시도·단락(short-circuit)할 수 있고, `chain.proceed(request)`로 다음 단계에 넘긴다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit08/interceptor-chain.png" width="100%">

애플리케이션 인터셉터는 `addInterceptor()`로, 네트워크 인터셉터는 `addNetworkInterceptor()`로 등록한다. 그림에서 볼 것은 두 가지다. 앱 인터셉터는 코어 **바깥**이라 재시도·리다이렉트를 몰라서 요청당 한 번만 보고, 네트워크 인터셉터는 코어 **안쪽**이라 실제 왕복마다 보인다.

| **항목** | **애플리케이션 인터셉터** | **네트워크 인터셉터** |
| --- | --- | --- |
| **호출 횟수** | 요청당 정확히 1회 | 네트워크 왕복마다 (리다이렉트면 여러 번) |
| **캐시 응답** | 호출됨 | 호출 안 됨 |
| **볼 수 있는 것** | 앱이 만든 원본 요청, 최종 응답 | OkHttp가 헤더를 보탠 실제 전송 요청, 압축된 원본 응답 |
| **용도** | 인증 헤더, 공통 파라미터, 로깅, 재시도 로직 | 전송 바이트 분석, 네트워크 진단 |

```kotlin
class AuthInterceptor(private val tokens: TokenStore) : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val req = chain.request()
        val token = tokens.accessToken() ?: return chain.proceed(req)
        return chain.proceed(
            req.newBuilder().header("Authorization", "Bearer $token").build()
        )
    }
}
```

<br>

### 3-1. Authenticator — 401 이후 토큰 갱신

OkHttp는 서버가 **401**을 보내면 `authenticator`를, 프록시가 **407**을 보내면 `proxyAuthenticator`를 부른다. 새 요청을 반환하면 OkHttp가 그 요청을 다시 보내고, `null`을 반환하면 포기한다. 갱신이 계속 실패해 같은 401이 반복되지 않도록 `priorResponse`를 따라가며 횟수를 세어 끊는다.

```kotlin
class TokenAuthenticator(private val tokens: TokenStore) : Authenticator {
    private val lock = Any()

    override fun authenticate(route: Route?, response: Response): Request? {
        if (responseCount(response) >= 2) return null
        val used = response.request.header("Authorization")
            ?.removePrefix("Bearer ")
        synchronized(lock) {
            val saved = tokens.accessToken()
            val token = when {
                saved != null && saved != used -> saved   // 이미 갱신됨
                else -> tokens.refreshBlocking() ?: return null
            }
            return response.request.newBuilder()
                .header("Authorization", "Bearer $token").build()
        }
    }

    private fun responseCount(r: Response): Int =
        generateSequence(r) { it.priorResponse }.count()
}
```

만료된 토큰 T1으로 요청 A·B·C가 동시에 나가 모두 401을 받았다고 하자. 리프레시 토큰을 한 번 쓰면 폐기하는 서버(rotation)라면 결과가 갈린다.

<img src="https://raw.githubusercontent.com/Team-Gravit/gravit-cs-notes/main/images/common-aos/unit08/refresh-race.png" width="100%">

위 코드의 핵심은 락을 얻은 **뒤에** 저장된 토큰(`saved`)과 실패한 요청이 쓴 토큰(`used`)을 비교하는 줄이다. 다르면 다른 스레드가 이미 갱신했다는 뜻이므로 갱신 없이 새 토큰으로 재요청한다.

> ⚠️ `authenticate`는 OkHttp 스레드에서 도는 블로킹 함수다. 안에서 `runBlocking`으로 suspend 함수를 기다리면 OkHttp의 스레드를 붙잡으므로, 갱신 호출은 블로킹 API로 만든다.

<br>

### 4. 재시도 전략

### 4-1. OkHttp가 자동으로 하는 것

| **상황** | **자동 재시도** | **조건** |
| --- | --- | --- |
| **연결 실패** | 예 | `retryOnConnectionFailure`(기본 true): 닿지 않는 IP, 끊어진 풀 커넥션, 닿지 않는 프록시 |
| **리다이렉트 3xx** | 예, 최대 20번 | `followRedirects`(기본 true). 넘으면 `ProtocolException` |
| **401** | `Authenticator`가 새 요청을 주면 | 3-1 |
| **408, 503 + `Retry-After: 0`** | 같은 요청 1번 더 | 408은 `retryOnConnectionFailure`가 true이고, `Retry-After`가 없거나 0이며, 직전 응답이 408이 아닐 때 (one-shot 본문은 제외) |
| **그 밖의 5xx, 응답 대기 중 타임아웃** | 아니오 | 서버에 닿았을 수 있어 멱등성은 개발자가 판단 |

<br>

### 4-2. 애플리케이션 레벨 재시도

```kotlin
suspend fun <T> retryWithBackoff(
    times: Int = 3, initialDelayMs: Long = 500, maxDelayMs: Long = 5_000,
    shouldRetry: (Throwable) -> Boolean = { it is IOException },
    block: suspend () -> T
): T {
    var delayMs = initialDelayMs
    repeat(times - 1) {
        try {
            return block()
        } catch (e: Throwable) {
            if (!shouldRetry(e)) throw e
        }
        delay(delayMs + Random.nextLong(0, delayMs / 2))   // 지터
        delayMs = (delayMs * 2).coerceAtMost(maxDelayMs)
    }
    return block()                       // 마지막 시도는 예외 그대로 전파
}
```

`times = 5`일 때 대기 시간은 이렇게 늘어난다 (지터는 0 ~ 지연의 절반 미만).

```
시도 1 실패 → 500ms + 지터 → 시도 2 실패 → 1000ms + 지터
시도 3 실패 → 2000ms + 지터 → 시도 4 실패 → 4000ms + 지터
시도 5 (마지막) → 실패하면 예외 전파   (다음 지연은 상한 5000ms)
```

지연을 두 배씩 늘리는 **지수 백오프**는 서버가 복구될 시간을 주고, **지터**는 같은 순간 실패한 수많은 클라이언트가 같은 시각에 재시도해 서버를 다시 쓰러뜨리는 것을 막는다.

| **상황** | **재시도** | **이유** |
| --- | --- | --- |
| **`IOException`** (연결 끊김, 타임아웃) | GET 등 멱등 요청만 | 서버 도달 여부 불명 — POST는 중복 생성 위험. 서버가 **멱등성 키(Idempotency-Key)**를 지원할 때만 POST도 가능 |
| **503·429** | `Retry-After` 존중 후 | 서버가 일시 과부하임을 알림 |
| **500·502** | 제한적으로 | 502(게이트웨이 오류)는 일시적일 때가 많지만, 500(서버 내부 오류)은 서버 버그면 반복해도 실패 |
| **400·404·422** | 하지 않음 | 같은 요청은 같은 실패 |
| **401** | 토큰 갱신 후 1회 | `Authenticator` 담당 |

<br>

### 5. 에러 처리 — 네트워크 예외를 UI까지 전달하기

실패는 HTTP 오류(`HttpException`), 타임아웃, 연결 불가 세 부류로 나온다. Repository 경계에서 **도메인 오류 타입**으로 바꿔 ViewModel이 HTTP 세부 사항을 모르게 한다 (unit09 참고).

```kotlin
sealed interface NetworkError {
    data object NoConnection : NetworkError
    data object Timeout : NetworkError
    data class Http(val code: Int, val message: String?) : NetworkError
    data class Unknown(val cause: Throwable) : NetworkError
}

suspend fun <T> safeApiCall(call: suspend () -> T): Result<T> = try {
    Result.success(call())
} catch (e: HttpException) {                    // 4xx·5xx
    Result.failure(ApiException(NetworkError.Http(e.code(), e.message())))
} catch (e: InterruptedIOException) {           // SocketTimeout, callTimeout 초과
    Result.failure(ApiException(NetworkError.Timeout))
} catch (e: IOException) {                      // UnknownHost, Connect 등
    Result.failure(ApiException(NetworkError.NoConnection))
}
```

- `InterruptedIOException`(`SocketTimeoutException`의 상위 타입)은 `IOException`의 하위 타입이라 **더 구체적인 쪽을 먼저** 잡아야 한다. `callTimeout` 초과는 `SocketTimeoutException`이 아니라 `InterruptedIOException`으로 온다
- `CancellationException`은 `IOException`이 아니라서 위 `catch`에 걸리지 않고 그대로 전파된다. `catch (e: Throwable)`로 넓게 잡는다면 반드시 다시 던진다. 삼키면 취소가 일반 오류처럼 처리되고, 화면이 닫힌 뒤에도 다음 취소 확인 지점까지 남은 코드가 실행된다
- 오프라인 여부는 예외에만 기대지 말고 `ConnectivityManager`의 네트워크 콜백으로 **사전 상태**를 보여 주면 사용자 경험이 좋다

> 💡 `Level.BODY`는 요청·응답 본문을 읽어 로그로 남기므로 릴리스 빌드에 남기면 성능 저하와 토큰·개인정보 노출로 이어진다. `BuildConfig.DEBUG`로 분기한다 (unit10 참고).

<br>

### 6. 정리 — 면접·실무 체크포인트

| **질문** | **핵심 답변** |
| --- | --- |
| **Retrofit과 OkHttp의 차이는?** | OkHttp는 실제 HTTP 클라이언트, Retrofit은 인터페이스를 요청으로 번역하는 어댑터. 통신 설정은 OkHttp에 둔다 |
| **앱 vs 네트워크 인터셉터는?** | 앱은 요청당 1회·캐시 응답도 통과, 네트워크는 실제 왕복마다·캐시 적중 시 건너뜀 |
| **동시에 401이 오면?** | `Authenticator`에서 락으로 직렬화하고, 락을 얻은 뒤 토큰이 이미 바뀌었는지 확인해 갱신을 1번만 한다 |
| **OkHttp의 자동 재시도는?** | 연결 실패·리다이렉트(최대 20번)·401(Authenticator). 그 밖의 5xx·타임아웃은 앱이 판단 |

오류의 도메인 변환은 **unit09**, 인증서 고정·평문 통신 차단은 **unit10**을 참고한다.
