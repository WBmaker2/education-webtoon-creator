---
name: education-webtoon-creator
description: 교육용 웹툰의 결과물 형식·규격·화풍을 승인형으로 선택하고, 산출물별 하이브리드 최종 사이트와 교육자료 패키지를 만든 뒤 별도 릴리스 승인 후 GitHub Pages 공개까지 안내합니다.
---

# Education Webtoon Creator

교육용 만화 제작 요청에서 학습목표와 사실 기준을 먼저 정리하고, 결과물 선택과 시각 초안 사용량 승인을 분리해 기록합니다. 이 스킬은 한국어 초등 교육을 우선 지원하지만 스키마는 중등·다국어 확장을 허용합니다.

## 핵심 계약

- 신규 프로젝트는 주 결과물, 규격, 보조 결과물, 시각 초안 수준을 아무 기본값 없이 제시합니다. 추천은 설명일 뿐 선택 상태가 아닙니다.
- 결과물 선택 승인 전에는 스토리보드 확정·이미지 생성·내보내기를 시작하지 않습니다.
- `visual-2`, `visual-4`, `custom`은 이미지 생성 호출 수와 사용량 안내를 보여준 뒤 별도 승인을 받습니다. 승인 전 imagegen을 호출하지 않습니다.
- 도구가 토큰이나 비용을 반환하지 않으면 숫자를 만들어내지 말고 호출 수, 상대 등급, 불확실성을 표시합니다.
- 교육적 사실의 근거를 이미지가 대신하지 않게 하며 교사 검수를 최종 기준으로 둡니다.
- 음성, TTS, 내레이션, 녹음, VoiceOver 구현과 검증은 범위에 넣지 않습니다.
- 외부 배포·전역 설치 권한은 선택 승인에 포함되지 않습니다.

## 최종 사이트 템플릿 계약

- 최종 사이트는 `common-shell` 하나를 공유하고, 승인된 `selectedFormat`에서 `siteTemplate`을 정확히 하나 파생합니다. 사용자가 뷰어를 다시 고르게 하지 않습니다.
- `sitePresentation`은 같은 뷰어의 읽기 방식이 실제로 달라질 때만 선택하게 하며, 그렇지 않으면 `null`로 둡니다. 시각 초안은 먼저 CSS 초안으로 제안하고 이미지 생성이 필요할 때만 사용량 승인 후 제공합니다.
- 화풍은 뷰어 템플릿을 복제하지 않고 색상·글꼴·배경·테두리·질감·강조색의 디자인 토큰으로 적용합니다.
- 결과물 종류나 규격이 바뀌면 `siteTemplate`, `sitePresentation`, `siteApproval`을 초기화하고, 공통 셸과 파생 뷰어 요약을 다시 승인받습니다.
- 화풍·화풍 설명·화풍 초안·화풍 후보·화풍 승인 중 하나라도 바뀌면 `siteTemplate`과 `sitePresentation`은 유지하되 `siteApproval`을 초기화합니다.
- 최종 사이트 구현·검수·다운로드·Pages 공개는 [산출물별 최종 사이트 템플릿](references/final-site-templates.md)과 후속 공개 절차를 함께 따릅니다.

## 작업 흐름

1. 학년·교과·단원·학습목표·오개념을 확인합니다.
2. 9개 결과물 유형을 장단점과 함께 비교하고, 선택되지 않은 상태에서 사용자가 고르게 합니다.
3. 컷/페이지/장면 수, 화면 비율, 보조 결과물을 선택합니다. 사실 검증과 검수 보고서는 생략하지 않습니다.
4. 시각 초안 수준(`none`, `layout-only`, `visual-2`, `visual-4`, `custom`)과 호출 수·상대 사용량을 안내합니다.
5. 실제 이미지 후보는 별도 사용량 승인 뒤에만 생성하며, 그 전에는 CSS 레이아웃 스케치를 사용합니다.
6. 선택 manifest와 승인 문구를 저장하고 교사 최종 검토를 요청합니다.

