"""Apply the scoped 7.3g Rift review and emit a per-guide evidence ledger.

This is a patch-diff + editorial/invariant review, NOT a full numerical data mine.
Unchanged skill numbers retain their original evidence and six known gaps remain.
Only heroes.json, hwei-profile.json and the Rift report are written.
"""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'assets/data'
DATE = '2026-11-30'
PATCH = '7.3g'
SOURCE = 'https://wildrift.leagueoflegends.com/zh-tw/news/game-updates/wild-rift-patch-notes-7-3g/'
SCOPE = ('逐份檢查召喚峽谷定位、評級、五件出裝、鞋線、符文、召喚師技能、技能、加點、連招、對局、前中後期與情境替換；'
         '本輪以7.3g官方差異更新數值，並用本站獨立邏輯重審配置。未變動的完整技能數值沿用既有來源，未重新逐級實測；不採外站Tier或勝率。')
LIMIT = '官方差異確認不等於所有英雄全級數值或特殊互動已驗證；既有六項缺證問題保留，策略判斷不表示統計勝率。'

def read(name):
    return json.loads((DATA / name).read_text())

H = read('heroes.json')
HW = read('hwei-profile.json')
HEROES = H['heroes'] + [HW]
BY = {h['id']: h for h in HEROES}
ITEMS = {x['id']: x for x in read('items-7.3.json')['items']}
RUNES = {x['id']: dict(x, tree=tree) for tree, rows in read('runes.json').items() for x in rows}
SPELLS = {x['id']: x for x in read('spells.json')}
BASE = {h['id']: deepcopy(h.get('reviewBaseline130', {
    'tier': h['tier'], 'runes': h['runes'], 'items': h['items'], 'boots': h['boots'],
    'editorialReview': h.get('editorialReview', {}), 'sourceNote': h.get('sourceNote', ''),
})) for h in HEROES}

NUMBERS = {
    'vayne': [
        {'title': '二技｜神聖銀箭', 'rows': [{'label': '目標最大生命真實傷害', 'before': '6/7/8/9%', 'after': '5.5/7/8.5/10%'}]},
        {'title': '大絕｜死亡通緝', 'rows': [{'label': '額外物攻', 'before': '30/40/50', 'after': '40/50/60'}]},
    ],
    'irelia': [
        {'title': '基礎能力', 'rows': [{'label': '基礎物攻', 'before': '58', 'after': '62'}]},
        {'title': '一技｜利刃衝擊', 'rows': [
            {'label': '基礎冷卻', 'before': '9/8/7/6秒', 'after': '8/7/6/5秒'},
            {'label': '治療物攻係數', 'before': '9/11/13/15%物攻', 'after': '11/13/15/17%物攻'},
        ]},
    ],
    'garen': [{'title': '三技｜審判', 'rows': [
        {'label': '每轉基礎傷害', 'before': '13/17/21/25', 'after': '10/13/16/19'},
        {'label': '每轉總物攻係數', 'before': '25/30/35/40%', 'after': '30/36/42/48%'},
        {'label': '物防削減', 'before': '10%', 'after': '15%'},
    ]}],
    'aurora': [{'title': '一技｜二重靈咒', 'rows': [
        {'label': '首次施放彈道寬度', 'before': '原判定', 'after': '縮小（官方未列尺寸）'},
        {'label': '再次施放彈道寬度', 'before': '原判定', 'after': '增加（官方未列尺寸）'},
    ]}],
    'smolder': [
        {'title': '二技｜悶燃黏嚏', 'rows': [{'label': '基礎冷卻', 'before': '12/11/10/9秒', 'after': '13/12/11/10秒'}]},
        {'title': '三技｜振翼高飛', 'rows': [{'label': '基礎冷卻', 'before': '18/16/14/12秒', 'after': '22/19/16/13秒'}]},
    ],
    'sylas': [
        {'title': '一技｜鍊斬', 'rows': [{'label': '爆炸對士兵傷害比例', 'before': '30%', 'after': '35%'}]},
        {'title': '二技｜弒君之道', 'rows': [{'label': '基本治療額外生命係數', 'before': '5%', 'after': '6.5%'}]},
    ],
}

