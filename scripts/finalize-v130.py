from pathlib import Path
import json,re,html,importlib.util,hashlib
from bs4 import BeautifulSoup
from importlib.machinery import SourceFileLoader
R=Path(__file__).resolve().parents[1];D=R/'assets/data'
e=lambda x:html.escape(str(x or ''),quote=True)
read=lambda f:json.loads((D/f).read_text())
review_html=SourceFileLoader('publish130',str(Path(__file__).with_name('publish-v130.py'))).load_module().review_html
official=read('official-7.3g.json');H=read('heroes.json');rift=H['heroes']+[read('hwei-profile.json')];A=read('aram/heroes.json');aram=A['heroes']

def rows(values):
    return '<ul>'+''.join('<li>'+e(x.get('label'))+'：'+e(x.get('before'))+' → <strong>'+e(x.get('after'))+'</strong></li>' for x in values or [])+'</ul>'
def entry(x,hero=False):
    groups=''.join('<h4>'+e(g.get('title'))+'</h4>'+rows(g.get('rows')) for g in x.get('groups',[]))
    body=groups+rows(x.get('rows'))+'<p>'+e(x.get('note',x.get('siteImpact','')))+'</p>'
    icon=''
    if hero:
        p='assets/images/heroes/portraits/'+x['id']+'.webp'
        if (R/p).exists():icon=f'<img src="{p}" alt="{e(x["name"])}" loading="lazy"/>'
    return '<article class="patch126-card'+(' patch130-text' if not icon else '')+'">'+icon+'<div><h4>'+e(x.get('name',x.get('title','官方異動')))+'</h4>'+body+'</div></article>'

official_body='<section class="update-v115 patch126" id="official-73g"><div class="home-update-heading"><div><span class="kicker">RIOT GAMES · 2026/11/25</span><h3>官方 7.3g 公告</h3></div><span class="home-update-badge">7.3g</span></div><p>6位英雄、6件一般裝備與絕對專注調整。符文大亂鬥另有獨立平衡；未公布的完整數值不自行推填。</p>'
official_body+=''.join(entry(x,True) for x in official['heroes'])
official_body+='<details class="official-history-item"><summary>一般裝備與符文調整</summary><div>'+''.join(entry(x) for x in official['items']+official['runes'])+'</div></details>'
aaa=official['aaa']
official_body+='<details class="official-history-item"><summary>符文大亂鬥限定調整與賽勒斯 ARAM 承傷</summary><div><p>以下英雄／道具改動預設僅限符文大亂鬥；賽勒斯承受傷害90%→80%同時適用普通ARAM。巴德與伊瑞莉雅的賽季增強不能套用到其他模式。</p>'
official_body+=''.join(entry(x) for x in aaa.get('seasonalBuffs',[])+aaa.get('champions',[])+aaa.get('items',[]))
official_body+='<p>「靈風利刃」彩蛋官方標示日後開放，不當成已生效功能。</p></div></details><p><a href="'+e(official['source'])+'" target="_blank" rel="noopener noreferrer">Riot 繁中完整公告</a></p></section>'

changes=[]
for mode,hs in [('峽谷',rift),('ARAM',aram)]:
    for h in hs:
        old=Path(__file__).resolve().parents[2]/'patch129/assets/data'/('hwei-profile.json' if h['id']=='hwei-mid' else 'heroes.json' if mode=='峽谷' else 'aram/heroes.json')
        d=json.loads(old.read_text());prev=d if h['id']=='hwei-mid' else next(x for x in d['heroes'] if x['id']==h['id'])
        if prev['tier']!=h['tier']:changes.append(dict(mode=mode,id=h['id'],name=h['name'],before=prev['tier'],after=h['tier'],reason=h['patch73gReview'].get('tierReason','')))
scope='已完成全英雄欄位與配置複核、官方7.3g差異同步。未改項目維持既有來源；不等於全部技能逐級數值、隱藏互動或每張增幅卡都經遊戲內實測。'
site_body='<section class="update-v115 patch126" id="site-73g"><div class="home-update-heading"><div><span class="kicker">SITE UPDATE · v130 · 2026/11/30</span><h3>7.3g 全英雄分項校正</h3></div><span class="home-update-badge">7.3g</span></div><p>143位英雄、204份峽谷分路、143份普通ARAM及143份符文大亂鬥路線。逐份檢視定位、Tier、出裝、鞋子、符文、召喚師技能、技能加點、連招與對局條件。</p><p>'+scope+'</p><p>本輪 '+str(len(changes))+' 筆Tier調整；配置與評級採本站判斷，不採外站排行。</p><p>賽勒斯：中路 '+next(x['tier'] for x in rift if x['id']=='sylas-mid')+'／普通ARAM '+next(x['tier'] for x in aram if x['id']=='sylas')+'，保守暫定。</p><p><a href="pages/review-7-3g.html">查看每位英雄分項紀錄</a></p></section>'

