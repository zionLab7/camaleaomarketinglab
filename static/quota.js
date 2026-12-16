(() => {
  const root = document.getElementById('codexQuota');
  if (!root) return;
  const note = root.querySelector('small'), check = root.querySelector('[data-check]');
  const resume = root.querySelector('[data-resume]');
  const format = t => t ? new Date(t*1000).toLocaleString('pt-BR',{
    day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit',timeZoneName:'short'
  }) : 'sem previsão';
  let busy=false, timer;
  async function update(action='') {
    if (busy || !state.csrf || document.hidden || (!action && !root.getClientRects().length)) return;
    clearTimeout(timer);
    busy=true;
    let again=false;
    try {
      const q=await api('/api/codex/quota'+action,action ? {method:'POST',body:'{}'} : {});
      for (const meter of root.querySelectorAll('[data-window]')) {
        const value=q.windows[meter.dataset.window], bar=meter.querySelector('progress');
        meter.querySelector('b').textContent=value ? value.used+'%' : '—';
        bar.hidden=!value;
        bar.value=value?.used||0;
        meter.dataset.level=bar.value>=100?'full':bar.value>=80?'high':'normal';
        meter.querySelector('span').textContent=value?.reset ?
          (value.reset*1000>Date.now() ? 'Renova em '+format(value.reset) : 'Aguardando nova leitura') :
          (value?'Renovação sem previsão':'Sem leitura disponível');
      }
      if (q.enabled===false) {
        note.textContent='Ative o Codex no executor editorial em Conexões.';
        check.disabled=resume.disabled=true;
        return;
      }
      const msg=q.requested ? 'Consulta solicitada ao executor' :
        !q.checked ? 'Aguardando conexão do Codex' :
        q.stale ? 'Leitura desatualizada' :
        q.blocked ? 'Em pausa até a cota voltar' :
        q.resumed && Date.now()/1000-q.resumed<600 ? (q.amount ? 'Retomada solicitada para '+q.amount : 'Nenhuma pendência de cota') :
        'Retomada automática ativa';
      note.textContent=[msg,q.waiting ? q.waiting+' pendente(s)' : '',q.checked?'Leitura de '+format(q.checked):''].filter(Boolean).join(' · ');
      check.disabled=Boolean(q.requested);
      resume.disabled=Boolean(q.resume);
      resume.textContent=q.resume?'Retomada programada':q.blocked?'Retomar quando voltar':'Retomar pendências';
      again=Boolean(q.requested);
    } catch(e) {
      note.textContent='Não foi possível atualizar a leitura. '+e.message;
      check.disabled=false;
    } finally {
      busy=false;
      timer=setTimeout(()=>update(),again?6000:45000);
    }
  }
  check.onclick=()=>update('/refresh');
  resume.onclick=()=>update('/resume');
  new IntersectionObserver(entries=>{ if(entries.some(e=>e.isIntersecting))update(); }).observe(root);
  document.addEventListener('visibilitychange',()=>update());
  window.addEventListener('focus',()=>update());
  window.addEventListener('codex-dashboard',()=>update());
})();
