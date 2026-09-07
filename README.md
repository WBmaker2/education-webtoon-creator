# education-webtoon-creator

교육용 웹툰과 학습만화를 결과물 선택, 화풍 시각화, 교사 검수, 부가 교육자료 패키징까지 승인형으로 제작하는 Codex 스킬입니다. 스킬 본문은 [`education-webtoon-creator/SKILL.md`](education-webtoon-creator/SKILL.md)에 있으며, 후속 자료 다운로드와 GitHub Pages 공개 절차는 [`post-production-and-publishing.md`](education-webtoon-creator/references/post-production-and-publishing.md)에 정리되어 있습니다.

## 선택형 결과물과 최종 뷰어

승인된 결과물 형식에서 최종 사이트 뷰어가 자동으로 파생됩니다.

| 결과물 형식 | 최종 뷰어 | 로컬 템플릿 미리보기 |
|---|---|---|
| 세로 스크롤 교육 웹툰 | `scroll-viewer` | [`scroll-viewer`](preview/final-site-templates/scroll-viewer/index.html) |
| 페이지형 학습만화·개념 그림책 | `page-viewer` | [`page-viewer`](preview/final-site-templates/page-viewer/index.html) |
| 학습 카드뉴스·쇼츠 시퀀스 | `card-viewer` | [`card-viewer`](preview/final-site-templates/card-viewer/index.html) |
| 16:9 시네마틱 스토리보드 | `storyboard-viewer` | [`storyboard-viewer`](preview/final-site-templates/storyboard-viewer/index.html) |
| 클린 원고·현지화판·복합 패키지 | `package-viewer` | [`package-viewer`](preview/final-site-templates/package-viewer/index.html) |

갤러리 전체는 [`최종 사이트 템플릿 갤러리`](preview/final-site-templates/index.html)에서 확인합니다. 사용자가 다시 뷰어를 고르는 것이 아니라, 승인된 결과물 종류에 따라 하나의 뷰어가 결정됩니다.

## 생성기 사용법

최종 사이트 manifest를 준비한 뒤 검토용 사이트를 생성합니다.

```bash
python3 education-webtoon-creator/scripts/build_final_site.py \
  samples/final-sites/scroll-sample.json \
  preview/final-site-templates/example
```

공개용 사이트는 교사 최종 승인, 사이트 구성 승인, 부가자료 확인과 별도 릴리스 승인을 모두 받은 뒤에만 `--release`를 사용합니다.

```bash
python3 education-webtoon-creator/scripts/build_final_site.py \
  manifest.json \
  preview/final-site-templates/example \
  --release
```

생성 결과는 상대 경로만 사용하므로 로컬 정적 서버와 GitHub Pages 하위 경로에서 같은 링크를 사용할 수 있습니다. 로컬에서 확인하려면 저장소 루트에서 다음을 실행한 뒤 <http://127.0.0.1:8789/preview/final-site-templates/>를 엽니다.

```bash
python3 -m http.server 8789 --bind 127.0.0.1
```

## 검증

```bash
python3 -m unittest discover
python3 -m unittest discover -s education-webtoon-creator/tests -p 'test_*.py'
node --test education-webtoon-creator/tests/state.test.cjs
python3 /Users/kimhongnyeon/.codex/skills/.system/skill-creator/scripts/quick_validate.py education-webtoon-creator
```

공식 검증 도구가 요구하는 `PyYAML`이 없는 환경에서는 설치 상태를 먼저 확인하고, 실패를 성공으로 표시하지 않습니다. Pages 공개 전에는 실제 Actions·Pages URL, 다운로드 링크, 390px 모바일 폭, 브라우저 콘솔을 별도로 확인합니다.

실제 제작 단계는 [`production-pipeline.md`](education-webtoon-creator/references/production-pipeline.md)를 따릅니다. 학습 설계·사실 근거·스토리보드·캐릭터/화풍 기준·대사 없는 원화·텍스트 합성·교육/시각/기술 검수·재생성을 단계별 산출물과 승인 게이트로 기록합니다. 화풍 ID와 설명은 [`data/style-catalog.json`](education-webtoon-creator/data/style-catalog.json)을 단일 데이터 소스로 사용합니다.

## GitHub Pages

릴리스 계획의 대상은 `WBmaker2/education-webtoon-creator` 공개 저장소이며, Actions workflow는 `preview/final-site-templates`를 Pages artifact로 업로드합니다. 예상 주소는 <https://wbmaker2.github.io/education-webtoon-creator/>입니다. 실제 주소와 배포 결과는 릴리스 후 Actions·Pages 검증을 통과한 뒤 확정합니다.

## 업데이트 내역

- 2026-09-01 — 결과물별 5종 최종 뷰어 생성기와 로컬 갤러리 문서화
- 2026-09-01 — 공개 전 안전 점검, 선택적 stage, GitHub Actions Pages 릴리스 계획 추가
- 2026-09-07 — 실제 제작 파이프라인과 단계별 산출물·승인 게이트 연결, 화풍 카탈로그 단일 데이터 소스 및 Pages 사전 검증 추가