IMPACT = {
    'vayne': '二技1級真傷略降、2級持平、3至4級提高；大絕各級多10物攻。後期反坦較強，但狂戰／槍銅與鬼索同時減攻速、鞋子回血下降，短射程及清線弱點仍在，保留A。',
    'irelia': '基礎物攻增加4、一技各級少1秒冷卻且治療係數提高2個百分點，改善補兵失誤後的循環與換血；仍需兵線、標記及普攻穿插，兩路保守維持A。AAA的被動暴擊與一技魔攻適性傷害不套入峽谷。',
    'garen': '三技基礎傷害降低、總物攻係數提高，各級新舊每轉傷害約在60／66.67／71.43／75總物攻相等（本站依公告公式計算）；不能說成無條件增傷。現有黑色切割者與精進之矛提供物攻，15%削甲強化持續貼身收益；暫升A，仍受缺乏突進與拉扯限制。',
    'aurora': '一技首次施放判定縮窄，回收判定加寬，不能只看回收改善就假設首段更容易命中；維持A，先對準首段再移動調整回收角度。公告未給寬度，不補猜碼數。',
    'smolder': '二技各級多1秒冷卻，三技依階級多4/3/2/1秒；前期安全堆層與失誤後撤退更受限，保守由S調至A。25/100/175層門檻沒有在本次改動，主一技與技能流核心保留。',
    'sylas': '一技爆炸對士兵比例35%與二技額外生命治療6.5%改善清線及帶生命裝的換血；這不是所有一技傷害提高35%。時光之杖與近身循環更契合，仍受重創、硬控、兵線擋鎖鏈及可偷大絕品質限制，維持中路A保守暫定。',
}

ITEM_IMPACT = {
    'wr73-9070': '鬼索攻速30%→25%；疊層與普攻特效路線仍成立，成形前不能照舊估計輸出頻率。',
    'wr73-9078': '不朽盾弓近戰護盾380–700、遠程320–550；遠程滿級上限沒有增加，仍是承受爆發的選項，不取代走位。',
    'wr73-9393': '熾灼魔器攻速增益30%→25%；優先給能持續普攻的隊友，無法輸出時單靠攻速增益沒有收益。',
    'wr73-9408': '和諧回音魔攻40→25；治療被動未在本次改值，保留續航用途，但不能沿用舊魔攻估算技能治療、護盾或傷害。',
    'wr73-9472': '狂戰士護脛攻速35%→30%、命中回血10→5；前期換血續航變弱，不能因有鞋就主動承受消耗。',
    'wr73-9474': '槍銅護脛攻速50%→45%、命中回血12→5；持續普攻收益降低，安全輸出空間仍比盲目升三級鞋重要。',
}
FOCUS_NOTE = '絕對專注改為生命高於70%才提供2–18物攻／3.3–30魔攻；不能把加成當作整場常駐。'

RUNE_CHANGES = {
    'ezreal': '伊澤瑞爾靠一技反覆命中與三技自保；改卓越取得不受70%血線限制的技能循環，降低被消耗後輸出和退路一起衰退的風險。',
    'aurora-mid': '歐羅拉需要反覆一技往返及二、三技調位；改卓越保留低血線時的技能循環，避免進場受傷即失去絕對專注。',
    'diana-mid': '黛安娜突進後容易承傷，無法穩定維持70%生命；改卓越服務護盾及下一輪技能，月光刷新仍須先命中。',
    'ekko-mid': '艾克換血、等待二技與回撤需要多輪技能；改卓越減少依賴高血線首輪爆發，大絕仍不保證被控時可按。',
    'fizz-mid': '飛斯三技兼具傷害和保命，近身後很難維持70%生命；改卓越優先縮短技能空窗，不用首輪面板取代撤退能力。',
    'twisted-fate-mid': '逆命的價值是清線、黃牌與支援，改同排卓越提高技能循環穩定性；保留法力流繫帶與光輝披風，沒有跨排塞入第四枚主系符文。',
}

BOOT_REASONS = {
    'wr73-9463': '貪婪護脛的適性輸出與全能吸血符合技能／普攻換血，三級不朽之靴仍需依血線運用；不是每次回城都優先升三級。',
    'wr73-9467': '愛歐尼亞之靴以技能循環及召喚師技能節奏為主，適合此頁功能或開戰任務；不把技能加速等同免控。',
    'wr73-9472': '保留狂戰士護脛服務持續普攻與特效觸發；攻速及回血削弱已計入，遭魔傷控制或物理普攻壓制時仍可按情境換防禦鞋。',
    'wr73-9476': '水星之靴處理魔法傷害與可被韌性縮短的控制；擊飛不能靠韌性解決。',
    'wr73-9480': '鍍板鋼蓋服務貼身承傷及抗普攻；遇魔法傷害與可縮短控制時改整條水星鞋線，不同時買兩雙鞋。',
    'wr73-9484': '魔力之靴支援魔法輸出；若被先手擊殺，應先用防禦鞋確保能施法，不能只追求面板傷害。',
    'wr73-9488': '爆發之靴配合物理爆發／穿透路線；有安全技能角度時才有收益，三級升級不應壓縮必需的保命或穿透核心。',
}

def names(ids, catalog):
    return ' → '.join(catalog[x]['name'] for x in ids)

