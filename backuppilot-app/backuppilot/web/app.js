'use strict';
const $=id=>document.getElementById(id);
let token=location.hash.slice(1)||sessionStorage.getItem('bp-token')||'';
if(location.hash){sessionStorage.setItem('bp-token',token);history.replaceState(null,'',location.pathname);}
let state={},lastSnapshotJob=0;
function page(id){document.querySelectorAll('.page').forEach(x=>x.hidden=x.id!==id);document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('active',x.dataset.page===id));}
document.querySelectorAll('[data-page]').forEach(x=>x.onclick=()=>page(x.dataset.page));$('new').onclick=()=>page('setup');
async function api(path,data){const options={headers:{'X-Session-Token':token}};if(data!==undefined){options.method='POST';options.headers['Content-Type']='application/json';options.body=JSON.stringify(data);}const r=await fetch('/api/'+path,options);const v=await r.json();if(!r.ok)throw Error(v.error||'Anfrage fehlgeschlagen');return v;}
function values(){return Object.fromEntries(['source','repo','password','snapshot','target','name','interval'].map(k=>[k,$(k).value]));}
async function perform(path,data){try{await api(path,data);$('notice').textContent='Aktion angenommen.';await refresh();}catch(e){$('notice').textContent=e.message;}}
document.querySelectorAll('[data-job]').forEach(x=>x.onclick=()=>{const action=x.dataset.job;if(['init','restore'].includes(action)&&!confirm(action==='init'?'Neues verschlüsseltes Repository erstellen?':'In den separaten leeren Zielordner wiederherstellen?'))return;perform('job',{...values(),action});page('overview');});
$('save').onclick=()=>{const {name,source,repo,interval}=values();perform('profile',{name,source,repo,interval});};$('load').onclick=()=>{const n=$('profiles').value;const p=state.profiles?.[n];if(p){for(const k of ['source','repo','interval'])$(k).value=p[k];$('name').value=n;}};
$('scheduleStart').onclick=()=>perform('schedule',values());$('scheduleStop').onclick=()=>perform('stop',{});
function options(el,items){const old=el.value;el.replaceChildren();for(const [v,t] of items){const o=document.createElement('option');o.value=v;o.textContent=t;el.append(o);}if(items.some(x=>x[0]===old))el.value=old;}
function renderOutput(job){
  const guidance = $('lock-guidance');
  const lock = job.status === 'error' && job.error_code === 'restic_lock';
  const notice = lock && typeof job.output === 'string' ? job.output : '';
  if (guidance.textContent !== notice) guidance.textContent = notice;
  guidance.hidden = !notice;
  $('output').textContent = notice || job.output === undefined ? '' :
    typeof job.output === 'string' ? job.output : JSON.stringify(job.output, null, 2);
}
async function refresh(){try{state=await api('status');const j=state.job;$('engine').textContent=state.system.restic?'Bereit':'Fehlt';$('schedule').textContent=state.scheduled?'Aktiv':'Inaktiv';const last=state.history.find(x=>x.action==='backup'&&x.status==='success');$('last').textContent=last?new Date(last.finished*1000).toLocaleString('de-DE'):'Noch keines';$('job').textContent=j.status==='idle'?'Bereit':`${j.action} · ${{running:'Läuft',success:'Erfolgreich',error:'Fehler'}[j.status]}`;$('progress').hidden=j.status!=='running';const p=j.progress||{};if(typeof p.percent_done==='number')$('progress').value=Math.max(0,Math.min(100,p.percent_done*100));else $('progress').removeAttribute('value');$('metrics').textContent=typeof p.percent_done==='number'?`${Math.round(p.percent_done*100)} % · ${p.files_done??'–'}/${p.total_files??'–'} Dateien · ${Math.round((p.bytes_done||0)/1048576)} MiB`:'Live-Status und Laufzeit';$('nextRun').textContent=state.scheduled&&state.next_run?'Nächster Lauf: '+new Date(state.next_run*1000).toLocaleString('de-DE'):'Nur solange der Server läuft';$('elapsed').textContent=j.started?Math.max(0,Math.floor(( (j.finished||Date.now()/1000)-j.started)))+' s':'';renderOutput(j);$('systemInfo').textContent=JSON.stringify(state.system,null,2);options($('profiles'),[['','Profil wählen'],...Object.keys(state.profiles).map(n=>[n,n])]);if(j.action==='snapshots'&&j.status==='success'&&lastSnapshotJob!==j.finished){lastSnapshotJob=j.finished;options($('snapshot'),j.output.map(s=>[s.id,s.time+' · '+s.id.slice(0,8)]));page('snapshots');}const list=$('historyList');list.replaceChildren();for(const h of state.history){const row=document.createElement('div');row.className='historyrow';row.textContent=new Date(h.started*1000).toLocaleString('de-DE')+' · '+h.action+' · '+h.status;list.append(row);}if(!state.history.length)list.textContent='Noch keine Vorgänge.';}catch(e){$('notice').textContent=e.message;}}
document.querySelectorAll('[data-folder]').forEach(b=>b.onclick=async()=>{b.disabled=true;try{const r=await api('folder',{});if(r.path)$(b.dataset.folder).value=r.path;}catch(e){$('notice').textContent=e.message;}finally{b.disabled=false;}});
refresh();setInterval(refresh,1000);
