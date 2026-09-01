# 화풍 카탈로그

| ID | 화풍 | 선·색·질감 |
|---|---|---|
| soft-flat | 따뜻한 플랫 일러스트 | 둥근 선, 종이색, 낮은 대비 |
| ink-wash | 담묵 수채화 | 번지는 선, 여백, 차분한 색 |
| bold-cutout | 대담한 종이 콜라주 | 큰 면, 선명한 색, 리듬감 |
| chalk-classroom | 분필 교실 | 분필선, 남색 칠판, 손글씨 감각 |
| science-notebook | 과학 노트 | 격자, 주석, 관찰 기록 |
| storybook-gouache | 그림책 과슈 | 불투명 색, 부드러운 질감 |
| pixel-study | 학습 픽셀 | 격자 도형, 제한 팔레트 |
| custom-style | 사용자 정의 화풍 | 매체·선·색·질감을 직접 기술 |

결과물 승인이 끝난 뒤에도 화풍은 기본 선택하지 않습니다. `style-board`는 CSS 무드보드만 만들고, `style-2`, `style-4`, `custom`은 사용량 승인 뒤 imagegen 후보를 만들되 후보 선택과 화풍 최종 승인을 별도로 받습니다.

선택 미리보기에는 스킬 내부 자산 [`assets/selection-preview/style-atlas-v1.png`](../assets/selection-preview/style-atlas-v1.png)을 사용한다. 하나의 교육 장면을 4열×2행으로 나눈 무문자 보드이며, 셀 순서는 위 행의 `clean-webtoon`, `soft-watercolor`, `flat-editorial`, `paper-cut`, 아래 행의 `cinematic-semi-real`, `retro-halftone`, `ink-wash`, `custom-style`이다. 정적 HTML을 빌드할 때는 PNG를 data URI로 내장한다.
