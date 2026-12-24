'use strict';
/* WRGuide independent preview only. Shares A1's existing verified session, never stores another credential. */
const CONFIG = __RC19_AUTH_CONFIG__;
const ORIGIN='https://wild-rift-guide-git-v8-development-zk98.vercel.app';
const SESSION='wr12.session';
const FIELDS='id,display_name,riot_id,server,rank,primary_role,secondary_role,wanted_roles,mode,online_time,voice,contact,note,status,created_at,updated_at,expires_at';
const UUID=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const dict={
 server:{tw:'台港澳',sea:'東南亞',jp:'日本',kr:'韓國',other:'其他'},
 rank:{unranked:'未定級',iron:'鐵牌',bronze:'銅牌',silver:'銀牌',gold:'金牌',platinum:'白金',emerald:'翡翠',diamond:'鑽石',master:'大師',grandmaster:'宗師',challenger:'菁英'},
 role:{baron:'巴龍路',jungle:'打野',mid:'中路',duo:'飛龍路',support:'輔助',fill:'補位／不限'},
 mode:{duoRank:'積分雙排',rankTeam:'積分組隊',normal:'一般對戰',aram:'ARAM',newbie:'新手交流'},
 time:{morning:'早上',afternoon:'下午',evening:'晚上',late:'深夜',weekend:'週末為主',flexible:'時間彈性'},
 voice:{either:'都可以',yes:'可以語音',no:'不開語音'},
 reason:{abuse:'辱罵或騷擾',spam:'廣告或洗版',scam:'詐騙或可疑連結',personal:'公開敏感個資',other:'其他不當內容'}
};
const allowed=(k,v)=>Object.hasOwn(dict[k],v);
function payload(v){
 const name=(v.name||'').trim(),riot=(v.riot||'').trim(),note=(v.note||'').trim(),contact=(v.contact||'').trim();
 if(!name||name.length>20||riot.length<3||riot.length>36||riot.indexOf('#')<1||!note||note.length>120||contact.length>40||!v.agree)throw Error('請填妥暱稱、Riot ID、自我介紹並同意公開。');
 for(const k of ['server','rank','mode','time','voice'])if(!allowed(k,v[k]))throw Error('請選擇有效欄位。');
 if(!allowed('role',v.role)||v.secondary&&(!allowed('role',v.secondary)||v.secondary===v.role))throw Error('請選擇不同主／副路。');
 const wanted=[...new Set(v.wanted||[])];if(!wanted.length||wanted.length>6||wanted.some(x=>!allowed('role',x)))throw Error('請至少選擇一個想找的位置。');
 return {display_name:name,riot_id:riot,server:v.server,rank:v.rank,primary_role:v.role,secondary_role:v.secondary||null,wanted_roles:wanted,mode:v.mode,online_time:v.time,voice:v.voice,contact:contact||null,note};
}
function mapRow(r){return {id:r.id,name:r.display_name,riot:r.riot_id,server:r.server,rank:r.rank,role:r.primary_role,secondary:r.secondary_role||'',wanted:r.wanted_roles||[],mode:r.mode,time:r.online_time,voice:r.voice,contact:r.contact||'',note:r.note,status:r.status,expires:r.expires_at};}
function createApi({origin,config,storage,fetcher,locks,now=()=>Date.now()}){
 const enabled=origin===ORIGIN&&config?.url==='https://zpxdapfahllixloccwtd.supabase.co'&&config?.key?.startsWith('sb_publishable_');
 function read(){try{return JSON.parse(storage.getItem(SESSION))}catch{return null}}
 async function raw(path,method='GET',token,body,prefer){
  if(!enabled)throw Error('本功能只在指定 8.0 測試網址啟用。');
  const headers={apikey:config.key,'Content-Type':'application/json'};
  if(token)headers.Authorization='Bearer '+token;if(prefer)headers.Prefer=prefer;
  const res=await fetcher(config.url+path,{method,headers,signal:AbortSignal.timeout(15000),cache:'no-store',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',body:body===undefined?undefined:JSON.stringify(body)});
  if(!res.ok){const e=await res.json().catch(()=>({}));const err=new Error(e.code==='23505'?'已有一筆徵友，或已檢舉過。請重新整理。':res.status===401||res.status===403?'權限或登入狀態已變更，請回會員中心重新確認。':'測試資料庫操作未完成，請稍後重試。');err.status=res.status;throw err;}
  if(res.status===204||prefer==='return=minimal')return null;
  const text=await res.text();return text?JSON.parse(text):null;
 }
 async function session(){
  if(!enabled)return null;
  const first=read();if(!first||!UUID.test(first.uid)||!first.token||!first.refresh||!Number.isFinite(first.until))return null;
  const job=async()=>{
   let s=read();if(!s||s.uid!==first.uid||!s.token||!s.refresh||!Number.isFinite(s.until))throw Error('登入狀態已變更。');
   if(s.until<now()+60000){
    if(!locks)throw Error('登入即將過期，請返回會員中心重新同步。');
    const next=await raw('/auth/v1/token?grant_type=refresh_token','POST',undefined,{refresh_token:s.refresh});
    if(read()?.refresh!==s.refresh||next?.user?.id!==s.uid||!next?.access_token||!next.refresh_token||!(next.expires_in>0))throw Error('登入已過期，請重新登入。');
    s={uid:s.uid,token:next.access_token,refresh:next.refresh_token,until:now()+next.expires_in*1000};storage.setItem(SESSION,JSON.stringify(s));
   }
   const me=await raw('/auth/v1/user','GET',s.token);
   if(!me||me.id!==s.uid||me.is_anonymous===true||read()?.uid!==s.uid)throw Error('無法確認會員身分，請重新登入。');
   return s;
  };
  return locks?locks.request('wr12.refresh',job):job();
 }
 async function authed(expectedUid,fn){const s=await session();if(!s||s.uid!==expectedUid||read()?.uid!==s.uid)throw Error('請回會員中心確認登入。');return fn(s.token);}
 const rest=(path,method,token,body,prefer)=>raw('/rest/v1/'+path,method,token,body,prefer);
 async function feed(){const rows=await rest('player_posts?select='+FIELDS+'&status=eq.active&expires_at=gt.'+encodeURIComponent(new Date(now()).toISOString())+'&order=updated_at.desc&limit=100','GET');return (rows||[]).map(mapRow);}
 async function mine(uid){return authed(uid,async t=>{const id=await rest('rpc/wrg_player_my_post_id','POST',t,{});if(id===null)return null;if(!UUID.test(id))throw Error('徵友識別資料有誤。');const rows=await rest('player_posts?select='+FIELDS+'&id=eq.'+id,'GET',t);return rows?.[0]?mapRow(rows[0]):null;});}
 async function reports(uid){return authed(uid,async t=>new Set((await rest('player_reports?select=post_id&limit=1000','GET',t)||[]).map(r=>r.post_id)));}
 async function save(uid,id,v){const body=payload(v);return authed(uid,async t=>{if(id&&!UUID.test(id))throw Error('徵友識別資料有誤。');const rows=await rest('player_posts?select='+FIELDS+(id?'&id=eq.'+id:''),id?'PATCH':'POST',t,body,'return=representation');if(!Array.isArray(rows)||rows.length!==1)throw Error('徵友不存在或無法修改。');return mapRow(rows[0]);});}
 async function remove(uid,id){if(!UUID.test(id))throw Error('徵友識別資料有誤。');return authed(uid,async t=>{const rows=await rest('player_posts?select=id&id=eq.'+id,'DELETE',t,undefined,'return=representation');if(!Array.isArray(rows)||rows.length!==1)throw Error('徵友不存在或無法刪除。');});}
 async function report(uid,id,reason,detail){if(!UUID.test(id)||!allowed('reason',reason)||detail.length>120)throw Error('請填寫有效檢舉原因。');return authed(uid,t=>rest('player_reports','POST',t,{post_id:id,reason,detail:detail.trim()||null},'return=minimal'));}
 return {enabled,session,feed,mine,reports,save,remove,report};
}

if(typeof module!=='undefined')module.exports={createApi,payload,mapRow,dict,ORIGIN};
if(typeof document!=='undefined'){
 const api=createApi({origin:location.origin,config:CONFIG,storage:localStorage,fetcher:fetch.bind(window),locks:navigator.locks});
 const $=s=>document.querySelector(s),form=$('#playerForm'),filters=$('#playerFilters'),reportForm=$('#reportForm');
 const label=(k,v)=>dict[k][v]||'未指定';let uid=null,mine=null,posts=[],reported=new Set(),busy=false;
 const status=(message,error=false)=>{$('#playerStatus').textContent=message;$('#playerStatus').classList.toggle('error',error);};
 for(const s of document.querySelectorAll('select[data-options]'))for(const [v,t] of Object.entries(dict[s.dataset.options]))s.add(new Option(t,v));
 for(const [v,t] of Object.entries(dict.role)){const l=document.createElement('label'),c=document.createElement('input');c.type='checkbox';c.name='wanted';c.value=v;l.append(c,document.createTextNode(t));$('#wantedRoles').append(l);}
 function element(tag,txt,klass){const e=document.createElement(tag);if(txt)e.textContent=txt;if(klass)e.className=klass;return e;}
 function fill(){
  form.reset();const editable=!!uid&&mine?.status!=='hidden';form.hidden=!editable;$('#editHeading').hidden=!uid;$('#deletePost').hidden=!mine||!editable;
  if(editable&&mine){for(const [k,v] of Object.entries(mine))if(k!=='wanted'&&form.elements.namedItem(k))form.elements.namedItem(k).value=v;for(const c of form.querySelectorAll('[name=wanted]'))c.checked=mine.wanted.includes(c.value);form.elements.agree.checked=true;}
 }
 function render(){
  const f=Object.fromEntries(new FormData(filters));const list=posts.filter(p=>p.status==='active'&&Date.parse(p.expires)>Date.now()).filter(p=>['server','rank','role','mode','time'].every(k=>!f[k]||p[k]===f[k])&&(!f.wanted||p.wanted.includes(f.wanted))&&(!f.q||[p.name,p.riot,p.note].join(' ').toLocaleLowerCase().includes(f.q.toLocaleLowerCase())));
  const container=$('#playerList');container.replaceChildren();$('#playerCount').textContent=list.length+' 筆徵友';
  if(!list.length)container.append(element('p','目前沒有符合條件的有效徵友。'));
  for(const p of list){
   const a=element('article',null,'playerCard');a.append(element('h3',p.name),element('p',p.riot,'playerRiot'),element('p',[label('server',p.server),label('rank',p.rank),label('role',p.role),p.secondary?label('role',p.secondary):''].filter(Boolean).join(' · ')),element('p','尋找：'+p.wanted.map(x=>label('role',x)).join('、')),element('p',[label('mode',p.mode),label('time',p.time),label('voice',p.voice)].join(' · ')),element('p',p.note));
   if(p.contact)a.append(element('p','聯絡備註：'+p.contact));
   if(mine?.id===p.id)a.append(element('small','你的徵友'));else if(uid){const b=element('button',reported.has(p.id)?'已檢舉':'檢舉');b.type='button';b.disabled=busy||reported.has(p.id);b.addEventListener('click',()=>{reportForm.reset();reportForm.elements.postId.value=p.id;reportForm.hidden=false;reportForm.elements.reason.focus();});a.append(b);}
   container.append(a);
  }
 }
 function disable(v){for(const b of document.querySelectorAll('#playerForm button,#reportForm button,#playerRefresh'))b.disabled=v;busy=v;}
 async function load(message=''){
  if(busy)return;disable(true);uid=null;mine=null;reported=new Set();form.hidden=true;reportForm.hidden=true;
  $('#playerAccount').textContent='正在確認登入狀態…';status('載入徵友中…');posts=[];
  try{if(!api.enabled){$('#playerAccount').textContent='僅指定測試網址可使用。';status('目前未連線。',true);return;}
   try{const session=await api.session();uid=session?.uid||null;}catch(e){status(e.message,true);}
   posts=await api.feed();
   if(uid){try{[mine,reported]=await Promise.all([api.mine(uid),api.reports(uid)]);}catch(e){uid=null;mine=null;reported=new Set();throw e;}}
   $('#playerAccount').textContent=uid?(mine?.status==='hidden'?'會員已驗證；徵友已隱藏，請聯絡站方。':'會員已驗證｜可發布或管理自己的徵友。'):'訪客｜可瀏覽徵友；登入會員後可發布及檢舉。';
   status(message||'');fill();
  }catch(e){$('#playerAccount').textContent='目前無法完成資料驗證。';status(e.message,true);fill();}
  finally{disable(false);render();}
 }
 async function mutate(fn,message){if(busy)return;disable(true);try{await fn();disable(false);await load(message);}catch(e){status(e.message,true);}finally{disable(false);render();}}
 $('#playerRefresh').addEventListener('click',()=>load());
 filters.addEventListener('input',render);filters.addEventListener('reset',()=>queueMicrotask(render));
 form.addEventListener('submit',e=>{e.preventDefault();const d=new FormData(form),v=Object.fromEntries(d);v.wanted=d.getAll('wanted');v.agree=d.has('agree');mutate(()=>api.save(uid,mine?.id,v),'徵友已儲存（14 天內有效）。');});
 $('#deletePost').addEventListener('click',()=>{if(mine&&confirm('刪除這筆徵友？'))mutate(()=>api.remove(uid,mine.id),'徵友已刪除。');});
 reportForm.addEventListener('submit',e=>{e.preventDefault();const {postId,reason,detail}=Object.fromEntries(new FormData(reportForm));mutate(()=>api.report(uid,postId,reason,detail),'檢舉已送出。');});
 $('#cancelReport').addEventListener('click',()=>reportForm.hidden=true);
 window.addEventListener('storage',e=>{if(e.key===SESSION||e.key===null){let stored;try{stored=JSON.parse(localStorage.getItem(SESSION))}catch{}if((stored?.uid||null)!==uid)location.reload();}});
 window.addEventListener('pageshow',e=>{if(e.persisted)location.reload();});
 load();
}
