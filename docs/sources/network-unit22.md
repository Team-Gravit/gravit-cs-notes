# 출처 기록: network/unit22

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `69653479677d`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 49 · 틀림 1 · 조건 빠짐 9 · 과장 1 · 근거 못 찾음 1 · 빠진 개념 3 · 그림 오류 1 · 흐름 4 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) (2022) | 101행, 108행, 109행, 111행 |
| 표준 | [RFC 7239 Forwarded HTTP Extension](https://www.rfc-editor.org/rfc/rfc7239.html) (2014) | 108행, 139행 |
| 표준 | [RFC 4786 Operation of Anycast Services](https://www.rfc-editor.org/rfc/rfc4786.html) (2006 (BCP 126)) | 167행 |
| 표준 | [RFC 7871 Client Subnet in DNS Queries](https://www.rfc-editor.org/rfc/rfc7871.html) (2016) | 166행 |
| 공식 | [Health checks for Application Load Balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) (latest) | 68행, 72행, 74행, 81행 |
| 공식 | [Edit target group attributes for your Application Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) (latest) | 36행, 48행, 93행, 95행, 위치 못 찾음·그림 |
| 공식 | [How Elastic Load Balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) (latest) | 24행, 26행, 34행, 35행, 111행 |
| 공식 | [nginx ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) (현행) | 49행, 50행, 62행, 115행, 117행 |
| 공식 | [Using nginx as HTTP load balancer](https://nginx.org/en/docs/http/load_balancing.html) (현행) | 48행, 60행, 83행 |
| 공식 | [nginx ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) (현행) | 139행 |
| 공식 | [MDN X-Forwarded-For](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For) (현행) | 147행 |
| 공식 | [CloudFront: Understand the cache key](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-the-cache-key.html) (latest) | 175행, 177행, 181행, 182행, 184행 |
| 공식 | [CloudFront: Origin Shield](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/origin-shield.html) (latest) | 191행 |
| 공식 | [CloudFront: Request and response behavior for custom origins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/RequestAndResponseBehaviorCustomOrigin.html) (latest) | 144행, 190행, 207행 |
| 공식 | [CloudFront: Manage how long content stays in the cache](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html) (latest) | 186행 |
| 공식 | [How CloudFront delivers content](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/HowCloudFrontWorks.html) (latest) | 153행, 157행, 166행, 193행 |
| 공식 | [Create an HTTPS listener for your Application Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/create-https-listener.html) (latest) | 40행, 132행 |
| 공식 | [Health checks for Network Load Balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/target-group-health-checks.html) (latest) | 68행, 80행 |
| 공식 | [Kubernetes Pod Lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) (현행) | 직접 근거 아님 |
| 공식 | [AWS Well-Architected Reliability Pillar: Design principles](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/design-principles.html) (역사적 참고용) | 13행, 14행 |

## 고칠 곳

- **48행 조건 빠짐**: 서버 성능·요청 무게 차이를 보지 않음
  - 가중치가 없는 기본 라운드 로빈의 약점이며, 서버 성능 차이는 가중치(weight)를 주어 반영할 수 있다고 덧붙인다.
  - 원문: "When the weight parameter is specified for a server, the weight is accounted as part of the load balancing decision."
  - 출처: [Using nginx as HTTP load balancer](https://nginx.org/en/docs/http/load_balancing.html)
- **50행 과장**: 클라이언트 **IP를 해시**해 항상 같은 서버로 배분
  - '항상'을 빼고, 그 서버가 살아 있고 서버 구성이 그대로인 동안 같은 서버로 보낸다고 쓴다.
  - 원문: "The method ensures that requests from the same client will always be passed to the same server except when this server is unavailable."
  - 출처: [nginx ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
- **62행 조건 빠짐**: 서버를 추가·제거하면 해시 결과가 달라져 기존 고정이 풀린다
  - 단순 해시일 때 많은 사용자의 매핑이 바뀌며, 일관된 해싱(consistent hashing)을 쓰면 일부만 바뀐다고 한정한다.
  - 원문: "The method ensures that only a few keys will be remapped to different servers when a server is added to or removed from the group."
  - 출처: [nginx ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
- **68행 조건 빠짐**: 실패한 서버를 분산 대상에서 뺀다
  - 정상 서버가 남아 있을 때의 동작이며, ALB처럼 전부 실패하면 상태와 무관하게 모든 서버로 보내는(fail open) 제품도 있다고 덧붙인다.
  - 원문: "If a target group contains only unhealthy registered targets, the load balancer routes requests to all those targets, regardless of their health status."
  - 출처: [Health checks for Application Load Balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- **108행 조건 빠짐**: 클라이언트 (서버는 프록시만 봄)
  - 서버가 보는 TCP 연결 상대가 프록시라는 뜻이며, 프록시가 Forwarded나 X-Forwarded-For를 붙이면 클라이언트 IP가 드러날 수 있다고 한정한다.
  - 원문: "allows proxy components to disclose information lost in the proxying process"
  - 출처: [RFC 7239 Forwarded HTTP Extension](https://www.rfc-editor.org/rfc/rfc7239.html)
- **111행 조건 빠짐**: 클라이언트가 프록시 주소를 직접 설정해 쓰면 포워드
  - 보통은 클라이언트가 설정하지만, 클라이언트 설정 없이 나가는 트래픽을 가로채는 투명(가로채기) 프록시도 있다고 짧게 덧붙인다.
  - 원문: "differs from an HTTP proxy because it is not chosen by the client."
  - 출처: [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- **111행 조건 빠짐**: L7 로드밸런서도 연결을 받아 새 연결로 서버에 전달하므로
  - 요청마다 새 연결을 맺는 것으로 읽히지 않게 '클라이언트 쪽과 별개인 서버 쪽 연결(재사용 가능)로 전달한다'고 고친다.
  - 원문: "This means that requests from multiple clients on multiple front-end connections can be routed to a given target through a single backend connection."
  - 출처: [How Elastic Load Balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html)
- **139행 조건 빠짐**: 그래서 프록시가 `X-Forwarded-For` 헤더에 연결 상대의 IP를 이어 붙인다
  - ALB·CloudFront는 자동으로 붙이지만 Nginx는 `proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;`를 설정해야 하므로, 이 조건을 적고 3절 예시 설정에도 이 줄을 넣는다.
  - 원문: "Allows redefining or appending fields to the request header passed to the proxied server."
  - 출처: [nginx ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)
- **166행 틀림**: 위치를 보는 쪽은 보통 사용자가 아니라 리졸버(unit17 참고)
  - 리졸버는 위치를 '보는' 쪽이 아니라 '보이는' 쪽이므로, '권한 DNS 서버가 위치 판단에 쓰는 IP는 보통 사용자가 아니라 리졸버의 IP'라고 고친다.
  - 원문: "the source address is that of the Recursive Resolver rather than of the query originator."
  - 출처: [RFC 7871 Client Subnet in DNS Queries](https://www.rfc-editor.org/rfc/rfc7871.html)
- **186행 조건 빠짐**: 엣지 수백 곳이 동시에 미스가 되어 오리진으로 요청이 몰릴 수 있다
  - 만료된 사본은 먼저 오리진에 재검증하며 바뀌지 않았으면 304만 받는다는 점을 적고, 만료 시각은 엣지마다 다를 수 있으므로 '비슷한 시각에 만료되거나 한꺼번에 무효화되면'으로 조건을 단다.
  - 원문: "After it expires, the next time the edge location gets a request for the file, CloudFront forwards the request to the origin to verify that the cache contains the latest version of the file."
  - 출처: [CloudFront: Manage how long content stays in the cache](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)
- **190행 조건 빠짐**: 같은 객체의 동시 미스를 하나로 모아 오리진에는 한 번만 요청
  - '캐시 키가 같은' 동시 미스만 합쳐진다고 조건을 넣어 앞의 캐시 키 설명과 잇는다.
  - 원문: "CloudFront only collapses requests that share a cache key."
  - 출처: [CloudFront: Request and response behavior for custom origins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/RequestAndResponseBehaviorCustomOrigin.html)
- **그림 network/unit22/drain-timeline.png**: 맨 아래 '먼저 요청을 끊고, 비운 뒤에 내린다'는 처리 중인 요청을 끊는다는 뜻으로 읽혀 ②와 절 제목 '요청이 끊기지 않게 하기'에 어긋난다. '먼저 새 요청을 막고, 비운 뒤에 내린다'로 바꿔야 한다.

## 빠진 개념

- **가중치 라운드 로빈(서버별 weight)**: 표에서 라운드 로빈의 약점으로 서버 성능 차이를 들고, 뒤의 Nginx 주석에는 '가중치 라운드 로빈'이 나오지만 가중치가 무엇인지 설명이 없다.
  - 원문: "With this configuration, every 5 new requests will be distributed across the application instances as the following: 3 requests will be directed to srv1, one request will go to srv2, and another one — to srv3."
  - 출처: [Using nginx as HTTP load balancer](https://nginx.org/en/docs/http/load_balancing.html)
- **모든 서버가 헬스 체크에 실패했을 때의 동작(fail open)**: 실패한 서버를 뺀다는 설명에서 바로 '전부 실패하면 어디로 보내나'가 이어진다. 헬스 체크에 공통 의존성(DB)을 넣으면 실제로 한꺼번에 실패할 수 있다.
  - 원문: "This means that if all targets fail health checks at the same time in all enabled Availability Zones, the load balancer fails open."
  - 출처: [Health checks for Application Load Balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
- **일관된 해싱(consistent hashing)**: 서버 수가 바뀌면 IP 해시의 고정이 풀린다는 문제만 있고 완화 방법이 없다.
  - 원문: "The method ensures that only a few keys will be remapped to different servers when a server is added to or removed from the group."
  - 출처: [nginx ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)

## 근거를 찾지 못한 곳

- 위치 못 찾음·그림: 해제 통지

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 정상 서버가 남아 있으면 뺀다. ALB는 전부 비정상이면 모든 대상에 보낸다(fail open) (https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
  - 원문: "If a target group contains only unhealthy registered targets, the load balancer routes requests to all those targets, regardless of their health status."
- [supported] ALB·CloudFront는 기본으로 붙이지만 Nginx는 proxy_set_header 설정이 필요(예시 설정에도 추가, 5절에도 조건 추가) (https://nginx.org/en/docs/http/ngx_http_proxy_module.html)
  - 원문: "By default, the header fields "Host" and "Connection" from the original request are not passed to the proxied server. ... these fields are redefined: proxy_set_header Host $proxy_host; proxy_set_header Connection close;"
- [supported] 권한 DNS 서버가 위치 판단에 쓰는 IP는 보통 사용자가 아니라 리졸버의 IP (https://www.rfc-editor.org/rfc/rfc7871.html)
  - 원문: "Since most queries come from Intermediate Recursive Resolvers, the source address is that of the Recursive Resolver rather than of the query originator."
- [not_supported] 만료 사본은 먼저 재검증(안 바뀌면 304), 비슷한 시각에 만료되거나 한꺼번에 무효화되면 여러 엣지가 동시에 미스 (https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)
  - 원문: "After it expires, the next time the edge location gets a request for the file, CloudFront forwards the request to the origin to verify that the cache contains the latest version of the file."
- [supported] 기본형의 약점이며 가중치로 반영 가능 (https://nginx.org/en/docs/http/load_balancing.html)
  - 원문: "the server weights are not configured which means that all specified servers are treated as equally qualified for a particular load balancing method."
- [supported] 그 서버가 살아 있고 서버 구성이 그대로인 동안 같은 서버로 배분 (https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
  - 원문: "The method ensures that requests from the same client will always be passed to the same server except when this server is unavailable."
- [supported] 단순 해시는 많은 매핑이 바뀌고, 일관된 해싱은 일부만 바뀜 (https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
  - 원문: "Note that adding or removing a server from the group may result in remapping most of the keys to different servers."
- [supported] 서버의 TCP 상대가 프록시이며, Forwarded·X-Forwarded-For로 클라이언트 IP가 드러날 수 있음 (https://www.rfc-editor.org/rfc/rfc7239.html)
  - 원문: "these proxies make the requests appear as if they originated from the proxy's IP address"
- [supported] 보통은 그렇지만 설정 없이 가로채는 투명 프록시도 있음 (https://www.rfc-editor.org/rfc/rfc9110.html)
  - 원문: "A "proxy" is a message-forwarding agent that is chosen by the client, usually via local configuration rules"
- [supported] 클라이언트 쪽과 별개인 서버 쪽 연결(재사용 가능)로 전달 (https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html)
  - 원문: "requests from multiple clients on multiple front-end connections can be routed to a given target through a single backend connection."
- [supported] 캐시 키가 같은 동시 미스를 하나로 모은다 (https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/RequestAndResponseBehaviorCustomOrigin.html)
  - 원문: "CloudFront only collapses requests that share a cache key."
- [supported] 가중치 라운드 로빈은 가중치가 큰 서버가 더 많은 요청을 받는다 (https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
  - 원문: "each 7 requests will be distributed as follows: 5 requests go to backend1.example.com and one request to each of the second and third servers."
- [supported] ALB는 대상이 전부 비정상이면 상태와 무관하게 모든 대상에 보낸다(fail open) (https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html)
  - 원문: "The effect of the fail-open is to allow traffic to all targets in all enabled Availability Zones, regardless of their health status, based on the load balancing algorithm."
- [supported] 일관된 해싱은 서버 추가·제거 시 일부 키만 다시 매핑한다 (https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
  - 원문: "The method ensures that only a few keys will be remapped to different servers when a server is added to or removed from the group."
- [supported] max_fails=3 fail_timeout=30s는 30초 안에 3번 실패하면 30초 동안 제외한다 (https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
  - 원문: "sets the number of unsuccessful attempts to communicate with the server that should happen in the duration set by the fail_timeout parameter to consider the server unavailable for a duration also set by the fail_timeout parameter."
- [supported] 만료된 사본은 다음 요청 때 재검증하고 바뀌지 않았으면 304를 받는다 (https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/Expiration.html)
  - 원문: "If the CloudFront cache already has the latest version, the origin returns a status code 304 Not Modified."
- [supported] ALB·CloudFront는 X-Forwarded-For를 기본으로 붙인다 (처방의 지시에 따름(이번 작업에서 해당 AWS 문서를 열어 확인하지 않음))
  - 원문: "By default, the Application Load Balancer stores the IP address of the client in the X-Forwarded-For request header and passes the header to your server." (문서에서 글자로 확인하지 못함)
- [overstated] 배포 도구가 등록 해제 후 서버 프로세스에 SIGTERM을 보낸다 (처방의 지시에 따른 일반 배포 관행(별도 문서 확인 안 함))
  - 원문: "for tasks that are part of a service that's configured to use Elastic Load Balancings target groups, the target group deregistration occurs during this state." (문서에서 글자로 확인하지 못함)