def ability(h, key):
    return next(a for a in h['abilities'] if a['key'] == key)

def retire_value(a, field, labels):
    old = a.get(field, [])
    removed = [v for v in old if v['label'] in labels]
    if not removed:
        return
    a.setdefault('valueHistory130', []).append({'field': field, 'supersededBy': PATCH, 'values': deepcopy(removed)})
    remain = [v for v in old if v['label'] not in labels]
    if remain:
        a[field] = remain
    else:
        a.pop(field)

def set_values(h, key, values):
    a = ability(h, key)
    a['patch73gValues'] = [{'label': label, 'value': value} for label, value in values]
    a['patch73gSource'] = SOURCE

def apply_direct(h):
    base = h.get('baseId', h['id'])
    h['patch73gNumbers'] = deepcopy(NUMBERS.get(base, []))
    if base == 'vayne':
        retire_value(ability(h, 'W'), 'patch73Values', {'取決於最大生命的真實傷害'})
        retire_value(ability(h, 'R'), 'patch73Values', {'物攻'})
        set_values(h, 'W', [('目標最大生命真實傷害', '5.5/7/8.5/10%')])
        set_values(h, 'R', [('額外物攻', '40/50/60')])
        h['summary'] = '前期仍要承受射程與清線劣勢；7.3g二技1級真傷略降、後段提高，大絕物攻增加。成形後靠真傷、翻滾隱形與釘牆處理高生命目標，仍需安全連續命中，不能忽略硬控與保排。'
    elif base == 'irelia':
        retire_value(ability(h, 'Q'), 'patch73fValues', {'治療量'})
        set_values(h, 'Q', [('基礎冷卻', '8/7/6/5秒'), ('治療物攻係數', '11/13/15/17%物攻')])
        h['playstyle']['前期'] = ('7.3g基礎物攻62、一技治療提高；先以普攻壓低小兵血量，再用可擊殺的一技刷新疊被動。'
                               '一技冷卻縮短不代表可以空交，沒有標記或能擊殺的士兵時，仍要保留回到安全位置的路線。')
    elif base == 'garen':
        set_values(h, 'E', [('每轉傷害', '10/13/16/19＋30/36/42/48%總物攻'), ('物防削減', '15%')])
        h['tier'] = 'A'
        h['playstyle']['中期'] = ('黑色切割者配合審判多次命中處理前排；7.3g審判削甲提高至15%，物攻裝也更能兌現新係數。'
                               '以亡者肩甲找接近角度，控制未交時先留勇氣承接第一輪；切割者與審判的削甲不能直接相加。')
    elif base == 'aurora':
        set_values(h, 'Q', [('首次施放彈道', '寬度縮小；官方未提供尺寸'), ('再次施放彈道', '寬度增加；官方未提供尺寸')])
        ability(h, 'P')['summary'] = '普攻與技能對敵人累積靈界層數，觸發額外傷害並取得精魂回復；進入靈界的移速效果須由相應技能條件取得。'
        h['playstyle']['前期'] = ('一技首段判定在7.3g縮窄，先等對手補刀或被限制走位時出手，再調整角度回收。'
                               '回收判定加寬不等於首段保證命中；二技與三技至少保留一個撤退選項，避免為第二段傷害走入控制範圍。')
    elif base == 'smolder':
        set_values(h, 'W', [('基礎冷卻', '13/12/11/10秒')])
        set_values(h, 'E', [('基礎冷卻', '22/19/16/13秒')])
        h['tier'] = 'A'
        h['playstyle']['前期'] = ('以一技尾刀及安全命中英雄累積龍性精通。7.3g二技基礎冷卻13/12/11/10秒，'
                               '不要連續空耗魔力等下一輪；三技基礎冷卻22/19/16/13秒，前期交掉後撤退空窗更長，敵方打野位置不明時保留。')
        h['combos'][0]['note'] = '二技穿兵消耗後以普攻、一技收尾；7.3g二技冷卻增加，首段未命中就先補兵。三技撤退空窗更長，不為追第二輪技能交掉。'
    elif base == 'sylas':
        set_values(h, 'Q', [('爆炸對士兵傷害比例', '35%')])
        set_values(h, 'W', [('基本治療額外生命係數', '6.5%')])
        ability(h, 'Q')['details'][1] = '7.3g官方：爆炸對士兵造成35%傷害。舊截圖顯示冷卻9秒，但缺少完整技能階級／技能加速條件，不能當作全級基礎冷卻。'
        ability(h, 'W')['details'] = [
            '舊截圖當前階級：傷害75＋60%魔攻；基本治療的固定部分為30＋30%魔攻。7.3g官方已將額外生命係數由5%提高為6.5%。',
            '舊截圖記錄損失生命會提高治療；本輪未以舊截圖推算新版完整最大治療表。舊截圖冷卻12秒仍缺少階級與技能加速條件，完整成長表待確認。',
        ]
        h['skillDataCaveats'] = [
            '7.3g官方只確認本次一技對兵比例與二技額外生命治療係數；其餘截圖為單一展示階級，不推算完整傷害、冷卻或魔力表。',
            '中路Tier為A（本站保守暫定）；不以電腦版排名或未核實勝率替代，偷取大絕特殊互動仍待逐項核實。',
        ]
        h['playstyle']['前期'] = ('鍊斬爆炸對士兵比例提高到35%，仍要先壓低小兵血量再清線。二技額外生命治療係數提高到6.5%，'
                               '但必須命中英雄才回血；遠程控制未交時不要穿越兵線，先保住回城節點，再找能退出的短換血。')
        specs = [
            ('tank', '高生命前排', '敵方高生命前排讓短爆發無法收尾，而且自己能持續命中。', 'wr73-9187', 'wr73-9204', '巫妖改黎安卓', '放棄施法後普攻爆發，改以持續魔法傷害處理高生命目標；敵方主要堆魔防時先保留虛空之杖。'),
            ('burst', '魔法爆發與先手', '敵方遠程魔法先手讓自己進場前便失去大半生命。', 'wr73-9219', 'wr73-9196', '帽子延後、補女妖', '犧牲死亡之帽的輸出成長，取得擋第一發技能的機會；女妖護盾被消耗掉後仍需等隊友先進。'),
            ('cc', '魔傷與控制鏈', '敵方以魔法傷害及可被韌性縮短的控制限制近身。', 'wr73-9484', 'wr73-9476', '二級鞋改水星', '整條鞋線改水星之靴→鎖鏈軍靴；韌性不縮短擊飛，也不保證能在硬控中按出二技。'),
            ('heal', '反覆治療', '團隊缺乏穩定重創，敵方治療持續抵銷集火。', 'wr73-9187', 'wr73-9168', '巫妖改黑魔禁書', '承擔重創分工，付出施法後普攻爆發；不要為單次小治療就打亂時光與中婭的生存核心。'),
            ('shield', '反覆大型護盾', '團隊沒有反盾來源，大型護盾使目標無法被收尾。', 'wr73-9187', 'wr73-9165', '巫妖改水仙三叉戟', '在能持續施加魔法傷害時承擔反盾；同一巫妖裝備格和反坦、重創選項擇一，不同時全買。'),
        ]
        h['matchupAdjustments'] = {'intro': '賽勒斯先保住近身與第二輪技能，再依實際威脅替換一格；這些是本站保守情境方案。', 'logicVersion': 'v130-7.3g', 'roleId': 'mid', 'archetype': 'ap-fighter', 'situations': []}
        for sid, label, trigger, oldid, newid, title, reason in specs:
            changes = [{'type': 'item', 'fromId': oldid, 'toId': newid, 'title': title, 'condition': trigger, 'reason': reason}]
            if sid == 'cc':
                changes.append({'type': 'item', 'fromId': 'wr73-9486', 'toId': 'wr73-9478', 'title': '三級鞋對應鎖鏈軍靴', 'condition': trigger, 'reason': '與二級水星之靴成套替換，不在五件成裝之外再買第二雙鞋。'})
            h['matchupAdjustments']['situations'].append({'id': sid, 'label': label, 'trigger': trigger, 'priority': '符合威脅才調整', 'changes': changes, 'keepTitle': '保留近身循環', 'keepText': '先保留能進場並等到第二輪技能的配置；同一格的候選擇一，不把所有情境加購。', 'warning': '替換會犧牲原裝備功能；先看隊伍是否已有相同分工。'})
    if h['id'] in RUNE_CHANGES:
        h['runes'] = ['transcendence' if x == 'absolute-focus' else x for x in BASE[h['id']]['runes']]
        for s in h.get('matchupAdjustments', {}).get('situations', []):
            for c in s.get('changes', []):
                if c.get('type') == 'rune' and c.get('fromId') == 'absolute-focus':
                    c['fromId'] = 'transcendence'
                    c['reason'] = c.get('reason', '').replace('絕對專注', '卓越')
    if base == 'jayce':
        h['skillSequenceNote'] = '杰西的變形技能不依一般大絕5/9/13級手動加點；本表為Q、W、E各5點，共15點，保留雙形態技能需求。'

