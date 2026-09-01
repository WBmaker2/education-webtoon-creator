(() => {
  const R=window.FinalSiteRuntime, root=R.$('viewer'), frames=R.data.frames||R.data.scenes||R.data.items||[]; let timeline=false;
  root.replaceChildren(); const bar=R.text('div','', 'viewer-toolbar'); const grid=R.button('프레임 격자',()=>{timeline=false;render();},'primary gi-pulse'); const time=R.button('타임라인',()=>{timeline=true;render();}); bar.append(grid,time); root.append(bar); const stage=R.text('div','', 'frame-grid'); root.append(stage);
  function render(){grid.setAttribute('aria-pressed',String(!timeline));time.setAttribute('aria-pressed',String(timeline));stage.replaceChildren();stage.className=timeline?'timeline':'frame-grid';frames.forEach((item,index)=>{const card=R.text('article','', 'frame-card');card.append(R.scene(item));const copy=R.text('div','', 'frame-copy');copy.append(R.text('h3',`장면 ${index+1} · ${item.title||'키프레임'}`),R.text('p',item.camera||item.description||R.itemText(item,'화면 구성과 학습 포인트')));card.append(copy);stage.append(card);});if(!frames.length)stage.append(R.text('p','아직 스토리보드 프레임이 준비되지 않았습니다.'));}
  render();
})();
