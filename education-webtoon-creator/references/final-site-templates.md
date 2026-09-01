# 산출물별 최종 사이트 템플릿

이 문서는 교육용 결과물을 공개하는 최종 사이트의 단일 기준이다. 사이트는 교육·검수·다운로드·배포 셸을 공유하고, 승인된 결과물 형식에 맞는 뷰어만 교체한다. 9개 결과물마다 완전히 독립된 사이트를 만들거나 사용자가 뷰어를 다시 고르게 하지 않는다.

## 1. 공통 셸

모든 최종 사이트는 다음 순서와 계약을 유지한다.

1. 제목, 학년, 교과, 단원, 학습목표
2. 승인된 결과물·규격·화풍·제작 정보와 `siteTemplate`
3. 교육적 주의사항, 사실 검증 상태, 대체 텍스트 안내
4. 결과물 전용 뷰어 슬롯
5. 교사 최종 승인과 사이트 구성 승인 상태
6. 연락시트, 교사용 해설, 학생 활동지, 검수 보고서
7. 자료별 다운로드와 전체 ZIP
8. 업데이트 내역, 반응형·접근성 안내, 배포 정보

공통 셸은 결과물의 읽기 방식과 무관하게 유지한다. 뷰어는 학습자가 내용을 읽고 교사가 검수하며 자료를 내려받을 수 있어야 한다. 이미지에 텍스트를 굽지 않는 원화 계약을 사용한 경우 텍스트 레이어와 대체 텍스트를 별도로 유지한다.

## 2. 승인 형식에서 파생하는 뷰어

`siteTemplate`은 승인된 `selectedFormat`에서 결정적으로 파생한다. 이 표의 매핑은 정확히 하나이며, `siteTemplate`은 사용자 선택 항목이 아니다.

| `selectedFormat` | `siteTemplate` | 핵심 사이트 UX |
|---|---|---|
| `vertical-webtoon` | `scroll-viewer` | 긴 세로 스크롤, 컷 순서 표시, 컷별 학습 포인트 |
| `page-comic` | `page-viewer` | 페이지 넘김, 확대, 인쇄용 페이지 구분 |
| `concept-picturebook` | `page-viewer` | 장면 넘김, 펼침면 또는 장면별 읽기 |
| `learning-cards` | `card-viewer` | 카드 스와이프, 전체 격자, 핵심어 복습 |
| `short-sequence` | `card-viewer` | 9:16 순서 재생, 정지·앞뒤 이동, 장면 번호 |
| `cinematic-board` | `storyboard-viewer` | 16:9 프레임, 장면 정보, 타임라인·키프레임 |
| `clean-reedit` | `package-viewer` | 원화·대사 데이터·레이어·재편집 파일 중심 |
| `localization` | `package-viewer` | 언어·난이도 전환, 원본 레이아웃 유지 |
| `multi-package` | `package-viewer` | 형식별 탭, 구성물 목록, 패키지별 다운로드 |

파생 과정은 다음과 같다.

```text
교사 승인 selectedFormat + selectedSpec
        ↓
정확히 하나의 siteTemplate 파생
        ↓
공통 셸에 뷰어 슬롯 연결
        ↓
필요한 경우에만 sitePresentation 선택
        ↓
사이트 구성 요약과 siteApproval
```

결과물 형식 또는 규격이 변경되면 파생 `siteTemplate`, `sitePresentation`, `siteApproval`을 모두 초기화한다. 이전 사이트 승인을 새 결과물에 재사용하지 않는다. 사용자가 `siteTemplate`을 직접 입력하거나 임의의 매핑을 보내도 안전한 정규화 과정에서 무시한다.

## 3. 표시 방식과 시각 초안

같은 뷰어에서 읽기 경험이 실질적으로 달라질 때만 2~3개의 `sitePresentation` CSS 초안을 제안한다. 예를 들어 `scroll-viewer`는 긴 스크롤·장별 스크롤·읽기 집중형, `card-viewer`는 스와이프·격자·수업 순서형을 제안할 수 있다. 초안이 필요하지 않으면 `sitePresentation: null`을 유지하고 자동으로 임의의 새 선택을 만들지 않는다.

