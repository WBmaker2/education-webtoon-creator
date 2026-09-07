# 화풍 카탈로그

화풍의 단일 데이터 소스는 [`data/style-catalog.json`](../data/style-catalog.json)이다. 선택 화면의 런타임 카탈로그와 이 문서의 표를 임의로 따로 수정하지 않는다. 카탈로그를 바꾼 뒤에는 `python3 -m unittest discover -s education-webtoon-creator/tests -p 'test_*.py'`로 ID·라벨·아틀라스 셀 일치를 확인한다.

| ID | 화풍 | 선·색·질감 |
|---|---|---|
| clean-webtoon | 클린 웹툰 | 정돈된 굵기, 명료한 고채도, 깨끗한 평면 |
| soft-watercolor | 부드러운 수채화 | 가벼운 연필선, 저채도 수채, 번짐과 종이결 |
| flat-editorial | 플랫 에디토리얼 | 간결한 외곽선, 제한 팔레트, 평면 도형 |
| paper-cut | 종이 오리기 | 단순한 윤곽, 선명한 색면, 종이 겹침 |
| cinematic-semi-real | 시네마틱 세미리얼 | 영화적 명암선, 깊은 대비, 광원과 공간감 |
| retro-halftone | 레트로 하프톤 | 인쇄 외곽선, 복고 제한 팔레트, 망점 |
| ink-wash | 담묵 수묵화 | 번지는 선, 여백과 차분한 색, 먹과 물결 |
| custom-style | 사용자 정의 화풍 | 매체·선·색·질감을 직접 기술 |

결과물 승인이 끝난 뒤에도 화풍은 기본 선택하지 않습니다. `style-board`는 CSS 무드보드만 만들고, `style-2`, `style-4`, `custom`은 사용량 승인 뒤 imagegen 후보를 만들되 후보 선택과 화풍 최종 승인을 별도로 받습니다.

선택 미리보기에는 스킬 내부 자산 [`assets/selection-preview/style-atlas-v1.png`](../assets/selection-preview/style-atlas-v1.png)을 사용한다. `atlasCell` 순서대로 하나의 교육 장면을 4열×2행으로 나눈 무문자 보드이며, 정적 HTML을 빌드할 때는 PNG를 data URI로 내장한다.
