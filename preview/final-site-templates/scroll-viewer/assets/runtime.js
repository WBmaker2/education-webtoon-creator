(() => {
  const data = window.SITE_DATA || {};
  const viewerByFormat = {
    'vertical-webtoon': 'scroll-viewer', 'page-comic': 'page-viewer', 'concept-picturebook': 'page-viewer',
    'learning-cards': 'card-viewer', 'short-sequence': 'card-viewer', 'cinematic-board': 'storyboard-viewer',
    'clean-reedit': 'package-viewer', localization: 'package-viewer', 'multi-package': 'package-viewer'
  };
  const viewerLabels = {'scroll-viewer':'세로 스크롤 뷰어','page-viewer':'페이지 넘김 뷰어','card-viewer':'카드 넘김 뷰어','storyboard-viewer':'스토리보드 뷰어','package-viewer':'자료 패키지 뷰어'};
  const specFieldLabels = {detail:'설명', ratio:'화면 비율', pages:'페이지', count:'수량', structure:'구성', width:'너비', height:'높이'};
  const $ = id => document.getElementById(id);
  const text = (tag, value, className) => { const node = document.createElement(tag); node.textContent = value == null ? '' : String(value); if (className) node.className = className; return node; };
  const button = (label, action, className = 'secondary') => { const node = text('button', label, className); node.type = 'button'; node.addEventListener('click', action); return node; };
  const link = (label, href, className = '') => { const node = text('a', label, className); if (href) { node.href = href; node.setAttribute('download', ''); } else { node.removeAttribute('href'); node.setAttribute('aria-disabled', 'true'); node.classList.add('disabled'); } return node; };
  const specDetails = data.specDetails && typeof data.specDetails === 'object' ? data.specDetails : null;
  const aspectRatio = data.aspectRatio || (specDetails && specDetails.ratio) || '';
  const specFallback = data.spec || data.selectedSpec || '';
  const styleName = data.styleLabel || data.selectedStyle || '';
  const viewer = viewerByFormat[data.selectedFormat] || 'scroll-viewer';
  const scene = (item, className = 'scene-placeholder') => { const box = document.createElement('div'); box.className = className; const label = item && (item.alt || item.title || item.label) || '학습 장면'; const ratio = item && (item.aspectRatio || item.ratio) || aspectRatio; if (ratio) box.style.aspectRatio = ratio; if (item && item.image) { const image = document.createElement('img'); image.src = item.image; image.alt = label; box.append(image); } else box.append(text('span', label)); return box; };
  const itemText = (item, fallback) => item && (item.text || item.description || item.caption || item.title) || fallback;
  const renderSpec = value => {
    const dd = document.createElement('dd');
    const details = value && typeof value === 'object' ? value : null;
    if (!details) { dd.textContent = value == null ? '' : String(value); return dd; }
    const wrapper = text('div', '', 'spec-value');
    const summary = details.label || details.detail || details.ratio || specFallback;
    if (summary) wrapper.append(text('strong', summary, 'spec-label'));
    const detailList = text('div', '', 'spec-details');
    Object.entries(specFieldLabels).forEach(([key, label]) => { const item = details[key]; if (item == null || item === '') return; const row = text('div', '', 'spec-detail'); row.append(text('span', label, 'spec-detail-label'), text('span', item, 'spec-detail-value')); detailList.append(row); });
    if (detailList.childElementCount) wrapper.append(detailList);
    if (!wrapper.childElementCount) wrapper.append(text('span', specFallback));
    dd.append(wrapper); return dd;
  };
  const tokens = data.styleTokens || {};
  ['color','muted','background','border','accent'].forEach(name => document.documentElement.style.setProperty(`--${name}`, tokens[name] || getComputedStyle(document.documentElement).getPropertyValue(`--${name}`)));
  if (tokens.font) document.documentElement.style.setProperty('--font', tokens.font);
  if (tokens.texture) document.documentElement.style.setProperty('--texture', tokens.texture);
  if (data.selectedStyle) document.documentElement.dataset.style = data.selectedStyle;
  document.title = data.title || '교육용 학습 자료';
  const description = data.summary || data.learningGoal || '학습 목표를 그림과 이야기로 살펴봅니다.';
  const meta = document.querySelector('meta[name="description"]'); if (meta) meta.setAttribute('content', description);
  $('site-title').textContent = data.title || '교육용 학습 자료'; $('site-summary').textContent = description;
  const learningMeta = $('learning-meta');
  [['학년',data.grade],['교과',data.subject],['단원',data.unit],['결과물',data.formatLabel||data.selectedFormat],['규격',specDetails||specFallback],['화풍',styleName],['화면 비율',aspectRatio]].filter(row => row[1] !== undefined && row[1] !== null && row[1] !== '').forEach(([label,value]) => { const box = document.createElement('div'); box.append(text('dt', label), label === '규격' ? renderSpec(value) : text('dd', value)); learningMeta.append(box); });
  const goal = $('learning-goal'); if (goal && data.learningGoal) goal.append(text('strong','학습 목표'), text('p',data.learningGoal));
  const notice = $('fact-notice'); notice.append(text('strong','학습 전 확인'), text('p',data.factCheckNote||'사실 검증과 교사 검수를 거친 교육용 자료입니다. 화면의 그림은 개념 이해를 돕는 보조 자료입니다.'));
  $('viewer').dataset.readMode = data.sitePresentation || 'default'; $('viewer').dataset.aspectRatio = aspectRatio; $('viewer-description').textContent = `${data.formatLabel||data.selectedFormat||'학습 자료'} · ${viewerLabels[viewer]} · ${data.sitePresentation||'기본 보기'}${aspectRatio?` · ${aspectRatio}`:''}`;
  const approval = $('approval-status'); [['교사 최종 검수',data.teacherApproval],['사이트 구성 승인',data.siteApproval],['검수 상태',data.reviewStatus||data.publicVerificationStatus],['파생 뷰어',viewerLabels[viewer]],['읽기 방식',data.sitePresentation||'기본 보기']].forEach(([label,value]) => { if(value==null||value==='') return; const box=text('div','', 'approval-badge'); box.append(text('strong',label),text('span',typeof value==='boolean'?(value?'승인됨':'확인 필요'):value,value===true?'approved':'')); approval.append(box); });
  const list = $('materials-list'); (data.downloads||[]).filter(file=>file&&file.path).forEach(file=>{const row=text('div','', 'material');row.append(text('span',file.label||file.name||'자료'),link('다운로드',file.path));list.append(row);}); $('download-all').replaceWith(data.zipPath?link('전체 자료 ZIP 다운로드',data.zipPath,'primary gi-pulse'):text('p','전체 ZIP은 아직 준비되지 않았습니다.','site-note'));
  const updates=data.updates||[{date:'2026-09-01',text:'교육용 최종 사이트 생성기 제작'}]; updates.forEach(item=>$('updates-list').append(text('li',`${item.date||''} ${item.text||''}`))); $('deployment-note').textContent=data.deploymentNote||'정적 HTML로 생성되어 file://와 GitHub Pages 하위 경로에서 동작합니다.';
  const dialog=$('updates-dialog'); $('updates-button').addEventListener('click',()=>{const content=$('dialog-content');content.replaceChildren();updates.forEach(item=>content.append(text('p',`${item.date||''} ${item.text||''}`)));dialog.showModal();}); $('dialog-close').addEventListener('click',()=>dialog.close());
  window.FinalSiteRuntime={data,$,text,button,link,scene,itemText,viewer,viewerLabels,aspectRatio};
})();
