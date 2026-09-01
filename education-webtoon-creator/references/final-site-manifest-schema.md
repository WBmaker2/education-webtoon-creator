# 최종 사이트 manifest 스키마

최종 사이트 생성기는 선택 manifest에 아래 공개용 필드를 추가로 받습니다. 기존 선택 스키마의 `version: "1.0"`과 호환되며, 알 수 없는 필드는 보존하지 않고 무시할 수 있습니다.

```json
{
  "version": "1.0",
  "title": "우리 반의 태양계",
  "summary": "행성이 태양 주위를 도는 까닭을 알아봅니다.",
  "grade": "초등 5학년",
  "subject": "과학",
  "unit": "태양계와 별",
  "learningGoal": "행성의 특징과 공전 관계를 설명한다.",
  "selectedFormat": "vertical-webtoon",
  "selectedSpec": "vertical-webtoon-2",
  "spec": "표준 12컷·1080px",
  "formatApproval": true,
  "usageApproval": true,
  "teacherApproval": true,
  "styleApproval": true,
  "siteApproval": true,
  "siteTemplate": "임의 입력은 무시됨",
  "styleTokens": {"color":"#17243c","background":"#f7f3ea","border":"#ddd6c8","accent":"#e77a57"},
  "scenes": [{"title":"태양", "text":"태양은 태양계의 중심 별입니다."}],
  "downloads": [{"label":"교사용 해설", "path":"materials/teacher-guide.md"}],
  "zipPath": "materials/all-materials.zip",
  "updates": [{"date":"2026-09-01", "text":"최종 사이트 생성"}]
}
```

뷰어 입력은 `scenes`/`items`(스크롤), `pages`(페이지), `cards`(카드), `frames`(스토리보드), `packages`(패키지) 중 파생 뷰어에 맞는 배열을 사용합니다. 각 장면은 `title`, `text` 또는 `description`, 선택적 `image`를 가집니다. `image`, `downloads[].path`, `zipPath`는 manifest 파일 기준의 로컬 상대 경로만 허용합니다.

`siteTemplate`은 사용자가 입력해도 신뢰하지 않습니다. 생성기가 `selectedFormat`과 승인 상태로 9→5 매핑을 다시 계산합니다. 임의의 뷰어 지정으로 다른 템플릿을 만들 수 없습니다.

기본 초안은 다음 명령으로 만듭니다.

```bash
python3 education-webtoon-creator/scripts/build_final_site.py manifest.json preview/final-site-templates/example
```

공개용 생성은 교사 최종 검수와 사이트 구성 승인을 모두 확인한 뒤에만 `--release`를 붙입니다.

```bash
python3 education-webtoon-creator/scripts/build_final_site.py manifest.json dist/example --release
```

`--release`는 해당 뷰어의 콘텐츠 배열(`scenes`, `pages`, `cards`, `frames`, `packages` 중 매핑된 배열)이 하나 이상 채워져 있고, `downloads`에 실제 개별 파일이 하나 이상 있으며, `zipPath`에 전체 ZIP 파일이 지정된 경우에만 통과합니다. 초안 생성에서는 콘텐츠가 비어 있어도 CSS placeholder로 구조를 확인할 수 있지만, 공개용 결과물은 모든 다운로드 파일이 실제로 존재해야 합니다.

생성 결과는 `index.html`, `assets/common.css`, `assets/runtime.js`, `assets/viewer.js`, `assets/site-data.js`와 허용된 로컬 자료입니다. 원격 URL, 경로 이탈(`..`), `.env`, key/token/secret, cache/log, `node_modules`, Playwright 산출물은 거부합니다. 모든 링크는 상대 경로여서 `file://`와 GitHub Pages 하위 경로에서 동일하게 동작합니다.
