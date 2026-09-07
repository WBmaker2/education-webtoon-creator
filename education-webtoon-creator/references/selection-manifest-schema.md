# Selection manifest schema

```json
{
  "version": "1.0",
  "title": "선택 페이지 제목",
  "selectedFormat": null,
  "selectedSpec": null,
  "spec": "",
  "supplements": [],
  "visualDraft": {"level": null, "customCount": null},
  "candidates": [],
  "selectedStructureCandidate": null,
  "formatApproval": false,
  "usageApproval": false,
  "selectedStyle": null,
  "customStyleDescription": "",
  "styleDraft": {"level": null, "customCount": null},
  "styleCandidates": [],
  "selectedStyleCandidate": null,
  "styleUsageApproval": false,
  "styleApproval": false,
  "siteTemplate": null,
  "sitePresentation": null,
  "siteApproval": false
}
```

프로젝트 메타데이터인 `version`, `title`, `introduction`, `storageKey`, `context`는 내보내기·불러오기에서 보존한다. `visual-2`, `visual-4`, `custom` 구조 후보를 요청한 경우 `selectedStructureCandidate`가 없으면 결과물 최종 승인을 허용하지 않는다. 승인값은 JSON 불리언 `true`만 유효하며, `formatApprovalFingerprint`, `styleApprovalFingerprint`, `siteApprovalFingerprint`는 해당 승인 대상이 바뀌면 다시 계산되어 기존 승인을 무효화한다.

`selectedFormat`와 `visualDraft.level`은 최초에 `null`이어야 합니다. `visualDraft.customCount`는 `custom`일 때 1~8 정수입니다. `formatApproval`과 `usageApproval`은 별도 게이트이며 기본값은 `false`입니다. `formats`는 선택 페이지에서 제공하는 9개 유형 배열이며 각 항목은 `id`, `label`, `ratio`, `structure`, `purpose`, `cssClass`를 가집니다. `candidates`의 각 항목은 `id`, `label`, 선택적 `image`, `promptSummary`를 가집니다. 이미지가 없으면 CSS 스케치를 표시합니다. 알 수 없는 필드는 보존하지 않고 안전하게 무시할 수 있습니다.

## 최종 사이트 필드

- `siteTemplate`: 사용자가 입력하지 않는 파생 문자열 또는 `null`. `formatApproval`이 `true`인 승인된 `selectedFormat`에만 `scroll-viewer`, `page-viewer`, `card-viewer`, `storyboard-viewer`, `package-viewer` 중 정확히 하나를 계산합니다. 매핑은 `references/final-site-templates.md`를 따릅니다.
- `sitePresentation`: 같은 뷰어의 표시 방식 선택 문자열 또는 `null`. 표시 방식이 필요하지 않거나 아직 고르지 않았으면 `null`이며, 파생 뷰어에 허용된 카탈로그 값만 저장합니다. 뷰어를 선택하는 필드가 아닙니다.
- `siteApproval`: 공통 셸과 파생 뷰어 구성 요약을 사용자가 확인한 뒤에만 `true`가 되는 별도 승인 게이트입니다. 초기값과 안전하지 않은 입력값은 `false`입니다.

정규화 구현은 다음 안전 규칙을 지킵니다.

1. 입력의 `siteTemplate`은 신뢰하지 않고 `selectedFormat`과 `formatApproval`에서 다시 계산합니다. 알 수 없는 형식은 `siteTemplate: null`로 만듭니다.
2. `sitePresentation`이 현재 파생 뷰어의 허용 목록에 없으면 `null`로 바꿉니다. `null` 자체는 유효한 미선택 상태입니다.
3. `siteApproval`은 승인된 형식에서 파생된 뷰어가 있을 때만 입력값을 반영하고, 그 밖에는 항상 `false`입니다.
4. 결과물 또는 규격 변경 이벤트는 `resetForFormat`을 거쳐 `siteTemplate: null`, `sitePresentation: null`, `siteApproval: false`로 초기화한 뒤 새 형식 승인을 받습니다. 이전 사이트 승인을 재사용하지 않습니다.
5. 화풍·화풍 설명·화풍 초안·화풍 후보·화풍 승인 변경은 `siteTemplate`과 `sitePresentation`을 유지하지만 `siteApproval`을 `false`로 초기화합니다. 화풍은 사이트 뷰어 구조가 아닌 별도 디자인 토큰입니다.

현재 필드는 기존 manifest에 추가되는 선택적 계약이므로 스키마 버전은 `1.0`을 유지합니다. 구현체가 사이트 필드를 필수로 검증하는 호환성 변경을 도입할 때만 다음 주 버전으로 올립니다.