for name in ['summoners-rift.html','aram.html','aram-augments.html']:
    p=R/name;so=BeautifulSoup(p.read_text(),'html.parser')
    for oldid,body in [('official-73f',official_body),('site-73f',site_body)]:
        old=so.find(id=oldid)
        if old and not so.find(id=oldid.replace('73f','73g')):
            old.insert_before(BeautifulSoup(body,'html.parser'))
            wrap=so.new_tag('details',attrs={'class':'official-history-item'});su=so.new_tag('summary');su.string='7.3f 歷史紀錄';wrap.append(su);old.wrap(wrap)
    # Update current labels outside the historical update sections.
    for t in list(so.find_all(string=lambda s:s and '7.3f' in s)):
        if any(a.get('id','').startswith(('official-','site-')) for a in t.parents):continue
        if any(a.name=='details' and '歷史' in (a.find('summary').get_text() if a.find('summary') else '') for a in t.parents):continue
        if t.parent.name not in ['script'] and '新英雄' not in str(t):t.replace_with(str(t).replace('7.3f','7.3g'))
    for tag in so.select('meta[content]'):
        if '7.3f' in tag['content']:tag['content']=tag['content'].replace('7.3f','7.3g')
    for el in so.select('.sylas-release-tier'):el.string='本站保守暫定：中路 '+next(x['tier'] for x in rift if x['id']=='sylas-mid')+' · ARAM '+next(x['tier'] for x in aram if x['id']=='sylas')
    p.write_text(str(so))

p=R/'index.html';s=p.read_text().replace('7.3f','7.3g').replace('2026/11/11','2026/11/25').replace('2026/11/12','2026/11/30').replace('雙模式初步校驗','全英雄分項複核').replace('站內初檢','站內複核').replace('官方差異與初步校驗','全英雄分項校正').replace('review-7-3f.html','review-7-3g.html')
so=BeautifulSoup(s,'html.parser')
for t in list(so.find_all(string=lambda s:s and '10位英雄、10件裝備' in s)):
    t.replace_with('204份峽谷、143份ARAM與143份符文大亂鬥路線逐項複核；同步6位英雄、6件一般裝備與絕對專注改動，保留未核實資料註記。')
p.write_text(str(so))

spec=importlib.util.spec_from_file_location('rift130',R/'scripts/generate-rift-readable-v130.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
body=mod.head('7.3g 全英雄分項校正紀錄｜Wild Rift Guide',scope,'https://www.wrguide.com/pages/review-7-3g.html',prefix='../')+mod.header('../')+'<main class="shell sg-main"><h1>7.3g 全英雄分項校正紀錄</h1><p>2026/11/30 · 143位英雄 · 204份峽谷／143份ARAM／143份符文大亂鬥</p><p>'+scope+'</p><p><a href="'+e(official['source'])+'">Riot 7.3g 官方公告</a></p><label>搜尋英雄或校正項目 <input id="review-search" type="search" placeholder="例如：賽勒斯、符文、待確認"/></label><p id="review-count">490份紀錄</p>'
body+='<h2>Tier 變更</h2>'+(''.join('<p>'+e(x['mode']+' '+x['name']+'：'+x['before']+' → '+x['after'])+'。'+e(x['reason'])+'</p>' for x in changes) or '<p>本輪維持既有評級。</p>')
for mode,hs in [('召喚峽谷',rift),('普通ARAM',aram),('符文大亂鬥',aram)]:
    body+='<details class="review127-group" open><summary>'+mode+'</summary>'
    for h in hs:
        o=h.get('aaaAram',{}) if mode=='符文大亂鬥' else h
        href='../pages/heroes.html?hero='+h['id'] if mode=='召喚峽谷' else '../aram-hero.html?id='+h['id']+('&amp;mode=aaa' if mode=='符文大亂鬥' else '')
        body+='<article class="review127-record"><h3><a href="'+href+'">'+e(h['name']+' '+(h.get('role','') if mode=='召喚峽谷' else mode))+'</a></h3>'+review_html(o.get('patch73gReview'),o.get('patch73gNumbers'))+'</article>'
    body+='</details>'
body+='</main><script src="../assets/js/review127.js?v=130.0.0"></script>'+mod.footer('../');(R/'pages/review-7-3g.html').write_text(body)

p=D/'patch.json';d=read('patch.json');d.update(version='7.3g',updated='2026-11-30',siteVersion='v130',dataVersion='7.3g-v130',riftDataVersion='7.3g',aramDataVersion='7.3g',aaaDataVersion='7.3g');d['notes']=[n for n in d['notes'] if not n.startswith('v130｜')];d['notes'].insert(0,'v130｜7.3g：全英雄分項複核與官方差異同步。'+scope);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

for p in list((R/'assets/js').glob('*.js'))+[R/n for n in ['index.html','summoners-rift.html','aram.html','aram-hero.html','aram-augments.html','pages/heroes.html','pages/items.html','pages/runes.html']]:
    s=p.read_text();s=re.sub(r'(assets/(?:js|data)/[^\s\"\'`?<>]+\?v=)[\w.-]+',r'\g<1>130.0.0',s);p.write_text(s)
(R/'reports/summary-v130.json').write_text(json.dumps(dict(patch='7.3g',date='2026-11-30',riftGuides=len(rift),aramGuides=len(aram),aaaGuides=len(aram),tierChanges=changes,scope=scope),ensure_ascii=False,indent=2)+'\n')
print('Published 7.3g announcements, per-field review page, metadata and cache versions')
