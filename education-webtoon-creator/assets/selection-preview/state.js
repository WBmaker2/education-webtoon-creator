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

  const fallbackStyleCatalog = [
    ['clean-webtoon', '클린 웹툰', '정돈된 선, 명확한 색, 교과서형 강조'], ['soft-watercolor', '부드러운 수채화', '번지는 색, 여백, 낮은 대비'],
    ['flat-editorial', '플랫 에디토리얼', '평면 도형, 선명한 색, 정보 중심'], ['paper-cut', '종이 오리기', '큰 면, 겹친 종이 질감, 단순한 선'],
    ['cinematic-semi-real', '시네마틱 세미리얼', '깊이 있는 빛, 장면 중심, 현실적인 질감'], ['retro-halftone', '레트로 하프톤', '점묘 질감, 제한 팔레트, 인쇄 감각'],
    ['ink-wash', '담묵 수묵화', '번지는 선, 여백, 차분한 색'], ['custom-style', '사용자 정의 화풍', '매체·선·색·질감을 직접 기술']
  ];
  const catalogValue = typeof window !== 'undefined' && Array.isArray(window.STYLE_CATALOG) ? window.STYLE_CATALOG : fallbackStyleCatalog;
  const styles = catalogValue.map((entry, index) => {
    const item = Array.isArray(entry) ? { id: entry[0], label: entry[1], description: entry[2] } : entry;
    return { id: typeof item?.id === 'string' ? item.id : `style-${index + 1}`, label: typeof item?.label === 'string' ? item.label : '', description: typeof item?.description === 'string' ? item.description : [item?.line, item?.color, item?.texture].filter(value => typeof value === 'string' && value).join(' · '), exampleImageId: typeof item?.exampleImageId === 'string' ? item.exampleImageId : typeof item?.atlasCell === 'string' ? `style-atlas-v1:${item.atlasCell}` : '' };
  }).filter(item => item.id && item.label);

  const defaults = {
    selectedFormat: null, selectedSpec: null, spec: '', supplements: [],
    visualDraft: { level: null, customCount: null }, candidates: [], selectedStructureCandidate: null,
    formatApproval: false, usageApproval: false, selectedStyle: null,
    customStyleDescription: '', styleDraft: { level: null, customCount: null },
    styleCandidates: [], selectedStyleCandidate: null,
    styleUsageApproval: false, styleApproval: false,
    siteTemplate: null, sitePresentation: null, siteApproval: false,
    formatApprovalFingerprint: null, styleApprovalFingerprint: null, siteApprovalFingerprint: null,
    version: '1.0', title: '', introduction: '', storageKey: 'education-webtoon-selection', context: {}
  };

  const count = value => Number.isInteger(Number(value)) && Number(value) >= 1 && Number(value) <= 8 ? Number(value) : null;
  const isTrue = value => value === true;
  const stable = value => {
    if (Array.isArray(value)) return `[${value.map(stable).join(',')}]`;
    if (value && typeof value === 'object') return `{${Object.keys(value).sort().map(key => `${JSON.stringify(key)}:${stable(value[key])}`).join(',')}}`;
    return JSON.stringify(value);
  };
  const fingerprint = value => {
    let hash = 2166136261;
    for (const char of stable(value)) { hash ^= char.charCodeAt(0); hash = Math.imul(hash, 16777619); }
    return `fnv1a-${(hash >>> 0).toString(16).padStart(8, '0')}`;
  };
  const candidate = value => value && typeof value === 'object' && typeof value.id === 'string'
    ? { id: value.id, label: typeof value.label === 'string' ? value.label : '', image: typeof value.image === 'string' ? value.image : '', promptSummary: typeof value.promptSummary === 'string' ? value.promptSummary : '' }
    : null;

  function normalize(value) {
    const input = value && typeof value === 'object' && !Array.isArray(value) ? value : {};
    const selectedFormat = formats.some(item => item.id === input.selectedFormat) ? input.selectedFormat : null;
    const selectedSpec = (specs[selectedFormat] || []).find(item => item.id === input.selectedSpec);
    const visual = input.visualDraft && typeof input.visualDraft === 'object' ? input.visualDraft : {};
    const styleDraft = input.styleDraft && typeof input.styleDraft === 'object' ? input.styleDraft : {};
    const candidates = (Array.isArray(input.candidates) ? input.candidates : []).map(candidate).filter(Boolean);
    const styleCandidates = (Array.isArray(input.styleCandidates) ? input.styleCandidates : []).map(candidate).filter(Boolean);
    const selectedStyle = styles.some(item => item.id === input.selectedStyle) ? input.selectedStyle : null;
    const selectedStyleDraft = ['none', 'style-board', 'style-2', 'style-4', 'custom'].includes(styleDraft.level) ? styleDraft.level : null;
    const legacyStructureCandidate = input.selectedStructureCandidate || input.context?.approvedStructureCandidate?.id;
    const selectedStructureCandidate = candidates.some(item => item.id === legacyStructureCandidate) ? legacyStructureCandidate : null;
    const selectedStyleCandidate = styleCandidates.some(item => item.id === input.selectedStyleCandidate) ? input.selectedStyleCandidate : null;
    const visualDraft = { level: ['none', 'layout-only', 'visual-2', 'visual-4', 'custom'].includes(visual.level) ? visual.level : null, customCount: count(visual.customCount) };
    const formatApprovalFingerprint = fingerprint({ selectedFormat, selectedSpec: selectedSpec?.id || null, visualDraft, candidates, selectedStructureCandidate });
    const styleApprovalFingerprint = fingerprint({ selectedStyle, customStyleDescription: typeof input.customStyleDescription === 'string' ? input.customStyleDescription : '', styleDraft: { level: selectedStyleDraft, customCount: count(styleDraft.customCount) }, styleCandidates, selectedStyleCandidate });
    const validStyleApproval = (
      selectedStyle && selectedStyleDraft &&
      (selectedStyle !== 'custom-style' || (typeof input.customStyleDescription === 'string' && input.customStyleDescription.trim())) &&
      (selectedStyleDraft !== 'custom' || count(styleDraft.customCount)) && isTrue(input.styleUsageApproval) &&
      (selectedStyleDraft === 'none' || selectedStyleDraft === 'style-board' || selectedStyleCandidate)
    );

    const structureRequired = ['visual-2', 'visual-4', 'custom'].includes(visualDraft.level);
    const formatApproval = Boolean(isTrue(input.formatApproval) && selectedFormat && selectedSpec && (!input.formatApprovalFingerprint || input.formatApprovalFingerprint === formatApprovalFingerprint) && (!structureRequired || selectedStructureCandidate));
    const siteTemplate = formatApproval ? viewerByFormat[selectedFormat] || null : null;
    const sitePresentation = siteTemplate && presentationsByTemplate[siteTemplate].includes(input.sitePresentation)
      ? input.sitePresentation
      : null;
    const siteApprovalFingerprint = fingerprint({ selectedFormat, selectedSpec: selectedSpec?.id || null, selectedStyle, customStyleDescription: typeof input.customStyleDescription === 'string' ? input.customStyleDescription : '', styleDraft: { level: selectedStyleDraft, customCount: count(styleDraft.customCount) }, selectedStyleCandidate, siteTemplate, sitePresentation });
    const validSiteApproval = Boolean(siteTemplate && sitePresentation);

    return {
      ...defaults,
      version: typeof input.version === 'string' ? input.version : '1.0',
      title: typeof input.title === 'string' ? input.title : '',
      introduction: typeof input.introduction === 'string' ? input.introduction : '',
      storageKey: typeof input.storageKey === 'string' && input.storageKey.trim() ? input.storageKey : defaults.storageKey,
      context: input.context && typeof input.context === 'object' && !Array.isArray(input.context) ? JSON.parse(JSON.stringify(input.context)) : {},
      selectedFormat,
      selectedSpec: selectedSpec?.id || null,
      spec: selectedSpec?.label || '',
      supplements: Array.isArray(input.supplements) ? input.supplements.filter(item => typeof item === 'string') : [],
      visualDraft,
      candidates,
      selectedStructureCandidate,
      formatApproval,
      usageApproval: Boolean(isTrue(input.usageApproval) && visualDraft.level && (visualDraft.level !== 'custom' || visualDraft.customCount)),
      selectedStyle,
      customStyleDescription: typeof input.customStyleDescription === 'string' ? input.customStyleDescription : '',
      styleDraft: { level: selectedStyleDraft, customCount: count(styleDraft.customCount) },
      styleCandidates,
      selectedStyleCandidate,
      styleUsageApproval: Boolean(isTrue(input.styleUsageApproval) && selectedStyle && selectedStyleDraft && (selectedStyleDraft !== 'custom' || count(styleDraft.customCount))),
      styleApproval: Boolean(validStyleApproval && isTrue(input.styleApproval) && (!input.styleApprovalFingerprint || input.styleApprovalFingerprint === styleApprovalFingerprint)),
      siteTemplate,
      sitePresentation,
      siteApproval: isTrue(input.siteApproval) && validSiteApproval && (!input.siteApprovalFingerprint || input.siteApprovalFingerprint === siteApprovalFingerprint),
      formatApprovalFingerprint: formatApproval ? formatApprovalFingerprint : null,
      styleApprovalFingerprint: validStyleApproval && isTrue(input.styleApproval) ? styleApprovalFingerprint : null,
      siteApprovalFingerprint: isTrue(input.siteApproval) && validSiteApproval && (!input.siteApprovalFingerprint || input.siteApprovalFingerprint === siteApprovalFingerprint) ? siteApprovalFingerprint : null
    };
  }

  const gates = state => {
    const requiredSupplements = state.supplements.includes('fact-check.md') && state.supplements.includes('review-report.md');
    const structureCandidateRequired = ['visual-2', 'visual-4', 'custom'].includes(state.visualDraft.level);
    const formatReady = Boolean(state.selectedFormat && state.selectedSpec && state.spec && state.visualDraft.level && state.usageApproval && state.formatApproval && (!structureCandidateRequired || state.selectedStructureCandidate));
    const styleCandidateRequired = Boolean(state.selectedStyle && ['style-2', 'style-4', 'custom'].includes(state.styleDraft.level));
    const styleReady = Boolean(state.selectedStyle && state.styleDraft.level && state.styleUsageApproval && state.styleApproval && (!styleCandidateRequired || state.selectedStyleCandidate));
    const generationReady = Boolean(requiredSupplements && formatReady && state.selectedStyle && state.styleDraft.level && state.styleUsageApproval);
    const finalReady = Boolean(generationReady && styleReady);
    const siteReady = Boolean(state.siteTemplate && state.sitePresentation && state.siteApproval);
    return {
      requiredSupplements,
      formatReady,
      structureCandidateRequired,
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
      selectedStructureCandidate: candidates.some(candidate => candidate.id === saved.selectedStructureCandidate) ? saved.selectedStructureCandidate : null,
      selectedStyleCandidate: styleCandidates.some(candidate => candidate.id === saved.selectedStyleCandidate)
        ? saved.selectedStyleCandidate
        : null
    };
    return normalize(merged);
  };

  const api = {
    formats, specs, styles, viewerByFormat, presentationsByTemplate, defaults, normalize, gates, mergeCatalog,
    resetSiteApproval: state => ({ ...state, siteApproval: false, siteApprovalFingerprint: null }),
    resetStyle: state => ({ ...state, selectedStyle: null, customStyleDescription: '', styleDraft: { level: null, customCount: null }, styleCandidates: [], selectedStyleCandidate: null, styleUsageApproval: false, styleApproval: false, styleApprovalFingerprint: null, siteApproval: false, siteApprovalFingerprint: null }),
    resetForFormat: (state, id) => normalize({ ...defaults, selectedFormat: id })
  };
  if (typeof module !== 'undefined') module.exports = api;
  else window.SelectionState = api;
})();
