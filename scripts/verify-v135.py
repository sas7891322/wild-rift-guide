"""Run from the WRGuide root after generating the v135 static pages."""
import json,re,sys
from pathlib import Path
from collections import Counter,defaultdict
from urllib.parse import urlsplit,unquote
def read(n):return json.loads(Path('assets/data/'+n+'.json').read_text())
h=read('heroes');H=h['heroes']+[read('hwei-profile')];a=read('aram/heroes');A=a['heroes'];S=read('spells');R=read('runes');G=read('aram/augments');P=read('patch');J=read('items-7.3');O=read('official-7.3i')
C=Counter();errors=[];I={j['id']:j for j in J['items']};K={j['name']:j['id'] for j in J['items']};codes=[v['id']for v in O['heroes']];active={k for k,v in I.items() if v['stage']=='主動裝備'}
refs={x['id']for x in G['augments']};sp={v['id']:v for v in S}
rmap={x['id']:(k,x.get('row'))for k,v in R.items()for x in v}
def eq(ok,*msg):
 if not ok:errors.append(' '.join(str(i)for i in msg))
def ids(y):return [z if type(z)==str else z['id']for z in y]
def present(src):return Path(src.removeprefix('../')).is_file()
def runes(x,k):
 r=ids(x);eq(len(set(r))==5 and all(s in rmap for s in r),k,'rune references')
 b,u,v,w,z=map(rmap.get,r)
 eq(b[0]=='keystone' and u[0]==v[0]==w[0] and sorted([u[1],v[1],w[1]])==[1,2,3] and z[0] not in ['keystone',u[0]],k,'rune layout')
exclusive=[{K[i]for i in g.split()}for g in ['致死宣告 多明尼克的問候 席利妲咒怨','魔提斯深淵 不朽盾弓 史特拉克手套','虛空之杖 死墓之花','三相之力 聖裂之杖 寒冰霸拳 巫妖之禍 暮夜與黎明']]
def gear(x,k):
 g=ids(x);eq(len(g)==len(set(g))==5 and all(i in I for i in g),k,'items',g)
 eq(len(active.intersection(g))<=1,k,'multiple actives')
 for gr in exclusive:eq(len(gr.intersection(g))<2,k,'overlap',gr.intersection(g))
def config(v,k,mode,main):
 gear(v['items'],k)
 b=ids(v['boots']);eq(len(b)==2 and b[1] in I[b[0]]['upgrades'],k,'boot order')
 eq(all(i in I for i in ids(v.get('starterItems',[]))),k,'start')
 if mode=='R' and main['roleId']=='support':eq(main['starterItems'][0]+'-evolved' in v['items'],k,'support item')
 if 'runes'in v:
  runes(v['runes'],k);C['runeSets']+=1
  s=ids(v['spells']);eq(len(set(s))==len(s)==2 and all(i in sp or (i=='snowball-chariot'and mode!='R')for i in s),k,'spells')
  if mode=='R':eq(('smite'in s)==(main['roleId']=='jungle')and 'snowball-chariot'not in s,k,'smite')
  else:eq(not set(s).intersection(['smite','teleport']),k,'rift spell in ARAM')
  C['spellSets']+=1
 C['paths']+=1;C[mode+'Paths']+=1
def review(v,k,m,mode):
 t=v['patch73iReview'];eq(t['patch']=='7.3i'and t['version']=='v135'and t['date']=='2026-12-23'and t['kitSources']==[O['source'],O['crossCheckSource']],k,'review')
 eq(t['mode']==mode and t['tierAfter']==v.get('tier') and t['directChange']==(m in codes) and all(f['reason'] for f in t['fields']),k,'review fields')
 nums=v['patch73iCommonNumbers'if mode=='X'else'patch73iNumbers'];eq(nums==next((z['groups']for z in O['heroes'] if z['id']==m),[]),k,'official diff')
 C['profiles']+=1;C[mode+'Direct']+=int(m in codes);C[mode+'Impacts']+=bool(t['itemRefs'])
 if t['pending']:C[mode+'Limits']+=1
 for key,val in t['itemRefs'].items():C[mode+key]+=1;C['itemLocations']+=len(val)
def cards():
 text=Path('pages/guides.html').read_text()
 blocks=re.findall(r'<article class="guide-role-card">.*?</article>',text,re.S)
 eq(len(blocks)==5,'five lanes')
 for b in blocks:
  r=re.search(r'heroes.html\?role=(\w+)',b)[1]
  eq(int(re.search(r'本路線收錄 (\d+)',b)[1])==sum(x['roleId']==r for x in H),r,'lane count')
  links=re.findall(r'href="../share/heroes/([^"]+)\.html"><span>([^<]+)</span>([^<]+)</a>',b)
  eq(len(links)==6,r,'tier links')
  for key,tier,name in links:
   x=by[key];eq(tier==x['tier'] and name==x['name']and r==x['roleId'],key,'stale tier card');C['tierCards']+=1