def structural_checks(h):
    errors = []
    def ck(ok, detail):
        if not ok:
            errors.append(detail)
    ck(len(h['items']) == 5 and len(set(h['items'])) == 5, '五件成裝必須不同')
    ck(h['coreItems'] == h['items'][:3], '核心三件須對齊預設順序')
    for key in ('items', 'boots', 'starterItems'):
        ck(all(i in ITEMS for i in h.get(key, [])), key + '引用裝備不存在')
    ck(len(h['boots']) == 2, '獨立二、三級鞋線')
    ck(h['boots'][1] in ITEMS[h['boots'][0]].get('upgrades', []), '鞋子升級路線不匹配')
    ck(len(h['spells']) == 2 and len(set(h['spells'])) == 2 and all(s in SPELLS for s in h['spells']), '召喚師技能引用')
    ck(h['roleId'] != 'jungle' or 'smite' in h['spells'], '打野必須帶重擊')
    ck(len(h['runes']) == 5 and all(r in RUNES for r in h['runes']), '五枚符文引用')
    rs = [RUNES[r] for r in h['runes']]
    ck(rs[0]['tree'] == 'keystone', '第一枚為基石')
    ck(len({r['tree'] for r in rs[1:4]}) == 1 and [r['row'] for r in rs[1:4]] == [1, 2, 3], '主系逐排各一')
    ck(rs[-1]['tree'] != rs[1]['tree'], '副系與主系不同')
    ck([a['key'] for a in h['abilities']] == list('PQWER'), '五項技能鍵')
    ck(all(a.get('title') and a.get('summary') and a.get('icon') for a in h['abilities']), '技能名稱圖示摘要缺漏')
    for a in h['abilities']:
        ck((ROOT / a['icon'].replace('../', '', 1)).is_file(), '技能圖示不存在:' + a['key'])
    ck((ROOT / h['avatar'].replace('../', '', 1)).is_file(), '頭像不存在')
    seq = h['skillSequence']; base = h.get('baseId', h['id'])
    ck(len(seq) == 15, '加點必須15點')
    target = {'Q': 5, 'W': 5, 'E': 5} if base == 'jayce' else ({'Q': 5, 'W': 3, 'E': 4, 'R': 3} if base == 'yuumi' else {'Q': 4, 'W': 4, 'E': 4, 'R': 3})
    ck(dict(Counter(seq)) == target, '加點上限')
    ck(base == 'jayce' or [i + 1 for i, s in enumerate(seq) if s == 'R'] == [5, 9, 13], '大絕等級')
    ck(len(h.get('combos', [])) >= 2, '至少兩組連招')
    for c in h.get('combos', []):
        ck(bool(c.get('name') and c.get('steps') and c.get('note')), '連招缺步驟或條件')
        for step in c['steps']:
            stepkey = step.get('key', '') if isinstance(step, dict) else step
            if stepkey.upper() == 'FLASH':
                ck('flash' in h['spells'], '閃現連招與預設技能不符')
    ck(all(h.get('playstyle', {}).get(k) for k in ('前期', '中期', '後期')), '前中後期缺漏')
    ck(all(isinstance(h.get('matchups', {}).get(k), list) for k in ('good', 'bad')), '對局欄位格式')
    ss = h.get('matchupAdjustments', {}).get('situations', [])
    ck(len(ss) >= 4 and len({s['id'] for s in ss}) == len(ss), '至少四種不重複情境')
    for s in ss:
        ck(bool(s.get('trigger')), '情境缺條件')
        for c in s.get('changes', []):
            kind = c.get('type')
            current = {'item': h['items'] + h['boots'], 'rune': h['runes'], 'spell': h['spells']}.get(kind, [])
            catalog = {'item': ITEMS, 'rune': RUNES, 'spell': SPELLS}.get(kind, {})
            ck(c.get('fromId') in current, '情境替換來源不在目前配置:' + str(c.get('fromId')))
            ck(c.get('toId') in catalog and c.get('toId') not in current, '情境替換目標不存在或重複:' + str(c.get('toId')))
            ck(bool(c.get('condition') and c.get('reason')), '情境替換缺理由')
    return errors

