from pathlib import Path
import json,shutil,zipfile
root=Path(__file__).resolve().parent
out=root.parent.parent/'beta1-site'
out.mkdir(exist_ok=True)
def load(n):return json.loads((root.parent/'assets/data'/(n+'.json')).read_text())
def save(n,v):
 f=out/(n+'.json');f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')))
def icon(s):
 if not s:return ''
 path=s.split('?')[0].lstrip('./')
 f=root.parent/path
 if not f.is_file():print('missing',path);return ''
 dst=out/path;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dst)
 return path
def pick(x,keys):return {k:x[k] for k in keys.split() if x.get(k)}
book={}
for group,arr in [('裝備',load('items-7.3')['items']),('符文',sum(load('runes').values(),[])),('召喚師技能',load('spells')),('增幅裝置',load('aram/augments')['augments'])]:
 for x in arr:book[x['id']]=dict(group=group,icon=icon(x.get('icon')),**pick(x,'name description stats passives price effect categories stage buildFrom upgrades officialTags cooldown category maps'))
for key,rows in load('runes').items():
 for x in rows:book[x['id']]['category']=dict(keystone='關鍵符文',conquest='征服',precision='精準',resolve='意志',sorcery='巫術')[key]
for x in load('items-7.3')['items']:
 if x.get('price') is not None:book[x['id']]['price']=x['price']
def ids(arr):
 res=[]
 for x in arr:
  if isinstance(x,dict):
   i=x['id']
   if i not in book:book[i]=dict(group='模式專用',name=x['name'],icon=icon(x.get('icon')))
  else:i=x
  assert i in book, i
  res.append(i)
 return res
def gear(x):return {k:ids(x.get(k,[])) for k in ['starterItems','items','boots','runes','spells']}
roles=['baron','jungle','mid','duo','support']
for r in roles:icon('assets/images/roles/'+r+'.png')
heroes={}
for x in load('aram/heroes')['heroes']:
 i=x['id'];heroes[x['name']]=dict(id=i,name=x['name'],en=x['enName'],pic=icon(x['avatar']),roles={},aram=x['tier'])
 save('standard/'+i,{**pick(x,'summary skillOrder skillNote playstyle buildOrderNote'),**gear(x),'situations':[pick(s,'name reason condition') for s in x.get('situationalItems',[])]})
 a=x['aaaAram'];save('augment/'+i,{**pick(a,'summary pilotNote playstyle sharedWithStandard'),'categories':a.get('augmentCategoryDecision',{}).get('categories',[]),'plans':[{**pick(s,'title trigger description'),**gear(s)} for s in a['buildPlans']],'ratings':[pick(s,'id tier reason') for s in a.get('augmentCompatibility',{}).get('ratings',[])],'runes':ids(x['runes']),'spells':ids(x['spells'])})
for x in load('heroes')['heroes']+[load('hwei-profile')]:
 h=heroes[x['name']];r=x['roleId'];assert r not in h['roles'];h['roles'][r]=x['tier'];h.setdefault("legacy",{})[r]=x["id"]
 save('rift/'+h['id']+'-'+r,{**pick(x,'summary skillOrder skillSequence playstyle combos matchups'),**gear(x),'situations':[pick(s,'label trigger changes keepText warning') for s in x.get('matchupAdjustments',{}).get('situations',[])]})
assert len(heroes)==144 and sum(len(h['roles']) for h in heroes.values())==205
assert len({x['id'] for x in heroes.values()})==144
assert [sum(r in h['roles'] for h in heroes.values()) for r in roles]==[50,52,48,23,32]
assert all(v in book for x in book.values() for k in ['buildFrom','upgrades'] for v in x.get(k,[]))
assert all((out/h['pic']).is_file() for h in heroes.values() if h['pic'])
assert [sum(x['group']==g for x in book.values()) for g in ['裝備','符文','召喚師技能','增幅裝置']]==[177,54,9,151]
save('catalog',list(heroes.values()));save('book',book)
for name in ['index.html','theme.css','core.css','app.js','vercel.json','robots.txt','sun.svg']:
 if (root/name).exists():shutil.copyfile(root/name,out/name)
from migrate import migrate
migrate(root,out,list(heroes.values()))
with zipfile.ZipFile(out.parent/'wrguide-v8-beta1.zip','w',8) as z:
 for f in out.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(out))
