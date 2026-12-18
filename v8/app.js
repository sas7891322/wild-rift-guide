const $=s=>document.querySelector(s), main=$('main'),dialog=$('dialog')
const modes={rift:'一般／積分',standard:'標準 ARAM',augment:'符文大亂鬥'}, lanes={baron:'巴龍路',jungle:'打野',mid:'中路',duo:'飛龍路',support:'輔助'}
const symbols=['M3 10 12 3 21 10V21H15V14H9V21H3Z','M4 4H10V10H4ZM14 4H20V10H14ZM4 14H10V20H4ZM14 14H20V20H14Z','M12 21V6Q8 3 2 4V18Q9 17 12 21Q15 17 22 18V4Q16 3 12 6','M5 3H19V21L12 16 5 21Z','M17 17 22 22M19 11A8 8 0 1 1 3 11A8 8 0 1 1 19 11']
const svg=i=>`<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-width="1.7" aria-hidden="true"><path d="${symbols[i]}"/></svg>`
let list=[],book={},mode='rift',lane='',page=0,tab=0,hero=null,role='',seq=0,query='',sort=false,filter='裝備',stars=[]
let recent=[],tracking=false,temporary=false
let cloud12
function readLocal(){
 if(cloud12?.on())return
 try{
  const saved=JSON.parse(localStorage.wrStars||'[]')
  stars=Array.isArray(saved)?[...new Set(saved.filter(id=>typeof id==='string'))]:[]
  tracking=localStorage.wrHistoryEnabled==='yes'
  const rows=JSON.parse(localStorage.wrHistory||'[]')
  recent=Array.isArray(rows)?rows.filter(x=>x&&typeof x.id==='string'&&['rift','standard','augment'].includes(x.mode)).slice(0,12):[]
 }catch{temporary=true}
}
readLocal()
function persist(key,value){
 try{localStorage.setItem(key,value)}catch{temporary=true}
}
function sharePath(h,m,r){
 const dir=m==='rift'?'heroes':m==='standard'?'aram':'augment'
 return '/share/'+dir+'/'+encodeURIComponent(m==='rift'?h.legacy[r]:h.id)+'.html'
}
function recordGuide(){
 if(!tracking||!hero)return
 const entry={id:hero.id,mode,role:mode==='rift'?role:''}
 recent=[entry,...recent.filter(x=>x.id!==entry.id||x.mode!==mode||x.role!==entry.role)].slice(0,12)
 if(cloud12.on())cloud12.run('view',[[entry.id,entry.mode,entry.role].join(':')]);else persist('wrHistory',JSON.stringify(recent))
}
let candidateStars=[]
function backupPanel(){
 return '<details class="backup"><summary>收藏備份與匯入</summary><p>備份只含英雄編號，不含帳號或最近瀏覽。換裝置後選取 JSON 檔，確認名單再合併。檔案只在本機讀取。登入後確認合併會同步英雄編號到雲端。</p><div class="backupActions"><button data-exportstars>下載備份</button><button data-importstars>選擇備份檔</button></div><input id="starFile" type="file" hidden accept=".json,application/json"><p role="status" id="backupStatus"></p></details>'
}
function exportStars(){
 const favorites=list.filter(h=>stars.includes(h.id)).map(h=>h.id)
 if(!favorites.length){$('#backupStatus').textContent='尚無可備份的收藏。';return}
 const blob=new Blob([JSON.stringify({format:'WRGuide',version:1,favorites},null,2)],{type:'application/json'})
 const a=document.createElement('a')
 a.download='WRGuide-favorites.json';a.href=URL.createObjectURL(blob)
 document.body.append(a);a.click();a.remove()
 setTimeout(()=>URL.revokeObjectURL(a.href),60000)
 $('#backupStatus').textContent='已準備 '+favorites.length+' 位英雄的備份。請在下載項目中確認檔案。'
}
function favoriteIds(input){
 if(!Array.isArray(input)||input.length>1000)throw Error()
 const keys=new Map()
 for(const h of list)for(const key of [h.id,...Object.values(h.legacy)])keys.set(key,h.id)
 return input.map(x=>{
  const key=typeof x==='string'?x:x?.hero_id
  return typeof key==='string'?keys.get(key.trim()):undefined
 })
}
document.addEventListener('change',async e=>{
 const field=e.target
 if(field.id!=='starFile')return
 const file=field.files[0];field.value=''
 if(!file)return
 const state=$('#backupStatus')
 try{
  if(file.size>131072)throw Error()
  const raw=JSON.parse(await file.text())
  if(!field.isConnected||dialog.open)return
  if(raw?.format!==undefined&&(raw.format!=='WRGuide'||raw.version!==1))throw Error()
  const ids=favoriteIds(Array.isArray(raw)?raw:raw?.favorites)
  const incoming=new Set(ids.filter(Boolean))
  const add=list.filter(h=>incoming.has(h.id)&&!stars.includes(h.id))
  const ignored=ids.length-incoming.size
  const msg='新增 '+add.length+' 位，已收藏 '+(incoming.size-add.length)+' 位，重複或無法辨識 '+ignored+' 筆。'
  state.textContent=msg
  if(!add.length)return
  candidateStars=add.map(h=>h.id)
  $('#info').innerHTML='<h2>確認合併收藏</h2><p>'+msg+'</p><p class="starNames">'+add.map(h=>esc(h.name)).join('、')+'</p><p>現有收藏會保留。</p><div class="backupActions"><button data-close>取消</button><button data-mergestars>合併收藏</button></div>'
  dialog.showModal()
 }catch{state.textContent='無法讀取。請選擇 128 KB 以內的 WRGuide 收藏 JSON 檔。'}
})
dialog.addEventListener('close',()=>{candidateStars=[]})
function mergeStars(){
 if(page!==3||hero||!candidateStars.length)return dialog.close()
 if(cloud12.on()){cloud12.run('add',candidateStars.slice());dialog.close();return}
 if(!temporary)readLocal()
 const n=stars.length
 stars=[...new Set([...stars,...candidateStars])]
 persist('wrStars',JSON.stringify(stars))
 dialog.close();query='';lane='';home()
 $('.backup').open=true
 $('#backupStatus').textContent='新增 '+(stars.length-n)+' 位。'+(cloud12.on()?'收藏與暱稱會同步至帳號。最近瀏覽需在各裝置開啟記錄才會上傳。':temporary?'瀏覽器無法儲存，請下載備份。':'已保存在此瀏覽器。')
}
function recentPanel(){
 let links=''
 for(const x of recent){
  const h=list.find(y=>y.id===x.id)
  if(!h||x.mode==='rift'&&!Object.hasOwn(h.legacy,x.role))continue
  links+='<a class="recentLink" href="'+sharePath(h,x.mode,x.role)+'">'+pic(h.pic)+esc(h.name)+'<small>'+(x.mode==='rift'?lanes[x.role]:modes[x.mode])+'</small>›</a>'
 }
 return '<section class="recentPanel"><div class="title"><h2>最近瀏覽</h2>'+button('tracking','',tracking?'停止記錄':'開啟記錄',tracking)+'</div><p class="note">'+(tracking?(cloud12.on()?'此裝置會同步最近 12 份攻略，停止記錄不會清除舊紀錄。':'只在此瀏覽器保留最近 12 份攻略。'):'目前未記錄新的瀏覽。開啟後可從這裡返回上次看的分路或模式。')+'</p>'+links+(links?button('clearrecent','','清除瀏覽紀錄',false,'chip'):'')+'</section>'
}
window.addEventListener('storage',e=>{
 if(cloud12.on()||temporary||!list.length||e.key&&!['wrStars','wrHistory','wrHistoryEnabled'].includes(e.key))return
 readLocal()
 if(hero){
  const b=$('[data-star]'),on=stars.includes(hero.id)
  if(b){b.textContent=on?'已收藏':'＋ 收藏';b.setAttribute('aria-pressed',String(on))}
 }else if(page===3)home()
})