교사 검토 뒤 실제 제작은 [교육용 웹툰 제작 파이프라인](references/production-pipeline.md)을 순서대로 실행합니다. 학습 설계(`learning-brief.md`)와 사실 근거(`fact-check.md`)를 먼저 확정하고, 스토리보드(`storyboard.md`), 캐릭터·화풍 기준(`production-brief.md`), 대사 없는 원화, 텍스트 합성, 교육·시각·기술 검수(`review-report.md`)를 단계별 산출물로 남깁니다. 검수에서 실패한 컷은 재생성 로그와 재검수 승인을 남긴 뒤에만 최종 사이트에 반영합니다.

각 단계의 승인 게이트는 독립적으로 기록하며, 입력이 바뀌면 이후 승인과 대상 fingerprint를 재사용하지 않습니다. 음성·TTS·내레이션·녹음·VoiceOver는 이 제작 범위에 포함하지 않습니다.

교사 최종 검수 뒤에는 승인된 공통 셸과 파생 뷰어를 사용해 최종 사이트 구성을 요약하고 `siteApproval`을 별도로 받습니다. 뷰어는 `selectedFormat`에서 자동 파생되며, 화풍은 디자인 토큰으로만 주입합니다.

교사 최종 검수가 끝나면 작업을 종료하지 말고 [후속 자료·GitHub Pages 공개 절차](references/post-production-and-publishing.md)를 읽습니다. 완성 웹툰과 부가 교육자료의 개별 다운로드 및 전체 ZIP을 먼저 안내하고, 저장소 소유자·이름·공개 범위·배포 파일·Pages 주소를 요약한 별도 릴리스 승인을 받습니다. 릴리스 승인 전에는 저장소 생성·Git 변경·외부 배포를 하지 않습니다. 승인 후에만 안전한 공개 파일 선별, 테스트, 선택적 stage, 커밋, 비강제 push, GitHub Actions Pages 배포와 공개 URL·모바일·콘솔·다운로드 링크 검증을 순서대로 진행합니다.

후속 자료 또는 릴리스 계약이 필요할 때는 위 reference를 단일 기준으로 사용합니다. 동일한 배포 실패가 세 번 반복되면 재시도를 멈추고 원인과 대안을 보고합니다.

결과물 승인 후 화풍 단계를 진행합니다. 화풍 선택, 화풍 초안 사용량 승인, 화풍 최종 승인을 분리합니다. `none`/`style-board`는 후보 없이 최종 승인할 수 있고, `style-2`/`style-4`/`custom`은 별도 사용량 승인만으로 생성하지 않으며 후보 선택 후에만 화풍 최종 승인을 허용합니다. 결과물 또는 규격이 바뀌면 화풍 선택과 관련 승인을 모두 초기화합니다.

선택 페이지를 만들 때는 `references/selection-workflow.md`, manifest를 교환할 때는 `references/selection-manifest-schema.md`, 유형·보조 산출물 설명이 필요할 때는 `references/output-formats.md`를 읽습니다. 화풍은 `data/style-catalog.json`을 단일 데이터 소스로 사용하고, 제작 단계는 `references/production-pipeline.md`를 읽습니다. 정적 비교 페이지는 `scripts/build_selection_preview.py`로 생성합니다.

최종 사이트를 구성할 때는 `references/final-site-templates.md`를 추가로 읽습니다. 이 reference가 정의한 매핑·공통 셸·검증 계약을 단일 기준으로 사용합니다.

승인된 manifest로 실제 정적 사이트를 만들 때는 `references/final-site-manifest-schema.md`를 읽고 `scripts/build_final_site.py`를 호출합니다. 생성기는 `selectedFormat`에서 뷰어를 파생하고 입력의 `siteTemplate`은 무시합니다. 먼저 승인 전 검토용 초안을 만들고, 교사 최종 검수와 `siteApproval`을 포함한 릴리스 게이트가 충족된 뒤에만 `--release` 공개용 결과물을 만듭니다. 생성 결과의 `index.html`과 `assets/`를 브라우저에서 확인한 뒤 후속 자료·GitHub Pages 공개 절차로 이동합니다.
