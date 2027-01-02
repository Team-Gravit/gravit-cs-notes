# 출처 기록: database/unit19

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `f29f33e02229`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 38 · 틀림 1 · 조건 빠짐 4 · 근거 못 찾음 1 · 빠진 개념 1 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 공식 | [HikariCP README](https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/README.md) (dev 브랜치) | 48행, 101행, 102행, 103행, 104행, 105행, 106행, 107행, 115행, 170행, 203행 |
| 공식 | [HikariCP Wiki: About Pool Sizing](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing) (현재 위키) | 67행, 70행, 73행, 231행 |
| 공식 | [HikariPool.java](https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/pool/HikariPool.java) (dev 브랜치) | 168행, 198행, 201행, 213행 |
| 공식 | [ProxyConnection.java](https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/pool/ProxyConnection.java) (dev 브랜치) | 42행, 172행, 187행 |
| 공식 | [Spring Boot Reference: SQL Databases](https://docs.spring.io/spring-boot/reference/data/sql.html) (4.x 현재 문서) | 91행, 137행 |
| 공식 | [HikariCP Wiki: Rapid Recovery](https://github.com/brettwooldridge/HikariCP/wiki/Rapid-Recovery) (현재 위키) | 211행, 223행 |
| 공식 | [MySQL 8.4 Reference Manual: Connection Interfaces](https://dev.mysql.com/doc/refman/8.4/en/connection-interfaces.html) (8.4) | 17행, 30행, 55행, 65행, 79행 |
| 공식 | [Spring Boot 2.0 Release Notes](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-2.0-Release-Notes) (2.0) | 89행 |
| 공식 | [PostgreSQL: Message Flow](https://www.postgresql.org/docs/current/protocol-flow.html) (current) | 16행, 19행 |
| 공식 | [HikariCP CHANGES](https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/CHANGES) (dev 브랜치) | 106행 |
| 공식 | [UtilityElf.java](https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/util/UtilityElf.java) (dev 브랜치) | 220행 |
| 공식 | [PoolBase.java](https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/pool/PoolBase.java) (dev 브랜치) | 187행 |
| 공식 | [Apache Commons DBCP Configuration](https://commons.apache.org/proper/commons-dbcp/configuration.html) (현재 문서) | 37행, 170행 |
| 공식 | [HikariDataSource.java](https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/HikariDataSource.java) (dev 브랜치) | 직접 근거 아님 |
| 공식 | [Java SE 21 API: ConnectionPoolDataSource](https://docs.oracle.com/en/java/javase/21/docs/api/java.sql/javax/sql/ConnectionPoolDataSource.html) (21) | 직접 근거 아님 |

## 고칠 곳

- **17행 조건 빠짐**: DB 서버가 세션용 메모리와 프로세스(또는 스레드)를 할당
  - ③ 인증 다음에 ④ 할당이 온다고 고정하지 말고, MySQL은 인증을 처리할 스레드를 먼저 배정하는 등 순서가 DBMS마다 다르다고 한 줄 덧붙인다.
  - 원문: "Connection manager threads associate each client connection with a thread dedicated to it that handles authentication and request processing for that connection."
  - 출처: [MySQL 8.4 Reference Manual: Connection Interfaces](https://dev.mysql.com/doc/refman/8.4/en/connection-interfaces.html)
- **37행 조건 빠짐**: 애플리케이션 시작 시점에 커넥션을 생성해 두므로 요청 대부분은 연결 수립을 기다리지 않는다.
  - 미리 만드는 시점과 개수는 풀마다 다르다고 덧붙인다(Commons DBCP의 initialSize 기본값은 0이고, HikariCP도 기본 생성자로 만들면 첫 getConnection() 때 풀을 만든다).
  - 원문: "The initial number of connections that are created when the pool is started."
  - 출처: [Apache Commons DBCP Configuration](https://commons.apache.org/proper/commons-dbcp/configuration.html)
- **106행 조건 빠짐**: | **keepalive-time** | 120000ms |
  - 기본값 120000ms는 HikariCP 6.2.1에서 바뀐 값이며 그 이전 버전에는 적용되지 않는다고 버전 조건을 적는다.
  - 원문: "* change default keepaliveTime to 2 minutes"
  - 출처: [HikariCP CHANGES](https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/CHANGES)
- **170행 조건 빠짐**: 새는 커넥션은 풀이 회수하지 못하므로 재시작 전까지 복구되지 않는다.
  - HikariCP는 누수를 로그로 알릴 뿐이라고 한정하고, Commons DBCP처럼 설정(기본 꺼짐)으로 오래 반납되지 않은 커넥션을 회수하는 풀도 있다고 적는다.
  - 원문: "Flags to remove abandoned connections if they exceed the removeAbandonedTimout."
  - 출처: [Apache Commons DBCP Configuration](https://commons.apache.org/proper/commons-dbcp/configuration.html)
- **220행 틀림**: 인스턴스당 `maximum-pool-size`가 곧 동시 재연결 상한이다
  - `maximum-pool-size`는 인스턴스가 다시 맺을 커넥션의 총수 상한이고, HikariCP는 기본적으로 풀마다 스레드 하나로 커넥션을 차례로 추가하므로 동시에 몰리는 정도는 주로 인스턴스(풀) 수에 달렸다고 고친다.
  - 원문: "var executor = new ThreadPoolExecutor(1 /*core*/, 1 /*max*/, 5 /*keepalive*/, SECONDS, queue, threadFactory, policy);"
  - 출처: [UtilityElf.java](https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/util/UtilityElf.java)

## 빠진 개념

- **한 스레드가 커넥션을 둘 이상 잡을 때의 풀 교착(pool-locking)**: 풀 크기를 작게 잡으라는 설명에서 바로 '얼마까지 줄여도 되나'가 이어진다. 스레드들이 커넥션을 하나씩 쥔 채 두 번째 커넥션을 기다리면 서로 반납하지 못해 모두 멈추므로 최소 크기 기준이 필요하다.
  - 원문: "pool size = Tn x (Cm - 1) + 1"
  - 출처: [HikariCP Wiki: About Pool Sizing](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing)

## 근거를 찾지 못한 곳

- 170행: 켜 오래 반납되지 않는 커넥션의 호출 위치를 로그로 확인한다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 120000ms (HikariCP 6.2.1부터) (https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/CHANGES)
  - 원문: "Changes in 6.2.1: "change default keepaliveTime to 2 minutes""
- [supported] HikariCP는 누수를 로그로 알릴 뿐 회수하지 않는다. Commons DBCP처럼 기본 꺼짐인 설정으로 회수하는 풀도 있다 (https://commons.apache.org/proper/commons-dbcp/configuration.html)
  - 원문: "Flags to remove abandoned connections if they exceed the removeAbandonedTimout. (default: false)" (문서에서 글자로 확인하지 못함)
- [supported] maximum-pool-size는 인스턴스가 다시 맺는 커넥션의 총수 상한이다. HikariCP는 기본적으로 풀마다 스레드 하나로 차례로 추가하므로 동시에 몰리는 정도는 주로 인스턴스(풀) 수에 달렸다 (https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/util/UtilityElf.java)
  - 원문: "new ThreadPoolExecutor(1 /*core*/, 1 /*max*/, 5 /*keepalive*/, SECONDS, queue, threadFactory, policy)"
- [overstated] 순서는 DBMS마다 다르며, MySQL은 전용 스레드를 먼저 배정하고 그 스레드가 인증을 처리한다는 문장을 덧붙임 (https://dev.mysql.com/doc/refman/8.4/en/connection-interfaces.html)
  - 원문: "Connection manager threads associate each client connection with a thread dedicated to it that handles authentication and request processing for that connection."
- [supported] 시작 시점에 생성해 두면 기다리지 않으며, 미리 만드는 시점과 개수는 풀마다 다르다 (https://commons.apache.org/proper/commons-dbcp/configuration.html)
  - 원문: "The initial number of connections that are created when the pool is started. (initialSize, default: 0)" (문서에서 글자로 확인하지 못함)
- [supported] Commons DBCP의 initialSize 기본값은 0이다 (https://commons.apache.org/proper/commons-dbcp/configuration.html)
  - 원문: "initialSize (default: 0): The initial number of connections that are created when the pool is started." (문서에서 글자로 확인하지 못함)
- [supported] HikariDataSource를 기본 생성자로 만들면 첫 getConnection()이 풀을 시작한다 (https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/HikariDataSource.java)
  - 원문: "The first call to {@link #getConnection()} starts the pool."
- [supported] effective_spindle_count는 활성 데이터가 모두 캐시에 있으면 0이고, 캐시 히트율이 낮아질수록 실제 디스크(스핀들) 수에 가까워진다 (https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing)
  - 원문: "Effective spindle count is zero if the active data set is fully cached, and approaches the actual number of spindles as the cache hit rate falls."
- [supported] 풀 교착(pool-locking)을 피하는 최소 크기는 Tn × (Cm - 1) + 1이며, 최적값이 아니라 교착을 막는 하한이다 (https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing)
  - 원문: "This is not necessarily the optimal pool size, but the minimum required to avoid deadlock."
- [supported] Commons DBCP의 removeAbandonedOnBorrow 등 회수 설정은 기본 꺼짐이다 (https://commons.apache.org/proper/commons-dbcp/configuration.html)
  - 원문: "removeAbandonedOnMaintenance, removeAbandonedOnBorrow (default: false)" (문서에서 글자로 확인하지 못함)
- [supported] HikariCP 누수 감지 로그에는 커넥션을 빌려 간 위치의 스택 트레이스가 남는다 (대여 시 감지 작업을 예약하며 예외 객체를 만든다) (https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/pool/ProxyLeakTask.java , https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/pool/HikariPool.java)
  - 원문: "LOGGER.warn("Connection leak detection triggered for {} on thread {}, stack trace follows", connectionName, threadName, exception);" (문서에서 글자로 확인하지 못함)
- [supported] HikariCP의 커넥션 추가 실행기는 기본적으로 풀마다 스레드 하나다 (https://raw.githubusercontent.com/brettwooldridge/HikariCP/dev/src/main/java/com/zaxxer/hikari/util/UtilityElf.java)
  - 원문: "new ThreadPoolExecutor(1 /*core*/, 1 /*max*/, 5 /*keepalive*/, SECONDS, queue, threadFactory, policy)"