const get=async path=>{let r=await fetch('/'+path+'.json');if(!r.ok)throw Error(path);return r.json()}
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const fmt=s=>Array.isArray(s)?s.map(fmt).join('、'):s&&typeof s==='object'?Object.values(s).map(fmt).join(' '):esc(s)
const pic=(src,load='lazy')=>src?`<img src="${src.startsWith('data:image/webp;base64,')?src:'/'+src}" loading="${load}" alt="">`:''
const button=(key,id,label,on=false,cl='')=>`<button data-${key}="${id}" class="${cl} ${on?'on':''}" aria-pressed="${on}">${label}</button>`
const map=(o,f)=>Object.entries(o||{}).map(([k,v])=>f(k,v)).join('')
const bar=()=>'<div class="modes row">'+map(modes,(k,v)=>button('mode',k,v,k===mode))+'</div>'
const search=()=>'<label class="search">'+svg(4)+'<input type="search" aria-label="搜尋" placeholder="搜尋英雄、裝備、符文、技能、文章"></label>'
const nav=()=>{$('nav').classList.remove('guideNav');$('nav').innerHTML=['首頁','英雄','資料庫','我的','搜尋'].map((v,i)=>button('page',i,svg(i)+v,i===page)).join('')}
const group=(t,s)=>s?`<h3>${t}</h3>${s}`:''
const norm=s=>s.toLowerCase().replace(/[\s'.・’\-]/g,'')
const tier=h=>mode==='standard'?h.aram:mode==='rift'&&lane?h.roles[lane]:''
const ref=(id,v)=>button('ref',id,pic(v.icon)+esc(v.name)+'<small>'+v.group+'</small>',false,'result')
let tag='',stage='',order='',task='baron',trail=[]
const emblem=path=>'<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="'+path+'"/></svg>'
const cup=emblem('M6 3H18V8A6 6 0 0 1 6 8ZM6 5H2Q2 12 8 12M18 5H22Q22 12 16 12M12 14V20M6 21H18M9 18H15')
const compass=emblem('M12 2L21 12 12 22 3 12ZM12 7L15 12 12 17 9 12ZM1 12H6M18 12H23')
const shortcuts=()=>'<div class="quick">'+button('page',5,cup+'<strong>Tier</strong> 英雄排行')+button('page',6,compass+'<strong>8.0</strong> 玩法專區')+'</div>'
const laneBar=selected=>'<div class="row roles">'+map(lanes,(k,v)=>button('lane',k,pic('assets/images/roles/'+k+'.png')+v,selected===k))+'</div>'
const rankTabs=()=>'<div class="row modes">'+map(modes,(k,v)=>button('mode',k,v,k===mode))+'</div>'
function rankPage(){
 if(mode==='rift'&&!lane)lane='baron'
 main.innerHTML='<div class="title"><h2>英雄 Tier 排行榜</h2><small>7.3h 攻略評級</small></div>'+rankTabs()+(mode==='rift'?laneBar(lane):'')
 if(mode==='augment'){
  main.innerHTML+='<article><h3>符文大亂鬥</h3><p>目前只有增幅裝置的適配評級，沒有獨立的英雄 Tier 榜。選擇英雄後可查看增幅建議。</p>'+button('page',1,'查看英雄',false,'chip')+button('augdb','','查詢增幅',false,'chip')+'</article>';return
 }
 main.innerHTML+=search()+'<div id="results"></div>'
 $('input').placeholder='在此排行搜尋英雄';$('input').value=query
 $('input').oninput=e=>{query=e.target.value;rankRows()};rankRows()
}
function rankRows(){
 let rows=list.filter(h=>tier(h)&&norm(h.name+h.en+h.id).includes(norm(query)))
 let html='<div class="title"><h2>'+(mode==='rift'?lanes[lane]:'標準 ARAM')+'<small>'+rows.length+' 位</small></h2><small>同級不分先後</small></div>'
 for(let t of ['S+','S','A','B','C','D']){
  let set=rows.filter(h=>tier(h)===t)
  if(set.length)html+='<section class="rank"><div class="rankLabel" data-tier="'+t+'"><b>'+t+'</b><small>'+set.length+' 位</small></div><div class="grid">'+set.map(h=>button('hero',h.id,pic(h.pic)+'<span>'+esc(h.name)+'</span>',false,'card')).join('')+'</div></section>'
 }
 $('#results').innerHTML=html+(rows.length?'':'<p>沒有符合的英雄。</p>')+'<p class="note">依本站 7.3h 攻略分級，未使用即時勝率。點選英雄可查看該位置或模式的攻略。</p>'
}
let stories=[]
const questData=Object.fromEntries(Object.keys(lanes).map(k=>[k,{title:lanes[k]+'任務',conditions:null,reward:null,impact:null}]))
function quest(k){
 const q=questData[k]
 if(!q)return ''
 return '<h3>'+q.title+'</h3>'+(q.conditions?sections({'任務條件':q.conditions,'獎勵':q.reward,'對線影響':q.impact}):'<p>任務條件、完成獎勵及對線影響待確認。</p>')
}
const reading='<div class="readerNav"><a href="/articles/">原創攻略</a><a href="/pages/patch.html">官方公告</a><a href="/pages/changelog.html">本站更新</a></div>'
let premium=false
const previewAd=id=>!premium&&new URLSearchParams(location.search).get('ads')==='preview'?'<aside class="adslot" data-placement="'+id+'">廣告版位預覽 · 未載入廣告</aside>':''
function openRoute(){
 let path=location.pathname,p=new URLSearchParams(location.search)
 let databases={'/pages/items.html':'裝備','/pages/runes.html':'符文','/pages/spells.html':'召喚師技能','/aram-augments.html':'增幅裝置'}
 if(databases[path]){
  page=2;filter=databases[path];home()
  const id=p.get('item'),ticket=seq
  if(id)loadBook().then(()=>{if(ticket===seq&&book[id]?.group===filter){trail=[id];info(id)}}).catch(()=>{})
  return
 }
 if(path==='/pages/member.html'){page=3;home();return}
 let aram=path.startsWith('/share/augment/')||path.startsWith('/share/aram/')||path.startsWith('/aram')
 let key=path.startsWith('/share/')?path.split('/').pop().replace(/\.html$/,''):p.get(aram?'id':'hero')
 mode=aram?(path.startsWith('/share/augment/')||p.get('mode')==='aaa'?'augment':'standard'):'rift'
 page=path==='/'||path==='/index.html'?0:1
 lane=Object.hasOwn(lanes,p.get('role'))?p.get('role'):''
 query=p.get('q')||''
 if(key){
  let h=list.find(x=>aram?x.id===key:Object.values(x.legacy).includes(key))||list.find(x=>x.id===key)
  if(h){hero=h;role=Object.keys(h.legacy).find(r=>h.legacy[r]===key)||lane||Object.keys(h.roles)[0];nav();detail();return}
 }
 home()
}
function guideAddress(){
 if(!hero)return
 let path=mode==='rift'?'/pages/heroes.html?hero='+encodeURIComponent(hero.legacy[role]):'/aram-hero.html?id='+encodeURIComponent(hero.id)+(mode==='augment'?'&mode=aaa':'')
 if(new URLSearchParams(location.search).get('ads')==='preview')path+='&ads=preview'
 history.replaceState({...history.state,hero:hero.id,fromList:history.state?.fromList||false},'',path)
 document.title=hero.name+'｜'+(mode==='rift'?lanes[role]:modes[mode])+'攻略｜WRGuide'
}

function newPlay(){
 main.innerHTML='<section class="banner"><small>WRGUIDE　／　8.0</small><h1>玩法專區</h1><p>新版本內容待官方確認</p></section><div class="title"><h2>五路位置任務</h2><small>預留欄位</small></div>'+laneBar(task)+'<article>'+quest(task)+''+button('browse',task,'查看 7.3h '+lanes[task]+'攻略 ›',false,'chip')+'</article><h2>地圖與遊戲機制</h2>'+fold('地圖變動','地形、物件與刷新時間待正式公告確認。')+fold('模式規則','各模式的新增與移除機制待確認。')+'<p class="note">以上為開發中的資訊欄位。現有攻略尚未套用 8.0 玩法。</p>'
}
const tags=v=>v.categories||v.officialTags||(v.category?[v.category]:[])
const price=v=>v.price==null?'':v.price.toLocaleString('zh-TW')+' 金'
function dropdown(key,title,values,active){
 return '<select aria-label="'+title+'" data-select="'+key+'"><option value="">'+title+'</option>'+values.map(v=>'<option '+(v===active?'selected':'')+'>'+esc(v)+'</option>').join('')+'</select>'
}
function dbPage(){
 if(!bookReady){
  const ticket=seq
  main.innerHTML='<p role="status">正在載入資料庫…</p>'
  loadBook().then(()=>{if(ticket===seq)dbPage()}).catch(()=>{if(ticket===seq)main.innerHTML=retryBox()})
  return
 }
 let rows=Object.values(book).filter(v=>v.group===filter),keys=[...new Set(rows.flatMap(tags))]
 let controls=keys.length?dropdown('tag',filter==='增幅裝置'?'全部標籤':'全部類別',keys,tag):''
 if(filter==='裝備')controls+=dropdown('stage','全部階段',[...new Set(rows.map(v=>v.stage))],stage)+dropdown('order','預設排序',['價格低到高','價格高到低'],order)
 main.innerHTML='<div class="title"><h2>資料庫</h2><small>7.3h 資料快照</small></div><div class="dbtabs">'+['裝備','符文','召喚師技能','增幅裝置','模式專用'].map(g=>button('filter',g,g,g===filter,'chip')).join('')+'</div>'+search()+'<div class="choices">'+controls+'</div><div id="results"></div>'
 $('input').placeholder='搜尋'+filter+'名稱或效果';$('input').value=query;$('input').oninput=e=>{query=e.target.value;dbRows()}
 if(filter==='裝備')$('.choices').insertAdjacentHTML('beforebegin','<a class="toolLink" href="/pages/build-check.html">五件成裝檢查 ›</a>')
 main.querySelectorAll('select').forEach(s=>s.onchange=()=>{if(s.dataset.select==='tag')tag=s.value;else if(s.dataset.select==='order')order=s.value;else stage=s.value;dbRows()})
 dbRows()
}
function dbRows(){
 let rows=Object.entries(book).filter(([k,v])=>v.group===filter&&(!tag||tags(v).includes(tag))&&(!stage||v.stage===stage)&&norm([v.name,v.effect,v.description,v.stats,fmt(v.passives),...tags(v)].join(' ')).includes(norm(query)))
 if(order)rows.sort(([,a],[,b])=>a.price==null?+(b.price!=null):b.price==null?-1:(a.price-b.price)*(order==='價格低到高'?1:-1))
 $('#results').innerHTML='<div class="title"><h2>'+filter+'<small>'+rows.length+' 筆</small></h2>'+button('reset','','清除篩選')+'</div>'+rows.map(([k,v])=>button('ref',k,(pic(v.icon)||svg(1))+'<span>'+esc(v.name)+'<small>'+esc(v.stage||tags(v).join(' · '))+'</small></span><b>'+esc(price(v)||(v.cooldown?v.cooldown+' 秒':'›'))+'</b>',false,'result dbrow')).join('')+(rows.length?'':'<p>沒有符合的資料，請調整篩選條件。</p>')
}
function info(id){
 let v=book[id];if(!v)return
 $('#info').innerHTML=(trail.length>1?button('prev','','‹ 上一筆'):'')+pic(v.icon,'eager')+'<h2>'+esc(v.name)+'</h2><small>'+[v.group,v.stage,...tags(v)].filter(Boolean).map(esc).join(' · ')+'</small>'+group(price(v)|| (v.cooldown?'冷卻 '+v.cooldown+' 秒':''),v.cooldown||v.price!=null?' ':null)+'<p>'+fmt(v.description||v.effect||v.stats||'目前僅提供名稱與圖示。')+'</p>'+group('適用地圖',fmt(v.maps))+(v.passives||[]).map(p=>group(esc(p.name),fmt(p.description))).join('')+group('合成來源',gear(v.buildFrom))+group('可升級為',gear(v.upgrades))
 if(!dialog.open)dialog.showModal()
 dialog.scrollTop=0
}

function grid(){
 let q=norm(query),showAll=q&&page!==2&&page!==3
 let rows=page===2?[]:list.filter(h=>(page!==3||stars.includes(h.id))&&(showAll||mode!=='rift'||!lane||h.roles[lane])&&norm(h.name+h.en+h.id).includes(q))
 if(sort&& !showAll)rows.sort((a,b)=>['S+','S','A','B','C','D'].indexOf(tier(a))-['S+','S','A','B','C','D'].indexOf(tier(b)))
 let refs=showAll||page===2?map(book,(k,v)=>(showAll||v.group===filter)&&norm(v.name).includes(q)?ref(k,v):''):''
 if(showAll)refs+=stories.filter(x=>norm(x.title+x.summary).includes(q)).map(x=>'<a class="story" href="'+x.path+'"><small>原創攻略</small><b>'+esc(x.title)+'</b></a>').join('')
 let canSort=!q&&(mode==='standard'||mode==='rift'&&lane)
 $('#results').innerHTML=(rows.length?`<div class="title"><h2>${q?'搜尋結果':page===3?'我的收藏':mode==='rift'&&lane?lanes[lane]:'全部英雄'}<small>${rows.length} 位</small></h2>${canSort?button('sort','',sort?'依評級 ↓':'依評級排序'):'<small>7.3h 快照</small>'}</div><div class="grid">`+rows.map(h=>button('hero',h.id,pic(h.pic)+(tier(h)&&!showAll?'<em data-tier="'+tier(h)+'">'+tier(h)+'</em>':'')+'<span>'+esc(h.name)+'</span>',false,'card')).join('')+'</div>':'')+refs+(showAll&&(!bookReady||!storiesReady)?(extraError?retryBox():'<p role="status">繼續搜尋資料庫與文章…</p>'):!rows.length&&!refs?'<p class="note">'+(page===3&&!stars.length?'還沒有收藏。打開英雄攻略，點選「收藏」即可加入。':'找不到符合條件的資料，請換個關鍵字。')+'</p>':'')
}
function home(focus=false){
 document.title='WRGuide｜激鬥峽谷攻略'
 seq++;hero=null;nav()
 if(page===5)return rankPage()
 if(page===6)return newPlay()
 if(page===2)return dbPage()
 main.innerHTML=(page===0?'<section class="banner"><small>WILD RIFT　／　蘇瑞瑪</small><h1>激鬥峽谷攻略</h1><p>144 位英雄　·　7.3h 攻略</p></section>':'<h2>'+['','英雄攻略','資料庫','我的','全站搜尋'][page]+'</h2>')+(page===0?reading:'')+(page===0||page===1?shortcuts():'')+search()+(bar()+(mode==='rift'?'<div class="row roles">'+button('lane','',svg(1)+'全部',!lane)+map(lanes,(k,v)=>button('lane',k,pic('assets/images/roles/'+k+'.png')+v,lane===k))+'</div>':''))+'<div id="results"></div><p class="note">測試版僅供介面預覽。攻略沿用 7.3h，尚未完成 8.0 校正。</p>'
 if(page===3){
  mountAccount()
  $('input').placeholder='搜尋已收藏的英雄'
  $('.search').insertAdjacentHTML('beforebegin','<p class="note">'+(cloud12.on()?'收藏與暱稱會同步至帳號。最近瀏覽需在各裝置開啟記錄才會上傳。':temporary?'瀏覽器無法儲存，變更僅在本頁有效。':'收藏與最近瀏覽只保存在此瀏覽器，不會隨會員登入或登出變更。')+'</p>')
  main.insertAdjacentHTML('beforeend',backupPanel()+recentPanel())
 }
 main.insertAdjacentHTML('beforeend',(page<2?previewAd('list-end'):'')+'<footer><a href="/pages/about.html">關於本站</a>　<a href="/pages/privacy.html">隱私權</a>　<a href="/pages/terms.html">服務條款</a>　<a href="/pages/contact.html">聯絡</a></footer>')
 $('input').value=query;$('input').oninput=e=>{query=e.target.value;grid()};grid();if(focus)$('input').focus()
}
const gear=(arr,ordered=false)=>arr?.length?'<div class="gear">'+arr.map((id,i)=>button('ref',id,(ordered?'<span class="step">'+(i+1)+'</span>':'')+pic(book[id]?.icon,'eager')+'<span>'+esc(book[id]?.name||id)+'</span>')).join('')+'</div>':''
const build=d=>group('起手裝備',gear(d.starterItems))+group('成裝順序',gear(d.items,true))+group('鞋子與附魔',gear(d.boots))+fmt(d.buildOrderNote)+reasons(d,['starterItems','items','boots'])
const fold=(title,body)=>`<details><summary>${esc(title)}</summary>${body}</details>`
const sections=d=>map(d,(k,v)=>group(esc(k),fmt(v)))
const skills=s=>fmt(s).replace(/[QWER]/g,c=>({Q:'1',W:'2',E:'3',R:'大絕'})[c])
function notes(rows){
 return (rows||[]).map(x=>group(esc(x.title||x.name),fmt(x.text||x.reason))).join('')
}
function reasons(d,fields){
 let rows=fields.flatMap(k=>d.why?.[k]||[])
 return rows.length?fold('選擇理由',notes(rows)):''
}
function skillsPanel(d){
 if(!d.abilities?.length)return ''
 return '<section id="skillInfo">'+group('技能說明',d.abilities.map(x=>'<details class="ability"><summary>'+(pic(x.icon)||'<b class="skillMark" aria-hidden="true">'+esc(x.label)+'</b>')+'<span><small>'+esc(x.label)+'</small>'+esc(x.title)+'</span></summary><p>'+fmt(x.summary)+'</p>'+(x.details||[]).map(s=>'<p>'+fmt(s)+'</p>').join('')+'</details>').join(''))+
 '</section>'+(hero?.id==='hwei'?'<a class="toolLink" href="/pages/hwei-demonstrations.html">赫威技能示範圖 ›</a>':'')+
 (d.mechanics?.length?fold(d.mechanicsTitle||'英雄機制',notes(d.mechanics)):'')
}
function extras(d,content){
 if(mode==='rift'){
  content['配點']+=skillsPanel(d)
  content['對線']+=(d.suitableSupports?.length?fold('推薦搭配輔助',notes(d.suitableSupports)):'')+(d.matchupNotes?.length?fold('對局應對筆記',notes(d.matchupNotes)):'')
  content['替換']+=(d.buildVariants||[]).map(v=>fold(v.title,fmt(v.when)+build(v)+group('符文',gear(v.runes))+group('召喚師技能',gear(v.spells))+fmt(v.note))).join('')
  if(d.ratings)content['總覽']+=fold('綜合評分 · 本站評估',map(d.ratings,(name,n)=>'<div class="metric"><span>'+esc(name)+'</span><b>'+fmt(n)+' / 5</b></div>'))
  if(d.provisional)content['總覽']='<p class="gold">暫定評級，仍需更多實戰驗證。</p>'+content['總覽']
 }
 if(mode==='standard'&&d.balance){
  const b=d.balance
  content['總覽']+=fold('標準 ARAM 平衡倍率',map({damageDealt:'造成傷害',damageTaken:'承受傷害',healing:'治療',shielding:'護盾'},(k,v)=>'<div class="metric"><span>'+v+'</span><b>'+fmt(b[k])+'</b></div>')+'<p>'+fmt(b.note)+'</p>')+fold('評級依據',fmt(d.tierReason))
 }
 if(d.sourceNote)content['總覽']+=fold('資料說明',fmt(d.sourceNote))
 content['符文']+=reasons(d,['runes','spells'])
 if(hero&&mode!=='augment'){
  let key=mode==='rift'?hero.legacy[role]:hero.id
  content['出裝']+='<a class="toolLink" href="/pages/build-check.html?mode='+(mode==='rift'?'rift':'aram')+'&amp;hero='+encodeURIComponent(key)+'">檢查五件成裝 ›</a>'
 }
}
async function shareCurrent(b){
 const url=location.origin+sharePath(hero,mode,role)
 try{
  if(navigator.share){await navigator.share({title:document.title,url});return}
  await navigator.clipboard.writeText(url);b.textContent='已複製'
 }catch(e){
  if(e.name==='AbortError')return
  $('#info').innerHTML='<h2>複製攻略連結</h2><input aria-label="攻略連結" readonly>'
  const field=$('#info input');field.value=url;dialog.showModal();field.select()
 }
}

function guide(d){
 fastNav()
 let aug=mode==='augment',std=mode==='standard'
 let content={'總覽':'<p>'+fmt(d.summary)+'</p>'+ (d.pilotNote?'<p>'+fmt(d.pilotNote)+'</p>':'')+group(aug?'預設路線 · 前三件成裝':'前三件成裝',gear((aug?d.plans?.[0]:d)?.items?.slice(0,3),true))+group('技能優先順序',skills(d.skillOrder)),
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
 extras(d,content)
 if(d.abilities?.length&&content['配點'].includes('id="skillInfo"'))content['配點']='<div class="skillJump">'+button('skills','','技能說明 ↓')+'</div>'+content['配點']
 let labels=Object.keys(content);if(tab>=labels.length)tab=0
 $('#tabs').innerHTML='<div class="tabs">'+labels.map((s,i)=>button('tab',i,s,tab===i)).join('')+'</div><article>'+(content[labels[tab]]||'7.3h 原始攻略尚無此項資料，待補。')+'</article>'+(mode==='rift'?fold('8.0 位置任務',quest(role)):'')+previewAd('guide-end')
}
let data,pendingJump=false
async function detail(){
 pendingJump=false
 const ticket=++seq,h=hero;data=null;fastNav()
 if(!h.roles[role])role=Object.keys(h.roles)[0]
 guideAddress()
 main.innerHTML='<div class="title">'+button('back','','‹ 返回列表')+button('share','','分享')+button('star','',stars.includes(h.id)?'已收藏':'＋ 收藏',stars.includes(h.id))+'</div>'+bar()+'<div class="identity">'+pic(h.pic,'eager')+'<div><small>'+esc(h.en)+'　／　7.3h</small><h1>'+h.name+'</h1>'+(mode==='rift'?map(h.roles,(k,v)=>button('role',k,lanes[k]+' · '+v,k===role,'chip')):modes[mode]+(mode==='standard'?' · '+h.aram:''))+'</div></div><div id="tabs">載入中…</div>'
 try{const [res]=await Promise.all([get(mode+'/'+h.id+(mode==='rift'?'-'+role:'')),loadBook()]);if(ticket!==seq)return;data=res;guide(res);recordGuide()
 if(pendingJump){pendingJump=false;$('#tabs').scrollIntoView({block:'start'})}
 remember()}catch(e){if(ticket===seq)$('#tabs').innerHTML=retryBox();console.error(e)}
}
if('scrollRestoration' in history)history.scrollRestoration='manual'
function remember(){
 if(!list.length)return
 const snapshot={v:2,page,mode,lane,query,sort,filter,tag,stage,order,task,y:scrollY,hero:hero?.id||null,role,tab,fromList:!!hero&&!!history.state?.fromList}
 history.replaceState(snapshot,'',location.href)
}
async function restore(s){
 if(s?.v!==2){tab=0;openRoute();return}
 ;({page,mode,lane,query,sort,filter,tag,stage,order,task,role,tab}=s)
 hero=list.find(h=>h.id===s.hero)||null
 if(hero){nav();await detail()}else home()
 scrollTo(0,s.y||0)
}
function newPage(){
 remember()
 history.pushState(null,'',new URLSearchParams(location.search).get('ads')==='preview'?'/?ads=preview':'/')
}
window.addEventListener('pagehide',remember)
window.addEventListener('pageshow',e=>{
 if(!e.persisted)return
 if(!temporary){
  readLocal()
  if(page===3&&!hero)home()
  if(hero&&$('[data-star]')){
   const on=stars.includes(hero.id)
   $('[data-star]').textContent=on?'已收藏':'＋ 收藏'
   $('[data-star]').setAttribute('aria-pressed',String(on))
  }
 }
 if(history.state?.v===2)scrollTo(0,history.state.y)
})
document.addEventListener('click',e=>{if(e.target.closest('a[href]'))remember()},true)
function fastNav(){
 if(!hero)return
 $('nav').classList.add('guideNav');$('nav').innerHTML=button('return','','<span aria-hidden="true">‹</span>列表')+
 ['總覽','出裝','符文'].map((label,i)=>button('jump',[0,1,3][i],label,tab===[0,1,3][i])).join('')+
 button('top','','↑ 頂端')
}

document.addEventListener('click',e=>{
 let b=e.target.closest('button');if(!b||!list.length)return
 let a=b.dataset
 if('retry'in a){if(hero)detail();else if(page===2)dbPage();else{loadExtras();grid()}return}
 if('close'in a)return dialog.close()
 if('ref'in a){if(!dialog.open)trail=[];trail.push(a.ref);info(a.ref);return}
 if('prev'in a){trail.pop();info(trail.at(-1));return}
 if('browse'in a){newPage();page=1;lane=a.browse;mode='rift';query='';home();scrollTo(0,0);return}
 if('augdb'in a){newPage();page=2;a.filter='增幅裝置'}
 if('filter'in a||'reset'in a){filter=a.filter||filter;tag=stage=order=query='';home();return}
 if('lane'in a&&page===6){task=a.lane;newPlay();return}
 if('page'in a&&+a.page===page&&!hero&&scrollY>0){
  scrollTo(0,0);if(page===4)$('input').focus();remember();return
 }
 if('page'in a||'home'in a){newPage();page=+(a.page||0);query=tag=stage=order='';if(page!==5)lane='';if(page===0)mode='rift';sort=false;window.scrollTo(0,0);home(page===4);if(page===3&&cloud12.on())cloud12.run();return}
 if('hero'in a){remember();hero=list.find(h=>h.id===a.hero);role=lane;tab=0;window.scrollTo(0,0);history.pushState({hero:hero.id,fromList:true},'',location.href);detail();return}
 if('back'in a||'return'in a){if(history.state?.fromList)history.back();else{history.replaceState(null,'',new URLSearchParams(location.search).get('ads')==='preview'?'/?ads=preview':'/');page=1;home();scrollTo(0,0)}return}
 if('exportstars'in a)return exportStars()
 if('importstars'in a)return $('#starFile').click()
 if('mergestars'in a)return mergeStars()
 if('tracking'in a){tracking=!tracking;if(cloud12.on())cloud12.track(tracking);else persist('wrHistoryEnabled',tracking?'yes':'no');home();return}
 if('clearrecent'in a){
  if(cloud12.on()){if(confirm('清除這個帳號在所有裝置上的瀏覽紀錄？'))cloud12.run('clear');return}
  if(confirm('清除這個瀏覽器的最近瀏覽紀錄？已收藏的英雄會保留。')){recent=[];persist('wrHistory','[]');home()}
  return
 }
 if('share'in a){shareCurrent(b);return}
 if('star'in a&&cloud12.on()){
  b.disabled=true
  cloud12.run(stars.includes(hero.id)?'remove':'add',[hero.id]).finally(()=>{b.disabled=false})
  return
 }
 if('star'in a){stars=stars.includes(hero.id)?stars.filter(id=>id!==hero.id):[...stars,hero.id];persist('wrStars',JSON.stringify(stars));b.textContent=stars.includes(hero.id)?'已收藏':'＋ 收藏';b.setAttribute('aria-pressed',String(stars.includes(hero.id)));return}
 if('skills'in a){
  const panel=$('#skillInfo'),first=panel.querySelector('details')
  first.open=true
  first.querySelector('summary').focus({preventScroll:true})
  scrollTo(0,scrollY+panel.getBoundingClientRect().top-$('.tabs').offsetHeight-8)
  return
 }
 if('top'in a){scrollTo(0,0);return}
 if('tab'in a||'jump'in a){
  if(!hero)return
  if(!data){
   if('jump'in a){tab=+a.jump;pendingJump=true;fastNav();remember()}
   return
  }
  let y=$('#tabs').getBoundingClientRect().top
  tab=+(a.tab??a.jump);guide(data)
  if(y<1||'jump'in a||innerHeight<680)$('#tabs').scrollIntoView({block:'start'})
  remember();return
 }
 if('role'in a){role=a.role;scrollTo(0,0);detail();return}
 if('mode'in a){if(page===5&&!hero)query='';mode=a.mode;tab=0;if(hero){detail();return}}
 if('lane'in a){
  lane=a.lane;query='';home()
  if(innerWidth<768||scrollY>0){const modesRow=$('.roles').previousElementSibling;scrollTo(0,scrollY+modesRow.getBoundingClientRect().bottom)}
  remember();return
 }
 
 if('sort'in a){sort=!sort;grid();return}
 home()
})
window.onpopstate=e=>{if(dialog.open)dialog.close();restore(e.state)}
let bookReady=false,storiesReady=false,bookRequest,storyRequest,extraError=false
const retryBox=()=>'<p role="alert">部分資料載入失敗。'+button('retry','','重新載入',false,'chip')+'</p>'
function loadBook(){
 if(!bookRequest)bookRequest=get('book').then(v=>{book=v;bookReady=true}).catch(e=>{bookRequest=null;throw e})
 return bookRequest
}
function loadExtras(){
 extraError=false
 if(!storyRequest)storyRequest=get('stories').then(v=>{stories=v;storiesReady=true}).catch(e=>{storyRequest=null;throw e})
 for(const req of [loadBook(),storyRequest])req.catch(()=>{extraError=true}).then(()=>{
  if(query&&!hero&&[0,1,4].includes(page)&&$('#results'))grid()
 })
}
if(['/summoners-rift.html','/aram-augments.html'].includes(location.pathname)&&/^#(updates|official-73[a-h]?|official-reksai|aaa-patch-73a|site-73[a-h])$/.test(location.hash)){
 location.replace('/pages/history.html'+location.hash)
}else get('catalog').then(async l=>{
 list=l
 await cloud12.init()
 restore(history.state)
 loadExtras()
}).catch(()=>{main.innerHTML='<p role="alert">英雄名錄載入失敗。<a href="">重新整理</a></p>'})

// Beta 11: a separate test project only. No session is persisted.
function mountAccount(){
 const box=document.createElement('section')
 box.className='account11'
 box.addEventListener('click',e=>e.stopPropagation())
 $('.search').before(box)
 account11(box)
}
const account11=(()=>{
 const config=null /* TEST_AUTH */
 const enabled=config && location.hostname==='wrguide-v8-development.vercel.app'
 let member=null,callback,notice='',busy=false
 const key='wr11.pkce'
 const encode=b=>btoa(String.fromCharCode(...new Uint8Array(b))).replaceAll('+','-').replaceAll('/','_').replaceAll('=','')
 const googleKey='wr12.google',coolKey='wr12.retry'
 let googleReady=false,sending=false
 const settings=enabled?fetch(config.url+'/auth/v1/settings',{headers:{apikey:config.key},credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',signal:AbortSignal.timeout(8000)})
  .then(r=>r.ok?r.json():null).then(d=>googleReady=d?.external?.google===true).catch(()=>false):Promise.resolve(false)
 async function challenge(){
  const verifier=encode(crypto.getRandomValues(new Uint8Array(48)))
  const code_challenge=encode(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(verifier)))
  return {verifier,code_challenge}
 }
 async function googleLogin(button){
  button.disabled=true
  try{
   const {verifier,code_challenge}=await challenge()
   sessionStorage.setItem(googleKey,verifier)
   const url=new URL(config.url+'/auth/v1/authorize')
   url.search=new URLSearchParams({provider:'google',code_challenge,code_challenge_method:'s256',redirect_to:location.origin+'/pages/member.html'})
   location.assign(url.href)
  }catch{button.disabled=false;alert('請允許此網站儲存登入資料，再試一次。')}
 }
 window.addEventListener('pageshow',e=>{
  if(e.persisted){sessionStorage.removeItem(googleKey);const btn=$('[data-account=google]');if(btn)btn.disabled=false}
 })
 function cooldown(){
  try{return JSON.parse(localStorage.getItem(coolKey))||{}}catch{return {}}
 }
 function waitForMail(form,button,status){
  const tick=()=>{
   if(!form.isConnected||!button.isConnected)return
   const {until,msg}=cooldown(),left=Math.ceil((until-Date.now())/1000)
   if(left>0){
    status.textContent=msg;button.disabled=true;button.textContent=left+' 秒後可再試'
    setTimeout(tick,1000)
   }else if(!sending){
    button.disabled=false;button.textContent='寄送一次性連結'
    if(until&&status.textContent===msg)status.textContent='若仍未收到信，可再試一次。'
   }
  }
  tick()
 }
 async function sendMail(email,signup){
  if(sending||cooldown().until>Date.now())return false
  sending=true
  try{
   const {verifier,code_challenge}=await challenge()
   localStorage.setItem('wr12.storageCheck','1');localStorage.removeItem('wr12.storageCheck')
   await post('otp',{email,create_user:signup,code_challenge,code_challenge_method:'s256'},AbortSignal.timeout(15000))
   localStorage.setItem(key,verifier)
   localStorage.setItem(coolKey,JSON.stringify({until:Date.now()+60000,msg:'剛剛已送出申請，請查看收件匣和垃圾郵件。'}))
   return true
  }finally{sending=false}
 }
 if(enabled && location.pathname==='/pages/member.html'){
  const args=new URLSearchParams(location.search)
  if(args.has('code')||args.has('error')||/access_token=|error=/.test(location.hash)){
   history.replaceState(null,'',location.pathname)
   callback=finish(args.get('code'))
  }
 }
 async function finish(code){
  busy=true
  try{
   const oauth=sessionStorage.getItem(googleKey)
   sessionStorage.removeItem(googleKey)
   const verifier=oauth||localStorage.getItem(key)
   if(!code||!verifier)throw Error()
   const d=await post('token?grant_type=pkce',{auth_code:code,code_verifier:verifier},AbortSignal.timeout(15000))
   if(!d.user?.id||!d.access_token||!(d.expires_in>0))throw Error()
   if(!oauth&&localStorage.getItem(key)===verifier)localStorage.removeItem(key)
   save(d)
  }catch{notice='連結無效或已過期。請用原瀏覽器重試，或重新寄送。'}
  finally{busy=false;const box=$('.account11');if(box)render(box)}
 }
 async function post(path,data,signal,token){
  const headers={'Content-Type':'application/json',apikey:config.key}
  if(token)headers.Authorization='Bearer '+token
  const res=await fetch(config.url+'/auth/v1/'+path,{method:'POST',headers,redirect:'error',credentials:'omit',referrerPolicy:'no-referrer',signal,body:JSON.stringify(data)})
  if(res.status===429&&path==='otp'){
   const data=await res.json().catch(()=>({}))
   const msg=data?.error_code==='over_email_send_rate_limit'?'測試站已達寄信上限（全站每小時 2 封）。請先查看上一封信，或等額度恢復後再試。':'寄送過於頻繁，請先查看上一封信，稍後再試。'
   const seconds=Math.min(3600,Math.max(60,Number(res.headers.get('Retry-After'))||0))
   localStorage.setItem(coolKey,JSON.stringify({until:Date.now()+seconds*1000,msg}))
   throw Error(msg)
  }
  if(!res.ok)throw Error('驗證未完成，請確認信箱或連結後重試。')
  return path.startsWith('token?')?res.json():null
 }
 const sessionKey='wr12.session'
 const stored=()=>{try{return JSON.parse(localStorage.getItem(sessionKey))}catch{return null}}
 let pending=Promise.resolve(),loading=false
 const lock=fn=>navigator.locks?navigator.locks.request('wr12.refresh',fn):fn()
 function save(d){
  if(!d.user?.id||!d.access_token||!d.refresh_token||!(d.expires_in>0))throw Error()
  const s={uid:d.user.id,email:d.user.email,token:d.access_token,refresh:d.refresh_token,until:Date.now()+d.expires_in*1000}
  localStorage.setItem(sessionKey,JSON.stringify(s))
  return s
 }
 async function active(uid){
  return lock(async()=>{
   let s=stored()
   if(!s||s.uid!==uid)throw Error()
   if(s.until<Date.now()+60000){
    const d=await post('token?grant_type=refresh_token',{refresh_token:s.refresh},AbortSignal.timeout(12000))
    if(stored()?.refresh!==s.refresh||d.user?.id!==uid)throw Error()
    s=save(d)
   }
   return s
  })
 }
 async function api(s,path,method='GET',data,prefer='return=minimal'){
  const res=await fetch(config.url+'/rest/v1/'+path,{method,signal:AbortSignal.timeout(15000),cache:'no-store',referrerPolicy:'no-referrer',redirect:'error',credentials:'omit',
   headers:{apikey:config.key,Authorization:'Bearer '+s.token,'Content-Type':'application/json',Prefer:prefer},body:data?JSON.stringify(data):undefined})
  if(!res.ok)throw Error()
  return method==='GET'?res.json():null
 }
 const guest=()=>{try{return [...new Set(favoriteIds(JSON.parse(localStorage.wrStars||'[]')).filter(Boolean))].filter(x=>!stars.includes(x))}catch{return []}}
 function paint(){
  if(page===3&&!hero&&!dialog.open&&!$('.authStage input'))home()
  const b=$('[data-star]')
  if(hero&&b){const on=stars.includes(hero.id);b.textContent=on?'已收藏':'＋ 收藏';b.setAttribute('aria-pressed',String(on))}
 }
 let expiryTimer,deadline=0,expiryLabel='',unverified=false
 function access(row,failed=false){
  clearTimeout(expiryTimer)
  unverified=failed
  deadline=Date.parse(row?.expires_at)-Date.parse(row?.checked_at)+Date.now()
  premium=deadline>Date.now()
  expiryLabel=premium?new Date(row.expires_at).toLocaleString('zh-TW',{timeZone:'Asia/Taipei',hour12:false}):''
  if(premium){
   document.querySelectorAll('.adslot').forEach(el=>el.remove())
   const tick=()=>{
    if(deadline>Date.now())expiryTimer=setTimeout(tick,Math.min(86400000,deadline-Date.now()))
    else{access(null);paint();run()}
   }
   tick()
  }
 }
 document.addEventListener('visibilitychange',()=>{if(!document.hidden&&enabled&&stored()?.uid)run()})
 async function sync(s){
  const uid=encodeURIComponent(s.uid)
  const [profiles,favs,views]=await Promise.all(['profiles?select=display_name&id=eq.'+uid,'favorite_heroes?select=hero_id&user_id=eq.'+uid+'&order=id.desc','recent_hero_views?select=hero_id,id&user_id=eq.'+uid+'&order=viewed_at.desc,id.desc'].map(x=>api(s,x)))
  const rights=await api(s,'my_premium?select=expires_at,checked_at').catch(()=>null)
  if(!profiles.length||stored()?.uid!==s.uid)throw Error()
  access(rights?.[0],!rights)
  member={...s,name:profiles[0].display_name||'',label:profiles[0].display_name||'免費會員'}
  stars=[...new Set(favoriteIds(favs).filter(Boolean))]
  recent=views.slice(0,12).map(v=>{const [id,mode,role]=v.hero_id.split(':');return {id,mode,role}}).filter(v=>Object.hasOwn(modes,v.mode))
  tracking=localStorage.getItem('wr12.track.'+s.uid)==='yes'
  if(views.length>12)await api(s,'recent_hero_views?user_id=eq.'+uid+'&id=in.('+views.slice(12).map(x=>x.id).join(',')+')','DELETE')
  notice='已同步 '+stars.length+' 位收藏'
 }
 function run(op='read',args=[]){
  const uid=stored()?.uid
  if(!uid)return
  const job=async()=>{
   if(stored()?.uid!==uid)return
   loading=true
   try{
    const s=await active(uid),user_id=s.uid,where='?user_id=eq.'+encodeURIComponent(user_id)
    const rows=args.map(hero_id=>({user_id,hero_id}))
    if(op==='add'&&rows.length)await api(s,'favorite_heroes?on_conflict=user_id,hero_id','POST',rows,'resolution=ignore-duplicates,return=minimal')
    if(op==='remove')await api(s,'favorite_heroes'+where+'&hero_id=eq.'+encodeURIComponent(args[0]),'DELETE')
    if(op==='name')await api(s,'profiles?id=eq.'+encodeURIComponent(user_id),'PATCH',{display_name:args[0]})
    if(op==='clear')await api(s,'recent_hero_views'+where,'DELETE')
    if(op==='view'){
     const path='recent_hero_views'+where+'&hero_id=eq.'+encodeURIComponent(args[0])
     await api(s,'recent_hero_views?on_conflict=user_id,hero_id','POST',rows,'resolution=ignore-duplicates,return=minimal')
     await api(s,path,'PATCH',{viewed_at:new Date().toISOString()})
    }
    await sync(s)
    if(op==='name')notice='暱稱已更新'
   }catch{
    if(stored()?.uid!==uid)return
    notice='同步失敗，請檢查網路後重新同步，或登出再登入。'
    if(!member){stars=[];recent=[];tracking=false;member={uid,label:'尚未驗證登入'}}
    if(op!=='read')alert('無法確認雲端更新，請到「我的」重新同步。')
   }finally{loading=false;busy=false;if(list.length&&stored()?.uid===uid)paint()}
  }
  pending=pending.then(job,job)
  return pending
 }
 function reset(){
  access(null)
  member=null;notice='';busy=false;readLocal()
  if(dialog.open)dialog.close()
  if(list.length)paint()
 }
 function clear(){
  const prev=enabled?stored():null
  if(prev){localStorage.removeItem(sessionKey);post('logout?scope=local',{},undefined,prev.token).catch(()=>{})}
  const stage=$('.authStage');if(stage)stage.replaceChildren()
  reset()
 }
 cloud12={on:()=>!!(enabled&&stored()?.uid),run,init:async()=>{
  if(!enabled)return
  if(stored()?.uid){stars=[];recent=[];tracking=false}
  await callback
  if(stored()?.uid)await run()
 },track:on=>persist('wr12.track.'+stored().uid,on?'yes':'no')}
 if(enabled){
  window.addEventListener('storage',e=>{
   if(e.key===sessionKey||e.key===null){
    if(stored()?.uid===member?.uid&&member)return
    location.reload()
   }
  })
  const refresh=()=>{if(!loading&&list.length&&stored()?.uid&&!$('.authStage input'))run()}
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()})
  window.addEventListener('pageshow',e=>{if(e.persisted){if(stored()?.uid!==member?.uid)location.reload();else refresh()}})
  window.addEventListener('online',refresh)
 }
 function render(box){

  const action=(id,label)=>'<button type="button" data-account="'+id+'">'+label+'</button>'
  box.innerHTML='<small>WRGUIDE　／　會員中心</small><h3></h3><p></p><div class="accountActions"></div><div class="authStage"></div><details><summary>Premium 會員權益</summary><p>測試期間僅模擬廣告版位。Premium 會員不顯示預覽版位。尚未開放訂閱，不會扣款。所有攻略皆可免費閱讀。</p></details>'
  box.querySelector('h3').textContent=member?member.label:'訪客'
  box.querySelector('p').textContent=member?(member.demo?'介面預覽中，未建立帳號。':'免費會員 · 此裝置保持登入。'):enabled?'內部測試僅寄送至專案團隊信箱，請用同一台裝置和瀏覽器開啟信件連結。':'測試站尚未連接會員服務。預覽不會寄信或建立帳號。'
  const actions=box.querySelector('.accountActions'),stage=box.querySelector('.authStage')
  if(busy){box.querySelector('p').textContent='正在驗證連結…';return}
  if(notice)box.querySelector('p').textContent=notice
  actions.innerHTML=member?action('out',member.demo?'結束預覽':'登出'):enabled?action('login','登入')+action('signup','免費註冊'):action('demo','預覽會員介面')
  if(member&&!member.demo){
   const badge=document.createElement('strong')
   badge.className='plan13'
   badge.textContent=premium?'Premium 會員 · 全站免廣告':unverified||!member.token?'會員權限待確認':'免費會員'
   box.querySelector('h3').textContent=member.name||'我的帳號'
   box.querySelector('h3').after(badge)
   if(premium)badge.append(document.createElement('br'),'有效至 '+expiryLabel+'（台灣時間）')
   const add=guest()
   actions.innerHTML=action('reload','重新同步')+action('edit','修改暱稱')+(add.length?action('merge','合併本機收藏（'+add.length+'）'):'')+actions.innerHTML
  }
  if(enabled&&!member)settings.then(ok=>{
   if(ok&&actions.isConnected&&!member&&!actions.querySelector('[data-account=google]'))actions.insertAdjacentHTML('afterbegin',action('google','使用 Google 登入'))
  })
  actions.onclick=e=>{
   const type=e.target.dataset.account
   if(!type)return
   if(type==='google'&&googleReady)return googleLogin(e.target)
   if(type==='reload'){stage.replaceChildren();box.querySelector('p').textContent='同步中…';return run()}
   if(type==='merge'){
    const ids=guest()
    if(ids.length&&confirm('將 '+list.filter(h=>ids.includes(h.id)).map(h=>h.name).join('、')+' 加入此帳號？原本的本機收藏會保留。'))run('add',ids)
    return
   }
   if(type==='edit'){
    stage.innerHTML='<form><label>會員暱稱<input maxlength="24" required autocomplete="nickname" placeholder="1 至 24 個字"></label><button>儲存暱稱</button>'+action('cancel','取消')+'</form>'
    const input=stage.querySelector('input')
    input.value=member.name||'';input.focus()
    stage.querySelector('[data-account]').onclick=()=>render(box)
    stage.querySelector('form').onsubmit=ev=>{
     ev.preventDefault()
     if(!input.value.trim())return
     const value=input.value.trim();stage.replaceChildren();run('name',[value])
    }
    return
   }
   if(type==='out')return clear()
   if(type==='demo'){member={demo:true,label:'免費會員 · 預覽'};return render(box)}
 

   const signup=type==='signup'

   stage.innerHTML='<form><label>'+(signup?'註冊':'登入')+'用電子信箱<input type="email" autocomplete="email" required maxlength="254"></label><button type="submit">寄送一次性連結</button>'+action('cancel','取消')+'<p role="status"></p></form>'
   const form=stage.querySelector('form'),submit=form.querySelector('button'),status=form.querySelector('p')
   form.querySelector('[data-account]').onclick=()=>render(box)
   form.querySelector('input').focus()
   waitForMail(form,submit,status)
   form.onsubmit=async ev=>{
    ev.preventDefault()
    if(submit.disabled)return
    submit.disabled=true;status.textContent='處理中…'
    const value=form.querySelector('input').value.trim()
    try{
     const send=()=>sendMail(value,signup)
     const sent=await (navigator.locks?navigator.locks.request('wr12.email',send):send())
     if(!form.isConnected||!sent)return
     form.querySelector('label').remove()
     submit.remove()
     status.textContent='請查看團隊信箱，用原瀏覽器開啟最新連結。未註冊者請先選免費註冊。'
    }catch(err){status.textContent=err.message.startsWith('請')||err.message.startsWith('驗證')?err.message:'連線未完成，請重試。'}
    finally{if(submit.isConnected){submit.disabled=false;waitForMail(form,submit,status)}}
   }
  }
 }
 return render
})()
