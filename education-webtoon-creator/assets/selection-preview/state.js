(() => {
  const formats = [
    { id: 'vertical-webtoon', label: '세로 스크롤 교육 웹툰', ratio: '세로형', structure: '12컷', purpose: '개념 설명·탐구 과정', cssClass: 'vertical' },
    { id: 'page-comic', label: '페이지형 학습만화', ratio: 'A4 세로', structure: '2~6쪽·쪽당 4~8컷', purpose: '인쇄·모둠 읽기', cssClass: 'page' },
    { id: 'concept-picturebook', label: '교육용 그림책·개념 동화', ratio: '4:3', structure: '8~16장면', purpose: '개념 도입·생활 연결', cssClass: 'book' },
    { id: 'learning-cards', label: '학습 카드뉴스', ratio: '1:1 또는 4:5', structure: '6~10장', purpose: '핵심 요약·복습', cssClass: 'cards' },
    { id: 'cinematic-board', label: '16:9 시네마틱 스토리보드', ratio: '16:9', structure: '장면별 1~2 키프레임', purpose: '영상 기획', cssClass: 'cinematic' },
    { id: 'short-sequence', label: '9:16 쇼츠 이미지 시퀀스', ratio: '9:16', structure: '6~12장', purpose: '짧은 복습 영상', cssClass: 'short' },
    { id: 'clean-reedit', label: '클린 원고·재편집 패키지', ratio: '선택 형식과 동일', structure: '대사 없는 원고+레이어', purpose: '후편집·재사용', cssClass: 'clean' },
    { id: 'localization', label: '다국어·수준별 현지화판', ratio: '원본 레이아웃 유지', structure: '2~3개 언어 또는 3단계', purpose: '다문화·쉬운 한국어', cssClass: 'locale' },
    { id: 'multi-package', label: '복합 패키지', ratio: '조합별 객관 규격', structure: '2개 이상 형식 조합', purpose: '원 소스 멀티유즈', cssClass: 'multi' }
  ];

  const viewerByFormat = {
    'vertical-webtoon': 'scroll-viewer', 'page-comic': 'page-viewer',
    'concept-picturebook': 'page-viewer', 'learning-cards': 'card-viewer',
    'short-sequence': 'card-viewer', 'cinematic-board': 'storyboard-viewer',
    'clean-reedit': 'package-viewer', 'localization': 'package-viewer',
    'multi-package': 'package-viewer'
  };

  const presentationsByTemplate = {
    'scroll-viewer': ['long-scroll', 'chapter-scroll', 'reading-focus'],
    'page-viewer': ['page-turn', 'spread', 'print-preview'],
    'card-viewer': ['card-swipe', 'card-grid', 'lesson-sequence'],
    'storyboard-viewer': ['frame-grid', 'director-focus', 'timeline'],
    'package-viewer': ['package-tabs', 'asset-grid', 'download-first']
  };

  const labels = {
    'vertical-webtoon': ['간단 8컷·1080px', '표준 12컷·1080px', '심화 16컷·1080px'],
    'page-comic': ['1쪽·4~6컷·A4 세로', '2쪽·쪽당 4~8컷·A4 세로', '4쪽·쪽당 4~8컷·A4 세로'],
    'concept-picturebook': ['8장면·4:3·1600×1200', '12장면·4:3·1600×1200', '16장면·4:3·1600×1200'],
    'learning-cards': ['6장·1:1·1080×1080', '8장·4:5·1080×1350', '10장·4:5·1080×1350'],
    'cinematic-board': ['6장면·1920×1080', '9장면·1920×1080', '12장면·1920×1080'],
    'short-sequence': ['6장·1080×1920', '9장·1080×1920', '12장·1080×1920'],
    'clean-reedit': ['세로 웹툰용·1080px 폭', '페이지 만화용·A4 세로', '카드뉴스용·1080×1350'],
    'localization': ['원본 규격 유지·2개 언어', '원본 규격 유지·3개 언어', '원본 규격 유지·3단계 난이도'],
    'multi-package': ['세로 웹툰+카드뉴스', '페이지 만화+활동지', '세로 웹툰+쇼츠 시퀀스']
  };

  const specs = Object.fromEntries(Object.entries(labels).map(([format, items]) => [
    format,
    items.map((label, index) => ({
      id: `${format}-${index + 1}`,
      label,
      detail: label,
      purpose: formats.find(item => item.id === format).purpose
    }))
  ]));

  const styles = [
    ['clean-webtoon', '클린 웹툰'], ['soft-watercolor', '부드러운 수채화'],
    ['flat-editorial', '플랫 에디토리얼'], ['paper-cut', '종이 오리기'],
    ['cinematic-semi-real', '시네마틱 세미리얼'], ['retro-halftone', '레트로 하프톤'],
    ['ink-wash', '담묵 수묵화'], ['custom-style', '사용자 정의 화풍']
  ].map(([id, label]) => ({ id, label }));

  const defaults = {
    selectedFormat: null, selectedSpec: null, spec: '', supplements: [],
    visualDraft: { level: null, customCount: null }, candidates: [],
    formatApproval: false, usageApproval: false, selectedStyle: null,
    customStyleDescription: '', styleDraft: { level: null, customCount: null },
    styleCandidates: [], selectedStyleCandidate: null,
    styleUsageApproval: false, styleApproval: false,
    siteTemplate: null, sitePresentation: null, siteApproval: false
  };

  const count = value => Number.isInteger(Number(value)) && Number(value) >= 1 && Number(value) <= 8 ? Number(value) : null;
  const candidate = value => value && typeof value === 'object' && typeof value.id === 'string'
    ? { id: value.id, label: typeof value.label === 'string' ? value.label : '', image: typeof value.image === 'string' ? value.image : '', promptSummary: typeof value.promptSummary === 'string' ? value.promptSummary : '' }
    : null;

  function normalize(value) {
    const input = value && typeof value === 'object' && !Array.isArray(value) ? value : {};
    const selectedFormat = formats.some(item => item.id === input.selectedFormat) ? input.selectedFormat : null;
    const selectedSpec = (specs[selectedFormat] || []).find(item => item.id === input.selectedSpec);
    const visual = input.visualDraft && typeof input.visualDraft === 'object' ? input.visualDraft : {};
    const styleDraft = input.styleDraft && typeof input.styleDraft === 'object' ? input.styleDraft : {};
    const styleCandidates = (Array.isArray(input.styleCandidates) ? input.styleCandidates : []).map(candidate).filter(Boolean);
    const selectedStyle = styles.some(item => item.id === input.selectedStyle) ? input.selectedStyle : null;
    const selectedStyleDraft = ['none', 'style-board', 'style-2', 'style-4', 'custom'].includes(styleDraft.level) ? styleDraft.level : null;
    const selectedStyleCandidate = styleCandidates.some(item => item.id === input.selectedStyleCandidate) ? input.selectedStyleCandidate : null;
    const validStyleApproval = Boolean(
      selectedStyle && selectedStyleDraft &&
      (selectedStyle !== 'custom-style' || (typeof input.customStyleDescription === 'string' && input.customStyleDescription.trim())) &&
      (selectedStyleDraft !== 'custom' || count(styleDraft.customCount)) && input.styleUsageApproval &&
      (selectedStyleDraft === 'none' || selectedStyleDraft === 'style-board' || selectedStyleCandidate)
    );

    const formatApproval = Boolean(input.formatApproval && selectedFormat && selectedSpec);
    const siteTemplate = formatApproval ? viewerByFormat[selectedFormat] || null : null;
    const sitePresentation = siteTemplate && presentationsByTemplate[siteTemplate].includes(input.sitePresentation)
      ? input.sitePresentation
      : null;

    return {
      ...defaults,
      selectedFormat,
      selectedSpec: selectedSpec?.id || null,
      spec: selectedSpec?.label || '',
      supplements: Array.isArray(input.supplements) ? input.supplements.filter(item => typeof item === 'string') : [],
      visualDraft: {
        level: ['none', 'layout-only', 'visual-2', 'visual-4', 'custom'].includes(visual.level) ? visual.level : null,
        customCount: count(visual.customCount)
      },
      candidates: (Array.isArray(input.candidates) ? input.candidates : []).map(candidate).filter(Boolean),
      formatApproval,
      usageApproval: Boolean(input.usageApproval && visual.level && (visual.level !== 'custom' || count(visual.customCount))),
      selectedStyle,
      customStyleDescription: typeof input.customStyleDescription === 'string' ? input.customStyleDescription : '',
      styleDraft: { level: selectedStyleDraft, customCount: count(styleDraft.customCount) },
      styleCandidates,
      selectedStyleCandidate,
      styleUsageApproval: Boolean(input.styleUsageApproval && selectedStyle && selectedStyleDraft && (selectedStyleDraft !== 'custom' || count(styleDraft.customCount))),
      styleApproval: validStyleApproval && Boolean(input.styleApproval),
      siteTemplate,
      sitePresentation,
      siteApproval: Boolean(input.siteApproval && siteTemplate)
    };
  }

  const gates = state => {
    const requiredSupplements = state.supplements.includes('fact-check.md') && state.supplements.includes('review-report.md');
    const formatReady = Boolean(state.selectedFormat && state.selectedSpec && state.spec && state.visualDraft.level && state.usageApproval && state.formatApproval);
    const styleCandidateRequired = Boolean(state.selectedStyle && ['style-2', 'style-4', 'custom'].includes(state.styleDraft.level));
    const styleReady = Boolean(state.selectedStyle && state.styleDraft.level && state.styleUsageApproval && state.styleApproval && (!styleCandidateRequired || state.selectedStyleCandidate));
    const generationReady = Boolean(requiredSupplements && formatReady && state.selectedStyle && state.styleDraft.level && state.styleUsageApproval);
    const finalReady = Boolean(generationReady && styleReady);
    const siteReady = Boolean(state.siteTemplate && state.siteApproval);
    return {
      requiredSupplements,
      formatReady,
      styleCandidateRequired,
      generationReady,
      finalReady,
      siteReady,
      publishReady: Boolean(finalReady && siteReady),
      styleReady,
      copyMode: finalReady ? 'final' : (generationReady && styleCandidateRequired && !state.selectedStyleCandidate ? 'generation' : null)
    };
  };

  // A project may ship a fresh candidate catalog while a learner/teacher already has saved approvals.
  // Manifest candidates take precedence; saved catalog entries are used only when the manifest is empty.
  const mergeCatalog = (manifestValue, savedValue) => {
    const manifest = normalize(manifestValue);
    const saved = normalize(savedValue);
    const candidates = manifest.candidates.length ? manifest.candidates : saved.candidates;
    const styleCandidates = manifest.styleCandidates.length ? manifest.styleCandidates : saved.styleCandidates;
    const merged = {
      ...saved,
      candidates,
      styleCandidates,
      selectedStyleCandidate: styleCandidates.some(candidate => candidate.id === saved.selectedStyleCandidate)
        ? saved.selectedStyleCandidate
        : null
    };
    return normalize(merged);
  };

  const api = {
    formats, specs, styles, viewerByFormat, presentationsByTemplate, defaults, normalize, gates, mergeCatalog,
    resetSiteApproval: state => ({ ...state, siteApproval: false }),
    resetStyle: state => ({ ...state, selectedStyle: null, customStyleDescription: '', styleDraft: { level: null, customCount: null }, styleCandidates: [], selectedStyleCandidate: null, styleUsageApproval: false, styleApproval: false, siteApproval: false }),
    resetForFormat: (state, id) => normalize({ ...defaults, selectedFormat: id })
  };
  if (typeof module !== 'undefined') module.exports = api;
  else window.SelectionState = api;
})();