records = []
for h in HEROES:
    h.setdefault('reviewBaseline130', deepcopy(BASE[h['id']]))
    apply_direct(h)
    id = h['id']; base = h.get('baseId', id); old = BASE[id]; logic = h['logicReview127']
    direct = base in NUMBERS
    pending = deepcopy(old['editorialReview'].get('pending', []))
    selected = h['items'] + h['boots']
    changed_items = [i for i in selected if i in ITEM_IMPACT]
    itemnotes = [ITEM_IMPACT[i] for i in changed_items]
    indirect = bool(itemnotes or 'absolute-focus' in old['runes'])
    role_reason = h['role'] + '｜' + h['position'] + '。' + logic['roleTask'] + ' 本次公告未更改分路名單，保留既有定位。'
    mechanics = logic['mechanics']
    tier_reason = IMPACT.get(base, f"維持{h['tier']}。{mechanics}")
    if not direct and itemnotes:
        tier_reason += ' 本頁共用裝備變更已納入：' + '、'.join(ITEMS[i]['name'] for i in changed_items) + '；核心任務未因此改變，不僅依單件增減數值升降Tier。'
    if not direct and 'absolute-focus' in old['runes']:
        tier_reason += ' 絕對專注的門檻及加成削弱已計入；沒有新實戰樣本，不據此虛構勝率變動。'
    item_reason = '保留起手' + names(h['starterItems'], ITEMS) + '；五件順序為' + names(h['items'], ITEMS) + '。' + logic['build']
    item_reason += (' 本次相依變更：' + ' '.join(ITEM_IMPACT[i] for i in h['items'] if i in ITEM_IMPACT)) if any(i in ITEM_IMPACT for i in h['items']) else ' 7.3g未直接改動這五件裝備，沿用機制相容的核心；不宣稱已計算所有配裝傷害極值。'
    boot_reason = names(h['boots'], ITEMS) + '。' + BOOT_REASONS[h['boots'][0]]
    boot_reason += ' ' + ' '.join(ITEM_IMPACT[i] for i in h['boots'] if i in ITEM_IMPACT)
    rune_reason = '目前為' + names(h['runes'], RUNES) + '。'
    if id in RUNE_CHANGES:
        rune_reason += RUNE_CHANGES[id] + ' ' + FOCUS_NOTE
    else:
        rune_reason += logic['runes']
        if 'absolute-focus' in h['runes']:
            rune_reason += ' ' + FOCUS_NOTE + ' 保留用途為安全開戰前的首輪傷害；低於門檻後不計加成，承傷型對局可改卓越或防禦副系。'
    spell_reason = names(h['spells'], SPELLS) + '。' + logic['spells'] + ' 7.3g沒有召喚師技能直接改值。'
    if h['roleId'] == 'jungle':
        spell_reason += ' 重擊的既有非本次公告完整重述之係數疑義仍依共用頁揭露，未補猜。'
    ability_reason = ('本次確認：' + IMPACT[base]) if direct else ('本次官方英雄平衡沒有此英雄；保留既有五項技能摘要與各自來源。' + mechanics)
    ability_reason += ' 其餘完整逐級數值沒有因這次審閱就升格為已實測。'
    if pending:
        ability_reason += f' 本頁仍有{len(pending)}項局部缺證說明。'
    skill_reason = h['skillOrder'] + '；' + logic['skills'] + ' ' + h.get('skillSequenceNote', '')
    if base == 'irelia':
        skill_reason += ' 一技治療及冷卻改善，仍主Q；沒有把AAA限定魔攻係數改成峽谷魔攻出裝。'
    elif base == 'smolder':
        skill_reason += ' 三技冷卻變長仍以保留使用解決，不能為追求逃生頻率就放棄一技成長主軸。'
    elif base == 'sylas':
        skill_reason += ' 保留一級Q、主W副E的保守近身方案；清線壓力大時可先補Q，但不是已證實的勝率最優解。'
    elif base == 'garen':
        skill_reason += ' 保留主E以使用旋轉與削甲；新係數不等於應無條件改全暴擊。'
    combos_reason = '保留' + '、'.join(c['name'] for c in h['combos']) + f'共{len(h["combos"])}組；技能鍵、召喚師技能與條件文字已檢查。' + h['combos'][0]['note']
    combos_reason += ' 連招是情境順序，未以影片逐幀證實全部傷害必定命中。'
    matchups_reason = logic['matchups']
    if base == 'sylas':
        matchups_reason = '不新增缺乏同版本對局樣本的固定優劣與Ban；仍以鎖鏈阻擋、重創、硬控與可偷大絕品質作對局判斷。'
    else:
        matchups_reason += ' 既有對位名單僅沿用機制提示，本輪未取得每一組對線的7.3g勝率證據。'
    play_reason = '前期：' + h['playstyle']['前期'] + ' 中後期延續' + h['position'] + '任務；' + mechanics
    situation_count = len(h['matchupAdjustments']['situations'])
    situ_reason = f'逐筆檢查本頁{situation_count}種情境的原裝備／符文／召喚師技能引用、替換目標與觸發條件；對應目前五件成裝加獨立鞋線，同格候選擇一。'
    if id == 'ezreal':
        situ_reason += ' 強開情境已由卓越改骨甲，與更新後預設符文同步。'
    if base == 'sylas':
        situ_reason += ' 補齊原先缺少的反坦、抗魔法爆發、控制鞋線、重創與反盾方案；近身循環優先，不以五種情境拼成一套。'
    if changed_items:
        situ_reason += ' 盾弓、攻速、回復與護盾收益採7.3g共用資料；選擇仍以實際死亡原因為準。'
    fields = [
        {'key': 'role', 'label': '定位', 'status': 'editorial-retained', 'reason': role_reason},
        {'key': 'tier', 'label': '本站Tier', 'status': 'editorial-updated' if h['tier'] != old['tier'] else 'editorial-retained', 'reason': tier_reason},
        {'key': 'items', 'label': '起手／核心／五件出裝', 'status': 'editorial-retained', 'reason': item_reason},
        {'key': 'boots', 'label': '鞋子', 'status': 'editorial-retained', 'reason': boot_reason.strip()},
        {'key': 'runes', 'label': '符文', 'status': 'editorial-updated' if id in RUNE_CHANGES else 'editorial-retained', 'reason': rune_reason},
        {'key': 'spells', 'label': '召喚師技能', 'status': 'editorial-retained', 'reason': spell_reason},
        {'key': 'abilities', 'label': '五項技能與數值來源', 'status': 'pending' if pending else ('official-updated' if direct else 'baseline-carried'), 'reason': ability_reason},
        {'key': 'skillOrder', 'label': '技能優先／1–15級', 'status': 'editorial-retained', 'reason': skill_reason.strip()},
        {'key': 'combos', 'label': '連招', 'status': 'editorial-updated' if base == 'smolder' else 'structural-checked', 'reason': combos_reason},
        {'key': 'matchups', 'label': '優劣對局與Ban', 'status': 'baseline-carried', 'reason': matchups_reason},
        {'key': 'playstyle', 'label': '前中後期策略', 'status': 'editorial-updated' if direct and base != 'vayne' else 'editorial-retained', 'reason': play_reason},
        {'key': 'situational', 'label': '情境替換', 'status': 'editorial-updated' if id in ('ezreal', 'sylas-mid') else 'structural-checked', 'reason': situ_reason},
    ]
    errors = structural_checks(h)
    review = {
        'patch': PATCH, 'version': 'v130', 'date': DATE, 'scope': SCOPE,
        'source': SOURCE, 'officialSource': SOURCE, 'confidence': 'low' if pending else 'editorial-moderate',
        'externalRankingsUsed': False, 'directChange': direct, 'indirectChange': indirect,
        'tierBefore': old['tier'], 'tierAfter': h['tier'], 'tierReason': tier_reason,
        'impact': IMPACT.get(base, '本次無直接英雄調整；依原機制、所選裝備／符文與分路任務檢查。'),
        'fields': fields, 'itemNotes': itemnotes, 'affectedItems': [ITEMS[i]['name'] for i in changed_items],
        'pending': pending, 'limitation': LIMIT, 'structuralErrors': errors,
        'build': item_reason, 'runes': rune_reason, 'spells': spell_reason,
        'evidencePolicy': {'officialDiff': 'confirmed-only-for-listed-changes', 'unlistedNumbers': 'historical-baseline-not-reverified', 'strategy': 'independent-editorial', 'matchupWinRates': 'not-claimed'},
    }
    h['patch73gReview'] = review
    h['editorialReviewBefore130'] = deepcopy(old['editorialReview'])
    er = {
        'version': 'v130', 'date': DATE, 'status': 'patch-diff-and-field-review', 'sourcePatch': PATCH,
        'sources': [SOURCE], 'checks': [{'field': f['key'], 'title': f['label'], 'status': f['status'], 'detail': f['reason'], 'sources': [SOURCE] if f['key'] == 'abilities' and direct else []} for f in fields],
        'pending': pending, 'limitation': LIMIT,
    }
    for key, reason in [('tier', tier_reason), ('build', item_reason), ('runes', rune_reason), ('spells', spell_reason), ('skills', skill_reason), ('mechanics', ability_reason), ('matchups', matchups_reason)]:
        er[key] = {'status': 'conservative-provisional' if key == 'tier' and base == 'sylas' else 'editorial', 'reason': reason}
    h['editorialReview'] = er
    h['logicReview130'] = {'version': 'v130', 'date': DATE, 'method': SCOPE, 'externalRankingsUsed': False, 'confidence': review['confidence'], 'tierLabel': '保守暫定' if base == 'sylas' else '本站評級', 'tierBefore': old['tier'], 'tierAfter': h['tier'], 'tierReason': tier_reason, 'mechanics': mechanics, 'roleTask': logic['roleTask'], 'build': item_reason, 'runes': rune_reason, 'spells': spell_reason, 'skills': skill_reason, 'matchups': matchups_reason, 'scope': LIMIT}
    h['patch'] = PATCH
    if 'version' in h:
        h['version'] = PATCH
    h['reviewedAt'] = DATE
    h['reviewStatus'] = '7.3g-patch-diff-and-field-review'
    h['guideContentAudit'] = {'version': 'v130', 'date': DATE, 'status': 'patch-diff-and-field-review', 'sourcePatch': PATCH}
    h['sourceNote'] = SCOPE + ' ' + LIMIT
    h['tierLabel'] = '保守暫定' if base == 'sylas' else '本站評級'
    records.append({'id': id, 'baseId': base, 'name': h['name'], 'roleId': h['roleId'], **deepcopy(review)})

