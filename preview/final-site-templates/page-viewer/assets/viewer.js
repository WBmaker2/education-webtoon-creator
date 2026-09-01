(() => {
  const R=window.FinalSiteRuntime, root=R.$('viewer'), pages=R.data.pages||R.data.scenes||R.data.items||[]; let current=0, allMode=false;
  root.replaceChildren(); const bar=R.text('div','', 'viewer-toolbar');
  const prev=R.button('이전',()=>{current=Math.max(0,current-1);render();}); const next=R.button('다음',()=>{current=Math.min(Math.max(0,pages.length-1),current+1);render();},'primary gi-pulse');
  const all=R.button('전체 보기',()=>{allMode=!allMode;render();}); const print=R.button('인쇄',()=>window.print()); const count=R.text('span','', 'viewer-count'); bar.append(prev,next,all,print,count); root.append(bar);
  const stage=R.text('div','', 'page-stage'); root.append(stage);
  function render(){all.setAttribute('aria-pressed',String(allMode));stage.replaceChildren();count.textContent=pages.length?`${current+1} / ${pages.length}쪽`:'자료 없음';prev.disabled=allMode||current===0;next.disabled=allMode||current>=pages.length-1;const values=allMode?pages:[pages[current]];values.forEach((item,index)=>{const page=R.text('article','', 'scroll-item');page.append(R.scene(item));const copy=R.text('div','', 'scene-copy');copy.append(R.text('h3',`페이지 ${allMode?index+1:current+1}`),R.text('p',R.itemText(item,'페이지 학습 내용을 읽어 보세요.')));page.append(copy);stage.append(page);});}
  render();
})();
