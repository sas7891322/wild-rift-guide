"""Apply the documented 7.3g delta; audit all catalog records without claiming client re-testing."""
from pathlib import Path
import json, copy
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'assets/data'
DATE='2026-11-30'; SOURCE='https://wildrift.leagueoflegends.com/zh-tw/news/game-updates/wild-rift-patch-notes-7-3g/'
EN='https://wildrift.leagueoflegends.com/en-us/news/game-updates/wild-rift-patch-notes-7-3g/'
def load(p): return json.loads((D/p).read_text())
def save(p,d): (D/p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def row(label,before,after):return {'label':label,'before':before,'after':after}
def group(title,*rows):return {'title':title,'rows':list(rows)}
def hero(id,name,groups,impact):return {'id':id,'name':name,'groups':groups,'siteImpact':impact}
def item(id,name,rows,impact):return {'id':id,'name':name,'rows':rows,'siteImpact':impact}
official={'patch':'7.3g','published':'2026-11-25','reviewedAt':DATE,'source':SOURCE,'sourceLanguage':'zh-tw','crossCheckSource':EN,'newHeroes':[],
'heroes':[
hero('vayne','汎',[group('二技｜神聖銀箭',row('被動傷害','6/7/8/9%','5.5/7/8.5/10%')),group('大絕｜死亡通緝',row('額外物攻','30/40/50','40/50/60'))],'二技一級稍降、三級後提高；大絕增強，但攻速鞋與鬼索削弱需一起評估。'),
hero('irelia','伊瑞莉雅',[group('基礎能力值',row('物攻','58','62')),group('一技｜利刃衝擊',row('冷卻時間','9/8/7/6秒','8/7/6/5秒'),row('治療效果','9/11/13/15%','11/13/15/17%'))],'補刀重置、對線換血與續戰更有餘裕；未命中標記時仍要承擔進場成本。'),
hero('garen','蓋倫',[group('三技｜審判',row('每次旋轉傷害','13/17/21/25 + 25/30/35/40%物攻','10/13/16/19 + 30/36/42/48%物攻'),row('物防削減','10%','15%'))],'基礎傷害降低而物攻係數提高，攻擊裝收益增加；不是所有坦裝情況都無條件增傷。'),
hero('aurora','歐羅拉',[group('一技｜二重靈咒',row('射彈寬度','原寬度','初次施放變窄；重施返還變寬（官方未公布數值）'))],'初次命中更需要預判，回收仍可透過移動調整角度。'),
hero('smolder','史矛德',[group('二技｜悶燃黏嚏',row('冷卻時間','12/11/10/9秒','13/12/11/10秒')),group('三技｜振翼高飛',row('冷卻時間','18/16/14/12秒','22/19/16/13秒'))],'二技堆層機會與三技撤退頻率下降；公告未直接更改每次取得的層數。'),
hero('sylas','賽勒斯',[group('一技｜鍊斬',row('對士兵爆炸傷害','30%','35%')),group('二技｜弒君之道',row('額外生命治療係數','5%','6.5%'))],'清兵與額外生命續戰收益提高，可支持半肉法鬥配置；仍依可偷大絕、控制與重創決定容錯。')],
'items':[
item('wr73-9078','不朽盾弓',[row('命脈護盾（近戰）','350–650','380–700'),row('命脈護盾（遠程）','300–550','320–550')],'近戰暴擊路線與遠程前期保命改善；不與同類命脈裝備重複預設。'),
item('wr73-9472','狂戰士護脛',[row('攻速','35%','30%'),row('護佑之鋒｜命中治療','10','5')],'攻速與普攻續航降低；保留於依賴普攻者，防守鞋視對手傷害選擇。'),
item('wr73-9474','槍銅護脛',[row('攻速','50%','45%'),row('護佑之鋒｜命中治療','12','5')],'升級的攻速仍較高，命中治療不再比二級鞋高。'),
item('wr73-9393','熾灼魔器',[row('魔器｜攻速增益','30%','25%')],'普攻型隊友仍可受益；不為純技能隊伍固定首出。'),
item('wr73-9408','和諧回音',[row('魔攻','40','25')],'直接魔攻降低；鏈接治療護盾功能仍是選擇依據。'),
item('wr73-9070','鬼索的狂暴之刃',[row('攻速','30%','25%')],'減少基礎攻速，不代表重複命中特效機制移除。')],
'runes':[{'id':'absolute-focus','name':'絕對專注','title':'絕對專注','rows':[row('生命門檻','65%','70%'),row('物攻（隨等級）','2–20','2–18'),row('魔攻（隨等級）','4–40','3.3–30')]}],
'spells':[],
'standardAramBalance':[{'id':'sylas','name':'賽勒斯','rows':[row('承受傷害','90%','80%')]}],
'aaa':{'seasonalBuffs':[{'id':'bard','name':'巴德','rows':[row('攻擊距離','原距離','增加100'),row('米普充能','原機制','每次普攻減少充能冷卻2秒'),row('攻速增幅','限制取得','解除取得限制')]},{'id':'irelia','name':'伊瑞莉雅','rows':[row('被動','原機制','可以造成暴擊'),row('一技','原係數與傷害類型','新增60%魔攻係數，改為適性傷害')]}],
'champions':[], 'items':[
item('wr73-9159','低語之環',[row('最大魔力轉治療與護盾比例','0.25%','0.18%')],'僅符文大亂鬥；標準模式資料不覆蓋。'),
item('wr73-9159-evolved','歌謠之冠',[row('最大魔力轉治療與護盾比例','0.25%','0.18%')],'僅符文大亂鬥。'),
item('edge-of-durand','杜蘭德之鋒',[row('物攻','25','40')],'僅符文大亂鬥。'),
item('wr73-9311','好戰者鎧甲',[row('最大生命','900','1200'),row('好戰之心冷卻','15秒','10秒')],'僅符文大亂鬥，不覆蓋標準道具的700生命與其觸發條件。'),
item('atmas-reckoning','終末戰戟',[row('每100生命暴擊率','1%','1.5%'),row('暴擊率加成上限','30%','45%')],'僅符文大亂鬥。'),
item('original-heartsteel','原版雄心之鋼',[row('衝刺傷害','140 + 3.5%最大生命','140 + 5%最大生命')],'僅符文大亂鬥。'),
item('ethereal-weapon','幻影武器',[row('停用距離','15','25')],'官方置於符文大亂鬥道具調整段落；保留公告分類，不推定其他模式生效。')],
'augments':[], 'qualityOfLife':[], 'bugfixes':[], 'easterEggs':['神祕復活節彩蛋限時登場，從商店購買特殊道具觸發。','靈風利刃彩蛋官方仍標示日後開放；觸發時首次卡牌選擇多一次重抽，尚不標成已上線。']},
'note':'一般英雄、道具與符文差異同步評估各適用模式；AAA專屬修改不套用一般ARAM。賽勒斯承受傷害80%是本篇唯一明示同時適用一般ARAM的模式倍率改動。未列項目沿用有來源的舊資料，不代表本輪已重新實測完整數值。'}
for id,name,rows in [
('akali','阿卡莉',[row('承受傷害','70%','80%'),row('技能冷卻時間','100%','90%')]),('blitzcrank','布里茨',[row('造成傷害','100%','110%'),row('承受傷害','95%','90%')]),('mordekaiser','魔鬥凱薩',[row('承受傷害','90%','100%')]),('yasuo','犽宿',[row('造成傷害','85%','80%')]),('missfortune','好運姐',[row('造成傷害','100%','105%'),row('承受傷害','100%','95%')]),('sett','賽特',[row('承受傷害','95%','100%')]),('masteryi','易大師',[row('承受傷害','105%','100%')]),('singed','辛吉德',[row('承受傷害','105%','100%')]),('ezreal','伊澤瑞爾',[row('造成傷害','100%','105%'),row('承受傷害','100%','95%')]),('kogmaw','寇格魔',[row('攻速係數','100%','90%')]),('sylas','賽勒斯',[row('承受傷害','90%','80%')]),('vi','菲艾',[row('承受傷害','90%','80%')]),('nasus','納瑟斯',[row('一技冷卻時間','7/6/5/4秒','4.5/4/3.5/3秒')])]:
 id={'missfortune':'miss-fortune','masteryi':'master-yi'}.get(id,id)
 official['aaa']['champions'].append({'id':id,'name':name,'rows':rows,'alsoStandardAram':id=='sylas'})
save('official-7.3g.json',official)
data=load('items-7.3.json'); legacy=load('items.json'); byid={i['id']:i for i in data['items']};changed=[]
for delta in official['items']:
 i=byid[delta['id']];id=i['id']
 if id=='wr73-9078': i['passives'][0]['description']=i['passives'][0]['description'].replace('350–650','380–700').replace('300–550','320–550')
 if id=='wr73-9472':
  i['stats']=[s.replace('+35% 攻擊速度','+30% 攻擊速度') for s in i['stats']];i['passives'][0]['description']='普攻命中時回復 5 生命。'
 if id=='wr73-9474':
  i['stats']=[s.replace('+50% 攻擊速度','+45% 攻擊速度') for s in i['stats']];i['passives'][1]['description']='普攻命中時回復 5 生命。'
 if id=='wr73-9393':i['passives'][0]['description']=i['passives'][0]['description'].replace('增加 30% 攻速','增加 25% 攻速')
 if id=='wr73-9408':i['stats']=[s.replace('+40 魔法攻擊','+25 魔法攻擊') for s in i['stats']]
 if id=='wr73-9070':i['stats']=[s.replace('+30% 攻擊速度','+25% 攻擊速度') for s in i['stats']]
 i.update(dataVersion='7.3g',lastReviewedPatch='7.3g',lastReviewedAt=DATE,patch73g={'source':SOURCE,'rows':delta['rows'],'note':delta['siteImpact']});changed.append(id)
for delta in official['aaa']['items']:
 if delta['id'] in byid:byid[delta['id']]['aaaOverride']={'patch':'7.3g','mode':'aaa','source':SOURCE,'rows':delta['rows'],'note':delta['siteImpact']}
for i in data['items']:
 i['review73g']={'date':DATE,'status':'official-delta-applied' if i['id'] in changed else 'no-general-change-announced','scope':'核對本版公告差異與資料結構；其他數值沿用既有來源，非重新逐件遊戲內實測。','source':SOURCE}
for i in legacy['items']:
 m=next((v for v in byid.values() if v['name']==i['name'] and v['id'] in changed),None)
 if m:
  for key in ['stats','price']:i[key]=copy.deepcopy(m[key])
  i['passives']=[p['name']+'：'+p['description'] for p in m['passives']]
  i['currentCatalogId']=m['id'];i['dataVersion']='7.3g';i['patch73g']=copy.deepcopy(m['patch73g'])
data.update(version='7.3g',updated=DATE,updatedAt=DATE)
note='7.3g：6件一般道具數值已套用官方差異；3件現行道具另存AAA專屬覆寫，普通ARAM不套用。圖示與原截圖保留原來源，不作為新版數值證明。 '
data['notes']=note+data['notes'].replace(note,'')
save('items-7.3.json',data);save('items.json',legacy)
runes=load('runes.json')
for xs in runes.values():
 for r in xs:
  r['reviewedThrough']='7.3g';r['reviewedAt']=DATE
  r['patch73gReview']={'status':'no-change-announced','source':SOURCE,'scope':'公告差異核對；其餘沿用各自dataVersion，不等於重新實測。'}
  if r['id']=='absolute-focus':
   text='生命高於 70% 時，增加額外 2–18 物理攻擊或 3.3–30 魔法攻擊（隨等級，適性）。'
   r.update(description=text,details=[text],status='7.3g 官方公告差異已校對；原截圖為歷史來源',dataVersion='7.3g')
   r['patch73gReview'].update(status='official-delta-applied',rows=official['runes'][0]['rows'])
save('runes.json',runes)
spells=load('spells.json')
for s in spells:s.update(reviewedThrough='7.3g',reviewedAt=DATE,patch73gReview={'status':'no-change-announced','source':SOURCE,'scope':'7.3g未公告召喚師技能改值，沿用原始dataVersion。'})
save('spells.json',spells)
# Full catalog structure/reference audit. Legacy-only assets are reported, not replaced with invented data.
records=[];issues=[]
allitems={i['id']:i for i in legacy['items']+data['items']}
for name,objs in [('items.json',legacy['items']),('items-7.3.json',data['items']),('runes.json',[r for xs in runes.values() for r in xs]),('spells.json',spells)]:
 ids=[i['id'] for i in objs];assert len(ids)==len(set(ids)),name
 for i in objs:
  asset=i.get('icon','');path=ROOT/asset.replace('../','').lstrip('/') if asset else None
  refs=[v for k in ['buildFrom','upgrades','evolvesTo'] for v in i.get(k,[]) if v not in allitems]
  issue=[]
  if not i.get('name'):issue.append('missing-name')
  if not path or not path.exists():issue.append('missing-icon' if not i.get('legacyOnly') else 'legacy-icon-not-preserved')
  if refs:issue.append('unresolved-item-refs:'+','.join(refs))
  if issue:issues.append({'catalog':name,'id':i['id'],'issues':issue})
  records.append({'catalog':name,'id':i['id'],'name':i['name'],'status':'structure-checked','numericStatus':'official-delta-applied' if (name=='items-7.3.json' and i['id'] in changed) or i['id']=='absolute-focus' else 'retained-source-values','issues':issue})
report={'patch':'7.3g','date':DATE,'source':SOURCE,'currentItems':len(data['items']),'legacyItems':len(legacy['items']),'runes':sum(map(len,runes.values())),'spells':len(spells),'changedItemIds':changed,'changedRuneIds':['absolute-focus'],'aaaScopedOverrides':['wr73-9159','wr73-9159-evolved','wr73-9311'],'records':records,'issues':issues,'scope':'逐筆結構、ID、資產、合成引用核對及7.3g差異套用；未把未改數值標為新版實測。'}
(ROOT/'reports/catalogs-v130.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['records','issues']},ensure_ascii=False));print('Issues',json.dumps(issues,ensure_ascii=False))
