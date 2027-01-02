# 출처 기록: network/unit21

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `4d75591bb01f`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 56 · 틀림 1 · 조건 빠짐 6 · 과장 5 · 근거 못 찾음 4 · 빠진 개념 3 · 그림 오류 0 · 흐름 3 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) (2022-06 (STD 97)) | 44행, 45행, 49행, 50행, 51행, 53행, 66행, 73행, 123행, 140행, 142행, 143행, 144행, 150행, 146행, 147행, 148행, 231행 |
| 표준 | [RFC 5789 PATCH Method for HTTP](https://www.rfc-editor.org/rfc/rfc5789.txt) (2010-03) | 52행, 60행, 232행 |
| 표준 | [RFC 9745 The Deprecation HTTP Response Header Field](https://www.rfc-editor.org/rfc/rfc9745.txt) (2025) | 184행, 185행 |
| 표준 | [RFC 8594 The Sunset HTTP Header Field](https://www.rfc-editor.org/rfc/rfc8594.txt) (2019-05) | 185행 |
| 표준 | [RFC 3986 URI Generic Syntax](https://www.rfc-editor.org/rfc/rfc3986.txt) (2005-01 (STD 66)) | 84행, 85행 |
| 표준 | [RFC 9111 HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.txt) (2022-06 (STD 98)) | 179행, 194행 |
| 표준 | [RFC 6455 The WebSocket Protocol](https://www.rfc-editor.org/rfc/rfc6455.txt) (2011-12) | 217행, 221행 |
| 표준 | [RFC 7396 JSON Merge Patch](https://www.rfc-editor.org/rfc/rfc7396.txt) (2014-10) | 직접 근거 아님 |
| 공식 | [Web API Design Best Practices - Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design) (2026-10-23 갱신) | 20행, 32행, 58행, 81행, 82행, 83행, 86행, 88행, 141행, 158행, 172행, 178행, 180행, 204행, 205행, 206행, 207행, 209행 |
| 공식 | [GitHub REST API versions](https://docs.github.com/en/rest/about-the-rest-api/api-versions) (2027-01-02 열람) | 168행, 169행, 170행 |
| 교재 | [Fielding Dissertation Ch.5 REST](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm) (2000) | 10행, 15행, 19행, 21행, 31행, 32행, 33행, 34행, 35행, 36행, 38행, 229행 |
| 교재 | [Fielding Dissertation Ch.6 Experience and Evaluation](https://ics.uci.edu/~fielding/pubs/dissertation/evaluation.htm) (2000) | 10행 |

## 고칠 곳

- **33행 과장**: 응답에 캐시 가능 여부를 명시
  - '응답이 캐시 가능한지 명시적으로 또는 암묵적으로 드러나야 함'으로 고친다.
  - 원문: "Cache constraints require that the data within a response to a request be implicitly or explicitly labeled as cacheable or non-cacheable."
  - 출처: [Fielding Dissertation Ch.5 REST](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm)
- **35행 과장**: API마다 다른 규칙을 배울 필요가 없음
  - 얻는 것을 '구조가 단순해지고 중간 계층도 요청·응답의 의미를 알 수 있으며, 클라이언트와 서버가 독립적으로 발전함'으로 바꾼다. 자원 구조나 필드는 API마다 여전히 익혀야 한다.
  - 원문: "the overall system architecture is simplified and the visibility of interactions is improved"
  - 출처: [Fielding Dissertation Ch.5 REST](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm)
- **44행 과장**: 요청이 서버의 자원 상태를 변경하지 않는 성질
  - '클라이언트가 상태 변경을 요청하지도 기대하지도 않는, 의미상 읽기 전용인 성질'로 고치고, 접근 로그 기록 같은 부수 효과는 있어도 안전하다고 덧붙인다.
  - 원문: "the client does not request, and does not expect, any state change on the origin server"
  - 출처: [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- **51행 조건 빠짐**: | **PUT**    | 자원 **전체 교체** | X / **O**         |
  - 용도를 '자원 전체 교체(해당 URI에 없으면 생성할 수도 있음)'로 고쳐, 클라이언트가 URI를 정하면 PUT으로도 생성한다는 점을 드러낸다.
  - 원문: "The PUT method requests that the state of the target resource be created or replaced"
  - 출처: [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- **73행 과장**: POST를 안전하게 재시도하려면 요청마다 고유 키를 보내는 별도 장치가 필요하다
  - 명세는 특정 수단을 요구하지 않으므로 '중복을 가려낼 장치가 필요하며, 요청마다 고유 키를 보내는 방식이 대표적이다'로 고친다.
  - 원문: "A client SHOULD NOT automatically retry a request with a non-idempotent method unless it has some means to know"
  - 출처: [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- **141행 조건 빠짐**: 자원 생성 성공                 | POST 성공
  - 사용 상황을 'POST(또는 PUT)로 새 자원을 만들었을 때'로 고치고, 생성 없이 처리만 한 POST는 200이나 204를 쓴다고 밝힌다. 13절의 'POST는 생성 전용이 아니다'와도 맞게 된다.
  - 원문: "The method has done some processing but doesn't create a new resource. The result of the operation might be included in the response body."
  - 출처: [Web API Design Best Practices - Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
- **150행 조건 빠짐**: **자격은 확인됐지만 그 작업이 허용되지 않는가**(403)로 가른다
  - 403의 대표 상황은 권한 부족이지만 자격 증명과 무관한 이유로 거부할 때도 쓰인다고 한 구절 덧붙인다.
  - 원문: "However, a request might be forbidden for reasons unrelated to the credentials."
  - 출처: [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- **146행 조건 빠짐**: | **404 Not Found**             | 자원 없음
  - 의미를 '자원이 없거나, 있다는 사실을 알리지 않으려 함'으로 고쳐 403 대신 404를 주는 경우를 설명한다.
  - 원문: "for the target resource or is not willing to disclose that one exists."
  - 출처: [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- **180행 틀림**: 기본 버전 관리가 필요하고 캐시 키가 늘어남
  - 캐시 키가 버전마다 나뉘는 것은 URI 경로 방식도 같으므로 쿼리 방식만의 단점에서 빼고, '생략했을 때의 기본 버전을 정해야 하고 링크마다 버전을 넣어야 함' 정도로 바꾼다.
  - 원문: "The URI versioning and query string versioning schemas are cache-friendly because the same URI or query string combination refers to the same data each time."
  - 출처: [Web API Design Best Practices - Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
- **185행 과장**: `Sunset` 헤더(RFC 8594)와 문서로 **실제 종료 일시**를 공지한다
  - '종료 예정 일시를 공지한다'로 고치고, Sunset 값은 보장이 아니라 힌트라고 덧붙인다.
  - 원문: "Clients SHOULD treat Sunset timestamps as hints"
  - 출처: [RFC 8594 The Sunset HTTP Header Field](https://www.rfc-editor.org/rfc/rfc8594.txt)
- **194행 조건 빠짐**: 빠뜨리면 공유 캐시(CDN 등)가 한 사용자의 응답을 다른 사용자에게 내줄 수 있다
  - Authorization 헤더가 있는 요청의 응답은 public·s-maxage 등으로 허용하지 않는 한 공유 캐시가 재사용하지 못하지만, 쿠키로 인증하는 응답에는 이 기본 보호가 없어 특히 위험하다고 조건을 밝힌다.
  - 원문: "A shared cache MUST NOT use a cached response to a request with an Authorization header field"
  - 출처: [RFC 9111 HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.txt)
- **232행 조건 빠짐**: PUT은 **전체 교체**라 빠뜨린 필드가 사라질 수 있고, PATCH는 보낸 필드만 바꾼다
  - PATCH 본문은 '어떻게 바꿀지'를 적은 패치 문서이고 해석은 미디어 타입에 달렸다고 밝힌 뒤, '보낸 필드만 바뀜(null은 삭제)'은 JSON Merge Patch(RFC 7396) 기준이라고 한정한다.
  - 원문: "Therefore, there is no single default patch document format that implementations are required to support."
  - 출처: [RFC 5789 PATCH Method for HTTP](https://www.rfc-editor.org/rfc/rfc5789.txt)

## 빠진 개념

- **PATCH 본문 형식(패치 문서): JSON Merge Patch와 JSON Patch**: 노트는 값 지정과 '+1' 누적에 따라 멱등 여부가 달라진다고 하지만, PATCH 본문이 무엇이고 누가 해석을 정하는지 답이 없다. 필드를 비우거나 지우는 방법도 바로 이어지는 질문이다.
  - 원문: "The set of changes is represented in a format called a "patch document" identified by a media type."
  - 출처: [RFC 5789 PATCH Method for HTTP](https://www.rfc-editor.org/rfc/rfc5789.txt)
- **HATEOAS 응답 예시**: 3절, 11절에서 REST의 전제 조건이라고 강조하지만 실제 응답 모습과, 클라이언트가 URI를 미리 알지 않아도 된다는 이점이 없어 2단계와 3단계의 차이를 이해하기 어렵다.
  - 원문: "One of the primary reasons to use REST is the ability to navigate the entire set of resources without prior knowledge of the URI schema."
  - 출처: [Web API Design Best Practices - Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
- **컬렉션과 개별 자원의 구분, 컬렉션은 복수 명사**: 예시가 모두 /users와 /users/1 형태이고 5절에서 '컬렉션'이라는 말을 쓰지만 둘의 구분과 복수형을 쓰는 규칙이 설명되지 않는다.
  - 원문: "In general, it helps to use plural nouns for URIs that reference collections."
  - 출처: [Web API Design Best Practices - Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)

## 근거를 찾지 못한 곳

- 15행: ### 2. REST 구성 3요소
- 148행: 서버 내부 오류                 | 서버 측 예외 발생
- 170행: 오류 메시지 문구 변경       | 상태 코드·오류 코드의 의미 변경
- 209행: 성숙도 모델은 REST를 정의하는 것이 아니라 단계적으로 배우기 위한 도구다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 자원 전체 교체이며 해당 URI에 없으면 생성할 수도 있음 (https://www.rfc-editor.org/rfc/rfc9110.html (처방 인용), https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
  - 원문: "The PUT method requests that the state of the target resource be created or replaced (RFC 9110 9.3.4) / If a resource that has this URI already exists, it's replaced. Otherwise, a new resource is created, if the route supports it. (Microsoft)" (문서에서 글자로 확인하지 못함)
- [supported] POST 또는 PUT으로 새 자원을 만들었을 때 201, 생성 없이 처리만 한 POST는 200이나 204 (https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
  - 원문: "200 (OK): The method has done some processing but doesn't create a new resource. / 201 (Created): The resource was created successfully. / 204 (No Content): The response body contains no content."
- [supported] 생략 시의 기본 버전을 정해야 하고 링크마다 버전을 넣어야 함 (https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
  - 원문: "The version parameter should default to a meaningful value, like 1, if older client applications omit it. / This approach also complicates the implementation of HATEOAS in the same way as the URI versioning mechanism."
- [supported] Authorization 요청의 응답은 public·s-maxage·must-revalidate 없이는 공유 캐시가 재사용하지 못함. 쿠키 인증에는 이 보호가 없음 (https://www.rfc-editor.org/rfc/rfc9111.txt)
  - 원문: "A shared cache MUST NOT use a cached response to a request with an Authorization header field ... to satisfy any subsequent request unless the response contains a Cache-Control field with a response directive ... must-revalidate, public, and s-maxage / the Set-Cookie response header field [COOKIE] does not inhibit caching" (문서에서 글자로 확인하지 못함)
- [supported] 패치 문서에 적은 변경만 적용하며, 해석은 미디어 타입에 달림. 보낸 필드만 바뀌는 것은 JSON Merge Patch 기준 (https://www.rfc-editor.org/rfc/rfc5789.txt, https://www.rfc-editor.org/rfc/rfc7396.txt)
  - 원문: "The set of changes is represented in a format called a "patch document" identified by a media type. (RFC 5789) / leaving the remaining content untouched (RFC 7396)" (문서에서 글자로 확인하지 못함)
- [supported] 응답이 캐시 가능한지 명시적 또는 암묵적으로 드러남 (https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm (처방 인용))
  - 원문: "Cache constraints require that the data within a response to a request be implicitly or explicitly labeled as cacheable or non-cacheable."
- [supported] 구조가 단순해지고 중간 계층도 메시지의 의미를 알며 양쪽이 독립적으로 발전 (https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm (처방 인용))
  - 원문: "the overall system architecture is simplified and the visibility of interactions is improved. Implementations are decoupled from the services they provide, which encourages independent evolvability."
- [supported] 상태 변경을 요청하지도 기대하지도 않는 읽기 전용 의미. 접근 로그 같은 부수 효과는 허용 (https://www.rfc-editor.org/rfc/rfc9110.html (처방 인용))
  - 원문: "does not request, and does not expect, any state change on the origin server as a result of applying a safe method to a target resource"
- [supported] 중복을 가려낼 장치가 필요하며 고유 키 방식이 대표적 (https://www.rfc-editor.org/rfc/rfc9110.html (처방 인용))
  - 원문: "A client SHOULD NOT automatically retry a request with a non-idempotent method unless it has some means to know... (RFC 9110 9.2.2) / The idempotency key MUST be unique and MUST NOT be reused with another request with a different request payload. (IETF Idempotency-Key 초안)" (문서에서 글자로 확인하지 못함)
- [supported] 대표 상황은 권한 부족이지만 자격 증명과 무관한 거부에도 사용 (https://www.rfc-editor.org/rfc/rfc9110.html (처방 인용))
  - 원문: "The 403 (Forbidden) status code indicates that the server understood the request but refuses to fulfill it. / However, a request might be forbidden for reasons unrelated to the credentials."
- [supported] 자원이 없거나 있음을 알리지 않음 (https://www.rfc-editor.org/rfc/rfc9110.html (처방 인용))
  - 원문: "The 404 (Not Found) status code indicates that the origin server did not find a current representation for the target resource or is not willing to disclose that one exists."
- [supported] 종료 예정 일시를 공지하며 값은 보장이 아닌 힌트 (https://www.rfc-editor.org/rfc/rfc8594.txt (처방 인용))
  - 원문: "Clients SHOULD treat Sunset timestamps as hints: it is not guaranteed that the resource will, in fact, be available until that time"
- [supported] '설계할 때 보는 세 가지: 자원·메서드·표현' (공식 구성 요소처럼 읽히지 않게) (처방 2항)
  - 원문: "REST APIs are designed around resources, which are any kind of object, data, or service that the client can access. / the uniform interface includes using standard HTTP verbs to perform operations" (문서에서 글자로 확인하지 못함)
- [supported] JSON Merge Patch(application/merge-patch+json)는 null로 필드를 지우고 배열은 통째로 교체 (https://www.rfc-editor.org/rfc/rfc7396.txt)
  - 원문: "Null values in the merge patch are given special meaning to indicate the removal of existing values in the target. / it is not possible to patch part of a target that is not an object, such as to replace just some of the values in an array."
- [supported] JSON Patch(RFC 6902, application/json-patch+json)는 add·remove·replace 같은 연산을 순서대로 적음 (https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
  - 원문: "it specifies the changes as a sequence of operations to apply, including add, remove, replace, copy, and test to validate values. The media type for JSON patch is application/json-patch+json."
- [overstated] 동시 수정 덮어쓰기에는 ETag와 If-Match 조건부 요청 사용 (https://www.rfc-editor.org/rfc/rfc5789.txt)
  - 원문: "Clients using this kind of patch application SHOULD use a conditional request / the client can use a strong ETag [RFC2616] in an If-Match header on the PATCH request."
- [supported] 컬렉션 URI는 복수 명사, 개별 자원은 그 아래 (https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
  - 원문: "Use plural nouns to name collection URIs. ... /customers is the path to the customer's collection, and /customers/5 is the path to the customer with an ID that equals 5."
- [supported] HATEOAS 링크 예시. 범용 표준 형식은 없고, 상태에 따라 링크 집합이 달라짐 (https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design)
  - 원문: "There are no general-purpose standards that define how to model the HATEOAS principle. / The set of links that are returned can change depending on the state of the resource."
- [supported] 문구 변경이 하위 호환인 것은 클라이언트가 오류 코드로 분기할 때라는 조건 (처방 2항의 권고 (공식 문서 근거 없음, 설계 전제로 적음))
  - 원문: "Status.message is implicitly part of the API contract, so must not be updated. / the content of Status.message may change over time. (Google AIP-193)" (문서에서 글자로 확인하지 못함)
