"""Beta only. Run through build.py with lxml installed."""
import json,re
from html import escape
from lxml import html,etree
from urllib.parse import urljoin,urlsplit
def migrate(root,out,heroes):
 src=root.parent
 origin='https://www.wrguide.com'
 def read(f):return json.loads((src/f).read_text())
 def put(path,text):
  f=out/path.lstrip('/');f.parent.mkdir(exist_ok=True,parents=True);f.write_text(text)
 def doc(path):return html.parse(str(src/path.lstrip('/')),html.HTMLParser(encoding='utf-8'))
 def title(d):return ' '.join(''.join(d.xpath('//h1[1]//text()') or d.xpath('//title/text()')).split())
 def meta(path,t,desc=''):
  return '<title>'+escape(t)+'</title><link rel="canonical" href="'+origin+path+'"><meta name="description" content="'+escape(desc or t,quote=True)+'">'
 nav='<div class="readerNav"><a href="/">英雄攻略</a><a href="/articles/">原創文章</a><a href="/pages/patch.html">官方公告</a><a href="/pages/changelog.html">本站更新</a></div>'
 def wrap(path,t,body,desc=''):
  return '<!doctype html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="robots" content="noindex,nofollow">'+meta(path,t+'｜WRGuide',desc)+'<link rel="icon" href="/assets/images/brand/favicon.svg"><link rel="apple-touch-icon" href="/assets/images/brand/apple-touch-icon.png"><link rel="stylesheet" href="/theme.css"><link rel="stylesheet" href="/core.css"></head><body class="reader"><header><a href="/" class="brand">WRGUIDE</a><small>8.0　BETA 12.1</small></header>'+nav+'<main>'+body+'</main><footer><a href="/pages/privacy.html">隱私權</a>　<a href="/pages/terms.html">服務條款</a>　<a href="#">回頂端 ↑</a></footer></body></html>'
 index=(out/'index.html').read_text()
 def shell(path):
  name='激鬥峽谷攻略' if path=='/' else title(doc(path))
  put('index.html' if path=='/' else path,re.sub('<title>.*?</title>',lambda _:meta(path,name+'｜WRGuide'),index))
 app=['/','/aram.html','/aram-hero.html','/aram-augments.html','/summoners-rift.html']+['/pages/'+n+'.html' for n in ['items','runes','spells','heroes']]
 for path in app:shell(path)
 urls={k:[urlsplit(x).path for x in etree.parse(str(src/k)).xpath('//*[local-name()="loc"]/text()')] for k in ['sitemap.xml','sitemap-editorial.xml']}
 allpaths=set(sum(urls.values(),[]))
 share={'/share/heroes/'+i+'.html' for h in heroes for i in h['legacy'].values()}|{'/share/aram/'+h['id']+'.html' for h in heroes}
 old={'/'+str(p.relative_to(src)) for p in (src/'share').glob('*/*.html')}
 assert old==share,(old-share,share-old)
 conf=read('vercel.json')
 test=json.loads((out/'vercel.json').read_text())
 test['redirects']=[dict(x,permanent=False) for x in conf['redirects']]
 test['rewrites']=[]
 put('vercel.json',json.dumps(test,ensure_ascii=False))
 archive='/assets/data/logic-review-7.3f-v127.json'
 put(archive,(src/archive.lstrip('/')).read_text())
 articles=[]
 for path in sorted(allpaths-set(app)-{'/articles/'}):
  d=doc(path);t=title(d);isarticle=path.startswith('/articles/')
  main=d.xpath('//main')[0]
  for e in main.xpath('.//script|.//style|.//ins|.//iframe|.//noscript|.//form|.//button|.//input[not(@id="review-search")]|.//select|.//svg|.//img|.//nav|.//aside|.//textarea|.//*[@hidden]'):e.drop_tree()
  for e in list(main.iterdescendants()):
   if not isinstance(e.tag,str):continue
   href=e.get('href','');ident=e.get('id')
   classes=set(e.get('class','').split()) & {'review127-group','review127-record'}
   terms=e.get('data-champion-terms','')
   e.attrib.clear()
   if classes:e.set('class',' '.join(sorted(classes)))
   if terms:e.set('data-champion-terms',terms)
   if ident=='review-search':
    e.set('type','search');e.set('aria-label','搜尋校正紀錄');e.set('placeholder','搜尋英雄、位置或裝備')
   if ident=='review-count':e.set('role','status')
   if ident:e.set('id',ident)
   if e.tag=='a':
    u=urlsplit(urljoin(origin+path,href))
    if u.netloc in ['wrguide.com','www.wrguide.com','wild-rift-guide.vercel.app']:
     target=u.path
     if u.fragment and target in ('/summoners-rift.html','/aram-augments.html'):
      e.set('href','/pages/history.html#'+u.fragment)
      continue
     if target=='/articles/index.html':target='/articles/'
     if target in allpaths|share|set(app)|{'/index.html','/pages/build-check.html',archive}:e.set('href',target+('?'+u.query if u.query else '')+('#'+u.fragment if u.fragment else ''))
    elif u.scheme in ('https','mailto'):e.set('href',u.geturl());e.set('rel','noopener noreferrer')
   if e.tag not in 'input h1 h2 h3 h4 p ol ul li a b strong i em section article div details summary span small table tr th td tbody thead br time code blockquote hr'.split():e.drop_tag()
  body=''.join(html.tostring(x,encoding='unicode') for x in main if isinstance(x.tag,str))
  if not main.xpath('.//h1'):body='<h1>'+escape(t)+'</h1>'+body
  if isarticle:
   toc=''.join('<a href="#'+escape(e.get('id'))+'">'+escape(''.join(e.itertext()))+'</a>' for e in main.xpath('.//article//h2[@id]'))
   if toc:body=body.replace('<article>','<details class="toc"><summary>文章目錄</summary>'+toc+'</details><article>',1)
   articles.append(dict(title=t,path=path,summary=''.join(d.xpath('//meta[@name="description"]/@content'))))
   body+='<div class="adslot" data-placement="article-end" hidden>文章末端廣告預覽</div><a class="more" href="/articles/">返回原創文章 ›</a>'
  if path=='/pages/support.html':body='<p class="note">此為測試頁，未開啟收款。</p>'+body
  if path=='/pages/players.html':body='<h1>玩家找隊友</h1><article>測試站停用登入與玩家配對服務。</article>'
  if path=='/pages/patch.html':
   links=''
   for f in sorted((src/'assets/data').glob('official-*.json'),reverse=True):
    x=json.loads(f.read_text());href=x['source'];assert href.startswith('https://wildrift.leagueoflegends.com/')
    links+='<a class="story" href="'+escape(href)+'"><small>'+x.get('published',x.get('sourceDate',''))+'　RIOT GAMES ↗</small><b>《激鬥峽谷》'+x['patch']+' 版本公告</b></a>'
   body='<h1>官方版本公告</h1><a class="story" href="/pages/history.html#updates">歷史數值與校正紀錄 ›</a><p>收錄至 7.3h，點選前往 Riot 原文。</p>'+links+'<details><summary>本站歷史版本整理</summary>'+body+'</details>'
  if path=='/pages/changelog.html':
   notes=read('assets/data/patch.json')['notes']
   body='<h1>本站更新紀錄</h1><article><h3>8.0 Beta 12.1 · 測試站</h3>新增寄送冷卻提示，寄送失敗保留前一封信的驗證資料。</article><article><h3>8.0 Beta 12 · 測試站</h3>會員可保持登入、修改暱稱、同步收藏，並自選是否同步最近瀏覽。</article><article><h3>8.0 Beta 11 · 測試站</h3>「我的」整合會員中心、本機收藏、備份及最近瀏覽。訪客可直接閱讀全部攻略。</article><article><h3>8.0 Beta 10 · 測試站</h3>藍寶「鐵屑電磁盾」與巴德「奇幻旅程」改用本站繪製的替代圖示。攻略內容維持原版本。</article><article><h3>8.0 Beta 9 · 測試站</h3>本機收藏可備份成 JSON，匯入前可確認新增名單。舊收藏會保留。</article><article><h3>8.0 Beta 8 · 測試站</h3>新增三模式分享預覽、本機最近瀏覽與手機廣告版位模擬。</article><article><h3>8.0 Beta 7 · 測試站</h3>英雄名單優先顯示，補回歷史校正 JSON 及五件成裝檢查連結。</article><article><h3>8.0 Beta 6 · 測試站</h3>調整首頁黑金主題、英雄評級標籤與攻略閱讀層次。</article><article><h3>8.0 Beta 5 · 測試站</h3>手機分路列固定、技能說明快速跳轉、分類定位與分路名稱調整。</article><article><h3>8.0 Beta 4 · 測試站</h3>恢復 7.3f、7.3g 紀錄搜尋，改善手機瀏覽及廣告預覽。</article><article><h3>8.0 Beta 3 · 測試站</h3>補回技能、對局筆記、配裝檢查及標準 ARAM 平衡資訊。</article><article><h3>8.0 Beta 2 · 測試站</h3>調整手機首頁、裝備順序與分頁導覽，保留返回前的分路及瀏覽位置。</article><article><h3>8.0 Beta 1 · 測試站</h3>整合原創文章、公告、舊連結及五路共用任務欄位。正式攻略仍為 7.3h。</article>'+''.join('<p class="story">'+escape(x)+'</p>' for x in notes)+'<details><summary>歷史更新全文</summary>'+body+'</details>'
  if path in ['/pages/patch.html','/pages/changelog.html']:
   body=body.replace('<h1>','<h2>').replace('</h1>','</h2>').replace('<h2>','<h1>',1).replace('</h2>','</h1>',1)
  if main.xpath('.//input[@id="review-search"]'):
   assert len(main.xpath('.//*[@class="review127-record"]'))=={'/pages/review-7-3f.html':347,'/pages/review-7-3g.html':493}[path]
   body+='<script src="/review.js"></script>'
  put(path,wrap(path,t,body,''.join(d.xpath('//meta[@name="description"]/@content'))))
 put('review.js',"""(()=>{
 const input=document.querySelector('#review-search'),count=document.querySelector('#review-count')
 const norm=s=>s.normalize('NFKC').toLowerCase().replace(/[’' .-]/g,'')
 const groups=Array.from(document.querySelectorAll('.review127-group'),g=>({
  g,rows:Array.from(g.querySelectorAll('.review127-record'),row=>({
   row,terms:(row.dataset.championTerms||'').split('|').map(norm),text:norm(row.textContent)
  }))
 }))
 let searching=false
 function filter(){
  const q=norm(input.value.trim()),exact=q&&groups.some(x=>x.rows.some(r=>r.terms.includes(q)))
  let total=0
  for(const group of groups){
   if(q&&!searching)group.wasOpen=group.g.open
   let n=0
   for(const r of group.rows){
    const show=exact?r.terms.includes(q):r.text.includes(q)
    r.row.hidden=!show
    if(show)n++
   }
   group.g.hidden=!n
   if(q)group.g.open=!!n
   else if(searching)group.g.open=group.wasOpen
   total+=n
  }
  searching=!!q
  count.textContent=total?total+' 份紀錄':'找不到紀錄，請換個關鍵字'
 }
 input.addEventListener('input',filter)
 window.addEventListener('pageshow',filter)
 filter()
})()""")
 assert len(articles)==10
 put('articles/index.html',wrap('/articles/','原創攻略','<section class="banner"><small>WRGUIDE　／　戰術筆記</small><h1>原創攻略</h1><p>從對線、資源掌握到團戰決策</p></section>'+''.join('<a class="story" href="'+a['path']+'"><b>'+escape(a['title'])+'</b><p>'+escape(a['summary'])+'</p></a>' for a in articles)))
 put('ad-preview.js',"""if(new URLSearchParams(location.search).get('ads')==='preview'){document.querySelectorAll('.adslot').forEach(s=>s.hidden=false)}""")
 for a in articles:
  f=out/a['path'].lstrip('/')
  f.write_text(f.read_text().replace('</body>','<script src="/ad-preview.js"></script></body>'))
 put('stories.json' ,json.dumps(articles,ensure_ascii=False))
 for p in allpaths:
  f=out/p.lstrip('/')
  if f.is_dir():f=f/'index.html'
  assert f.is_file(),p
  d=html.parse(str(f));assert d.xpath('//link[@rel="canonical"]/@href')==[origin+p],p
  assert d.xpath('//meta[@name="robots" and contains(@content,"noindex")]')
  assert not d.xpath('//script[not(@src="/app.js" or @src="/ad-preview.js" or @src="/review.js")]|//ins|//iframe')
 print('Sitemaps',[(k,len(v)) for k,v in urls.items()],'unique',len(allpaths),'share',len(share))
 # Recover legacy pages which were intentionally excluded from sitemaps.
 import shutil
 test['redirects'].append(dict(source='/pages/hwei.html',destination='/pages/heroes.html?hero=hwei-mid',permanent=False))
 put('vercel.json',json.dumps(test,ensure_ascii=False))
 path='/pages/build-check.html'
 m=doc(path).xpath('//main')[0]
 for el in m.xpath('.//script|.//ins|.//noscript|.//iframe'):el.drop_tree()
 for el in m.iter():
  for attr in list(el.attrib):
   if attr.startswith('on') or attr=='style':del el.attrib[attr]
 body=html.tostring(m,encoding='unicode').replace('<main ','<div ',1).replace('</main>','</div>').replace('7.3e 五件成裝檢查','五件成裝檢查')
 put(path,wrap(path,'五件成裝檢查',body+'<script src="/check.js"></script>'))
 js=(src/'assets/js/build-check.js').read_text()
 js=js[:js.index(' const paths=')]+""" const [db,rift,hwei,aram]=await (await fetch('/check-data.json')).json();
 """+js[js.index(' const items='):]
 js=js.replace("refreshHeroes();status.textContent=", """const params=new URLSearchParams(location.search);
 if(params.get('mode')==='aram')mode.value='aram';
 refreshHeroes();
 if(pool().some(h=>h.id===params.get('hero'))){heroSelect.value=params.get('hero');load()}
 status.textContent=""").replace('資料版本7.3e · 官方來源核對2026/11/04。','7.3h 配裝資料 · 沿用 7.3e 檢查規則。')
 put('check.js',js)
 path='/pages/hwei-demonstrations.html'
 gallery=''
 for e in doc(path).xpath('//main//img[contains(@src,"skill-")]'):
  rel=e.get('src').lstrip('./')
  assert rel.startswith('assets/images/heroes/hwei/') and '..' not in rel
  import subprocess
  subprocess.run(['convert',str(src/rel),'-thumbnail','1040x1040>','-strip','-quality','72',str(out/rel)],check=True)
  gallery+='<a href="/'+rel+'"><img loading="lazy" src="/'+rel+'" alt="'+escape(e.get('alt','赫威技能示範'))+'"></a>'
 put(path,wrap(path,'赫威技能示範','<h1>赫威技能示範</h1><p>早期實機畫面，非最新數值。點圖可放大。</p><a href="/pages/heroes.html?hero=hwei-mid">返回赫威攻略</a><section class="gallery">'+gallery+'</section>'))
 print('Hwei gallery',gallery.count('<img'))
 # Preserve article deep links without adding the historical tables to the app shell.
 nodes=[doc('/summoners-rift.html').getroot().get_element_by_id('updates'),doc('/aram-augments.html').getroot().get_element_by_id('aaa-patch-73a')]
 archiveBody='<h1>7.3 系列歷史資料</h1><p>以下為當時的版本紀錄，並非當前攻略。</p><a class="story" href="#site-73b">7.3b 英雄校正</a><a class="story" href="#homeUpdateSite">歷史更新</a>'
 for node in nodes:
  for e in node.xpath('.//script|.//img|.//input|.//label|.//button|.//iframe|.//style|.//ins|.//noscript'):e.drop_tree()
  for e in node.iter():
   if not isinstance(e.tag,str):continue
   ident=e.get('id');href=e.get('href');e.attrib.clear()
   if ident:e.set('id',ident)
   if e.tag=='header':e.tag='section'
   if e.tag=='a' and href:
    u=urlsplit(urljoin(origin+'/',href))
    assert u.scheme=='https'
    e.set('href',('/pages/history.html#'+u.fragment if u.fragment else u.path+('?'+u.query if u.query else '')) if u.netloc=='www.wrguide.com' else u.geturl())
  archiveBody+=html.tostring(node,encoding='unicode')
 put('/pages/history.html',wrap('/pages/patch.html','7.3 系列歷史資料','<div class="archive">'+archiveBody+'</div>'))

 # Static meta tags for clients which do not run JavaScript.
 preview='https://wrguide-v8-development.vercel.app'
 labels=dict(baron='巴龍路',jungle='打野',mid='中路',duo='飛龍路',support='輔助')
 def card(h,path,label,file):
  data=json.loads((out/(file+'.json')).read_text())
  name=h['name']+'｜'+label+'攻略 · 7.3h'
  desc=' '.join(str(data['summary']).split())[:120]
  canonical=path if '/augment/' not in path else '/aram-hero.html?id='+h['id']+'&mode=aaa'
  tags=meta(canonical,name+'｜WRGuide',desc)
  for k,value in [('title',name),('description',desc),('image',preview+'/'+h['pic']),('url',preview+path),('type','article'),('site_name','WRGuide 測試站'),('locale','zh_TW')]:
   tags+='<meta property="og:'+k+'" content="'+escape(value,quote=True)+'">'
  tags+='<meta name="twitter:card" content="summary">'
  put(path,re.sub('<title>.*?</title>',lambda _:tags,index))
 for h in heroes:
  for r,key in h['legacy'].items():card(h,'/share/heroes/'+key+'.html',labels[r],'rift/'+h['id']+'-'+r)
  for k,label in [('aram','標準 ARAM'),('augment','符文大亂鬥')]:
   card(h,'/share/'+k+'/'+h['id']+'.html',label,('standard' if k=='aram' else k)+'/'+h['id'])
 put('/pages/member.html',re.sub('<title>.*?</title>',lambda _:meta('/pages/member.html','我的｜WRGuide'),index))
 for name in ['favicon.svg','apple-touch-icon.png']:
  path='assets/images/brand/'+name
  (out/path).parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(src/path,out/path)
