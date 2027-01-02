# 출처 기록: web-security/unit11

2027-01-02 공식 문서 감사. 행 번호는 감사 당시 노트 기준(본문 해시 `cf226d2176bd`)이다. AI가 비교한 결과이며 사람이 전부 확인한 것은 아니다.

확인 34 · 틀림 2 · 조건 빠짐 2 · 과장 2 · 근거 못 찾음 2 · 빠진 개념 2 · 그림 오류 0 · 흐름 2 · 인용 불일치 0

## 근거 문서

| **등급** | **문서** | **확인한 곳** |
| --- | --- | --- |
| 표준 | [WHATWG MIME Sniffing Standard](https://mimesniff.spec.whatwg.org/) (Living Standard) | 79행, 80행, 81행, 82행 |
| 표준 | [Jakarta Servlet Specification 6.0](https://jakarta.ee/specifications/servlet/6.0/jakarta-servlet-spec-6.0) (6.0) | 35행 |
| 공식 | [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) (현행 웹판 (2027-01-02 열람)) | 11행, 15행, 36행, 45행, 46행, 49행, 55행, 106행, 126행, 141행, 159행, 161행, 168행, 172행 |
| 공식 | [Apache HTTP Server 2.4 mod_mime](https://httpd.apache.org/docs/2.4/mod/mod_mime.html) (2.4) | 69행 |
| 공식 | [Apache HTTP Server 2.4 core (AllowOverride)](https://httpd.apache.org/docs/2.4/mod/core.html) (2.4) | 직접 근거 아님 |
| 공식 | [Red Hat: ImageTragick (CVE-2016-3714)](https://access.redhat.com/security/vulnerabilities/ImageTragick) (2016) | 163행, 165행, 166행 |
| 공식 | [NVD CVE-2016-3714](https://nvd.nist.gov/vuln/detail/CVE-2016-3714) | 직접 근거 아님 (열지 못함) |
| 공식 | [Java SE 21 API: java.nio.file.Path](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/nio/file/Path.html) (21) | 184행, 215행, 193행 |
| 공식 | [CWE-434 Unrestricted Upload of File with Dangerous Type](https://cwe.mitre.org/data/definitions/434.html) (4.19) | 9행, 16행, 44행 |
| 공식 | [CWE-22 Path Traversal](https://cwe.mitre.org/data/definitions/22.html) (현행 웹판) | 176행, 188행 |
| 공식 | [MDN X-Content-Type-Options](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options) (현행 웹판) | 직접 근거 아님 |
| 공식 | [PHP Manual: POST method uploads](https://www.php.net/manual/en/features.file-upload.post-method.php) (현행 웹판) | 37행 |
| 교재 | [A better zip bomb (WOOT '19, David Fifield)](https://www.usenix.org/system/files/woot19-paper_fifield_0.pdf) (2019) | 190행, 215행 |

## 고칠 곳

- **11행 조건 빠짐**: 공격이 성립하려면 세 조건이 **모두** 필요하다. 하나만 끊어도 공격은 실패한다.
  - 세 조건은 '웹쉘 실행 공격'에 한한 것이라고 밝히고, 서버가 실행하지 않아도 브라우저에서 실행되는 HTML·SVG나 파서 취약점 공격은 따로 남는다고 덧붙인다.
  - 원문: "Client-side active content (XSS, CSRF, etc.) that could endanger other users if the files are publicly retrievable."
  - 출처: [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
- **35행 조건 빠짐**: `shell.PHP`, `shell.jSp`
  - 서블릿 컨테이너는 `*.jsp` 매핑의 대소문자를 구분하므로 `shell.jSp`는 필터를 지나도 JSP로 실행되지 않을 수 있다. 예시를 `shell.pHp`로 바꾸거나 서버가 대소문자를 구분하지 않을 때라는 조건을 단다.
  - 원문: "The container must use case-sensitive string comparisons for matching."
  - 출처: [Jakarta Servlet Specification 6.0](https://jakarta.ee/specifications/servlet/6.0/jakarta-servlet-spec-6.0)
- **141행 과장**: 그래서 다른 축이 모두 우회돼도 피해가 서버 장악까지 번지지 않는다
  - 웹 루트 밖에 저장해도 이미지 처리기 같은 파서 취약점(§9)으로 코드가 실행될 수 있으니 'URL 직접 요청으로 웹쉘이 실행되는 경로가 막힌다'로 좁힌다. 같은 절 표의 '다른 취약점으로 파일이 실행될 때'와도 맞는다.
  - 원문: "Exploit vulnerabilities in the file parser or processing module"
  - 출처: [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
- **159행 과장**: 끝에 붙은 스크립트와 메타데이터 속 페이로드가 새 파일에 들어가지 않는다
  - 바로 위 표의 '메타데이터 복사' 위험과 모순되므로, 끝에 붙은 데이터는 보통 빠지지만 메타데이터는 라이브러리가 복사할 수 있어 명시적으로 제거해야 한다고 고친다.
  - 원문: "Rewriting does not guarantee that all malicious content is removed, and the image processor itself handles untrusted input."
  - 출처: [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
- **190행 틀림**: **42KB**가 5겹(16개씩) 중첩 해제되면 **4.5PB**가 된다
  - 논문은 여섯 겹으로 세므로 '6겹'으로 고치거나 겹 수를 빼고 '중첩된 압축을 끝까지 풀면 4.5PB'로 적는다.
  - 원문: "expands to a formidable 4.5 PB if all six of its layers are"
  - 출처: [A better zip bomb (WOOT '19, David Fifield)](https://www.usenix.org/system/files/woot19-paper_fifield_0.pdf)
- **190행 틀림**: 중첩 없이 엔트리가 데이터를 겹쳐 쓰는 방식은 42KB가 5.4GB로 커진다
  - 5.4GB를 5.5GB(5,461,307,620바이트)로 고친다.
  - 원문: "zbsm.zip 42 kB → 5.5 GB"
  - 출처: [A better zip bomb (WOOT '19, David Fifield)](https://www.usenix.org/system/files/woot19-paper_fifield_0.pdf)

## 빠진 개념

- **서버가 아니라 브라우저에서 실행되는 업로드 파일(HTML·SVG)과 안전한 다운로드 응답**: §7은 애플리케이션이 파일을 스트리밍하라고 하지만, 그 응답을 브라우저가 HTML로 해석하면 웹 루트 밖에 저장해도 다른 사용자에게 XSS가 발생한다. 서버가 정한 Content-Type과 nosniff가 필요한 이유가 빠져 있다. XSS 원리는 unit03을 참조하면 된다.
  - 원문: "the browser uses the supplied `Content-Type` as-is instead of examining the content to infer the type."
  - 출처: [MDN X-Content-Type-Options](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options)
- **업로드 크기 제한**: 압축 해제 크기 제한만 있고, 일반 파일을 크게 또는 많이 올려 저장 공간을 고갈시키는 공격과 그 방어가 없다.
  - 원문: "The application should set proper size limits for the upload service in order to protect the file storage capacity."
  - 출처: [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

## 근거를 찾지 못한 곳

- 3행: KISA의 모의침투 점검에서도 파일 업로드 취약점이 반복해서 발견됐다
- 141행: 우선순위는 **① → ② → ③ → ④** 순이다

## 개선 뒤 재확인

고치거나 넣은 주장을 다른 로봇이 출처를 다시 열어 대조한 결과다.

- [supported] 세 조건은 웹쉘 실행 공격에 한한다. 브라우저에서 실행되는 HTML·SVG와 파일 처리 라이브러리를 노린 공격은 따로 남는다. (https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
  - 원문: "Client-side active content (XSS, CSRF, etc.) that could endanger other users if the files are publicly retrievable. / Exploit vulnerabilities in the file parser or processing module"
- [not_supported] 다른 축이 우회돼도 URL을 직접 요청해 웹쉘을 실행하는 경로는 막힌다 (https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
  - 원문: "Store the files outside the webroot, where only administrative access is allowed."
- [not_supported] 끝에 붙은 스크립트는 보통 빠지지만, 메타데이터는 라이브러리가 복사할 수 있어 명시적으로 제거해야 한다 (https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
  - 원문: "For images, decode and re-encode to an allowed image format, explicitly removing unnecessary metadata. / Rewriting does not guarantee that all malicious content is removed"
- [supported] shell.PHP, shell.pHp (서버가 대소문자를 가리지 않고 실행할 때라는 조건 추가) (https://jakarta.ee/specifications/servlet/6.0/jakarta-servlet-spec-6.0 (처방의 인용, 직접 열람하지 않음))
  - 원문: "Case manipulation, e.g. .pHp, .phP, to bypass case-sensitive blocklist filters / The extension argument is case-insensitive" (문서에서 글자로 확인하지 못함)
- [supported] 압축 파일을 16개씩 겹겹이 넣은 42KB 파일로, 6겹을 모두 풀면 4.5PB (https://www.usenix.org/system/files/woot19-paper_fifield_0.pdf (본문은 열지 못했고 웹 검색 결과와 처방의 인용으로 확인))
  - 원문: "The best-known zip bomb, 42.zip [1], expands to a formidable 4.5 PB if all six of its layers are recursively unzipped"
- [supported] 42KB가 5.5GB로 커진다 (https://www.usenix.org/system/files/woot19-paper_fifield_0.pdf (본문은 열지 못했고 웹 검색 결과와 처방의 인용으로 확인))
  - 원문: "zbsm.zip 42 kB → 5.5 GB"
- [overstated] nosniff는 브라우저가 선언된 Content-Type 대신 내용을 보고 형식을 추측하지 못하게 한다. 업로드된 HTML·SVG가 문서로 해석되면 XSS가 발생한다. (https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Content-Type-Options)
  - 원문: "the browser uses the supplied Content-Type as-is instead of examining the content to infer the type. / This prevents XSS-attacks where user-uploaded content is executed as an HTML document"
- [supported] Content-Disposition: attachment는 응답을 화면에 표시하지 않고 내려받게 한다. (https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Disposition)
  - 원문: "attachment (indicating it should be downloaded; most browsers presenting a 'Save as' dialog"
- [supported] 파일 크기와 업로드 양을 제한하지 않으면 저장 공간이 고갈될 수 있다. (https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
  - 원문: "The application should set proper size limits for the upload service in order to protect the file storage capacity."
- [supported] 다운로드할 때 요청자의 파일 접근 권한을 확인한다(unit13 참조). (https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
  - 원문: "The user should have appropriate permissions to access or modify the files"
- [supported] §8의 우선순위(4축 → 1축 → 3축 → 2축)는 실행 차단 효과를 기준으로 이 노트가 정리한 것임을 밝혔다. (노트 자체 기준(처방 2))
  - 원문: "우선순위는 실행 차단 효과를 기준으로 이 노트가 정리한 것으로, 4축 → 1축 → 3축 → 2축 순이다." (문서에서 글자로 확인하지 못함)
