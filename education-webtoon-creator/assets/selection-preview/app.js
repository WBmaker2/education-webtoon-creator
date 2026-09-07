(() => {
  const A = window.SelectionState || {};
  const $ = id => document.getElementById(id);
  const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' }[char]));
  const manifestState = A.normalize(window.SELECTION_MANIFEST);
  const storageKey = manifestState.storageKey || 'education-webtoon-selection';
  let state = manifestState;

  try {
    const saved = localStorage.getItem(storageKey);
    if (saved) state = A.mergeCatalog(manifestState, JSON.parse(saved));
  } catch { /* malformed local data is ignored */ }

  const save = () => localStorage.setItem(storageKey, JSON.stringify(state));
  const formatById = id => A.formats.find(item => item.id === id);
  const styleById = id => A.styles.find(item => item.id === id);
  const presentationLabels = {
    'long-scroll': '긴 스크롤 읽기', 'chapter-scroll': '챕터 구분 읽기', 'reading-focus': '읽기 집중 모드',
    'page-turn': '페이지 넘김', 'spread': '펼침면 보기', 'print-preview': '인쇄 미리보기',
    'card-swipe': '카드 넘김', 'card-grid': '카드 격자', 'lesson-sequence': '학습 순서 보기',
    'frame-grid': '프레임 격자', 'director-focus': '감독 시점', 'timeline': '타임라인',
    'package-tabs': '자료별 탭', 'asset-grid': '자료 격자', 'download-first': '다운로드 중심'
  };
  const viewerLabels = {
    'scroll-viewer': '스크롤 뷰어', 'page-viewer': '페이지 뷰어', 'card-viewer': '카드 뷰어',
    'storyboard-viewer': '스토리보드 뷰어', 'package-viewer': '패키지 뷰어'
  };
  const styleAtlasSrc = window.STYLE_ATLAS_SRC || 'style-atlas-v1.png';
  const clearStyle = () => { state = A.resetStyle(state); };
  const clearSiteApproval = () => { state = A.resetSiteApproval(state); };
  const supplements = [
    ['learning-brief.md', '학습 브리프'], ['fact-check.md', '사실 검증 (제작 시 필수, 자동 선택 안 함)'],
    ['teacher-guide.md', '교사용 안내서'], ['student-worksheet.md', '학생 활동지'],
    ['alt-text.json', '대체 텍스트'], ['review-report.md', '검수 보고서 (제작 시 필수, 자동 선택 안 함)'],
    ['contact-sheet.png', '접촉 시트']
  ];
  const visualLevels = [
    ['none', '생성하지 않음', '이미지 0회 · 텍스트 비교'], ['layout-only', 'CSS 레이아웃만', '이미지 0회 · 구조 스케치'],
    ['visual-2', '실제 후보 2개', '2회 예상 · 상대 사용량 낮음'], ['visual-4', '실제 후보 4개', '4회 예상 · 상대 사용량 중간'],
    ['custom', '직접 수량 지정', '1~8회 · 별도 추정']
  ];
  const styleLevels = [
    ['none', '특성만 비교', '이미지 0회'], ['style-board', 'CSS 무드보드', '이미지 0회'],
    ['style-2', '화풍 후보 2개', '2회 예상'], ['style-4', '화풍 후보 4개', '4회 예상'],
    ['custom', '직접 수량 지정', '1~8회 · 별도 추정']
  ];
  const draftUsage = (level, customCount) => ({
    none: '0회 · 이미지 생성 없음',
    'layout-only': '0회 · 이미지 생성 없음',
    'visual-2': '2회 예상 · 상대 사용량 낮음',
    'visual-4': '4회 예상 · 상대 사용량 중간',
    'style-2': '2회 예상 · 상대 사용량 낮음',
    'style-4': '4회 예상 · 상대 사용량 중간',
    custom: `${customCount || '1~8'}회 예상 · 정확한 비용 미확정`
  }[level] || '미선택');

  function renderFormats() {
    $('formatList').innerHTML = A.formats.map(format => `<button class="format-option gi-pulse ${state.selectedFormat === format.id ? 'selected' : ''}" data-format="${format.id}"><b>${format.label}</b><small>${format.ratio} · ${format.structure}</small><small>${format.purpose}</small></button>`).join('');
    document.querySelectorAll('[data-format]').forEach(button => {
      button.onclick = () => { state = A.resetForFormat(state, button.dataset.format); render(); };
    });
  }

  function renderSpecs() {
    const list = A.specs[state.selectedFormat] || [];
    $('specOptions').innerHTML = list.length
      ? list.map(item => `<label class="spec-option"><input type="radio" name="spec" value="${item.id}" ${state.selectedSpec === item.id ? 'checked' : ''}><span><b>${item.label}</b><small>${item.detail} · ${item.purpose}</small></span></label>`).join('')
      : '<p>결과물 유형을 먼저 선택해 주세요.</p>';
    document.querySelectorAll('[name=spec]').forEach(input => {
      input.onchange = () => {
        const selected = list.find(item => item.id === input.value);
        if (!selected) return;
        state.selectedSpec = selected.id;
        state.spec = selected.label;
        state.formatApproval = false;
        state.formatApprovalFingerprint = null;
        clearStyle();
        render();
      };
    });
  }

  function renderSupplements() {
    $('supplements').innerHTML = supplements.map(([id, label]) => `<label><input type="checkbox" value="${id}" ${state.supplements.includes(id) ? 'checked' : ''}>${label}</label>`).join('');
    document.querySelectorAll('#supplements input').forEach(input => {
      input.onchange = () => { state.supplements = [...document.querySelectorAll('#supplements input:checked')].map(item => item.value); render(); };
    });
  }

  function renderVisual() {
    $('visualLevels').innerHTML = visualLevels.map(([id, label, note]) => `<label class="visual-level"><input type="radio" name="visual" value="${id}" ${state.visualDraft.level === id ? 'checked' : ''}><span><b>${label}</b><small>${note}</small></span></label>`).join('') + (state.visualDraft.level === 'custom' ? `<input id="customCount" type="number" min="1" max="8" value="${state.visualDraft.customCount ?? ''}" placeholder="구조 후보 수 1~8">` : '');
    document.querySelectorAll('[name=visual]').forEach(input => {
      input.onchange = () => { state.visualDraft = { level: input.value, customCount: null }; state.usageApproval = false; state.formatApproval = false; state.formatApprovalFingerprint = null; clearSiteApproval(); render(); };
    });
    const custom = $('customCount');
    if (custom) custom.oninput = () => { const count = Number(custom.value); state.visualDraft.customCount = Number.isInteger(count) && count >= 1 && count <= 8 ? count : null; state.usageApproval = false; state.formatApproval = false; state.formatApprovalFingerprint = null; clearSiteApproval(); render(); };
    $('usageNote').textContent = state.visualDraft.level ? '구조 초안 수준을 골라도 이미지는 자동 생성되지 않습니다. 사용량 승인 후 별도 생성합니다.' : '시각 초안을 선택하지 않았습니다.';
  }

  function renderStyle() {
    const gates = A.gates(state);
    if (!gates.formatReady || !gates.requiredSupplements) {
      $('styleArea').className = 'style-locked';
      $('styleArea').textContent = '결과물 규격·필수 검증물·구조 초안 사용량·결과물 승인을 먼저 완료해 주세요.';
      return;
    }
    $('styleArea').className = 'style-open';
    const styleButtons = A.styles.map(style => `<button class="style-option gi-pulse ${state.selectedStyle === style.id ? 'selected' : ''}" data-style="${style.id}"><span class="style-sample ${style.id}"><img class="style-sample-image ${style.id}" src="${esc(styleAtlasSrc)}" alt="" aria-hidden="true"></span><b>${style.label}</b><small>${esc(style.description || '선·색·질감 무드')}</small></button>`).join('');
    const customDescription = state.selectedStyle === 'custom-style' ? `<label class="field">사용자 정의 화풍 설명<textarea id="customStyleDescription" rows="3" placeholder="예: 행성의 질감은 부드럽고, 선은 굵게">${esc(state.customStyleDescription)}</textarea></label>` : '';
    const levels = styleLevels.map(([id, label, note]) => `<label class="visual-level"><input type="radio" name="styleDraft" value="${id}" ${state.styleDraft.level === id ? 'checked' : ''}><span><b>${label}</b><small>${note}</small></span></label>`).join('');
    const customCount = state.styleDraft.level === 'custom' ? `<input id="styleCustomCount" type="number" min="1" max="8" value="${state.styleDraft.customCount ?? ''}" placeholder="화풍 후보 수 1~8">` : '';
    const candidates = state.styleCandidates.length ? `<div class="candidate-list" aria-label="화풍 후보">${state.styleCandidates.map(candidate => `<button class="candidate ${state.selectedStyleCandidate === candidate.id ? 'selected' : ''}" data-style-candidate="${esc(candidate.id)}">${candidate.image ? `<img src="${esc(candidate.image)}" alt="${esc(candidate.label || candidate.id)}">` : ''}<b>${esc(candidate.label || candidate.id)}</b><small>${esc(candidate.promptSummary)}</small></button>`).join('')}</div>` : '<p class="usage-note">이미지 화풍 후보는 별도 사용량 승인과 후보 생성 이후 표시됩니다.</p>';
    const styleSelectionReady = Boolean(state.selectedStyle && state.styleDraft.level && (state.styleDraft.level !== 'custom' || state.styleDraft.customCount));
    const styleUsageDisabled = !styleSelectionReady;
    const styleApprovalDisabled = !styleSelectionReady || !state.styleUsageApproval || (gates.styleCandidateRequired && !state.selectedStyleCandidate);
    const styleApprovalHint = styleApprovalDisabled ? '<p class="usage-note style-approval-hint">후보 생성 후 하나를 선택하면 최종 승인할 수 있습니다.</p>' : '';
    $('styleArea').innerHTML = `<div class="style-grid">${styleButtons}</div>${customDescription}<fieldset><legend>화풍 초안 수준</legend>${levels}${customCount}<p class="usage-note">화풍 후보 수준은 사용량 승인 전까지 생성되지 않습니다.</p></fieldset>${candidates}<label class="approval-check gi-pulse"><input id="styleUsageApproval" type="checkbox" ${state.styleUsageApproval ? 'checked' : ''} ${styleUsageDisabled ? 'disabled' : ''}> 화풍 사용량 안내를 확인했으며 승인합니다.</label><label class="approval-check gi-pulse"><input id="styleApproval" type="checkbox" ${state.styleApproval ? 'checked' : ''} ${styleApprovalDisabled ? 'disabled' : ''}> 화풍 선택과 후보를 최종 승인합니다.</label>${styleApprovalHint}`;
    document.querySelectorAll('[data-style]').forEach(button => {
      button.onclick = () => { state.selectedStyle = button.dataset.style; state.styleApproval = false; state.styleUsageApproval = false; state.styleCandidates = []; state.selectedStyleCandidate = null; clearSiteApproval(); render(); };
    });
    document.querySelectorAll('[name=styleDraft]').forEach(input => {
      input.onchange = () => { state.styleDraft = { level: input.value, customCount: null }; state.styleCandidates = []; state.selectedStyleCandidate = null; state.styleUsageApproval = false; state.styleApproval = false; state.styleApprovalFingerprint = null; clearSiteApproval(); render(); };
    });
    const description = $('customStyleDescription');
    if (description) description.oninput = () => { state.customStyleDescription = description.value; state.styleApproval = false; clearSiteApproval(); save(); renderSummary(); };
    const count = $('styleCustomCount');
    if (count) count.oninput = () => { const value = Number(count.value); state.styleDraft.customCount = Number.isInteger(value) && value >= 1 && value <= 8 ? value : null; state.styleUsageApproval = false; state.styleApproval = false; state.styleApprovalFingerprint = null; clearSiteApproval(); render(); };
    document.querySelectorAll('[data-style-candidate]').forEach(button => {
      button.onclick = () => { state.selectedStyleCandidate = button.dataset.styleCandidate; state.styleApproval = false; state.styleApprovalFingerprint = null; clearSiteApproval(); render(); };
    });
    $('styleUsageApproval').onchange = () => { state.styleUsageApproval = $('styleUsageApproval').checked; clearSiteApproval(); render(); };
    $('styleApproval').onchange = () => { state.styleApproval = $('styleApproval').checked; state.styleApprovalFingerprint = null; clearSiteApproval(); render(); };
  }

  function renderSite() {
    const area = $('siteArea');
    if (!area) return;
    const gates = A.gates(state);
    if (!gates.finalReady) {
      area.className = 'site-locked';
      area.innerHTML = '<p>결과물·규격·구조 후보·화풍 승인을 완료하면 최종 사이트 구성을 선택할 수 있습니다.</p>';
      return;
    }
    const viewer = state.siteTemplate || A.viewerByFormat[state.selectedFormat];
    const presentations = A.presentationsByTemplate[viewer] || [];
    const format = formatById(state.selectedFormat);
    const style = styleById(state.selectedStyle);
    const presentationOptions = presentations.map(id => `<label class="presentation-option"><input type="radio" name="sitePresentation" value="${esc(id)}" ${state.sitePresentation === id ? 'checked' : ''}><span><b>${esc(presentationLabels[id] || id)}</b><small>${esc(id)}</small></span></label>`).join('');
    const ready = Boolean(viewer && presentations.includes(state.sitePresentation));
    area.className = 'site-open';
    area.innerHTML = `<div class="site-summary-grid"><div><span>파생 뷰어</span><b>${esc(viewerLabels[viewer] || viewer)}</b><small>${esc(viewer)}</small></div><div><span>결과물 규격</span><b>${esc(format?.label || '미선택')}</b><small>${esc(state.spec || '미선택')}</small></div><div><span>선택 화풍</span><b>${esc(style?.label || '미선택')}</b><small>${esc(state.customStyleDescription || style?.description || '')}</small></div></div><fieldset><legend>사이트 읽기 방식</legend><div class="presentation-options">${presentationOptions}</div></fieldset><label class="approval-check gi-pulse"><input id="siteApproval" type="checkbox" ${state.siteApproval ? 'checked' : ''} ${ready ? '' : 'disabled'}> 사이트 템플릿·읽기 방식·실제 규격·화풍을 최종 승인합니다.</label><p class="usage-note">${ready ? '선택한 사이트 구성으로 최종 산출물을 제작할 수 있습니다.' : '읽기 방식을 하나 선택하면 최종 사이트 구성 승인이 활성화됩니다.'}</p>`;
    document.querySelectorAll('[name=sitePresentation]').forEach(input => {
      input.onchange = () => { state.sitePresentation = input.value; clearSiteApproval(); render(); };
    });
    $('siteApproval').onchange = () => {
      if (!$('siteApproval').checked || !ready) { clearSiteApproval(); render(); return; }
      state.sitePresentation = state.sitePresentation || presentations[0];
      state.siteApproval = true;
      state.siteApprovalFingerprint = null;
      state = A.normalize(state);
      render();
    };
  }

  function renderSummary() {
    const gates = A.gates(state);
    const viewer = state.siteTemplate ? (viewerLabels[state.siteTemplate] || state.siteTemplate) : '미정';
    $('summary').textContent = `결과물: ${formatById(state.selectedFormat)?.label || '미선택'}\n규격: ${state.spec || '미선택'}\n보조 결과물: ${state.supplements.length ? state.supplements.join(', ') : '미선택'}\n구조 초안 사용량: ${draftUsage(state.visualDraft.level, state.visualDraft.customCount)}\n화풍: ${styleById(state.selectedStyle)?.label || '미선택'}\n화풍 초안 사용량: ${draftUsage(state.styleDraft.level, state.styleDraft.customCount)}\n선택 화풍 후보: ${state.selectedStyleCandidate || '없음'}\n파생 사이트 뷰어: ${viewer}\n사이트 읽기 방식: ${presentationLabels[state.sitePresentation] || state.sitePresentation || '미선택'}\n필수 검증물: ${gates.requiredSupplements ? '선택됨' : '미선택'}\n사이트 구성 승인: ${gates.siteReady ? '완료' : '미완료'}`;
    const button = $('copyApproval');
    button.disabled = !gates.copyMode;
    button.textContent = gates.copyMode === 'generation' ? '후보 생성 승인 문구 복사' : gates.copyMode === 'final' ? '최종 승인 문구 복사' : '승인 문구 복사';
    $('approvalStatus').textContent = gates.copyMode === 'generation'
      ? `후보 생성 승인 단계: 구조 후보 ${draftUsage(state.visualDraft.level, state.visualDraft.customCount)}, 화풍 후보 ${draftUsage(state.styleDraft.level, state.styleDraft.customCount)}. 최종 승인이 아닙니다.`
      : gates.copyMode === 'final' ? (gates.siteReady ? '후보 선택·화풍·사이트 구성 최종 승인이 완료되었습니다.' : '화풍 승인이 완료되었습니다. 사이트 구성과 읽기 방식을 선택해 주세요.') : '필수 선택과 승인 단계를 완료하면 문구를 복사할 수 있습니다.';
  }

  function render() {
    renderFormats(); renderSpecs(); renderSupplements(); renderVisual(); renderStyle(); renderSite(); renderSummary();
    $('formatApproval').checked = state.formatApproval;
    $('formatApproval').disabled = !Boolean(state.selectedFormat && state.selectedSpec && state.spec && (!A.gates(state).structureCandidateRequired || state.selectedStructureCandidate));
    $('usageApproval').checked = state.usageApproval;
    $('usageApproval').disabled = !Boolean(state.visualDraft.level && (state.visualDraft.level !== 'custom' || state.visualDraft.customCount));
    $('statusText').textContent = state.selectedFormat ? '구성 편집 중' : '선택 대기';
    $('statusDetail').textContent = state.selectedFormat ? '선택 내용을 조정하세요.' : '아직 아무 선택도 하지 않았습니다.';
    save();
  }

  function renderCanvas() {
    const format = formatById(state.selectedFormat);
    $('candidateArea').innerHTML = '';
    if (!format) {
      $('canvas').className = 'canvas empty';
      $('canvas').innerHTML = '<div class="empty-mark">＋</div><p>아직 펼친 결과물이 없습니다</p>';
      return;
    }
    $('canvas').className = 'canvas';
    $('canvas').innerHTML = `<div class="canvas-preview ${format.cssClass}" aria-label="${esc(format.label)} CSS 구조 스케치">${Array.from({ length: 6 }, (_, index) => `<i title="${index + 1}번째 구조"></i>`).join('')}</div>`;
    $('canvasHint').textContent = `${format.label} · ${format.ratio} · ${format.structure} CSS 구조 스케치`;
    if (state.candidates.length) {
      $('candidateArea').innerHTML = `<section class="structure-candidates" aria-labelledby="structureCandidateTitle"><h3 id="structureCandidateTitle">구조 후보 선택</h3><p class="usage-note">후보를 하나 선택해야 구조 승인과 최종 승인이 잠금 해제됩니다.</p><div class="structure-candidate-list">${state.candidates.map(candidate => `<button type="button" class="structure-candidate ${state.selectedStructureCandidate === candidate.id ? 'selected' : ''}" data-structure-candidate="${esc(candidate.id)}"><img src="${esc(candidate.image)}" alt="${esc(candidate.label || candidate.id)}"><h4>${esc(candidate.label || candidate.id)}</h4><p>${esc(candidate.promptSummary)}</p></button>`).join('')}</div></section>`;
      document.querySelectorAll('[data-structure-candidate]').forEach(button => { button.onclick = () => { state.selectedStructureCandidate = button.dataset.structureCandidate; const chosen = state.candidates.find(candidate => candidate.id === state.selectedStructureCandidate); state.context = { ...(state.context || {}), approvedStructureCandidate: chosen ? { id: chosen.id, label: chosen.label } : null }; state.formatApproval = false; state.formatApprovalFingerprint = null; clearSiteApproval(); render(); }; });
    }
  }

  $('formatApproval').onchange = () => { state.formatApproval = $('formatApproval').checked; state.formatApprovalFingerprint = null; state = A.normalize(state); clearSiteApproval(); render(); };
  $('usageApproval').onchange = () => { state.usageApproval = $('usageApproval').checked; render(); };
  $('reset').onclick = () => { state = A.normalize({}); localStorage.removeItem(storageKey); render(); renderCanvas(); };
  $('exportManifest').onclick = () => { const link = document.createElement('a'); link.href = URL.createObjectURL(new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' })); link.download = 'selection-manifest.json'; link.click(); };
  $('updates').onclick = () => $('updateDialog').showModal();
  $('closeUpdates').onclick = () => $('updateDialog').close();
  $('importManifest').onchange = event => { const file = event.target.files[0]; if (!file) return; const reader = new FileReader(); reader.onload = () => { try { state = A.normalize(JSON.parse(reader.result)); render(); renderCanvas(); } catch { alert('유효한 JSON manifest가 아닙니다.'); } }; reader.readAsText(file); };
  $('copyApproval').onclick = async () => { const gates = A.gates(state); if (!gates.copyMode) return; const text = gates.copyMode === 'generation' ? `${$('summary').textContent}\n\n후보 생성을 승인합니다. 구조 후보 ${draftUsage(state.visualDraft.level, state.visualDraft.customCount)}, 화풍 후보 ${draftUsage(state.styleDraft.level, state.styleDraft.customCount)}입니다. 이 문구는 최종 승인이 아닙니다.` : `${$('summary').textContent}\n\n결과물·규격·구조 초안·화풍·화풍 초안 사용량·사이트 템플릿·읽기 방식을 최종 승인합니다.`; try { await navigator.clipboard.writeText(text); } catch { window.prompt('승인 문구를 복사하세요', text); } };
  document.addEventListener('click', () => setTimeout(renderCanvas, 0));
  render(); renderCanvas();
})();
