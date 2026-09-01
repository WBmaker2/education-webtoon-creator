# 5종 최종 사이트 HTML 생성기 구현 계획

- 작성일: 2026-09-01
- 대상: `education-webtoon-creator`
- 상태: 사용자 승인 후 구현

## 목표

승인된 교육 결과물 manifest에서 공통 사이트 셸과 정확히 하나의 전용 뷰어를 조합하여 GitHub Pages에 올릴 수 있는 정적 HTML 사이트를 생성한다. `scroll-viewer`, `page-viewer`, `card-viewer`, `storyboard-viewer`, `package-viewer`를 실제 동작하는 HTML/CSS/JavaScript 템플릿으로 제공한다.

## 시각 논지

따뜻한 종이 질감과 짙은 남색 정보 계층을 공통 기반으로 사용하되, 콘텐츠가 주인공이 되도록 뷰어 크롬은 절제한다. 화풍은 색상·글꼴·배경·테두리·질감·강조색 토큰으로만 바꾸고, 읽기 구조는 결과물 형식에서 파생한다.

## 콘텐츠 계획

1. 제목·학년·교과·학습목표와 결과물 메타데이터
2. 결과물별 전용 뷰어
3. 교육적 주의사항·사실 검증·교사 승인 상태
4. 연락시트와 부가 교육자료
5. 개별 다운로드·전체 ZIP
6. 업데이트 내역과 배포 정보

## 상호작용 논지

- 공통 진입 애니메이션으로 제목과 뷰어를 순차적으로 드러낸다.
- 각 뷰어는 읽기 방식에 맞는 한 가지 핵심 전환을 제공한다: 스크롤 위치, 페이지 넘김, 카드 이동, 타임라인, 패키지 탭.
- 중요한 다음 행동과 다운로드 버튼에는 절제된 `gi-pulse` 강조를 사용하고 `prefers-reduced-motion`에서 제거한다.

## 파일 구조

```text
education-webtoon-creator/
├── assets/final-site/
│   ├── shell.html
│   ├── common.css
│   ├── runtime.js
│   └── viewers/
│       ├── scroll-viewer.js
│       ├── page-viewer.js
│       ├── card-viewer.js
│       ├── storyboard-viewer.js
│       └── package-viewer.js
├── scripts/build_final_site.py
├── references/final-site-manifest-schema.md
├── samples/final-sites/*.json
└── tests/test_final_site_generator.py
```

각 파일은 500줄 미만으로 유지한다. 공통 셸과 런타임은 중복하지 않고, 생성 결과에는 선택된 뷰어 코드만 복사한다.

## 생성기 계약

- 입력: 최종 사이트 manifest JSON, 출력 디렉터리, 선택적 `--release` 플래그
- `selectedFormat`에서 뷰어를 결정하며 입력의 임의 `siteTemplate`은 무시한다.
- 기본 생성은 검토용 초안이며 `--release`는 교사 최종 승인과 `siteApproval`이 모두 있어야 한다.
- `index.html`, `assets/common.css`, `assets/runtime.js`, `assets/viewer.js`, `site-data.js`를 생성한다.
- 로컬 상대 경로만 허용하고 경로 이탈, 원격 스크립트, 비밀·임시 파일을 거부한다.
- 실제 manifest에 기록된 공개용 이미지와 다운로드 파일만 복사한다.
- 결과는 `file://`와 정적 HTTP/GitHub Pages 하위 경로에서 모두 동작한다.

## 뷰어 요구사항

| 뷰어 | 핵심 동작 |
|---|---|
| `scroll-viewer` | 세로 컷 연속 읽기, 컷 번호·학습 포인트, 현재 위치 |
| `page-viewer` | 앞·뒤 이동, 페이지 표시, 전체 보기·인쇄 |
| `card-viewer` | 앞·뒤 카드, 격자 전환, 키보드 이동 |
| `storyboard-viewer` | 프레임 격자·타임라인 전환, 장면 메타데이터 |
| `package-viewer` | 구성물 그룹 탭, 언어·난이도 메타데이터, 파일 중심 다운로드 |

## 샘플과 시각 확인

- 다섯 viewer manifest를 제공한다.
- `preview/final-site-templates/` 아래에 다섯 개 생성 결과와 갤러리 index를 만든다.
- 샘플은 실제 이미지 파일이 없어도 CSS 기반 교육 장면 placeholder로 읽기 구조를 확인할 수 있어야 한다.

## 검증

- 9개 결과물 → 5개 뷰어 매핑과 임의 뷰어 입력 무시
- preview/release 승인 게이트
- 경로 이탈·원격 스크립트·민감 파일 차단
- 다섯 샘플 생성 및 산출 파일·다운로드 링크 검사
- JavaScript 구문, Python 테스트, 공식 스킬 검증
- 데스크톱과 390px에서 다섯 뷰어의 핵심 상호작용, 가로 넘침, 콘솔 오류 검사
- VoiceOver 검증은 제외

## 비범위

- 새 웹툰 원화 생성
- GitHub 저장소 생성·커밋·푸시·Pages 배포 실행
- 음성, TTS, 내레이션, 녹음, VoiceOver 구현·검증
