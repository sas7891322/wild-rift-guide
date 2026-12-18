from pathlib import Path
import json,shutil,zipfile
root=Path(__file__).resolve().parent
out=root.parent.parent/'alpha2-site'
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
 for x in arr:book[x['id']]=dict(group=group,icon=icon(x.get('icon')),**pick(x,'name description stats passives price effect'))
def ids(arr):
 res=[]
 for x in arr:
  if isinstance(x,dict):
   i=x['id']
   if i not in book:book[i]=dict(group='模式專用',name=x['name'],icon=icon(x.get('icon')))
  else:i=x
  if i not in book:print('unknown',i)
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
 h=heroes[x['name']];r=x['roleId'];assert r not in h['roles'];h['roles'][r]=x['tier']
 save('rift/'+h['id']+'-'+r,{**pick(x,'summary skillOrder skillSequence playstyle combos matchups'),**gear(x),'situations':[pick(s,'label trigger changes keepText warning') for s in x.get('matchupAdjustments',{}).get('situations',[])]})
assert len(heroes)==144 and sum(len(h['roles']) for h in heroes.values())==205
save('catalog',list(heroes.values()));save('book',book)
for name in ['index.html','theme.css','core.css','app.js','vercel.json','robots.txt','sun.svg']:
 if (root/name).exists():shutil.copyfile(root/name,out/name)
with zipfile.ZipFile(out.parent/'wrguide-v8-alpha2.zip','w',8) as z:
 for f in out.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(out))