def htmlpage(v,k,group):
 s=Path('share/'+group+'/'+k+'.html').read_text()
 eq('7.3i'in re.search(r'<title>(.*?)</title>',s)[1] and 'id="review73i"'in s and '2026-12-23'in s,k,'page status')
 eq('noindex,follow'in s and 'href="https://www.wrguide.com/share/'+group+'/'+k+'.html"'in s,k,'guide robots/canonical')
 eq(re.findall(r'data-config-group="items" data-config-id="([^"]+)"',s)==ids(v['items']),k,'static items')
 eq(re.findall(r'data-config-group="runes" data-config-id="([^"]+)"',s)==ids(v['runes']),k,'static rune order')
 if group=='heroes':eq(re.findall('data-skill-key="(.*?)"',s)==v['skillSequence'],k,'static level order')
 else:
  eq('id="aaa"'in s,k,'static AAA')
  for ix,plan in enumerate(v['aaaAram']['buildPlans']):eq(re.findall('data-config-group="aaa-'+str(ix)+'" data-config-id="(.*?)"',s)==ids(plan['items']),k,'static AAA plan',ix)
 for js in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):json.loads(js)
 C['readPages']+=1
eq(len(h['heroCatalog'])==len(set(x['baseId']for x in H))==len(A)==144,'roster')
eq(set(ids(h['heroCatalog']))==set(ids(A))==set(x['baseId']for x in H),'hero keys')
eq(len(H)==len(set(ids(H)))==205 and len(set(ids(A)))==144,'unique')
eq(Counter(x['tier']for x in A)==a['tierCounts'],'aram tiers')
eq(P['version']==h['version']==a['gameVersion']==G['gameVersion']==J['version']=='7.3i' and P['siteVersion']=='v135','patch')
eq(O['publishedAtTaipei']=='2026-12-23T18:00:00+08:00'and O['effectiveAt']is None and len(O['items'])==3 and len(codes)==8,'announcement')
eq(O['standardAramBalance']==[]and not any(O['aaa'].values()),'no new mode numbers')
C['officialRows']=sum(len(t['rows']) for x in O['heroes'] for t in x['groups'])+sum(len(z['rows'])for z in O['items'])
eq(C['officialRows']==18,'official rows')
for t in O['items']:
 j=I[t['id']];i=next(z for z in read('items')['items'] if z['name']==t['name']);eq(i['price']==j['price']and i['stats']==j['stats'] and j['patch73i']['rows']==t['rows'],j['name'],'item sync')
eq(I['wr73-9179']['price']==2900 and '最大生命 2% 'in I['wr73-9288']['passives'][0]['description'] and '10% 傷害'in I['wr73-9278']['passives'][0]['description'],'official item values')
idx={(x['roleId'],x['name']):x for x in H};by={x['id']:x for x in H}
eq(Counter(t['detailHeroId']for x in h['heroCatalog']for t in x['roles'])==Counter(ids(H)),'catalog role references')
for hh in h['heroCatalog']:
 for t in hh['roles']:
  f=by[t['detailHeroId']];eq(t['tier']==f['tier'] and hh['id']==f['baseId'] and t['roleId']==f['roleId'],f['id'],'catalog tier')
