(() => {
  const R=window.FinalSiteRuntime, root=R.$('viewer'), groups=R.data.packages||R.data.groups||[]; let active=0;
  root.replaceChildren(); const tabs=R.text('div','', 'package-tabs'); tabs.setAttribute('role','tablist'); const content=R.text('div','', 'package-content'); root.append(tabs,content);
  function render(){tabs.replaceChildren();content.replaceChildren();groups.forEach((group,index)=>{const tab=R.button(group.label||group.title||`자료 ${index+1}`,()=>{active=index;render();},'package-tab');tab.id=`package-tab-${index+1}`;tab.setAttribute('role','tab');tab.setAttribute('aria-selected',String(index===active));tab.setAttribute('aria-controls','package-content');tabs.append(tab);});const group=groups[active];if(!group){content.append(R.text('p','아직 패키지 자료가 준비되지 않았습니다.'));return;}content.id='package-content';(group.files||group.downloads||[]).forEach(file=>{const row=R.text('div','', 'package-row');const copy=R.text('span','');copy.append(R.text('strong',file.label||file.name||'파일'),R.text('small',file.description||file.language||''));row.append(copy,file.path?R.link('다운로드',file.path):R.text('span','준비 중','site-note'));content.append(row);});}
  render();
})();
