# GitHub Pages 릴리스 계획

- 작성일: 2026-09-01
- 상태: 릴리스 완료
- 저장소 소유자: `WBmaker2`
- 저장소 이름: `education-webtoon-creator`
- 공개 범위: `public`
- Pages artifact: `preview/final-site-templates`
- 예상 Pages 주소: <https://wbmaker2.github.io/education-webtoon-creator/>
- 실제 Pages 주소: <https://wbmaker2.github.io/education-webtoon-creator/>
- 배포 커밋: `24e7483dbe071b54c8fb1d3278b475d7ff2cbf85`
- 성공한 Actions 실행: <https://github.com/WBmaker2/education-webtoon-creator/actions/runs/33494765386>

## 승인된 범위

이 계획은 교육 웹툰 스킬과 정적 최종 사이트 템플릿 갤러리를 GitHub Pages로 공개하기 위한 실행 계약입니다. 실제 저장소 생성·커밋·푸시·Pages 배포는 이 계획과 별도의 릴리스 승인을 받은 뒤에만 실행합니다.

공개 대상은 스킬 문서·참고자료·생성기·검증 테스트·`preview/final-site-templates` 아래의 공개용 정적 파일입니다. 학생 개인정보, 비밀값, 원본 참고자료, 임시 산출물, `output/`, `deploy/`, Playwright 로그·스크린샷은 포함하지 않습니다.

## 실행 순서

1. 부가 교육자료의 개별 다운로드와 전체 ZIP을 먼저 안내하고 교사 최종 검수를 완료합니다.
2. 소유자, 저장소 이름, `public` 공개 범위, 배포 artifact 경로, 예상 Pages 주소를 다시 요약합니다.
3. 사용자의 별도 릴리스 승인을 확인합니다. 승인 전에는 원격 저장소나 Pages를 변경하지 않습니다.
4. 새 저장소이면 승인된 이름과 공개 범위로 만들고, 기존 저장소이면 원격·기본 브랜치가 승인 내용과 일치하는지 확인합니다.
5. 안전한 `.gitignore`와 공개 파일 목록을 검토한 뒤 의도한 파일만 stage합니다.
6. 공식 quick validation과 Python·Node 회귀 테스트를 실행하고 staged diff와 비밀 검색을 확인합니다.
7. conventional commit을 만들고 승인된 브랜치에 non-force push합니다.
8. `.github/workflows/pages.yml`을 통해 `preview/final-site-templates`를 Pages artifact로 배포합니다.
9. Actions·Pages 성공 상태, 실제 URL, HTTP 응답, 다운로드 링크, 모바일 가로 넘침, 브라우저 콘솔을 검증해 링크와 함께 보고합니다.

## 중단 규칙

동일한 실패 원인은 최대 세 번까지 진단합니다. 세 번째 같은 실패가 반복되면 재시도를 멈추고 로그·원인·수동 Pages 설정 또는 로컬 패키지 전달 같은 대안을 사용자에게 보고합니다. 강제 푸시나 승인 범위를 넓히는 우회는 하지 않습니다.