for x in H:
 k=x['id'];m=x['baseId'];review(x,k,m,'R')
 eq(x['patch']=='7.3i'and x['coreItems']==x['items'][:3]and x['playstyle']and x['editorialReview']['tier']['tier']==x['tier'],k,'meta')
 eq(''.join(t['key']for t in x['abilities'])=='PQWER' and all(present(t['icon'])and t['summary'] for t in x['abilities']),k,'abilities')
 for group in x['patch73iNumbers']:
  if group['key']!='base':
   t=next(i for i in x['abilities']if i['key']==group['key'])
   eq([q['value']for q in t['patch73iValues']]==[r['after']for r in group['rows']],k,'live skill')
 q=x['skillSequence'];C['abilities']+=5;C['skillPoints']+=len(q)
 allowed={'jayce':'QQQQQWWWWWEEEEE','yuumi':'QQQQQWWWEEEERRR'}.get(m,'QQQQWWWWEEEERRR')
 eq(Counter(q)==Counter(allowed) and ([i+1 for i,k1 in enumerate(q)if k1=='R']==([] if m=='jayce'else[5,9,13])),k,'skill levels')
 eq(sorted('QWE',key=lambda key:-q[::-1].index(key))==re.findall('[QWE]',x['skillOrder']),k,'skill priority')
 for co in x['combos']:
  C['combos']+=1;eq(bool(co['steps']and co['name'] and co.get('note')),k,'blank combo')
  for step in co['steps']:
   key=step if isinstance(step,str)else step['key'];C['comboSteps']+=1
   eq(key in 'Q W E R AA MOVE FLASH IGNITE P EXHAUST Q3 E2 SMITE ITEM WAIT BARRIER F GHOST E1 KILL HEAL'.split(),k,'step',key)
   alt=key.lower()if key!='F'else'flash'
   if alt in sp and alt not in x['spells']:
    eq(sp[alt]['name'] in co['note'] and '略過'in co['note'],k,'unmarked conditional spell');C['conditionalSpells']+=1
 for z in [x]+x.get('buildVariants',[]):config(z,k,'R',x)
 for s in x['matchupAdjustments']['situations']:
  C['scenarios']+=1
  footwear={t['fromId']:t['toId'] for t in s['changes'] if t['fromId']in x['boots']}
  if footwear:
   pair=[footwear.get(t,t)for t in x['boots']]
   eq(len(footwear)==2 and pair[1]in I[pair[0]]['upgrades'],k,'shoe change')
   C['bootSwaps']+=1
  for z in s['changes']:
   C['swaps']+=1;src=z['fromId'];dst=z['toId'];ar=x['runes'] if z['type']=='rune'else x['items']
   if src in footwear:continue
   eq(src in ar and dst not in ar and z['reason'] and z['condition'],k,'swap',src,dst)
   (runes if z['type']=='rune'else gear)([dst if u==src else u for u in ar],k+' '+s['id'])
 choices=x['matchups'];eq(not set(choices['good'])&set(choices['bad']),k,'contradictory')
 for group in ['good','bad','conditional','otherRoles']:
  for name in choices.get(group,[]):
   eq(name!=x['name'] and name in {u['name']for u in A},k,'matchup',name)
   if group in ('good','bad'):
    opp=idx.get((x['roleId'],name));eq(opp and x['name']not in opp['matchups'][group],k,'reciprocal',name)
   C['matchups']+=1
 for j in x.get('suitableSupports',[]):eq(('support',j['name'])in idx and j['reason'],k,'support');C['supportPairs']+=1
 htmlpage(x,k,'heroes')
for x in A:
 m=x['id'];y=x['aaaAram'];review(x,m,m,'A');review(y,m,m,'X')
 eq(x['patch']==y['version']==x['tierListVersion']=='7.3i'and x['playstyle'] and y['playstyle'] and x['balance'],m,'ARAM meta')
 for v in [x]+x.get('buildVariants',[]):config(v,m,'A',x)
 eq(len(set(ids(x['situationalItems'])))==len(x['situationalItems']),m,'duplicate alternate')
 for it in x['situationalItems']:
  k=it['id'];C['aramSituationals']+=1
  eq(k in I and I[k]['name']==it['name'] and it.get('reason'),m,'alternative',k)
  if k in ids(x['items']):eq(it['action']in ['reorder','retain'],m,'duplicate purchase')
  elif k in active and set(ids(x['items']))&active:eq(it.get('replaceId') in set(ids(x['items']))&active,m,'active item alternative')
 eq(ids(x['runes'])==ids(y['runeReuse']['runes']),m,'shared runes')
 abilities=next(g['abilities']for g in H if g['baseId']==m)
 eq([abilities[int(k)]['icon'].removeprefix('../') for k in re.findall('[123]',x['skillOrder'])]==x['skillIcons'],m,'ARAM skill icons')
 for v in y['buildPlans']:config(v,m+' '+v['title'],'X',x);eq(v['trigger'] and v['description'],m,'path trigger')
 for v in [x]+y['buildPlans']+x.get('buildVariants',[]):
  for z in v['items']+v['boots']+v.get('starterItems',[]):eq(z['name']==I[z['id']]['name'] and present(z['icon']),m,'item labels/icons',z['name'])
 ratings=y['augmentCompatibility']['ratings']
 eq(len(ratings)==len(set(ids(ratings)))==y['augmentCompatibility']['total'] and set(ids(ratings))<=refs,m,'augment references')
 eq(all(z.get('reason')and z.get('tag')and z['tier']in ['S+','S','A','B','C','D']for z in ratings),m,'augment reason')
 C['augments']+=len(ratings);htmlpage(x,m,'aram')
eq(len(refs)==G['total']==151 and C['profiles']==493 and C['readPages']==349,'guide and card totals')
cards()
print(json.dumps(C,ensure_ascii=False));print('issues',len(errors))
for item,n in Counter(errors).most_common(14):print(n,item[:126])
if errors:sys.exit(1)

