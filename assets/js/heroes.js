(() => {
  const $ = (s, root=document) => root.querySelector(s);
  const $$ = (s, root=document) => [...root.querySelectorAll(s)];
  const star = n => '★'.repeat(n) + '☆'.repeat(5-n);
  const roleNames = {all:'ALL', baron:'巴龍路', jungle:'打野', mid:'中路', duo:'飛龍路', support:'輔助'};
  const tierOrder = ['S+','S','A','B','C','D','待評'];

  const state = { role:'all', heroId:'', query:'', filter:'all', heroes:[], heroCatalog:[], laneMeta:{}, runes:[], items:[], spells:[] };


  function clipDescription(value, max=155){
    const text=String(value||'').replace(/\s+/g,' ').trim();
    return text.length>max?`${text.slice(0,max-1)}…`:text;
  }
  function updateHeroPageHeading({eyebrow,title,description,badgeLabel,badgeText}){
    const eyebrowNode=$('#heroPageEyebrow');
    const titleNode=$('#heroPageTitle');
    const descriptionNode=$('#heroPageDescription');
    const badgeLabelNode=$('#heroPageBadgeLabel');
    const badgeTextNode=$('#heroPageBadgeText');
    if(eyebrowNode) eyebrowNode.textContent=eyebrow;
    if(titleNode) titleNode.textContent=title;
    if(descriptionNode) descriptionNode.textContent=description;
    if(badgeLabelNode) badgeLabelNode.textContent=badgeLabel;
    if(badgeTextNode) badgeTextNode.textContent=badgeText;
  }
  function heroCanonicalPath(hero){
    return `/pages/heroes.html?hero=${encodeURIComponent(hero.id)}`;
  }
  function setHeroListSeo(){
    if(!window.WRGSeo) return;
    const roleLabel=state.role==='all'?'全英雄':(roleNames[state.role]||'英雄');
    const limited=Boolean(state.query)||state.filter!=='all';
    const roleSeo={
      baron:{title:'激鬥峽谷巴龍路英雄推薦與 Tier List｜Wild Rift Guide',heading:'巴龍路英雄推薦與 Tier List'},
      jungle:{title:'激鬥峽谷打野英雄推薦與 Tier List｜Wild Rift Guide',heading:'打野英雄推薦與 Tier List'},
      mid:{title:'激鬥峽谷中路英雄推薦與 Tier List｜Wild Rift Guide',heading:'中路英雄推薦與 Tier List'},
      duo:{title:'激鬥峽谷飛龍路英雄推薦與 Tier List｜Wild Rift Guide',heading:'飛龍路英雄推薦與 Tier List'},
      support:{title:'激鬥峽谷輔助英雄推薦與 Tier List｜Wild Rift Guide',heading:'輔助英雄推薦與 Tier List'}
    };
    const current=roleSeo[state.role];
    if(current){
      const count=state.heroes.filter(h=>h.roleId===state.role&&h.patch73iReview).length;
      current.description=`${roleLabel} ${count} 份攻略完成 7.3i 公告差異與配置核對，提供分路評級、出裝、符文、召喚師技能、加點與對局建議。待確認項目與來源版本分別註明；本站評級並非官方排名或勝率排行。`;
      current.count=`7.3i 核對 ${count} 份 · 本站評級`;
    }
    const title=current?.title||'激鬥峽谷英雄攻略與 Tier List｜Wild Rift Guide';
    const description=current?.description||'激鬥峽谷 7.3i：144 位英雄、205 份分路攻略，提供本站評級、出裝、符文、召喚師技能、加點與對局建議。待確認項目與來源版本分別註明；本站評級並非官方排名或勝率排行。';
    const heading=current?.heading||'英雄攻略與 Tier List';
    const path=state.role==='all'?'/pages/heroes.html':`/pages/heroes.html?role=${encodeURIComponent(state.role)}`;
    updateHeroPageHeading({
      eyebrow:'激鬥峽谷 · PATCH 7.3i · 公告與配置核對',title:heading,description,
      badgeLabel:state.role==='all'?'繁體中文英雄攻略':`${roleLabel}攻略資料`,
      badgeText:current?.count||'144 位英雄 · 205 份英雄位置配置'
    });
    window.WRGSeo.set({
      title,description,path,
      robots:limited?'noindex,follow':'index,follow,max-image-preview:large',
      structuredData:{
        '@context':'https://schema.org','@graph':[
          {'@type':'WebSite','@id':`${window.WRGSeo.SITE_ORIGIN}/#website`,url:window.WRGSeo.absolute('/'),name:'激鬥峽谷攻略網',alternateName:'Wild Rift Guide',inLanguage:'zh-Hant-TW'},
          {'@type':'CollectionPage',name:heading,description,url:window.WRGSeo.absolute(path),inLanguage:'zh-Hant-TW',isPartOf:{'@id':`${window.WRGSeo.SITE_ORIGIN}/#website`}},
          {'@type':'BreadcrumbList',itemListElement:[
            {'@type':'ListItem',position:1,name:'首頁',item:window.WRGSeo.absolute('/')},
            {'@type':'ListItem',position:2,name:heading,item:window.WRGSeo.absolute(path)}
          ]}
        ]
      }
    });
  }
  function setHeroDetailSeo(hero){
    if(!window.WRGSeo||!hero) return;
    const roleLabel=roleNames[hero.roleId]||hero.role||'英雄';
    const heading=`${hero.name}${roleLabel}攻略`;
    const title=`${hero.name}攻略｜${roleLabel}出裝、符文、技能加點｜激鬥峽谷`;
    const description=clipDescription(`${hero.name}（${hero.enName||''}）激鬥峽谷 ${hero.patch||'7.3i'} ${roleLabel}攻略；本站評級 ${hero.tier}${tierEvidencePending(hero)?'（此分路評級依據待補）':''}。整理出裝、符文、加點、機制與對局應對，待確認項目分別註明。${hero.summary||''}`);
    const path=heroCanonicalPath(hero);
    updateHeroPageHeading({
      eyebrow:`激鬥峽谷 ${roleLabel}攻略 · PATCH ${hero.patch||'7.3i'} · 本站校正`,title:heading,description,
      badgeLabel:'本站評級與配置建議',badgeText:'出裝 · 符文 · 技能 · 對局'
    });
    window.WRGSeo.set({
      title,description,path,image:hero.avatar||undefined,type:'article',
      robots:'noindex,follow',
      structuredData:{
        '@context':'https://schema.org','@graph':[
          {'@type':'WebSite','@id':`${window.WRGSeo.SITE_ORIGIN}/#website`,url:window.WRGSeo.absolute('/'),name:'激鬥峽谷攻略網',alternateName:'Wild Rift Guide',inLanguage:'zh-Hant-TW'},
          {'@type':'Article','@id':`${window.WRGSeo.absolute(path)}#article`,headline:heading,name:title,description,
            url:window.WRGSeo.absolute(path),mainEntityOfPage:window.WRGSeo.absolute(path),
            image:window.WRGSeo.absolute(String(hero.avatar||'/assets/images/brand/wild-rift-guide-og.png').replace(/^\.\.\//,'/')),
            inLanguage:'zh-Hant-TW',dateModified:hero.reviewedAt||'2026-09-29',
            author:{'@type':'Organization',name:'Wild Rift Guide'},
            about:{'@type':'VideoGame',name:'英雄聯盟：激鬥峽谷',alternateName:'League of Legends: Wild Rift'}},
          {'@type':'BreadcrumbList',itemListElement:[
            {'@type':'ListItem',position:1,name:'首頁',item:window.WRGSeo.absolute('/')},
            {'@type':'ListItem',position:2,name:'英雄攻略',item:window.WRGSeo.absolute('/pages/heroes.html')},
            {'@type':'ListItem',position:3,name:heading,item:window.WRGSeo.absolute(path)}
          ]}
        ]
      }
    });
  }
  async function shareHeroGuide(hero,button){
    const roleLabel=roleNames[hero.roleId]||hero.role||'英雄';
    const url=window.WRGSeo?.heroShareUrl(hero.id)||location.href;
    const data={title:`${hero.name}攻略｜${roleLabel}出裝與符文｜激鬥峽谷`,text:`${hero.name}激鬥峽谷 ${hero.patch||'7.3i'} ${roleLabel}出裝、符文、技能加點與對局攻略`,url};
    try{
      if(navigator.share){ await navigator.share(data); return; }
      if(navigator.clipboard?.writeText){
        await navigator.clipboard.writeText(url);
        const original=button.textContent;
        button.textContent='連結已複製';
        setTimeout(()=>{ if(button.isConnected) button.textContent=original; },1600);
        return;
      }
    }catch(err){
      if(err?.name==='AbortError') return;
    }
    window.prompt('複製英雄攻略連結',url);
  }

  function flattenRunes(data){ return Object.values(data || {}).flatMap(v => Array.isArray(v) ? v : []); }
  function normalizeItems(data){ return Array.isArray(data) ? data : (data?.items || []); }
  function byId(arr,id){ return arr.find(x=>x.id===id); }
  function safeIcon(x){ return x?.icon || ''; }
  function safeText(x){ return x || ''; }
  function reviewText(value){ return String(value??'').replace(/[&<>"']/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char])); }
  function tierEvidencePending(hero){
    const profile=hero.editorialReview?hero:state.heroes.find(profile=>profile.id===(hero.detailHeroId||hero.id));
    return profile?.editorialReview?.tier?.status==='limited-evidence';
  }
  function editorialChecks(hero){ return Array.isArray(hero.editorialReview?.checks)?hero.editorialReview.checks:[]; }
  function renderEditorialWarnings(hero,field){
    return editorialChecks(hero).filter(check=>check.status==='pending'&&check.field===field).map(check=>`<aside class="editorial-pending" data-review-field="${reviewText(field)}" data-review-status="pending"><strong>待確認｜${reviewText(check.title||'此項資料')}</strong><p>${reviewText(check.detail)}</p></aside>`).join('');
  }
  function reviewSourceLinks(sources){
    const urls=[...new Set((sources||[]).map(source=>typeof source==='string'?source:source?.url).filter(source=>typeof source==='string'&&/^https:\/\//.test(source)))];
    return urls.flatMap(url=>{
      try{
        const host=new URL(url).hostname.replace(/^www\./,'');
        const label=host==='wildrift.leagueoflegends.com'?'Riot 官方資料':host==='wildriftfire.com'?'WildRiftFire 參考攻略':host;
        return `<a href="${reviewText(url)}" target="_blank" rel="noopener noreferrer">${reviewText(label)} ↗</a>`;
      }catch{return [];}
    }).join(' · ');
  }
  function abilityMedia(x, cls='ability-icon-placeholder'){ return safeIcon(x) ? `<img src="${safeIcon(x)}" alt="${safeText(x?.label)||safeText(x?.title)}" loading="lazy">` : `<span class="${cls}">${safeText(x?.key)||'?'}</span>`; }
  function abilityVariants(x){ const arr=Array.isArray(x?.variantIcons)?x.variantIcons:[]; if(arr.length<=1) return ''; return `<div class="ability-variants">${arr.map((src,i)=>`<img src="${src}" alt="${safeText(x?.label)||safeText(x?.title)} ${i+1}" loading="lazy">`).join('')}</div>`; }

  function heroByName(name){ return state.heroes.find(h=>h.name===name); }
  function matchupChip(name){
    const h=heroByName(name);
    return h?.avatar
      ? `<span class="matchup-chip has-icon"><img src="${h.avatar}" alt="${name}" loading="lazy"><b>${name}</b></span>`
      : `<span class="matchup-chip"><b>${name}</b></span>`;
  }
  function getSkillPriority(hero){
    const raw=String(hero.skillOrder||'').split('>').map(x=>x.trim()).filter(Boolean);
    const numMap={'1':'Q','2':'W','3':'E','4':'R'};
    return raw.map(x=>numMap[x]||x.toUpperCase());
  }
  function renderSkillPriority(hero){
    const abilities=Object.fromEntries((hero.abilities||[]).map(a=>[a.key,a]));
    return `<div class="skill-priority-row">${getSkillPriority(hero).map((key,i)=>{
      const a=abilities[key]||{key,label:key,title:''};
      return `<div class="skill-priority-step"><span class="skill-priority-rank">${i+1}</span>${abilityMedia(a,'skill-priority-placeholder')}<div><b>${safeText(a.label)||key}</b><small>${safeText(a.title)}</small></div></div>${i<getSkillPriority(hero).length-1?'<span class="skill-priority-arrow">→</span>':''}`;
    }).join('')}</div>`;
  }
  function firstBasicComponent(item, seen=new Set()){
    if(!item || seen.has(item.id)) return null;
    seen.add(item.id);
    if(item.stage==='基本裝備' || String(item.id||'').startsWith('basic-') || String(item.id||'').startsWith('support-')) return item;
    for(const id of (item.buildFrom||[])){
      const child=byId(state.items,id);
      const found=firstBasicComponent(child,seen);
      if(found) return found;
    }
    return null;
  }
  function resolveTier2Boot(item, seen=new Set()){
    if(!item || seen.has(item.id)) return item||null;
    seen.add(item.id);
    if(Number(item.tier)===2 || item.stage==='二級鞋') return item;
    for(const id of (item.buildFrom||[])){
      const parent=byId(state.items,id);
      const found=resolveTier2Boot(parent,seen);
      if(found && (Number(found.tier)===2 || found.stage==='二級鞋')) return found;
    }
    return item;
  }
  function buildSet(title, subtitle, cards, cls=''){
    return `<div class="build-group ${cls}"><div class="build-group-head"><strong>${title}</strong>${subtitle?`<small>${subtitle}</small>`:''}</div><div class="build-group-items">${cards}</div></div>`;
  }

  function buildMiniCard(x, type='item'){
    if(!x) return '<div class="build-mini missing">資料待補</div>';
    const inner=`<img src="${safeIcon(x)}" alt="${x.name}" loading="lazy"><span>${x.name}</span>`;
    return String(x.id).startsWith('wr73-')
      ? `<a class="build-mini ${type}" href="items.html?item=${encodeURIComponent(x.id)}" aria-label="查看${x.name}裝備說明">${inner}</a>`
      : `<div class="build-mini ${type}">${inner}</div>`;
  }

  const rolePriority=['baron','jungle','mid','duo','support'];
  function baseIdOf(x){ return x?.baseId || String(x?.id||'').replace(/-(baron|jungle|mid|duo|support)$/,''); }
  function catalogFromLegacyLaneTiers(laneTiers={}){
    const map=new Map();
    for(const roleId of rolePriority){
      for(const h of (laneTiers?.[roleId]||[])){
        const key=baseIdOf(h);
        if(!map.has(key)) map.set(key,{id:key,name:h.name||'',enName:h.enName||'',avatar:h.avatar||'',roles:[]});
        const item=map.get(key);
        item.roles.push({roleId,tier:h.tier||'',origin:h.origin||'native',detailHeroId:h.detailHeroId||'',avatar:h.avatar||item.avatar||''});
      }
    }
    return [...map.values()];
  }
  function roleEntry(catalogHero,roleId){ return (catalogHero?.roles||[]).find(x=>x.roleId===roleId); }
  function catalogHeroByBaseId(id){ return state.heroCatalog.find(x=>x.id===id); }
  function activeGuideIds(){ return new Set(state.heroCatalog.flatMap(h=>(h.roles||[]).map(r=>r.detailHeroId).filter(Boolean))); }
  function resolveHeroId(heroId){
    if(!heroId) return '';
    const active=activeGuideIds();
    if(active.has(heroId)) return heroId;
    const catalog=catalogHeroByBaseId(baseIdOf({id:heroId}));
    return catalog?.roles?.find(r=>r.detailHeroId)?.detailHeroId||'';
  }
  function allHeroes(){
    return state.heroCatalog.map(h=>({
      id:h.id,
      name:h.name,
      enName:h.enName,
      introHref:h.introHref||'',
      aliases:Array.isArray(h.aliases)?h.aliases:[],
      avatar:h.avatar||h.roles?.find(r=>r.avatar)?.avatar||'',
      roles:(h.roles||[]).map(r=>r.roleId),
      detailIds:(h.roles||[]).map(r=>r.detailHeroId).filter(Boolean)
    })).sort((a,b)=>(a.enName||a.name).localeCompare(b.enName||b.name,'en'));
  }
  function roleHeroesRaw(){
    if(state.role==='all') return allHeroes();
    return state.heroCatalog.flatMap(h=>{
      const lane=roleEntry(h,state.role);
      return lane?[{
        id:h.id,
        name:h.name,
        enName:h.enName,
        aliases:Array.isArray(h.aliases)?h.aliases:[],
        avatar:lane.avatar||h.avatar||'',
        tier:lane.tier,
        introHref:h.introHref||'',
        origin:lane.origin||'native',
        detailHeroId:lane.detailHeroId
      }]:[];
    });
  }
  function normalizeSearch(value){
    return String(value||'')
      .normalize('NFKD')
      .toLocaleLowerCase('en')
      .replace(/[\s\-_'’.’·]/g,'');
  }
  function heroMatches(h,query){
    const q=normalizeSearch(query);
    if(!q) return true;
    return [h.name,h.enName,h.id,...(h.aliases||[])].some(value=>normalizeSearch(value).includes(q));
  }
  function searchedHeroes(){
    const heroes=roleHeroesRaw();
    const query=state.query.trim();
    return query ? heroes.filter(h=>heroMatches(h,query)) : heroes;
  }
  function normalizeFilter(role,filter){
    const value=String(filter||'all');
    if(role==='all') return ['all','single','multi'].includes(value)?value:'all';
    return ['all',...tierOrder].includes(value)?value:'all';
  }
  function roleHeroes(){
    const heroes=searchedHeroes();
    const filter=normalizeFilter(state.role,state.filter);
    if(filter==='all') return heroes;
    if(state.role==='all') return heroes.filter(h=>filter==='multi'?h.roles.length>1:h.roles.length===1);
    return heroes.filter(h=>h.tier===filter);
  }

  function buildUrl({role=state.role,heroId=state.heroId,query=state.query,filter=state.filter}={}){
    const p=new URLSearchParams();
    if(role && role!=='all') p.set('role',role);
    if(heroId) p.set('hero',heroId);
    if(query) p.set('q',query);
    const safeFilter=normalizeFilter(role,filter);
    if(safeFilter!=='all') p.set('filter',safeFilter);
    const qs=p.toString();
    return `${location.pathname}${qs?`?${qs}`:''}`;
  }
  function makeHistoryState(view=state.heroId?'detail':'list',scrollY=0){
    return {wrgHeroes:true,view,role:state.role,heroId:view==='detail'?state.heroId:'',query:state.query,filter:state.filter,scrollY:Number(scrollY)||0};
  }
  function syncUrl(view=state.heroId?'detail':'list',scrollY=state.heroId?0:window.scrollY){
    history.replaceState(makeHistoryState(view,scrollY),'',buildUrl());
  }
  function openHero(heroId){
    heroId=resolveHeroId(heroId);
    if(!heroId) return;
    history.replaceState(makeHistoryState('list',window.scrollY),'',buildUrl({heroId:''}));
    state.heroId=heroId;
    history.pushState(makeHistoryState('detail',0),'',buildUrl());
    renderDetail();
  }
  function restoreListScroll(scrollY){
    const y=Number(scrollY)||0;
    requestAnimationFrame(()=>requestAnimationFrame(()=>window.scrollTo(0,y)));
  }
  function syncSearchUI(){
    const input=$('#heroSearchInput');
    const clear=$('#heroSearchClear');
    const status=$('#heroSearchStatus');
    if(input && input.value!==state.query) input.value=state.query;
    if(clear) clear.hidden=!state.query;
    if(status){
      const total=roleHeroesRaw().length;
      const visible=roleHeroes().length;
      const isLimited=Boolean(state.query)||state.filter!=='all';
      status.textContent=isLimited?`顯示 ${visible} / ${total} 位英雄`:`共 ${total} 位英雄`;
    }
  }

  function resetHeroConditions({focus=true}={}){
    state.query='';
    state.filter='all';
    state.heroId='';
    const input=$('#heroSearchInput');
    if(input) input.value='';
    syncUrl('list',window.scrollY);
    renderOverview();
    if(focus && input) input.focus();
  }
  function noResultHTML(){
    const query=state.query.trim();
    const detail=query?`目前沒有名稱包含「${query.replace(/[<>&\"']/g,'')}」且符合篩選條件的英雄。`:'目前沒有符合所選條件的英雄。';
    return `<div class="hero-search-no-result" role="status"><strong>沒有符合條件的英雄</strong><p>${detail}</p><button type="button" class="hero-result-reset">清除搜尋與篩選</button></div>`;
  }
  function bindHeroImageFallbacks(root=document){
    $$('img[data-hero-fallback]',root).forEach(img=>{
      const fallback=()=>{
        if(!img.isConnected) return;
        const span=document.createElement('span');
        span.className=img.dataset.fallbackClass||'tier-hero-placeholder';
        span.textContent=img.dataset.fallbackLetter||'?';
        span.setAttribute('aria-label',`${img.alt||'英雄'}頭像暫時無法載入`);
        img.replaceWith(span);
      };
      img.addEventListener('error',fallback,{once:true});
      if(img.complete && img.naturalWidth===0) fallback();
    });
  }
  function favoriteButtonHTML(heroId, heroName, detail=false){
    const label=detail?'收藏英雄':'收藏';
    return `<button type="button" class="hero-favorite-button ${detail?'detail':''}" data-favorite-hero="${heroId}" data-hero-name="${heroName}" aria-label="${label} ${heroName}" aria-pressed="false"><span aria-hidden="true">☆</span>${detail?'<b>收藏英雄</b>':''}</button>`;
  }
  async function syncFavoriteButtons(root=document){
    const buttons=$$('[data-favorite-hero]',root);
    if(!buttons.length || !window.WRGAuth) return;
    await window.WRGAuth.ready;
    buttons.forEach(button=>{
      const name=button.dataset.heroName||'英雄';
      const active=window.WRGAuth.isFavorite(button.dataset.favoriteHero);
      button.classList.toggle('is-favorite',active);
      button.setAttribute('aria-pressed',String(active));
      const icon=button.querySelector('span');
      const text=button.querySelector('b');
      if(icon) icon.textContent=active?'★':'☆';
      if(text) text.textContent=active?'已收藏':'收藏英雄';
      button.setAttribute('aria-label',`${active?'取消收藏':'收藏'} ${name}`);
    });
  }
  function bindFavoriteButtons(root=document){
    $$('[data-favorite-hero]',root).forEach(button=>button.addEventListener('click',async event=>{
      event.preventDefault();
      event.stopPropagation();
      if(!window.WRGAuth) return;
      await window.WRGAuth.ready;
      if(!window.WRGAuth.configured || !window.WRGAuth.user){
        location.href=window.WRGAuth.memberUrl(window.WRGAuth.relativeCurrentUrl());
        return;
      }
      button.disabled=true;
      try{
        await window.WRGAuth.toggleFavorite(button.dataset.favoriteHero);
        await syncFavoriteButtons(document);
      }catch(error){
        console.error(error);
        window.alert('收藏操作失敗，請稍後再試。');
      }finally{
        button.disabled=false;
      }
    }));
    syncFavoriteButtons(root);
  }
  function bindOverviewActions(content){
    $$('.tier-hero-card[data-hero]',content).forEach(btn=>btn.addEventListener('click',()=>openHero(btn.dataset.hero)));
    $$('.hero-result-reset',content).forEach(btn=>btn.addEventListener('click',()=>resetHeroConditions()));
    bindHeroImageFallbacks(content);
    bindFavoriteButtons(content);
  }

  function renderRoleTabs(){
    $$('.hero-role-tab').forEach(btn => btn.classList.toggle('active', btn.dataset.role===state.role));
  }

  function renderFilterBar(){
    const shell=$('#heroFilterBar');
    if(!shell) return;
    state.filter=normalizeFilter(state.role,state.filter);
    const source=searchedHeroes();
    const options=state.role==='all'
      ? [
          {value:'all',label:'全部英雄',count:source.length},
          {value:'single',label:'單一路線',count:source.filter(h=>h.roles.length===1).length},
          {value:'multi',label:'多路線',count:source.filter(h=>h.roles.length>1).length}
        ]
      : [
          {value:'all',label:'全部 Tier',count:source.length},
          ...tierOrder.map(tier=>({value:tier,label:`${tier} Tier`,count:source.filter(h=>h.tier===tier).length}))
        ];
    const limited=Boolean(state.query)||state.filter!=='all';
    shell.innerHTML=`<span class="hero-filter-label">條件篩選</span><div class="hero-filter-options" role="group" aria-label="${state.role==='all'?'依可用路線數篩選':'依 Tier 篩選'}">${options.map(option=>`<button type="button" class="hero-filter-chip ${option.value===state.filter?'active':''}" data-filter="${option.value}" aria-pressed="${option.value===state.filter}"><span>${option.label}</span><small>${option.count}</small></button>`).join('')}</div>${limited?'<button type="button" class="hero-filter-reset">重設條件</button>':''}`;
    $$('.hero-filter-chip',shell).forEach(btn=>btn.addEventListener('click',()=>{
      const next=normalizeFilter(state.role,btn.dataset.filter);
      if(next===state.filter && !state.heroId) return;
      state.filter=next;
      state.heroId='';
      syncUrl('list',window.scrollY);
      renderOverview();
    }));
    $('.hero-filter-reset',shell)?.addEventListener('click',()=>resetHeroConditions());
  }

  function renderOverview(){
    $('.hero-page')?.setAttribute('data-view','list');
    setHeroListSeo();
    const heroes = roleHeroes();
    const content = $('#heroContent');
    renderFilterBar();
    syncSearchUI();
    if(state.role==='all'){
      content.innerHTML = `<section class="hero-overview-shell all-heroes-shell">
        <div class="hero-overview-head"><div><span class="eyebrow">ALL CHAMPIONS</span><h2>全英雄列表</h2><p>同一英雄只顯示一次；下方位置標籤代表目前遊戲內可選路線。已完成詳細資料的英雄可直接點入。</p></div><span class="hero-overview-count">${heroes.length}</span></div>
        ${heroes.length?`<div class="tier-hero-grid all-hero-grid">${heroes.map(h=>{
          const media=`<span class="tier-hero-avatar-wrap">${h.avatar?`<img src="${h.avatar}" alt="${h.name}" class="tier-hero-avatar" loading="lazy" data-hero-fallback data-fallback-letter="${h.name.slice(0,1)}">`:`<span class="tier-hero-placeholder">${h.name.slice(0,1)}</span>`}</span>`;
          const roleBadges=`<span class="all-role-badges">${h.roles.map(r=>{
            const profile=state.heroes.find(profile=>h.detailIds?.includes(profile.id)&&profile.roleId===r);
            return `<i${profile&&tierEvidencePending(profile)?' title="此分路評級依據待補"':''}>${roleNames[r]}</i>`;
          }).join('')}</span>`;
          const label=`${media}<strong>${h.name}</strong><small>${h.enName||''}</small>${roleBadges}`;
          const detail=h.detailIds?.[0]||'';
          const card=h.introHref?`<a class="tier-hero-card all-hero-card" href="${safeText(h.introHref)}">${label}</a>`:detail?`<button class="tier-hero-card all-hero-card" data-hero="${detail}">${label}</button>`:`<div class="tier-hero-card all-hero-card is-pending" title="詳細攻略待補">${label}</div>`;
          return `<div class="tier-hero-card-wrap">${card}</div>`;
        }).join('')}</div>`:noResultHTML()}
      </section>`;
      bindOverviewActions(content);
      return;
    }
    const title = roleNames[state.role] || '英雄';
    const meta = state.laneMeta?.[state.role] || {};
    const limited=Boolean(state.query)||state.filter!=='all';
    const nativeCount = limited?heroes.filter(h=>h.origin!=='cross').length:Number(meta.nativeCount ?? heroes.filter(h=>h.origin!=='cross').length);
    const crossCount = limited?heroes.filter(h=>h.origin==='cross').length:Number(meta.crossCount ?? heroes.filter(h=>h.origin==='cross').length);
    const introCards = heroes.filter(h=>h.introHref&&!h.tier);
    const introGroup = introCards.length?`<section class="tier-overview-section"><div class="tier-overview-heading"><strong>新英雄・技能介紹</strong></div><div class="tier-hero-grid">${introCards.map(h=>`<div class="tier-hero-card-wrap"><a class="tier-hero-card" href="${safeText(h.introHref)}"><span class="tier-hero-avatar-wrap"><img class="tier-hero-avatar" src="${safeText(h.avatar)}" alt="${safeText(h.name)}" loading="lazy"></span><strong>${safeText(h.name)}</strong><small>${safeText(h.enName)}</small></a></div>`).join('')}</div></section>`:'';
    const groups = introGroup + tierOrder.map(tier => {
      const members = heroes.filter(h=>h.tier===tier);
      if(!members.length) return '';
      return `<section class="tier-overview-section">
        <div class="tier-overview-heading"><span class="tier-overview-badge tier-${tier.toLowerCase().replace('+','p')}">${tier}</span><strong>${tier} Tier</strong><small>${members.length} 位英雄</small></div>
        <div class="tier-hero-grid">
          ${members.map(h=>{
            const avatar=h.avatar||'';
            const media=`<span class="tier-hero-avatar-wrap">${avatar?`<img src="${avatar}" alt="${h.name}" class="tier-hero-avatar" loading="lazy" data-hero-fallback data-fallback-letter="${h.name.slice(0,1)}">`:`<span class="tier-hero-placeholder">${h.name.slice(0,1)}</span>`}</span>`;
            const label=`${media}<strong>${h.name}</strong><small>${h.enName}</small>${h.origin==='cross'?'<span class="tier-cross-tag">跨路</span>':''}${tierEvidencePending(h)?'<span class="tier-evidence-note" title="此分路評級依據待補，詳細理由見攻略校正重點">評級依據待補</span>':''}`;
            const card=h.introHref?`<a class="tier-hero-card" href="${safeText(h.introHref)}">${label}</a>`:h.detailHeroId
              ? `<button class="tier-hero-card" data-hero="${h.detailHeroId}">${label}</button>`
              : `<div class="tier-hero-card is-pending" title="完整攻略待補">${label}</div>`;
            return `<div class="tier-hero-card-wrap">${card}</div>`;
          }).join('')}
        </div>
      </section>`;
    }).join('');
    const countCopy = crossCount>0 ? `原生 ${nativeCount}＋跨路 ${crossCount}` : `原生 ${nativeCount}`;
    content.innerHTML = `<section class="hero-overview-shell">
      <div class="hero-overview-head"><div><span class="eyebrow">${state.role==='duo'?'DRAGON LANE':title.toUpperCase()}</span><h2>${title} Tier 總覽</h2><p>7.3i 本站編輯評級 · 非官方排名或勝率排行 · ${countCopy}${meta.detailComplete?' · 詳細攻略已開放':(state.role==='duo'?' · 已完成英雄可點擊查看詳細資料':(meta.avatarComplete?' · 英雄頭像已完成 · 詳細攻略後續補齊':' · 頭像與詳細資料後續補齊'))}</p></div><span class="hero-overview-count">${heroes.length}</span></div>
      ${groups || ((state.query||state.filter!=='all')?noResultHTML():`<div class="hero-profile-empty">${title}尚未匯入英雄資料。</div>`)}
    </section>`;
    bindOverviewActions(content);
  }

  function renderRatings(hero){
    if(!Object.keys(hero.ratings||{}).length) return '<p>新英雄尚未完成各項實戰評分。</p>';
    return Object.entries(hero.ratings).map(([name,n])=>`<div class="hero-rating"><div class="rating-label"><span>${name}</span><strong>${n}/5</strong></div><div class="rating-stars">${star(n)}</div><div class="rating-bar"><i style="width:${n*20}%"></i></div></div>`).join('');
  }

  function renderSkillGrid(hero){
    const abilities = Object.fromEntries((hero.abilities||[]).filter(a=>['Q','W','E','R'].includes(a.key)).map(a=>[a.key,a]));
    const sequence = hero.skillSequence || [];
    const levels = Array.from({length:15},(_,i)=>i+1);
    const rows = ['Q','W','E','R'].map(key=>{
      const a=abilities[key]||{};
      return `<div class="skill-grid-row">
        <div class="skill-grid-skill">${abilityMedia(a,'skill-icon-placeholder')}<div><b>${safeText(a.label)||key}</b><small>${safeText(a.title)}</small></div></div>
        ${levels.map((lvl,i)=>`<div class="skill-grid-cell ${sequence[i]===key?'active':''}" aria-label="等級 ${lvl}${sequence[i]===key?' 點 '+key:''}">${sequence[i]===key?'<span>●</span>':''}</div>`).join('')}
      </div>`;
    }).join('');
    return `<div class="skill-level-grid"><div class="skill-grid-row skill-grid-header"><div class="skill-grid-skill label">技能</div>${levels.map(x=>`<div class="skill-grid-cell">${x}</div>`).join('')}</div>${rows}</div>`;
  }

  function renderStructuredPriority(hero){
    const abilities=Object.fromEntries((hero.abilities||[]).map(a=>[a.key,a]));
    const priority=getSkillPriority(hero).filter(key=>['Q','W','E'].includes(key));
    return `<div class="yone-priority-icons">${priority.map((key,index)=>{
      const ability=abilities[key]||{key};
      return `<span class="yone-priority-item">
        ${abilityMedia(ability,'yone-priority-placeholder')}
        <i>${index+1}</i>
      </span>${index<priority.length-1?'<b>＞</b>':''}`;
    }).join('')}</div>`;
  }

  function renderStructuredSkillGrid(hero){
    const abilities=Object.fromEntries((hero.abilities||[]).map(a=>[a.key,a]));
    const sequence=Array.isArray(hero.skillSequence)?hero.skillSequence:[];
    const levels=Array.from({length:15},(_,i)=>i+1);
    const labelMap={Q:'1',W:'2',E:'3',R:'4'};

    const rows=['Q','W','E','R'].map(key=>`
      <div class="yone-level-row">
        <div class="yone-level-skill">
          ${abilityMedia(abilities[key]||{},'yone-level-placeholder')}
          <span>${labelMap[key]}</span>
        </div>
        ${levels.map((level,index)=>`
          <div class="yone-level-cell ${sequence[index]===key?'active':''}" aria-label="等級 ${level}">
            ${sequence[index]===key?'<i></i>':''}
          </div>
        `).join('')}
      </div>
    `).join('');

    return `<div class="yone-level-block">
      <div class="yone-level-title">
        <strong>技能加點順序</strong>
        ${renderStructuredPriority(hero)}
      </div>
      <div class="yone-level-table">
        <div class="yone-level-row header">
          <div class="yone-level-skill title">1～15等</div>
          ${levels.map(level=>`<div class="yone-level-cell">${level}</div>`).join('')}
        </div>
        ${rows}
      </div>
    </div>`;
  }

  function renderStructuredSkillInfo(hero){
    const abilities=Object.fromEntries((hero.abilities||[]).map(a=>[a.key,a]));
    const labels={P:'被動',Q:'1技',W:'2技',E:'3技',R:'4技'};

    return `<div class="yone-skill-list">${['P','Q','W','E','R'].map(key=>{
      const ability=abilities[key]||{};
      return `<article class="yone-skill-row">
        <div class="yone-skill-image">${abilityMedia(ability,'yone-skill-placeholder')}</div>
        <div class="yone-skill-text">
          <strong>${labels[key]}｜${safeText(ability.title)}</strong>
          <p>${safeText(ability.summary)}</p>
          ${(Array.isArray(ability.details)?ability.details:[]).map(detail=>`<p>${safeText(detail)}</p>`).join('')}
          ${renderEditorialWarnings(hero,`ability:${key}`)}
          ${ability.patch73iValues?.length?`<details class="ability-patch-values" open><summary>7.3i 最新官方調整</summary><dl>${ability.patch73iValues.map(row=>`<dt>${safeText(row.label)}</dt><dd>${safeText(row.value)}</dd>`).join('')}</dl></details>`:''}
          ${ability.patch73hValues?.length?`<details class="ability-patch-values"><summary>7.3h 歷史官方調整</summary><dl>${ability.patch73hValues.map(row=>`<dt>${safeText(row.label)}</dt><dd>${safeText(row.value)}</dd>`).join('')}</dl></details>`:''}
          ${ability.patch73gValues?.length?`<details class="ability-patch-values"><summary>7.3g 歷史官方調整</summary><dl>${ability.patch73gValues.map(row=>`<dt>${safeText(row.label)}</dt><dd>${safeText(row.value)}</dd>`).join('')}</dl></details>`:''}
          ${ability.patch73fValues?.length?`<details class="ability-patch-values"><summary>7.3f 歷史調整（以較新數值為準）</summary><dl>${ability.patch73fValues.map(row=>`<dt>${safeText(row.label)}</dt><dd>${safeText(row.value)}</dd>`).join('')}</dl></details>`:''}
          ${ability.patch73dValues?.length?`<details class="ability-patch-values"><summary>7.3d 歷史調整（以較新數值為準）</summary><dl>${ability.patch73dValues.map(row=>`<dt>${safeText(row.label)}</dt><dd>${safeText(row.value??row.after)}</dd>`).join('')}</dl></details>`:''}
          ${ability.patch73bValues?.length?`<details class="ability-patch-values patch73b-values"><summary>7.3b 歷史調整（以較新數值為準）</summary><dl>${ability.patch73bValues.map(row=>`<dt>${safeText(row.label)}</dt><dd>${safeText(row.value)}</dd>`).join('')}</dl><p><small>完整前後對照見「7.3b 校正重點」；未列項目沿用先前數值。</small></p></details>`:''}
          ${ability.patch73aValues?.length?`<details class="ability-patch-values"><summary>7.3a 公告數值（歷史基準）</summary><dl>${ability.patch73aValues.map(row=>`<dt>${safeText(row.label)}</dt><dd>${safeText(row.value)}</dd>`).join('')}</dl><p><small>與 7.3b 重疊的項目以新值為準；未變動項目沿用。</small></p></details>`:''}
          ${ability.patch73Values?.length?`<details class="ability-patch-values"><summary>7.3 公告數值（歷史基準）</summary><dl>${ability.patch73Values.map(row=>`<dt>${safeText(row.label)}</dt><dd>${safeText(row.value)}</dd>`).join('')}</dl><p><small>本區保留7.3歷史值；有後續版本變動的項目以上方新值為準，未變動項目沿用。不是完整技能成長表。</small></p></details>`:''}
        </div>
      </article>`;
    }).join('')}</div>`;
  }

  function renderStructuredCombos(hero){
    const combos=Array.isArray(hero.combos)?hero.combos:[];
    const abilities=Object.fromEntries((hero.abilities||[]).map(a=>[a.key,a]));
    const names={P:'被動',Q:'1技',Q3:'1技擊飛',W:'2技',E:'3技',E1:'3技第一段',E2:'返回',R:'4技',AA:'普攻'};
    const actionMarks={FLASH:'閃',F:'閃',IGNITE:'燃',EXHAUST:'虛',SMITE:'重',GHOST:'鬼',BARRIER:'盾',HEAL:'療',MOVE:'移',ITEM:'裝',WAIT:'等',KILL:'收'};

    function renderStep(rawStep){
      const isObject=rawStep&&typeof rawStep==='object';
      const step=isObject?String(rawStep.key||'').toUpperCase():String(rawStep||'').toUpperCase();
      const label=isObject&&rawStep.label?safeText(rawStep.label):(names[step]||step);
      if(step==='AA'){
        return `<span class="yone-combo-step"><i class="yone-combo-aa">A</i><small>${label||'普攻'}</small></span>`;
      }
      if(actionMarks[step]){
        return `<span class="yone-combo-step"><i class="yone-combo-action">${actionMarks[step]}</i><small>${label}</small></span>`;
      }
      const baseKey=step==='Q3'?'Q':(step==='E1'||step==='E2')?'E':step;
      const ability=abilities[baseKey];
      if(!ability){
        return `<span class="yone-combo-step"><i class="yone-combo-action">${safeText(step).slice(0,1)||'?'}</i><small>${label}</small></span>`;
      }
      return `<span class="yone-combo-step">
        ${abilityMedia(ability,'yone-combo-placeholder')}
        <small>${label}</small>
      </span>`;
    }

    return `<div class="yone-combo-list">
      <div class="yone-subheading">技能連招</div>
      ${combos.map(combo=>`<details class="yone-combo-item">
        <summary>${safeText(combo.name)}<i>⌄</i></summary>
        <div class="yone-combo-content">
          <div class="yone-combo-steps">
            ${combo.steps.map((step,index)=>`${renderStep(step)}${index<combo.steps.length-1?'<b>→</b>':''}`).join('')}
          </div>
          <p>${safeText(combo.note)}</p>
        </div>
      </details>`).join('')}
    </div>`;
  }

  function renderStructuredSkillSection(hero){
    return `<section class="hero-section yone-structured-skills">
      <div class="hero-section-title"><h3>技能</h3><span>Skills</span></div>
      <div class="yone-subheading">技能說明</div>
      ${renderStructuredSkillInfo(hero)}
      ${hero.skillDataCaveats?.length?`<details><summary>技能數值來源與待確認項目</summary>${hero.skillDataCaveats.map(n=>`<p>${safeText(n)}</p>`).join('')}</details>`:''}
      ${renderStructuredCombos(hero)}
    </section>`;
  }

  function renderStructuredBuildSection(hero,items,boots){
    const starterIds=Array.isArray(hero.starterItems)?hero.starterItems:[];
    const starter=starterIds.map(id=>byId(state.items,id)).find(Boolean)||firstBasicComponent(items[0]);
    const coreIds=Array.isArray(hero.coreItems)?hero.coreItems:[];
    const coreItems=coreIds.map(id=>byId(state.items,id)).filter(Boolean);
    const isChogath=baseIdOf(hero)==='chogath';
    const secondTierBoot=isChogath
      ? (boots.find(x=>Number(x?.tier)===3 || x?.stage==='三級鞋')||boots[0]||null)
      : (resolveTier2Boot(boots[0])||boots[0]||null);
    const finalBoot=boots.find(x=>Number(x?.tier)===3 || x?.stage==='三級鞋')||secondTierBoot;
    const sixItems=[...items.slice(0,5),finalBoot].filter(Boolean).slice(0,6);

    function circleItem(item){
      if(!item) return '';
      return `<div class="yone-item">
        <div class="yone-item-circle">${buildMiniCard(item)}</div>
        <small>${safeText(item.name)}</small>
      </div>`;
    }

    return `<section class="hero-section yone-structured-build">
      <div class="hero-section-title"><h3>裝備配置</h3><span>Build</span></div>

      <div class="yone-build-top">
        <div class="yone-build-group">
          <strong>起手裝備</strong>
          ${circleItem(starter)}
        </div>
        <div class="yone-build-group">
          <strong>${isChogath?'三級鞋':'鞋子'}</strong>
          ${circleItem(secondTierBoot)}
          ${finalBoot&&finalBoot.id!==secondTierBoot?.id?`<small>升級後</small>${circleItem(finalBoot)}`:''}
        </div>
        <div class="yone-build-group core">
          <strong>核心三件裝</strong>
          <div class="yone-core-items">${coreItems.map(circleItem).join('')}</div>
        </div>
      </div>

      <div class="yone-six-build">
        <div class="yone-subheading">六件裝備</div>
        <div class="yone-six-grid">${sixItems.map(circleItem).join('')}</div>
      </div>
    </section>`;
  }

  function renderStructuredMatchups(hero){
    if(!hero.matchups?.good?.length&&!hero.matchups?.bad?.length&&!hero.matchups?.conditional?.length) return `<section class="hero-section"><div class="hero-section-title"><h3>對局</h3></div><p>${hero.matchupReview113?'本輪已複核，但沒有足夠依據列出特定優劣對手，暫不補造名單。':'對局優劣仍待實戰校正。'}</p>${hero.matchupReview113?`<p class="matchup-review-note">${safeText(hero.matchupReview113.note)}</p>`:''}${hero.matchupNotes?.length?`<details class="matchup-review-details"><summary>展開對局應對重點</summary>${hero.matchupNotes.map(n=>`<p><b>${safeText(n.title)}</b><br>${safeText(n.text)}</p>`).join('')}</details>`:''}</section>`;
    return `<section class="hero-section">
      <div class="hero-section-title"><h3>對局</h3><span>${hero.matchupReview113?'7.3 機制複核 · 非勝率':'Matchup'}</span></div>
      <div class="matchup-grid yone-no-ban">
        <div class="matchup-box good">
          <span>${hero.matchupReview113?'較有利條件':'較好打'}</span>
          <div>${(hero.matchups?.good||[]).map(matchupChip).join('')||'暫無固定名單'}</div>
        </div>
        <div class="matchup-box bad">
          <span>${hero.matchupReview113?'需注意的對手':'較難打'}</span>
          <div>${(hero.matchups?.bad||[]).map(matchupChip).join('')||'暫無固定名單'}</div>
        </div>
      </div>
      ${hero.matchups?.conditional?.length?`<p class="matchup-review-note"><strong>看時機出手</strong>　${hero.matchups.conditional.map(safeText).join('、')}，請展開下方應對重點。</p>`:''}
      ${hero.matchupReview113?`<p class="matchup-review-note">${safeText(hero.matchupReview113.note)}</p>`:''}
      ${hero.matchupNotes?.length?`<details class="matchup-review-details"><summary>展開對局應對重點</summary>${hero.matchupNotes.map(n=>`<p><b>${safeText(n.title)}</b><br>${safeText(n.text)}</p>`).join('')}</details>`:''}
    </section>`;
  }

  function renderSuitableSupports(hero){
    const pairs=Array.isArray(hero.suitableSupports)?hero.suitableSupports:[];
    if(hero.roleId!=='duo' || !pairs.length) return '';
    return `<section class="hero-section duo-support-section">
      <div class="hero-section-title"><h3>合適輔助</h3><span>Support Synergy</span></div>
      <div class="duo-support-grid">${pairs.map(pair=>`<article class="duo-support-card">${matchupChip(pair.name)}<p>${safeText(pair.reason)}</p></article>`).join('')}</div>
    </section>`;
  }


  function renderMatchupAdjustments(hero){
    const config=hero?.matchupAdjustments;
    const situations=Array.isArray(config?.situations)?config.situations:[];
    if(!situations.length) return '';

    function assetCard(type,id,side){
      const source=type==='rune'?state.runes:state.items;
      const asset=byId(source,id);
      if(!asset) return `<div class="matchup-adjust-asset missing"><span>${side==='from'?'原配置':'調整後'}</span><strong>資料待補</strong></div>`;
      return `<div class="matchup-adjust-asset ${side}">
        <span>${side==='from'?'原配置':'調整後'}</span>
        ${safeIcon(asset)?`<img src="${safeIcon(asset)}" alt="${safeText(asset.name)}" loading="lazy">`:''}
        <strong>${safeText(asset.name)}</strong>
      </div>`;
    }

    function renderChange(change){
      return `<article class="matchup-adjust-change">
        <div class="matchup-adjust-change-head"><b>${safeText(change.title)}</b><span>${change.type==='rune'?'符文調整':'裝備調整'}</span></div>
        <div class="matchup-adjust-swap">
          ${assetCard(change.type,change.fromId,'from')}
          <i aria-hidden="true">→</i>
          ${assetCard(change.type,change.toId,'to')}
        </div>
        <p><b>什麼時候換：</b>${safeText(change.condition)}</p>
        <p><b>為什麼：</b>${safeText(change.reason)}</p>
      </article>`;
    }

    return `<section class="hero-section matchup-adjust-section">
      <div class="hero-section-title"><h3>對局調整</h3><span>Adaptive Build</span></div>
      <p class="matchup-adjust-intro">${safeText(config.intro)}</p>
      <div class="matchup-adjust-tabs" role="tablist" aria-label="${safeText(hero.name)}對局調整情境">
        ${situations.map((x,i)=>`<button type="button" class="matchup-adjust-tab ${i===0?'active':''}" data-adjustment-target="${safeText(x.id)}" role="tab" aria-selected="${i===0?'true':'false'}"><span>${safeText(x.icon)}</span><b>${safeText(x.label)}</b></button>`).join('')}
      </div>
      <div class="matchup-adjust-panels">
        ${situations.map((x,i)=>`<article class="matchup-adjust-panel ${i===0?'active':''}" data-adjustment-panel="${safeText(x.id)}" ${i===0?'':'hidden'}>
          <div class="matchup-adjust-panel-head"><strong>${safeText(x.icon)} ${safeText(x.label)}</strong><span>優先度：${safeText(x.priority)}</span></div>
          <p class="matchup-adjust-trigger"><b>適用情況：</b>${safeText(x.trigger)}</p>
          ${Array.isArray(x.changes)&&x.changes.length?`<div class="matchup-adjust-change-list">${x.changes.map(renderChange).join('')}</div>`:`<div class="matchup-adjust-nochange"><b>✓ ${safeText(x.keepTitle||'維持標準配置')}</b><p>${safeText(x.keepText)}</p></div>`}
          ${Array.isArray(x.changes)&&x.changes.length&&x.keepText?`<div class="matchup-adjust-keep"><b>${safeText(x.keepTitle)}</b><p>${safeText(x.keepText)}</p></div>`:''}
          ${x.warning?`<div class="matchup-adjust-warning"><b>注意：</b>${safeText(x.warning)}</div>`:''}
        </article>`).join('')}
      </div>
    </section>`;
  }

  function bindMatchupAdjustments(root=document){
    const tabs=$$('.matchup-adjust-tab',root);
    if(!tabs.length) return;
    tabs.forEach(tab=>tab.addEventListener('click',()=>{
      const target=tab.dataset.adjustmentTarget;
      tabs.forEach(x=>{ const active=x===tab; x.classList.toggle('active',active); x.setAttribute('aria-selected',active?'true':'false'); });
      $$('.matchup-adjust-panel',root).forEach(panel=>{
        const active=panel.dataset.adjustmentPanel===target;
        panel.classList.toggle('active',active);
        panel.hidden=!active;
      });
    }));
  }


  function resetHeroDetailScroll(){
    const goTop=()=>{
      window.scrollTo(0,0);
      document.documentElement.scrollTop=0;
      document.body.scrollTop=0;
      const content=$('#heroContent');
      if(content) content.scrollTop=0;
    };
    goTop();
    requestAnimationFrame(()=>requestAnimationFrame(goTop));
    setTimeout(goTop,40);
  }

  function renderPatch73fReview(hero){
    const r=hero.patch73fReview,l=hero.logicReview127;if(!r)return '';
    const groups=(hero.patch73fNumbers||[]).map(g=>`<h4>${safeText(g.title)}</h4>${g.rows.map(x=>`<p>${safeText(x.label)}：${safeText(x.before)} → <strong>${safeText(x.after)}</strong></p>`).join('')}`).join('');
    const fields=l?[['roleTask','位置任務'],['build','配裝取捨'],['runes','符文觸發'],['spells','召喚師技能'],['skills','技能加點'],['matchups','對局條件']].map(([k,label])=>`<h4>${label}</h4><p>${safeText(l[k])}</p>`).join(''):'';
    const pending=editorialChecks(hero).filter(c=>c.status==='pending').map(c=>`<aside class="editorial-pending" data-review-field="${safeText(c.field)}" data-review-status="pending"><strong>待確認｜${safeText(c.title)}</strong><p>${safeText(c.detail)}</p></aside>`).join('');
    return `<details class="hero-section"><summary><strong>7.3f 歷史複核${l?.confidence==='low'?' · 保守暫定':''}</strong></summary><p>${safeText(r.tierReason)}</p>${fields}${groups}${(r.itemNotes||[]).map(t=>`<p>${safeText(t)}</p>`).join('')}${pending}<p>${safeText(r.scope)}</p><a href="../pages/review-7-3f.html">全英雄複核紀錄</a></details>`;
  }
  function renderPatch73eReview(hero){
    const r=hero.patch73eReview;if(!r)return '';
    return `<details class="hero-section"><summary><strong>7.3e 校正重點（點開查看）</strong></summary><p>Tier：${safeText(r.tierBefore)} → ${safeText(r.tierAfter)}。${safeText(r.tierReason)}</p><p>${safeText(r.build)}</p><p>${safeText(r.runes)}</p><p>${safeText(r.spells)}</p><p>${safeText(r.scope)}</p><p><a href="../pages/review-7-3e.html">本輪全部核對紀錄</a></p></details>`;
  }
  function renderPatch73dReview(hero){
    const r=hero.patch73dReview;
    if(!r)return '';
    const groups=(hero.patch73dNumbers||[]).map(g=>`<h4>${safeText(g.title)}</h4>${(g.rows||[]).map(x=>`<p>${safeText(x.label)}：${safeText(x.before)} → <strong>${safeText(x.after)}</strong></p>`).join('')}`).join('');
    return `<details class="hero-section"><summary><strong>7.3d 校正重點（點開查看）</strong></summary><p>本頁已核對7.3d官方差異與配置參照；保留有依據的既有搭配，不以版本號自動升降Tier。</p>${groups}<p>${safeText(r.itemNote||'')}</p><p>${safeText(r.reason||r.summary||r.note||'')}</p><p><a href="../summoners-rift.html#official-73d">完整公告與裝備數值</a></p></details>`;
  }
  function renderPatchReview(hero){
    const r=hero.editorialReview;
    if (['v131','v133','v135'].includes(r?.version)) return hero.patch73bReview ? renderPatch73bFirstPassReview(hero) : '';
    if(['v126','v127'].includes(r?.version))return '';
    if(!r)return renderPatch73bFirstPassReview(hero);
    const officialUrl='https://wildrift.leagueoflegends.com/zh-tw/news/game-updates/wild-rift-patch-notes-7-3b/';
    const groups=(hero.patch73bNumbers||[]).map(g=>`<section class="patch-numeric-group"><h4>${reviewText(g.title)}</h4><div class="patch-numeric-scroll"><table><thead><tr><th scope="col">項目</th><th scope="col">調整前</th><th scope="col">7.3b 調整後</th></tr></thead><tbody>${g.rows.map(x=>`<tr><th scope="row">${reviewText(x.label)}</th><td>${reviewText(x.before)}</td><td>${reviewText(x.after)}</td></tr>`).join('')}</tbody></table></div></section>`).join('');
    const checks=editorialChecks(hero);
    const checkLabels={resolved:'已修正',confirmed:'已核對',pending:'待確認'};
    const checkList=checks.length?`<details class="editorial-checks"><summary>逐項核對紀錄（${checks.length} 項）</summary><div>${checks.map(check=>`<article class="editorial-check ${check.status==='pending'?'is-pending':''}" data-review-field="${reviewText(check.field)}" data-review-status="${reviewText(check.status)}"><strong><span>${reviewText(checkLabels[check.status]||'核對紀錄')}</span> ${reviewText(check.title)}</strong><p>${reviewText(check.detail)}</p>${reviewSourceLinks(check.sources)?`<p class="hero-review-source-links">${reviewSourceLinks(check.sources)}</p>`:''}</article>`).join('')}</div></details>`:'';
    const fields=[['tier','本站評級'],['build','出裝順序'],['runes','符文取捨'],['spells','召喚師技能'],['skills','技能加點'],['mechanics','機制與連招'],['matchups','對局與情境']];
    return `<details class="hero-section hero-patch-review patch73b-review editorial-review-v118"><summary><span>7.3b 校正重點 · 本站評級與推薦</span><span class="patch-review-toggle"><span class="patch-review-expand">展開</span><span class="patch-review-collapse">收合</span><i aria-hidden="true">⌄</i></span></summary><div class="patch-review-body"><small>本站校正 · ${reviewText(r.date)} · ${reviewText(r.version)}</small>
      <p class="hero-review-scope">評級與配置屬本站編輯建議，不是官方 Tier 或勝率排名。未解決的疑點只標在對應項目，並不代表整份攻略未完成。</p>
      ${r.limitation?`<p>${reviewText(r.limitation)}</p>`:''}
      <p class="hero-review-source"><b>參考資料標示版本：</b>${reviewText(r.sourcePatch||'未標示')}。來源版本與本頁校正版本分開列示。</p>
      ${fields.filter(([key])=>r[key]?.reason).map(([key,label])=>`<section class="editorial-field" data-editorial-field="${key}"><p><b>${label}${key==='tier'?` ${reviewText(hero.tier)}`:''}：</b>${reviewText(r[key].reason)}</p>${r[key].status==='conditional-recommendation'?'<p class="editorial-condition">此配置有適用條件，請搭配上方理由與下方情境換裝使用。</p>':''}${renderEditorialWarnings(hero,key)}</section>`).join('')}
      ${checks.some(check=>check.status==='pending')?`<p class="editorial-pending-summary">仍有 ${checks.filter(check=>check.status==='pending').length} 項資料待確認，細節見下方逐項核對紀錄及相關技能旁的提示。</p>`:''}
      ${checkList}
      ${groups?`<div class="patch-numeric"><h3>官方 7.3b 數值調整</h3>${groups}</div>`:'<p>官方 7.3b 公告未直接調整此英雄的數值；本頁的配置與分路評級仍按版本環境作本站判斷。</p>'}
      ${reviewSourceLinks(r.sources)?`<p class="hero-review-source-links"><b>校正參考：</b>${reviewSourceLinks(r.sources)}</p>`:''}
      <p><a href="${officialUrl}" target="_blank" rel="noopener noreferrer">Riot 官方 7.3b 公告 ↗</a> · <a href="../summoners-rift.html#updates">查看全站更新</a></p>
      ${renderPatch73bFirstPassReview(hero)}</div></details>`;
  }

  function renderPatch73bFirstPassReview(hero){
    const r=hero.patch73bReview;
    if(!r)return `<p class="hero-review-scope">此頁尚未載入 7.3b 校正紀錄，請重新整理後查看；以下保留較早版本紀錄。</p>${renderPatch73aReview(hero)}`;
    const officialUrl='https://wildrift.leagueoflegends.com/zh-tw/news/game-updates/wild-rift-patch-notes-7-3b/';
    const groups=(hero.patch73bNumbers||[]).map(g=>`<section class="patch-numeric-group"><h4>${safeText(g.title)}</h4><div class="patch-numeric-scroll"><table><thead><tr><th scope="col">項目</th><th scope="col">調整前</th><th scope="col">7.3b 調整後</th></tr></thead><tbody>${g.rows.map(x=>`<tr><th scope="row">${safeText(x.label)}</th><td>${safeText(x.before)}</td><td>${safeText(x.after)}</td></tr>`).join('')}</tbody></table></div></section>`).join('');
    const sources=[r.source,...(r.sources||[])].map(source=>typeof source==='string'?{url:source}:source).filter(source=>/^https:\/\//.test(source?.url||''));
    const referenceSources=sources.filter((source,index)=>source.url!==officialUrl&&sources.findIndex(s=>s.url===source.url)===index);
    const referenceLinks=referenceSources.map(source=>{
      const host=new URL(source.url).hostname.replace(/^www\./,'');
      const label=source.label||source.title||(host==='wildriftfire.com'?'WildRiftFire 攻略參考':host==='wildrift.leagueoflegends.com'?'Riot 公開資料':host+' 參考資料');
      return `<a href="${safeText(source.url)}" target="_blank" rel="noopener noreferrer">${safeText(label)} ↗</a>`;
    }).join(' · ');
    const firstWave=hero.patch73bFirstWaveReview;
    const firstWaveHistory=firstWave?`<details class="hero-patch-review"><summary>7.3b 官方數值首波紀錄（v116）</summary><div class="patch-review-body"><small>${safeText(firstWave.date)}</small><p>${safeText(firstWave.limitation)}</p>${(firstWave.notes||[]).map(note=>`<p>${safeText(note)}</p>`).join('')}<p>本段保留首波完成時的範圍；目前配置與評級以上方最新校正為準。</p></div></details>`:'';
    return `<details class="hero-section hero-patch-review ${hero.editorialReview?'patch73b-first-pass-history':'patch73b-review'}"><summary><span>${hero.editorialReview?'7.3b 第一輪歷史（v117）':'7.3b 校正重點'}</span><span class="patch-review-toggle"><span class="patch-review-expand">展開</span><span class="patch-review-collapse">收合</span><i aria-hidden="true">⌄</i></span></summary><div class="patch-review-body">${hero.editorialReview?'<p class="hero-review-warning">以下保留第一輪當時的評級、配置理由與來源；現行推薦以上方 v118 校正及本頁配置為準。</p>':''}<small>全英雄首輪校正 · ${safeText(r.date)} · ${safeText(r.version)}</small>
      <p class="hero-review-scope">${safeText(r.limitation)}</p>
      <p class="hero-review-source"><b>參考攻略標示版本：</b>${safeText(r.sourcePatch||'未標示')}${r.referenceRole?` · 參考分路：${safeText(r.referenceRole)}`:''}。本頁另依官方 7.3b 差異與此分路需求作編輯校正，參考版本不等於本頁版本。</p>
      ${[['評級判斷',r.tierReason],['出裝順序',r.buildReason],['符文取捨',r.runeReason],['召喚師技能',r.spellReason],['技能加點',r.skillReason],['機制與連招',r.mechanicsReason],['對局與情境',r.matchupReason]].filter(([,value])=>value).map(([label,value])=>`<p><b>${label}：</b>${safeText(value)}</p>`).join('')}
      ${(r.notes||[]).map(x=>`<p>${safeText(x)}</p>`).join('')}
      ${hero.editorialReview?'':groups?`<div class="patch-numeric"><h3>官方 7.3b 數值調整</h3>${groups}</div>`:'<p>官方 7.3b 公告未直接調整此英雄的數值；本輪仍檢查裝備、符文、加點、機制與分路配置。</p>'}
      ${referenceLinks?`<p class="hero-review-source-links"><b>配置與機制參考：</b>${referenceLinks}</p>`:''}
      <p><a href="${officialUrl}" target="_blank" rel="noopener noreferrer">Riot 官方 7.3b 公告 ↗</a> · <a href="../summoners-rift.html#updates">查看全站更新</a></p>
      ${firstWaveHistory}${renderPatch73aReview(hero)}</div></details>`;
  }

  function renderPatch73aReview(hero){
    const r=hero.patch73aReview;
    if(!r) return renderPreviousPatchReview(hero);
    const groups=(hero.patch73aNumbers||[]).map(g=>`<section class="patch-numeric-group"><h4>${safeText(g.title)}</h4><div class="patch-numeric-scroll"><table><thead><tr><th scope="col">項目</th><th scope="col">調整前</th><th scope="col">7.3a 調整後</th></tr></thead><tbody>${g.rows.map(x=>`<tr><th scope="row">${safeText(x.label)}</th><td>${safeText(x.before)}</td><td>${safeText(x.after)}</td></tr>`).join('')}</tbody></table></div></section>`).join('');
    const as=hero.patch73aAttackSpeed;
    return `<details class="hero-section hero-patch-review">
      <summary><span>7.3a 校正重點（歷史紀錄）</span><span class="patch-review-toggle"><span class="patch-review-expand">展開</span><span class="patch-review-collapse">收合</span><i aria-hidden="true">⌄</i></span></summary>
      <div class="patch-review-body"><p class="hero-review-warning">以下依 7.3a 當時版本保留；目前配置、評級與重疊數值以上方 7.3b 校正為準。</p><small>第一次校正 · ${safeText(r.date)} · ${safeText(r.version)}</small>
      <p class="hero-review-scope">${safeText(r.limitation)}</p>
      <p><b>評級判斷：</b>${safeText(r.tierReason)}</p>
      <p><b>出裝順序：</b>${safeText(r.buildReason)}</p>
      <p><b>符文取捨：</b>${safeText(r.runeReason)}</p>
      <p><b>召喚師技能：</b>${safeText(r.spellReason)}</p>
      <p><b>技能加點：</b>${safeText(r.skillReason)}</p>
      ${r.jungleChange?'<p>重擊野怪燃燒：每秒基礎30–198 → 22–162；主動600／1000／1400真實傷害不變。</p>':''}
      ${groups?`<div class="patch-numeric"><h3>官方7.3a數值調整</h3>${groups}</div>`:'<p>本次公告未直接調整此英雄技能；仍已檢查裝備、符文引用及分路配置。</p>'}
      ${as?`<section class="patch-numeric-group"><h4>7.3a 現行攻速參數</h4><dl>${as.rows.map(x=>`<dt>${safeText(x.label)}</dt><dd>${safeText(x.value)}</dd>`).join('')}</dl><p>${safeText(as.note)}</p></section>`:''}
      <p><a href="${safeText(r.source)}" target="_blank" rel="noopener noreferrer">Riot 官方7.3a公告 ↗</a> · <a href="../summoners-rift.html#updates">查看全站更新</a></p>
      ${renderPreviousPatchReview(hero)}
      </div></details>`;
  }

  function renderPreviousPatchReview(hero){
    const r=hero.patch73Review;
    if(!r) return '';
    const numbers=(hero.patch73Numbers||[]).map(group=>`<section class="patch-numeric-group"><h4>${safeText(group.title)}</h4><div class="patch-numeric-scroll"><table><thead><tr><th scope="col">項目</th><th scope="col">調整前</th><th scope="col">7.3 調整後</th></tr></thead><tbody>${group.rows.map(row=>`<tr><th scope="row">${safeText(row.label)}</th><td>${safeText(row.before||'—')}</td><td>${safeText(row.after||'—')}</td></tr>`).join('')}</tbody></table></div></section>`).join('');
    const audit=hero.officialReview114;
    const attack=hero.patch73AttackSpeed;
    const attackTable=attack?`<section class="patch-numeric-group"><h4>攻速資料（官方 7.3 附錄）</h4><div class="patch-numeric-scroll"><table><thead><tr><th scope="col">項目</th><th scope="col">7.3 列示值</th></tr></thead><tbody>${attack.rows.map(row=>`<tr><th scope="row">${safeText(row.label)}</th><td>${safeText(row.value)}</td></tr>`).join('')}</tbody></table></div><p><small>${safeText(attack.note)}</small></p></section>`:'';
    return `<details class="hero-section hero-patch-review">
      <summary><span>7.3 校正紀錄（歷史）</span><span class="patch-review-toggle"><span class="patch-review-expand">展開</span><span class="patch-review-collapse">收合</span><i aria-hidden="true">⌄</i></span></summary>
      <div class="patch-review-body"><p class="hero-review-warning">以下為7.3歷史紀錄；出裝、符文、Tier及重疊數值請以上方較新版本內容為準。</p><small>${audit?'公開資料已校正 · '+audit.date:hero.tierReview113||r.version==='v113'?'已複核':'首輪'} · 評級暫定</small>
      ${audit?`<p class="hero-review-scope">${safeText(audit.note)}</p><p><a href="${audit.patchSource}" target="_blank" rel="noopener noreferrer">官方 7.3 公告</a> · <a href="${audit.source}" target="_blank" rel="noopener noreferrer">英雄技能來源</a></p>`:''}
      ${audit?.sourceConflict?`<p class="hero-review-scope">${safeText(audit.sourceConflict.note)} <a href="${audit.sourceConflict.url}" target="_blank" rel="noopener noreferrer">交叉核對來源</a></p>`:''}
      ${audit?.warning?`<p class="hero-review-warning">${safeText(audit.warning)}</p>`:''}
      <p><b>出裝順序：</b>${safeText(r.buildReason)}</p>
      <p><b>符文取捨：</b>${safeText(r.runeReason)}</p>
      <p><b>召喚師技能：</b>${safeText(r.spellReason)}</p>
      <p><b>技能加點：</b>${safeText(r.skillReason)}</p>
      <p><b>評級判斷：</b>${safeText(r.tierReason)}</p>
      <p><small>${safeText(r.matchupBasis)}</small></p>
      ${numbers?`<div class="patch-numeric"><h3>官方 7.3 數值調整</h3>${numbers}</div>`:''}
      ${attackTable}
      </div>
    </details>`;
  }

  function renderBuildVariants(hero){
    if(!hero.buildVariants?.length)return '';
    return `<section class="hero-section"><div class="hero-section-title"><h3>情境完整配置</h3></div>${hero.buildVariants.map(v=>`<details><summary>${safeText(v.title)}</summary><p>${safeText(v.when)}</p><div class="build-groups">${buildSet('五件成裝','整套擇一使用',v.items.map(id=>buildMiniCard(byId(state.items,id))).join(''),'final-group')}</div><p>鞋子：${(v.boots||hero.boots).map(id=>safeText(byId(state.items,id).name)).join(' → ')}</p><p>符文：${v.runes.map(id=>safeText(byId(state.runes,id).name)).join(' ／ ')}</p><p>召喚師技能：${v.spells.map(id=>safeText(byId(state.spells,id).name)).join(' ／ ')}</p><p>${safeText(v.note)}</p></details>`).join('')}</section>`;
  }

  function renderDetail(){
    const resolvedHeroId=resolveHeroId(state.heroId);
    if(resolvedHeroId && resolvedHeroId!==state.heroId){ state.heroId=resolvedHeroId; syncUrl('detail',0); }
    const hero=state.heroes.find(h=>h.id===state.heroId);
    if(!hero){ state.heroId=''; syncUrl('list',0); renderOverview(); return; }
    $('.hero-page')?.setAttribute('data-view','detail');
    setHeroDetailSeo(hero);
    const runes=(hero.runes||[]).map(id=>byId(state.runes,id));
    const items=(hero.items||[]).map(id=>byId(state.items,id));
    const boots=(hero.boots||[]).map(id=>byId(state.items,id));
    const spells=(hero.spells||[]).map(id=>byId(state.spells,id));
    const tags=(hero.tags||[]).map(t=>`<span>${t}</span>`).join('');
    const catalogHero=catalogHeroByBaseId(baseIdOf(hero));
    const profiles=(catalogHero?.roles||[]).map(role=>state.heroes.find(x=>x.id===role.detailHeroId)).filter(Boolean);
    const laneSwitch=profiles.length>1?`<div class="hero-lane-switch">${profiles.map(x=>`<button data-profile="${x.id}" class="${x.id===hero.id?'active':''}">${roleNames[x.roleId]||x.role}</button>`).join('')}</div>`:'';
    const runeHTML=runes.map((x,i)=>`<div class="hero-rune-card ${i===0?'keystone':''}">${x?`${safeIcon(x)?`<img src="${safeIcon(x)}" alt="${x.name}">`:'<span class="rune-text-icon" aria-hidden="true">速</span>'}<div><small>${i===0?'關鍵符文':'副符文'}</small><strong>${x.name}</strong><p>${x.removedPatch?'7.3 已移除，這份配置待更新':(x.tag||'')}</p></div>`:'<span>資料待補</span>'}</div>`).join('');
    const spellHTML=spells.map(x=>buildMiniCard(x,'spell')).join('');
    const starter=firstBasicComponent(items[0]);
    const starterHTML=buildMiniCard(starter,'starter');
    const coreHTML=items.slice(0,3).map((x,i)=>`<div class="hero-build-slot"><b>${i+1}</b>${buildMiniCard(x)}</div>`).join('');
    const bootHTML=boots.map((x,i)=>`<div class="hero-build-slot boot"><b>${i===0?'II':'III'}</b>${buildMiniCard(x,'boot')}</div>`).join('<div class="build-arrow">→</div>');
    const finalHTML=[...items.slice(0,5),boots[1]].map((x,i)=>`<div class="hero-build-slot final"><b>${i<5?i+1:'III'}</b>${buildMiniCard(x,i===5?'boot':'item')}</div>`).join('');
    const abilities = Array.isArray(hero.abilities) ? hero.abilities : [];
    const passive = abilities.find(x=>x.key==='P');
    const activeAbilities = abilities.filter(x=>x.key!=='P');
    const abilityHTML = activeAbilities.map(x=>`<div class="ability-card ability-${(x.key||'').toLowerCase()}"><div class="ability-head">${abilityMedia(x)}<div><small>${safeText(x.label)}</small><strong>${safeText(x.title)}</strong></div></div>${abilityVariants(x)}<p>${safeText(x.summary)}</p>${renderEditorialWarnings(hero,`ability:${x.key}`)}</div>`).join('');

    const useStructuredYone=['structured-yone-v38','structured-baron-v40'].includes(hero.detailTemplate);

    const defaultBuildSection=`<section class="hero-section"><div class="hero-section-title"><h3>裝備配置</h3><span>Build Path</span></div><div class="build-groups">${buildSet('起手裝備','開局優先',starterHTML,'starter-group')}${buildSet('三件核心裝備','核心成形',coreHTML,'core-group')}${buildSet('鞋子','二級 → 三級',`<div class="hero-boot-path">${bootHTML}</div>`,'boots-group')}${buildSet('完整成裝','5 件裝備＋三級鞋',finalHTML,'final-group')}</div></section>`;

    const quickSkillSection=useStructuredYone
      ? `<section class="hero-section yone-structured-skills" id="hero-skill-order"><div class="hero-section-title"><h3>技能加點</h3><span>Lv.1 ～ Lv.15</span></div>${hero.skillSequence?.length?renderStructuredSkillGrid(hero):`<p>${safeText(hero.skillOrder)}；大絕可升時優先。逐級加點待確認。</p>`}${hero.skillSequenceNote?`<p>${safeText(hero.skillSequenceNote)}</p>`:''}</section>`
      : `<section class="hero-section" id="hero-skill-order"><div class="hero-section-title"><h3>技能優先級</h3><span>Skill Priority</span></div>${renderSkillPriority(hero)}<div class="hero-section-title"><h3>技能加點</h3><span>Lv.1 ～ Lv.15</span></div>${renderSkillGrid(hero)}</section>`;

    const defaultSkillSection=`
      ${passive?`<section class="hero-section"><div class="hero-section-title"><h3>被動</h3><span>Passive</span></div><div class="passive-feature">${abilityMedia(passive,'passive-icon-placeholder')}<div><small>${safeText(passive.label)}</small><strong>${safeText(passive.title)}</strong>${abilityVariants(passive)}<p>${safeText(passive.summary)}</p>${renderEditorialWarnings(hero,'ability:P')}</div></div></section>`:''}
      <section class="hero-section"><div class="hero-section-title"><h3>技能介紹</h3><span>Q / W / E / R</span></div><div class="ability-grid">${abilityHTML}</div></section>`;

    const defaultMatchupSection=`<section class="hero-section"><div class="hero-section-title"><h3>對局</h3><span>Matchup</span></div><div class="matchup-grid"><div class="matchup-box good"><span>較好打</span><div>${hero.matchups.good.map(matchupChip).join('')||'暫無固定名單'}</div></div><div class="matchup-box bad"><span>較難打</span><div>${hero.matchups.bad.map(matchupChip).join('')||'暫無固定名單'}</div></div><div class="matchup-box ban"><span>優先 Ban</span><div>${matchupChip(hero.matchups.ban)}</div></div></div></section>`;

    const buildSection=useStructuredYone
      ? renderStructuredBuildSection(hero,items,boots)
      : defaultBuildSection;
    const skillSection=useStructuredYone
      ? renderStructuredSkillSection(hero)
      : defaultSkillSection;
    const matchupSection=useStructuredYone
      ? renderStructuredMatchups(hero)
      : defaultMatchupSection;
    const suitableSupportSection=renderSuitableSupports(hero);
    const matchupAdjustmentSection=renderMatchupAdjustments(hero);
    const reviewHistory=[window.WRGReview130?.render(hero.patch73iReview,hero.patch73iNumbers)||'',window.WRGReview130?.render(hero.patch73hReview,hero.patch73hNumbers)||'',(window.WRGReview130?.render(hero.patch73gReview,hero.patch73gNumbers)||'').replace(' open data-review-patch=', ' data-review-patch='),renderPatch73fReview(hero),renderPatch73eReview(hero),renderPatch73dReview(hero),renderPatchReview(hero)].join('');

    $('#heroContent').innerHTML=`
      <div class="hero-detail-toolbar"><button id="backToTier" class="hero-back-button">← 返回 ${state.role==='all'?'ALL 英雄列表':roleNames[state.role]+' Tier 總覽'}</button><div class="hero-detail-actions">${laneSwitch}${favoriteButtonHTML(baseIdOf(hero),hero.name,true)}<button id="shareHeroGuide" class="hero-share-button" type="button">分享攻略</button></div></div>
      <section class="hero-profile">
        <section class="hero-profile-hero">
          ${hero.avatar ? `<img class="hero-avatar hero-avatar-image" src="${hero.avatar}" alt="${hero.name}" loading="lazy" data-hero-fallback data-fallback-letter="${hero.name.slice(0,1)}" data-fallback-class="hero-avatar hero-avatar-placeholder">` : `<div class="hero-avatar hero-avatar-placeholder"><span>${hero.name.slice(0,1)}</span></div>`}
          <div class="hero-title-block"><div class="hero-title-row"><h2>${hero.name}</h2><span class="tier-badge-large" title="本站評級，非官方排名${tierEvidencePending(hero)?'；此分路評級依據待補':''}">${hero.tier}</span>${(hero.provisional || hero.patch73gReview?.confidence==='low')?'<span class="tier-evidence-note">保守暫定</span>':''}${tierEvidencePending(hero)?'<span class="tier-evidence-note" data-review-field="tier" data-review-status="pending" title="此分路評級依據待補，詳細理由見校正重點">評級依據待補</span>':''}</div><div class="hero-en">${hero.enName} · ${hero.role} · ${hero.editorialReview?`${hero.patch||'7.3i'} 校正／本站評級`:'本站評級／最新校正紀錄尚未載入'}</div><div class="hero-position">${hero.position}</div><div class="hero-tags">${tags}</div></div>
        </section>
        <section class="hero-summary-box"><span>一句話玩法</span><p>${hero.summary}</p></section>
        <details class="hero-section hero-rating-details"><summary><span><b>綜合評分</b><small>${safeText(hero.patch||'7.3i')} · 本站評估 · 點擊展開</small></span><i>⌄</i></summary><div class="hero-ratings rating-details-body">${!Object.keys(hero.ratings||{}).length?'<p>目前提供保守暫定Tier與理由，細分星等尚未評定。</p>':renderRatings(hero)}</div></details>
        <section class="hero-section"><div class="hero-section-title"><h3>召喚師技能＋符文</h3><span>Summoner / Runes</span></div><div class="summoner-rune-layout"><div class="summoner-box"><div class="subsection-label">召喚師技能</div><div class="hero-spells">${spellHTML}</div></div><div class="rune-box"><div class="subsection-label">符文</div><div class="hero-runes">${runeHTML}</div></div></div></section>
        ${buildSection}
        ${hero.patch73iReview?.itemRefs && Object.keys(hero.patch73iReview.itemRefs).length ? `<details class="hero-section hero-gear-73i"><summary><strong>7.3i 裝備取捨</strong></summary>${(hero.itemAdvice73i||[]).map(t=>`<p>${safeText(t)}</p>`).join('')}</details>` : ''}
        ${quickSkillSection}
        ${matchupSection}
        ${suitableSupportSection}
        <details class="hero-section hero-extra-details"><summary><strong>完整技能說明${useStructuredYone?'與連招':''}</strong></summary>${skillSection}</details>
        ${renderBuildVariants(hero)}
        ${matchupAdjustmentSection}
        ${Array.isArray(hero.mechanics)&&hero.mechanics.length?`<section class="hero-section"><div class="hero-section-title"><h3>${hero.mechanicsTitle||'特殊機制'}</h3><span>Champion Mechanic</span></div><div class="stack-grid">${hero.mechanics.map(x=>`<div class="stack-card">${x.icon?`<img src="${x.icon}" alt="${x.title}" loading="lazy">`:''}${x.stacks!=null?`<strong>${x.stacks}</strong>`:''}<span>${x.title}</span><p>${x.text}</p></div>`).join('')}</div></section>`:''}
        <section class="hero-section"><div class="hero-section-title"><h3>實戰節奏</h3></div><div class="playstyle-timeline">${Object.entries(hero.playstyle).map(([k,v])=>`<div class="playstyle-step"><b>${k}</b><p>${v}</p></div>`).join('')}</div></section>
        ${reviewHistory?`<details class="hero-section hero-review-history"><summary><strong>版本校正與歷史紀錄</strong> <small>點擊展開</small></summary>${reviewHistory}</details>`:''}
        <div class="hero-source-note">${hero.sourceNote}</div>
      </section>`;

    bindHeroImageFallbacks($('#heroContent'));
    bindFavoriteButtons($('#heroContent'));
    bindMatchupAdjustments($('#heroContent'));

    window.WRGAuth?.recordHeroView({ guideId: hero.id, heroId: baseIdOf(hero), roleId: hero.roleId })
      .catch(error => console.warn('最近瀏覽紀錄寫入失敗', error));

    $('#shareHeroGuide')?.addEventListener('click',event=>shareHeroGuide(hero,event.currentTarget));

    $('#backToTier').addEventListener('click',()=>{
      if(history.state?.wrgHeroes && history.state.view==='detail') history.back();
      else { state.heroId=''; syncUrl('list',0); renderOverview(); restoreListScroll(0); }
    });
    $$('.hero-lane-switch button').forEach(btn=>btn.addEventListener('click',()=>{ const p=state.heroes.find(x=>x.id===btn.dataset.profile); if(!p) return; state.heroId=p.id; if(state.role!=='all') state.role=p.roleId; syncUrl('detail',0); render(); }));
    resetHeroDetailScroll();
  }

  function render(){ renderRoleTabs(); if(state.heroId){ renderFilterBar(); renderDetail(); } else renderOverview(); }

  async function init(){
    const intro=$('#heroPageIntro');
    if(intro){
      const compact=window.matchMedia('(max-width:800px)');
      const syncIntro=()=>{intro.open=!compact.matches;};
      syncIntro();
      if(compact.addEventListener) compact.addEventListener('change',syncIntro);
      else if(compact.addListener) compact.addListener(syncIntro);
    }
    window.WRGAuth?.subscribe(()=>syncFavoriteButtons(document));
    try{
      const [heroData,runeData,itemData,spellData,hweiProfile,currentItems]=await Promise.all([
        getJSON('../assets/data/heroes.json?v=135.0.0'), getJSON('../assets/data/runes.json?v=135.0.0'), getJSON('../assets/data/items.json?v=135.0.0'), getJSON('../assets/data/spells.json?v=135.0.0'), getJSON('../assets/data/hwei-profile.json?v=135.0.0'), getJSON('../assets/data/items-7.3.json?v=135.0.0')
      ]);
      state.heroes=heroData.heroes||heroData||[]; state.heroCatalog=Array.isArray(heroData.heroCatalog)?heroData.heroCatalog:catalogFromLegacyLaneTiers(heroData.laneTiers||{}); state.laneMeta=heroData.laneMeta||{}; state.runes=flattenRunes(runeData); state.items=[...normalizeItems(itemData),...normalizeItems(currentItems)]; state.spells=spellData;
      // Include Hwei's standalone guide with the same editorial review UI.
      if(!state.heroes.some(h=>h.id===hweiProfile.id)) state.heroes.push(hweiProfile);
      if(!state.heroCatalog.some(h=>h.id==='hwei')) state.heroCatalog.push({id:'hwei',name:'赫威',enName:'Hwei',aliases:['赫威','Hwei'],avatar:hweiProfile.avatar,roles:[{roleId:'mid',tier:hweiProfile.tier,origin:'native',detailHeroId:hweiProfile.id}]});

      const params=new URLSearchParams(location.search);
      const saved=history.state?.wrgHeroes?history.state:null;
      const validRoles=['baron','jungle','mid','duo','support','all'];
      if(saved){
        if(validRoles.includes(saved.role)) state.role=saved.role;
        state.query=String(saved.query||'');
        state.filter=normalizeFilter(state.role,saved.filter);
        state.heroId=saved.view==='detail'?resolveHeroId(String(saved.heroId||'')):'';
      }else{
        if(params.get('role') && validRoles.includes(params.get('role'))) state.role=params.get('role');
        state.query=String(params.get('q')||'');
        state.filter=normalizeFilter(state.role,params.get('filter'));
        const initialHero=resolveHeroId(String(params.get('hero')||''));
        if(initialHero){
          const detailUrl=buildUrl({heroId:initialHero});
          state.heroId='';
          history.replaceState(makeHistoryState('list',0),'',buildUrl({heroId:''}));
          state.heroId=initialHero;
          history.pushState(makeHistoryState('detail',0),'',detailUrl);
        }else{
          state.heroId='';
          syncUrl('list',0);
        }
      }

      $$('.hero-role-tab').forEach(btn=>btn.addEventListener('click',()=>{
        state.role=btn.dataset.role;
        state.filter='all';
        state.heroId='';
        syncUrl('list',0);
        render();
        restoreListScroll(0);
      }));

      const searchInput=$('#heroSearchInput');
      const searchClear=$('#heroSearchClear');
      if(searchInput){
        searchInput.value=state.query;
        searchInput.addEventListener('input',()=>{
          state.query=searchInput.value.trim();
          state.heroId='';
          syncUrl('list',window.scrollY);
          renderOverview();
        });
        searchInput.addEventListener('keydown',event=>{
          if(event.key==='Escape' && state.query){
            searchInput.value='';
            state.query='';
            syncUrl('list',window.scrollY);
            renderOverview();
          }
        });
      }
      if(searchClear) searchClear.addEventListener('click',()=>{
        state.query='';
        if(searchInput){ searchInput.value=''; searchInput.focus(); }
        syncUrl('list',window.scrollY);
        renderOverview();
      });

      let scrollTimer=0;
      window.addEventListener('scroll',()=>{
        if(state.heroId) return;
        window.clearTimeout(scrollTimer);
        scrollTimer=window.setTimeout(()=>syncUrl('list',window.scrollY),80);
      },{passive:true});

      window.addEventListener('popstate',event=>{
        const entry=event.state?.wrgHeroes?event.state:null;
        const urlParams=new URLSearchParams(location.search);
        if(entry){
          state.role=validRoles.includes(entry.role)?entry.role:'all';
          state.query=String(entry.query||'');
          state.filter=normalizeFilter(state.role,entry.filter);
          state.heroId=entry.view==='detail'?resolveHeroId(String(entry.heroId||'')):'';
          render();
          if(!state.heroId) restoreListScroll(entry.scrollY||0);
          return;
        }
        state.role=validRoles.includes(urlParams.get('role'))?urlParams.get('role'):'all';
        state.query=String(urlParams.get('q')||'');
        state.filter=normalizeFilter(state.role,urlParams.get('filter'));
        state.heroId=resolveHeroId(String(urlParams.get('hero')||''));
        render();
        if(!state.heroId) restoreListScroll(0);
      });

      render();
      if(!state.heroId) restoreListScroll(saved?.scrollY||0);
    }catch(err){
      console.error(err); $('#heroContent').innerHTML='<div class="hero-profile-empty">英雄資料載入失敗。<small>請確認網站是透過 HTTP / GitHub Pages 開啟。</small></div>';
    }
  }
  init();
})();
