const $=s=>document.querySelector(s), main=$('main'),dialog=$('dialog')
const modes={rift:'一般／積分',standard:'標準 ARAM',augment:'符文大亂鬥'}, lanes={baron:'巴龍路',jungle:'打野',mid:'中路',duo:'雙人路',support:'輔助'}
const symbols=['M3 10 12 3 21 10V21H15V14H9V21H3Z','M4 4H10V10H4ZM14 4H20V10H14ZM4 14H10V20H4ZM14 14H20V20H14Z','M12 21V6Q8 3 2 4V18Q9 17 12 21Q15 17 22 18V4Q16 3 12 6','M5 3H19V21L12 16 5 21Z','M17 17 22 22M19 11A8 8 0 1 1 3 11A8 8 0 1 1 19 11']
const svg=i=>`<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-width="1.7" aria-hidden="true"><path d="${symbols[i]}"/></svg>`
let list=[],book={},mode='rift',lane='',page=0,tab=0,hero=null,role='',seq=0,query='',sort=false,filter='裝備',stars=[]
try{stars=JSON.parse(localStorage.wrStars||'[]')}catch{}
const get=async path=>{let r=await fetch(path+'.json');if(!r.ok)throw Error(path);return r.json()}
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const fmt=s=>Array.isArray(s)?s.map(fmt).join('、'):s&&typeof s==='object'?Object.values(s).map(fmt).join(' '):esc(s)
const pic=src=>src?`<img src="${src}" loading="lazy" alt="">`:''
const button=(key,id,label,on=false,cl='')=>`<button data-${key}="${id}" class="${cl} ${on?'on':''}" aria-pressed="${on}">${label}</button>`
const map=(o,f)=>Object.entries(o||{}).map(([k,v])=>f(k,v)).join('')
const bar=()=>'<div class="modes row">'+map(modes,(k,v)=>button('mode',k,v,k===mode))+'</div>'
const search=()=>'<label class="search">'+svg(4)+'<input type="search" aria-label="搜尋" placeholder="搜尋英雄、裝備、符文、技能、增幅"></label>'
const nav=()=>{$('nav').innerHTML=['首頁','英雄','資料庫','收藏','搜尋'].map((v,i)=>button('page',i,svg(i)+v,i===page)).join('')}
const group=(t,s)=>s?`<h3>${t}</h3>${s}`:''
const norm=s=>s.toLowerCase().replace(/[\s'.・’\-]/g,'')
const tier=h=>mode==='standard'?h.aram:mode==='rift'&&lane?h.roles[lane]:''
const ref=(id,v)=>button('ref',id,pic(v.icon)+esc(v.name)+'<small>'+v.group+'</small>',false,'result')
function grid(){
 let q=norm(query),showAll=q&&page!==2&&page!==3
 let rows=page===2?[]:list.filter(h=>(page!==3||stars.includes(h.id))&&(showAll||mode!=='rift'||!lane||h.roles[lane])&&norm(h.name+h.en+h.id).includes(q))
 if(sort&& !showAll)rows.sort((a,b)=>['S+','S','A','B','C','D'].indexOf(tier(a))-['S+','S','A','B','C','D'].indexOf(tier(b)))
 let refs=showAll||page===2?map(book,(k,v)=>(showAll||v.group===filter)&&norm(v.name).includes(q)?ref(k,v):''):''
 let canSort=!q&&(mode==='standard'||mode==='rift'&&lane)
 $('#results').innerHTML=(rows.length?`<div class="title"><h2>${q?'搜尋結果':page===3?'我的收藏':mode==='rift'&&lane?lanes[lane]:'全部英雄'}<small>${rows.length} 位</small></h2>${canSort?button('sort','',sort?'依評級 ↓':'依評級排序'):'<small>7.3h 快照</small>'}</div><div class="grid">`+rows.map(h=>button('hero',h.id,pic(h.pic)+(tier(h)&&!showAll?'<em>'+tier(h)+'</em>':'')+h.name,false,'card')).join('')+'</div>':'')+refs+(!rows.length&&!refs?'<p class="note">'+(page===3&&!stars.length?'還沒有收藏。打開英雄攻略，點選「收藏」即可加入。':'找不到符合條件的資料，請換個關鍵字。')+'</p>':'')
}
function home(focus=false){
 if(location.hash==='#guide')history.replaceState(null,'',location.pathname)
 seq++;hero=null;nav()
 main.innerHTML=(page===0?'<section class="banner"><small>WILD RIFT　／　台灣繁中</small><h1>激鬥峽谷攻略</h1><p>144 位英雄　·　7.3h 資料快照</p></section>':'<h2>'+['','英雄攻略','資料庫','我的收藏','全站搜尋'][page]+'</h2>')+search()+(page===2?['裝備','符文','召喚師技能','增幅裝置','模式專用'].filter(g=>Object.values(book).some(v=>v.group===g)).map(g=>button('filter',g,g,g===filter,'chip')).join(''):bar()+(mode==='rift'?'<div class="row roles">'+button('lane','',svg(1)+'全部',!lane)+map(lanes,(k,v)=>button('lane',k,pic('assets/images/roles/'+k+'.png')+v,lane===k))+'</div>':''))+'<div id="results"></div><p class="note">測試版僅供介面預覽。攻略沿用 7.3h，尚未完成 8.0 校正。</p>'
 $('input').value=query;$('input').oninput=e=>{query=e.target.value;grid()};grid();if(focus)$('input').focus()
}
const gear=arr=>arr?.length?'<div class="gear">'+arr.map(id=>button('ref',id,pic(book[id]?.icon)+esc(book[id]?.name||id))).join('')+'</div>':''
const build=d=>group('起手裝備',gear(d.starterItems))+group('成裝順序',gear(d.items))+group('鞋子與附魔',gear(d.boots))+fmt(d.buildOrderNote)
const fold=(title,body)=>`<details><summary>${esc(title)}</summary>${body}</details>`
const sections=d=>map(d,(k,v)=>group(esc(k),fmt(v)))
const skills=s=>fmt(s).replace(/[QWER]/g,c=>({Q:'1',W:'2',E:'3',R:'大絕'})[c])
function guide(d){
 let aug=mode==='augment',std=mode==='standard'
 let content={'總覽':fmt(d.summary)+'<p>'+fmt(d.pilotNote)+'</p>',
 '出裝':aug?d.plans.map((p,i)=>(i?fold(p.title,fmt(p.trigger)+'<p>'+fmt(p.description)+'</p>'+build(p)):group(esc(p.title),fmt(p.trigger)+'<p>'+fmt(p.description)+'</p>'+build(p)))).join(''):build(d)}
 if(aug)content['增幅']=(d.categories||[]).map(c=>fold(c.tag+' · '+c.level,fmt(c.note))).join('')+(d.ratings||[]).map(v=>fold((v.tier||'')+'　'+(book[v.id]?.name||v.id),fmt(v.reason))).join('')
 else content['替換']=(d.situations||[]).map(s=>fold(s.label||s.name,fmt(s.trigger||s.condition)+fmt(s.reason)+(s.changes||[]).map(c=>group(esc(c.title),fmt(c.condition)+'<p>'+fmt(c.reason)+'</p>')).join('')+'<p>'+fmt(s.keepText)+'</p>'+fmt(s.warning))).join('')
 content['符文']=group('推薦符文',gear(d.runes))+group('召喚師技能',gear(d.spells))+(aug?'<p>此模式的基礎符文與召喚師技能沿用 7.3h 標準 ARAM 配置。</p>':'')
 content['配點']=aug?d.sharedWithStandard.map(s=>group(s.title,fmt(s.value)+'<p>'+fmt(s.note)+'</p>')).join(''):group('升級優先順序',skills(d.skillOrder))+fmt(d.skillNote)+(d.skillSequence?group('各等級配點','<div class="seq">'+d.skillSequence.map((s,i)=>'<b><small>'+(i+1)+'</small>'+skills(s)+'</b>').join('')+'</div>'):'')
 if(!aug&&!std){
 content['連招']=(d.combos||[]).map(c=>group(esc(c.name),(c.steps||[]).map(s=>fmt(s.label||s.key||s)).join(' → ')+'<p>'+fmt(c.note)+'</p>')).join('')
 content['對線']=group('適合對付',fmt(d.matchups?.good))+group('須注意提防',fmt(d.matchups?.bad))
 }
 content['打法']=sections(d.playstyle)
 let labels=Object.keys(content);if(tab>=labels.length)tab=0
 $('#tabs').innerHTML='<div class="tabs">'+labels.map((s,i)=>button('tab',i,s,tab===i)).join('')+'</div><article>'+(content[labels[tab]]||'7.3h 原始攻略尚無此項資料，待補。')+'</article>'+(mode==='rift'?fold('8.0 位置任務','待官方資訊確認後補上。'):'')
}
let data
async function detail(){
 const ticket=++seq,h=hero
 if(!h.roles[role])role=Object.keys(h.roles)[0]
 main.innerHTML='<div class="title">'+button('back','','‹ 返回列表')+button('star','',stars.includes(h.id)?'已收藏':'＋ 收藏')+'</div>'+bar()+'<div class="identity">'+pic(h.pic)+'<div><small>'+esc(h.en)+'　／　7.3h</small><h1>'+h.name+'</h1>'+(mode==='rift'?map(h.roles,(k,v)=>button('role',k,lanes[k]+' · '+v,k===role,'chip')):modes[mode]+(mode==='standard'?' · '+h.aram:''))+'</div></div><div id="tabs">載入中…</div>'
 try{const res=await get(mode+'/'+h.id+(mode==='rift'?'-'+role:''));if(ticket!==seq)return;data=res;guide(res)}catch(e){if(ticket===seq)$('#tabs').innerHTML='攻略載入失敗，請重新選擇模式。';console.error(e)}
}
let offset=0
document.addEventListener('click',e=>{
 let b=e.target.closest('button');if(!b||!list.length)return
 let a=b.dataset
 if('close'in a)return dialog.close()
 if('ref'in a){let v=book[a.ref];if(!v)return;$('#info').innerHTML=pic(v.icon)+'<h2>'+esc(v.name)+'</h2><small>'+v.group+'</small><p>'+fmt(v.description||v.effect||v.stats)+'</p>'+(v.passives||[]).map(p=>group(esc(p.name),fmt(p.description))).join('');dialog.showModal();return}
 if('page'in a||'home'in a){page=+(a.page||0);query='';lane='';sort=false;window.scrollTo(0,0);home(page===4);return}
 if('hero'in a){offset=scrollY;hero=list.find(h=>h.id===a.hero);role=lane;tab=0;window.scrollTo(0,0);history.pushState({hero:hero.id},'','#guide');detail();return}
 if('back'in a){history.back();return}
 if('star'in a){stars=stars.includes(hero.id)?stars.filter(id=>id!==hero.id):[...stars,hero.id];try{localStorage.wrStars=JSON.stringify(stars)}catch{}b.textContent=stars.includes(hero.id)?'已收藏':'＋ 收藏';return}
 if('tab'in a){tab=+a.tab;guide(data);return}
 if('role'in a){role=a.role;detail();return}
 if('mode'in a){mode=a.mode;tab=0;if(hero){detail();return}}
 if('lane'in a){lane=a.lane;query=''}
 if('filter'in a)filter=a.filter
 if('sort'in a){sort=!sort;grid();return}
 home()
})
window.onpopstate=()=>{home();scrollTo(0,offset)}
Promise.all([get('catalog'),get('book')]).then(([l,b])=>{list=l;book=b;home()}).catch(()=>main.textContent='資料載入失敗，請重新整理。')