for c in H['heroCatalog']:
    for role in c['roles']:
        role['tier'] = BY[role['detailHeroId']]['tier']

H['version'] = PATCH
H['updated'] = DATE
for role, meta in H['laneMeta'].items():
    n = sum(h['roleId'] == role for h in HEROES)
    meta.update(verification=f'{n}份分路攻略完成7.3g差異與12欄位檢查；歷史數值與缺證項保留來源限制。', detailVersion='v130-7.3g-field-review', guideAuditVersion='v130', guideAuditStatus='patch-diff-and-field-review')
note = 'v130｜7.3g：143位英雄／204份峽谷攻略逐份12欄位檢查；6位英雄8份攻略官方差異更新，史矛德S→A、蓋倫B→A，6份符文改卓越。既有6項缺證機制保留，不宣稱完整逐級實測。'
H['notes'] = [note] + [n for n in H['notes'] if not n.startswith('v130｜')]
pending_records = [{'id': h['id'], 'detail': p} for h in HEROES for p in h['patch73gReview']['pending']]
tier_changes = [{'id': h['id'], 'before': BASE[h['id']]['tier'], 'after': h['tier'], 'reason': h['patch73gReview']['tierReason']} for h in HEROES if h['tier'] != BASE[h['id']]['tier']]
rune_changes = [{'id': h['id'], 'field': 'runes', 'before': BASE[h['id']]['runes'], 'after': h['runes'], 'reason': RUNE_CHANGES[h['id']]} for h in HEROES if h['runes'] != BASE[h['id']]['runes']]
errors = [{'id': r['id'], 'issues': r['structuralErrors']} for r in records if r['structuralErrors']]
assert len(HEROES) == 204 and len({h.get('baseId', h['id']) for h in HEROES}) == 143
assert len(pending_records) == 6
assert len([r for r in records if r['directChange']]) == 8
report = {
    'version': 'v130', 'patch': PATCH, 'date': DATE, 'source': SOURCE, 'scope': SCOPE, 'limitation': LIMIT,
    'guides': len(HEROES), 'champions': 143, 'fieldsPerGuide': 12, 'fieldChecks': len(HEROES) * 12,
    'directChampionChanges': 6, 'directGuideChanges': 8, 'indirectGuides': sum(r['indirectChange'] for r in records),
    'tierChanges': tier_changes, 'configurationChanges': rune_changes, 'pendingMechanics': pending_records,
    'byRole': dict(Counter(h['roleId'] for h in HEROES)), 'statusCounts': dict(Counter(f['status'] for r in records for f in r['fields'])),
    'structuralErrors': errors, 'records': records,
    'renderContract': {'currentReview': 'hero.patch73gReview', 'fields': 'fields[{key,label,status,reason}]', 'currentNumbers': 'hero.patch73gNumbers[{title,rows[{label,before,after}]}]', 'abilityNumbers': 'ability.patch73gValues[{label,value}]', 'history': 'patch73fReview / patch73fNumbers / logicReview127 / valueHistory130 are historical, not current review'},
}
H['patch73gAudit'] = {k: report[k] for k in ['version', 'patch', 'date', 'source', 'scope', 'limitation', 'guides', 'champions', 'fieldsPerGuide', 'fieldChecks', 'directChampionChanges', 'directGuideChanges', 'byRole']}
H['patch73gAudit'].update(tierChanges=tier_changes, configurationChanges=rune_changes, pendingMechanics=6)
if errors:
    print(json.dumps({'errors': errors}, ensure_ascii=False, indent=2))
    raise SystemExit('Structural issues must be resolved before writing the review.')
for filename, content in [('heroes.json', H), ('hwei-profile.json', HW)]:
    (DATA / filename).write_text(json.dumps(content, ensure_ascii=False, indent=2) + '\n')
(ROOT / 'reports').mkdir(exist_ok=True)
(ROOT / 'reports/rift-review-v130.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: report[k] for k in ['guides', 'champions', 'fieldChecks', 'directGuideChanges', 'byRole', 'statusCounts', 'structuralErrors']}, ensure_ascii=False, indent=2))
print(f'Tier changes: {len(tier_changes)}; rune changes: {len(rune_changes)}; pending mechanics: {len(pending_records)}')