사용자가 시각 초안을 요청하면 먼저 CSS 레이아웃 초안을 제시하고, 이미지 후보가 필요한 경우 예상 호출 수·상대 사용량·비용 불확실성을 안내한다. 사용량 승인을 받기 전에는 이미지 생성 도구를 호출하지 않는다. 초안 선택은 사이트 승인과 별도이며, 최종 사이트는 선택된 결과물과 승인된 화풍을 반영한 뒤 `siteApproval`을 받는다.

## 4. 화풍 디자인 토큰

화풍은 `siteTemplate`과 분리된 디자인 토큰으로 주입한다. 최소 토큰은 `color`, `font`, `background`, `border`, `texture`, `accent`이며, 토큰 변경은 콘텐츠 구조·뷰어 매핑·다운로드 목록을 바꾸지 않는다. 뷰어별 CSS에 화풍별 레이아웃을 복제하지 않고 공통 셸과 뷰어가 토큰을 참조하도록 한다.

`selectedStyle` 또는 승인된 화풍 후보가 없으면 화풍 토큰을 확정하지 않는다. 화풍·화풍 설명·화풍 초안·화풍 후보·화풍 승인이 바뀌면 화풍 관련 승인을 초기화하고 `siteTemplate`과 `sitePresentation`은 유지하되 `siteApproval`을 초기화한다. 결과물 형식이 바뀌는 경우에는 화풍과 사이트 승인을 모두 다시 받는다.

## 5. 최종 사이트 승인과 검증

사이트 구성 요약에는 결과물, 규격, 파생 뷰어, 선택적 표시 방식, 화풍 토큰, 공통 셸, 다운로드 목록을 함께 표시한다. 사용자가 확인하기 전에는 `siteApproval`을 `true`로 만들지 않는다. `siteApproval`은 교사 최종 검수와 별개의 사이트 구성 승인이다.

승인 전후에 다음을 확인한다.

- 파생 뷰어가 표의 9개 매핑과 일치하고 임의의 사용자 뷰어 선택이 없다.
- 제목·학습목표·사실 검증·교사 승인·연락시트가 공통 셸에 존재한다.
- 선택된 결과물의 실제 규격과 이미지 비율이 뷰어에 반영된다.
- 좁은 모바일 폭에서 가로 스크롤과 잘린 라디오·버튼이 없다.
- 키보드로 주요 이동·승인·다운로드를 수행할 수 있고, 라벨·대체 텍스트·명확한 포커스가 있다.
- 개별 다운로드와 전체 ZIP 목록이 실제 생성 파일과 일치한다.
- 공개 전에는 개인정보·비밀·임시 산출물을 제외하고, Pages URL·상대 경로·브라우저 콘솔 오류를 검증한다.

GitHub 저장소 생성·커밋·푸시·Pages 배포는 다운로드 안내 뒤 별도 릴리스 승인 이후에만 수행하며, 세부 순서는 `post-production-and-publishing.md`를 따른다.

## 6. 실제 HTML 생성기

승인 manifest를 실제 사이트로 묶을 때는 `final-site-manifest-schema.md`를 확인한 뒤 다음 생성기를 사용한다.

```bash
python3 education-webtoon-creator/scripts/build_final_site.py manifest.json preview/final-site-templates/example
```

이 명령은 공통 `shell.html`, `common.css`, `runtime.js`와 파생 뷰어 하나를 조합해 `index.html`과 `assets/`를 만든다. 공개 릴리스는 교사 최종 검수·사이트 구성 승인·자료 확인 후 별도 승인받아 `--release`로 실행한다. 생성된 결과는 먼저 `file://` 또는 로컬 정적 서버에서 확인하고, 그 다음 후속 자료·GitHub Pages 공개 절차로 라우팅한다.
