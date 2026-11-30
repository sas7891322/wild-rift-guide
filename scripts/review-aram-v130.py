#!/usr/bin/env python3
"""Apply 7.3g official deltas and audit 143 ARAM / AAA guides without invented baselines.

The sibling patch129 is the preserved input so reruns produce the same review.
Current catalog and official-7.3g.json are authoritative only for announced deltas.
"""
import copy
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / 'patch129'
DATE = '2026-11-30'
PATCH = '7.3g'
SOURCE = 'https://wildrift.leagueoflegends.com/zh-tw/news/game-updates/wild-rift-patch-notes-7-3g/'

def read(path):
    return json.loads(path.read_text())

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

data = read(BASE / 'assets/data/aram/heroes.json')
augments = read(BASE / 'assets/data/aram/augments.json')
official = read(ROOT / 'assets/data/official-7.3g.json')
catalog = {x['id']: x for x in read(ROOT / 'assets/data/items-7.3.json')['items']}
runecatalog = {x['id']: x for entries in read(ROOT / 'assets/data/runes.json').values() if isinstance(entries, list) for x in entries if isinstance(x, dict) and 'id' in x}
augcatalog = {x['id']: x for x in augments['augments']}
hero_deltas = {x['id']: x for x in official['heroes']}
aaa_deltas = {x['id']: x for x in official['aaa']['champions']}
seasonal = {x['id']: x for x in official['aaa']['seasonalBuffs']}
report = {'patch': PATCH, 'date': DATE, 'source': SOURCE, 'scope': '143份標準ARAM與143份符文大亂鬥逐欄資料／配置審查；官方差異、編輯推論、舊來源及待實測分開。', 'tierChanges': [], 'buildChanges': [], 'runeChanges': [], 'augmentReasonCorrections': [], 'validationErrors': [], 'heroes': []}

ITEM_NOTES = {
    'wr73-9078': '7.3g命脈護盾：近戰380–700、遠程320–550；與其他命脈裝備擇一，保護提高不代表可無視集火。',
    'wr73-9472': '7.3g攻速30%、護佑之鋒命中治療5；近身換血與續航低於舊版，受控即死時優先防禦鞋。',
    'wr73-9474': '7.3g攻速45%、護佑之鋒命中治療5；這是狂戰士鞋線的升級選擇，不能把兩雙鞋同時計入成裝。',
    'wr73-9393': '7.3g魔器提供的攻速降至25%；仍要有可對隊友施加的治療或護盾及能持續普攻的受益者。',
    'wr73-9408': '7.3g魔攻降至25；以治療功能決定購買，不把它視為高魔攻爆發裝。',
    'wr73-9070': '7.3g基礎攻速降至25%；反覆普攻與命中特效仍是選用前提，不能單靠削弱就否定整條特效路線。',
}
AAA_ITEM_NOTES = {
    'wr73-9159': '7.3g僅符文大亂鬥：最大魔力轉治療與護盾比例0.18%，標準模式係數不變。',
    'wr73-9159-evolved': '7.3g僅符文大亂鬥：最大魔力轉治療與護盾比例0.18%，不把冠冕每秒治療係數一起改掉。',
    'wr73-9311': '7.3g僅符文大亂鬥：最大生命1200，好戰之心冷卻10秒；必須有脫戰空間，其他觸發條件以當局卡面為準。',
}

# These replace inherited Rift-only rationale in the CURRENT review, preserving archives.
MECHANICS = {
 'amumu': '繃帶與範圍大絕能在單線限制多人；雪球進場仍須等隊友跟上，第一輪控制後要有防裝支撐。',
 'heimerdinger': '砲台能封鎖單線與草叢入口；推進或後撤會改變陣地，離開砲台區後不可照原位置硬打。',
 'karma': '遠距消耗、群體護盾與加速支援單線換血和撤退；缺少持續普攻輸出，必須保護隊伍的主力。',
 'miss-fortune': '彈射壓血與大絕適合單線聚集站位；引導必須有掩護，遭打斷時不能按完整大絕估算傷害。',
 'akali': '煙幕與多段位移能追擊後排；單線缺少繞行空間，先讓隊友引出控制，無法代替前排承傷。',
 'gnar': '小型態消耗與大型態範圍控制支援正面團戰；怒氣和變身時機限制先手，不能每波都承諾完整大絕。',
 'jax': '反擊風暴可阻擋普攻並接暈眩，持續普攻適合第二波進場；單線被技能消耗時需先保血線。',
 'lee-sin': '位移與踢回能把敵人送進隊友火力；單線深入敵陣常無法撤出，後期保留大絕踢走刺客同樣有價值。',
 'nunu-and-willump': '雪球與範圍大絕可打開單線戰場，吞噬提供補給；雪球容易被擋，引導大絕須先確認敵方打斷技能。',
 'renekton': '怒氣強化暈眩與短連招適合跟進近戰；怒氣不足或兩段位移用完後，要退回隊友控制範圍。',
 'rammus': '嘲諷與反普攻防禦能限制敵方物理核心；遇到多法傷、真傷或不依賴普攻的陣容，不能只堆物防。',
 'shen': '嘲諷與擋普攻可保住單線核心，大絕能救被切入隊友；長冷卻與離開前排位置的代價限制主動性。',
 'talon': '短爆發能處理被消耗的後排；單線可用地形有限，不能以峽谷跨牆遊走的效率評估大亂鬥。',
 'tryndamere': '短暫不死與旋轉位移提供切入時間；單線沒有分推空間，被控到大絕結束時很難換到有效擊殺。',
 'bard': '一技雙目標暈眩、補包與大絕可切割單線戰場；大絕也可能保住敵人，先與隊友的爆發時機配合。',
 'fiora': '破綻與格擋可處理靠近的前排；單線多人集火難繞出四面破綻，不能照單挑強度評價團戰。',
 'vayne': '二技真傷與大絕支援打前排，但射程和清線依然受限；7.3g一級二技略降、後段加強，鞋與鬼索削弱部分抵銷收益。',
 'irelia': '兵線和標記可連續刷新一技；7.3g基礎物攻與回血提高、未刷新時冷卻縮短，但正面硬控仍限制進場。',
 'garen': '沉默、減傷與斬殺適合跟進前排；7.3g三技基礎值降低、物攻係數與削甲提高，傷害型鬥士裝受益但不能解決被風箏。',
 'aurora': '一技首次射彈變窄、回程變寬後，應先確認首段命中再利用移動調整回程；位移仍要留出安全退路。',
 'smolder': '單線成長後的範圍輸出仍有價值；7.3g二技與飛行冷卻拉長，疊層及逃生空窗增加，需隊友保護且不能向前亂交飛行。',
 'sylas': '7.3g官方確認標準ARAM承傷80%，且二技額外生命治療係數提高至6.5%；可用半肉魔攻打第二輪，但仍怕重創、控制和不利的敵方大絕池。',
}

AAA_IMPACT = {
 'akali': '承傷80%比舊70%更脆，技能冷卻90%則改善循環；需要先躲控制再進場，不能把冷卻補償誤當額外減傷。',
 'blitzcrank': '造成傷害110%、承傷90%提高鉤中後換血與前排容錯；抓錯目標仍可能替敵方開戰。',
 'mordekaiser': '承傷回到100%，取消舊10%減傷；進入多人火力前先補防禦，不因隔離大絕就略過陣容風險。',
 'yasuo': '造成傷害80%使正面輸出更受限制；風牆與擊飛聯動仍有用，暴擊增幅要先解決近身條件。',
 'miss-fortune': '造成傷害105%、承傷95%提高輸出與容錯；大絕仍需可靠引導角度，不能只因倍率增加就向前站。',
 'sett': '承傷回到100%，不能沿用95%承傷估算抗性；保留二技盾的時機比追求最高真傷更重要。',
 'master-yi': '承傷105%降至100%，改善進場生存；鞋和鬼索攻速削弱、硬控威脅仍在，優先等首輪控制。',
 'singed': '承傷105%降至100%，便於持續移動拉扯；仍須留出跑動空間，不要直線衝進完整控制鏈。',
 'ezreal': '造成傷害105%、承傷95%增加安全消耗收益；一技命中與技能間普攻才是實際輸出的前提。',
 'kogmaw': '攻速係數90%與鞋、鬼索削弱同時壓低攻速路線；射程和百分比傷害仍有效，不能把普攻增幅一律列最高。',
 'sylas': '承傷80%與二技額外生命係數6.5%支持魔攻生命路線；增幅先補進場或續戰，不假設能無限偷取同一人的大絕。',
 'vi': '承傷80%提高指定進場的容錯；選擇隊友接得到的目標，倍率不等於免疫控制或可單獨衝五人。',
 'nasus': '一技冷卻4.5/4/3.5/3秒提高疊層和近戰循環；仍需能安全補刀的兵線，不將它寫入標準ARAM。',
 'bard': '本賽季AAA射程加100，每次普攻讓米普充能少2秒，攻速增幅限制解除；有安全普攻空間時可走納什混合路線。',
 'irelia': '本賽季AAA被動可暴擊，一技新增60%魔攻並改為適性傷害；需要實際暴擊率或魔攻來源才轉裝，未抽到配套仍以鬥士路線起手。',
}

def item_ref(id, reason):
    x = catalog[id]
    return {'id': id, 'name': x['name'], 'icon': x.get('icon', '').removeprefix('../'), 'reason': reason, 'itemSourcePatch': x.get('dataVersion', 'source-retained')}

def rune_ref(id, reason=None):
    x = runecatalog[id]
    return {'id': id, 'name': x['name'], 'icon': x.get('icon', '').removeprefix('../'), 'reason': reason or x.get('description', '')}

def walk_items(obj):
    if isinstance(obj, dict):
        if obj.get('id') in catalog:
            yield obj
        else:
            for key, value in obj.items():
                if key not in {'sources', 'logicReview127', 'review73c', 'review73d', 'review73e', 'review73f', 'patch72eReview', 'fullReview95', 'standardAramAudit', 'sourcesBefore127'}:
                    yield from walk_items(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk_items(value)

def names(entries):
    return '、'.join(x.get('name', x.get('id', '?')) for x in entries)

def field(key, label, status, reason):
    return {'key': key, 'label': label, 'status': status, 'reason': reason}

for h in data['heroes']:
    hid, name = h['id'], h['name']
    aaa = h['aaaAram']
    before_tier = h['tier']
    before_build = [x['id'] for x in h['items']]
    before_runes = [x['id'] for x in h['runes']]
    mechanics = MECHANICS.get(hid, h.get('logicReview127', {}).get('mechanics') or h['summary'])
    if hid == 'sylas':
        h['tier'] = 'A'
        h['tierLabel'] = '本站保守暫定'
        h['balance']['damageTaken'] = '80%'
        h['balance']['sourcePatch'] = '7.3g-partial-official'
        h['balance']['reviewedThrough'] = PATCH
        h['balance']['note'] = '7.3g官方明示承受傷害90%→80%也適用標準ARAM。其他輸出、治療、護盾倍率未在本版公布，維持未核定；不把承傷改善寫成治療倍率。'
        h['items'][1] = item_ref('wr73-9217', '7.3g二技額外生命治療係數提高；魔攻、生命與長戰回復支持第二輪技能。只有安全短打一套時，可改巫妖之禍。')
        h['situationalItems'].append(item_ref('wr73-9187', '敵方脆皮多、能安全施法後接被動普攻時，替換峽谷製造者走短爆發；不能同時假設長戰續航收益。'))
        aaa['buildPlans'][0]['items'] = copy.deepcopy(h['items'])
        aaa['buildPlans'][0]['title'] = '魔攻生命續戰'
        aaa['buildPlans'][0]['badge'] = '保守預設'
        aaa['buildPlans'][0]['description'] = '時光解決魔力與生命，峽谷製造者支援長戰，停滯留給被集火時。7.3g承傷80%和二技額外生命治療加強均已納入；需要安全近身才有第二輪收益。'
        aaa['status'] = 'editorial-reviewed'
        aaa['label'] = '符文大亂鬥條件式攻略'
    if hid == 'smolder':
        h['tier'] = 'A'
        h['playstyle']['7.3g調整'] = '二技冷卻13/12/11/10秒、飛行22/19/16/13秒；飛行留作撤退，二技先求同時命中兵線與英雄，不冒進換層數。官方沒有直接更改每次獲得的層數。'
    if hid == 'yone':
        h['runes'][-1] = rune_ref('bone-plating', '7.3g絕對專注門檻提高到70%且收益下調；犽凝近身常被壓低血線，改骨甲保護第一次接觸。消耗先打掉骨甲後仍應等冷卻。')
    if hid == 'fiddlesticks':
        for r in h['runes']:
            if r['id'] == 'absolute-focus':
                r['reason'] = '7.3g須生命高於70%才有2–18物攻或3.3–30魔攻。保留給視野外高血量開大；正面先被消耗時不能計入增傷。'
    if hid == 'zilean':
        h['items'] = [item_ref(i, reason) for i, reason in [
            ('wr73-9206','反覆炸彈與重置需要魔力和加速；累積滿層才進化，不把進化裝另算一格。'),
            ('wr73-9163','減速與雙炸彈暈眩能標記目標，隊友接傷害才兌現控制收益。'),
            ('wr73-9210','技能加速、生命與命中後移速支援反覆控制及拉開距離。'),
            ('wr73-9219','提高炸彈與復活相關魔攻收益；隊伍缺保命時可延後。'),
            ('wr73-9157','被敵方先手時保留自身施法機會；停滯期間不能替隊友施放復活。')]]
        aaa['buildPlans'][0]['items'] = copy.deepcopy(h['items'])
        aaa['buildPlans'][0]['title'] = '減速控場與復活'
        aaa['buildPlans'][0]['description'] = '以魔力、加速及控場標記支援單線團戰；沒有可持續施加的隊友治療或護盾，不能預設靠基礎技能頻繁觸發魔器。'
        for p in aaa['buildPlans'][1:]:
            p['items'] = copy.deepcopy(h['items'][:-1]) + [item_ref('wr73-9149','隊伍需要範圍補血時，以贖罪神石替換停滯；延遲生效，需預判隊友移動，不是持續治療技能。')]
            p['title'] = '控場與範圍補給'
            p['trigger'] = '隊伍需要補給，而且自身不依賴停滯保命'
            p['description'] = '保留魔力與控制路線，只以贖罪神石提供額外區域治療；時光倒流並非可頻繁使用的一般治療，不能預設持續觸發魔器。'

    if hid in MECHANICS:
        h['summary'] = mechanics
    h['tierReason'] = ('由' + before_tier + '調整為' + h['tier'] + '。' if h['tier'] != before_tier else '維持' + h['tier'] + '。') + mechanics + ' 本站編輯推論，非官方評級或勝率排名。'
    h['patch'] = PATCH
    h['tierListVersion'] = PATCH
    h['reviewStatus'] = '7.3g官方差異與配置逐欄複核；完整數值待實測'
    h['reviewedAt'] = DATE
    if hid != 'sylas':
        h['balance']['reviewedThrough'] = PATCH
        h['balance']['note'] = re.sub(r'本輪核對至7\.3[e-f]', '本輪公告差異核對至7.3g', h['balance'].get('note', ''))
        h['balance']['patch73gStatus'] = '本版未公告標準ARAM專屬調整；現有倍率保留歷史來源，未取得全英雄最新遊戲內總表。'

    # Update only live display copies, not historical patch archives.
    standard_refs = list(walk_items({k: h[k] for k in ['starterItems','items','boots','situationalItems']}))
    aaa_refs = list(walk_items(aaa.get('buildPlans', [])))
    for ref in standard_refs + aaa_refs:
        cid = ref['id']
        if cid in ITEM_NOTES:
            ref['reason'] = name + '：' + ITEM_NOTES[cid]
            ref['itemSourcePatch'] = PATCH
    for ref in aaa_refs:
        if ref['id'] in AAA_ITEM_NOTES:
            ref['reason'] = name + '：' + AAA_ITEM_NOTES[ref['id']]
            ref['aaaSourcePatch'] = PATCH
            ref['mode'] = 'aaa'
    if isinstance(aaa.get('runeReuse'), dict):
        aaa['runeReuse']['runes'] = copy.deepcopy(h['runes'])
        aaa['runeReuse']['note'] = '一般符文共用本頁標準ARAM配置；已核對7.3g絕對專注差異，增幅卡不屬於一般符文。'
    for shared in aaa.get('sharedWithStandard', []):
        if shared.get('title') == '一般符文':
            shared['note'] = '一般符文已重新檢視7.3g觸發條件；符文大亂鬥增幅另依實際抽卡選擇。'
        if shared.get('title') == '技能加點':
            shared['value'] = h['skillOrder']
            shared['note'] = h['skillNote']
    aaa['version'] = PATCH
    aaa['dataVersion'] = '7.3g-v130'
    aaa['reviewedAt'] = DATE
    aaa['pilotNote'] = mechanics + ' ' + AAA_IMPACT.get(hid, '增幅先補這位英雄的進場、輸出或生存條件；卡面效果能觸發後才考慮換掉核心裝。')
    if hid in AAA_IMPACT:
        aaa['playstyle']['7.3g重點'] = AAA_IMPACT[hid]
    groups = copy.deepcopy(hero_deltas.get(hid, {}).get('groups', []))
    standard_groups = copy.deepcopy(groups)
    if hid == 'sylas':
        standard_groups.append({'title': '標準ARAM專屬調整', 'rows': official['standardAramBalance'][0]['rows']})
    if standard_groups:
        h['patch73gNumbers'] = standard_groups
    if hid in aaa_deltas:
        change = aaa_deltas[hid]
        groups.append({'title': '符文大亂鬥專屬調整', 'rows': copy.deepcopy(change['rows'])})
        mapping = {'造成傷害':'damageDealt','承受傷害':'damageTaken','技能冷卻時間':'skillCooldown','攻速係數':'attackSpeedCoefficient','一技冷卻時間':'qCooldown'}
        aaa['balance'] = {'sourcePatch': PATCH, 'source': SOURCE, 'note': '只列7.3g官方已公布欄位；未列項目不是100%，亦不沿用標準ARAM倍率。'}
        for row in change['rows']:
            aaa['balance'][mapping[row['label']]] = row['after']
    if hid in seasonal:
        groups.append({'title': '本賽季符文大亂鬥限定機制', 'rows': copy.deepcopy(seasonal[hid]['rows'])})
    if groups:
        aaa['patch73gNumbers'] = groups

    # Per-field observations are tied to the actual guide, not a blanket "verified" flag.
    common_fields = [
        field('identity','名稱、位置與圖示','reference-checked',f'{name}／{h.get("enName", "")}，{h.get("position", "")}；名稱、英雄ID與圖示路徑已對應，本版未公告新增或改名。'),
        field('skills','技能加點與連招','editorial-reviewed',h['skillOrder'] + '；' + h['skillNote']),
        field('skillNumbers','技能逐級數值','official-delta-applied' if hid in hero_deltas else 'source-retained',hero_deltas[hid]['siteImpact'] if hid in hero_deltas else f'{name}未列在7.3g一般英雄改動；既有技能描述保留，完整每級基礎值與係數沒有重新實測。'),
        field('starterItems','起手裝備','editorial-reviewed',names(h['starterItems']) + '作為目前核心的組件；按實際金額補齊，起手組件不額外計入五件成裝。'),
        field('items','核心裝備與順序','editorial-reviewed',names(h['items']) + '；五件成裝已核對ID及互斥穿透／命脈，按存活時間、敵方防禦與回補金額調序。'),
        field('boots','鞋子與升級','editorial-reviewed',names(h['boots']) + '為鞋線選項；升級替換前一雙，進場即死時改相應防禦鞋。'),
        field('runes','一般符文','editorial-reviewed',names(h['runes']) + '；' + h['runes'][0].get('reason','') + (' 絕對專注已套用本版門檻與收益。' if any(x['id']=='absolute-focus' for x in h['runes']) else '')),
        field('spells','召喚師技能','editorial-reviewed',names(h['spells']) + '；' + ('雪球命中後先確認隊友跟進，二段不是必須立刻交。' if any(x['id']=='snowball-chariot' for x in h['spells']) else '位移與防禦技能先用來維持輸出位置，本版未公告召喚師技能數值改動。')),
        field('playstyle','分階段打法','editorial-reviewed',mechanics),
        field('situationalItems','情境替換','editorial-reviewed',(names(h.get('situationalItems', [])) or '以核心裝備中的防禦格調整') + '；依對方治療、物防／魔防及強切威脅替換，不在五件裝外追加。'),
    ]
    standard_notes = list(dict.fromkeys(ITEM_NOTES[x['id']] for x in standard_refs if x['id'] in ITEM_NOTES))
    aaa_notes = list(dict.fromkeys([ITEM_NOTES[x['id']] for x in aaa_refs if x['id'] in ITEM_NOTES] + [AAA_ITEM_NOTES[x['id']] for x in aaa_refs if x['id'] in AAA_ITEM_NOTES]))
    h['patch73gReview'] = {
        'patch': PATCH, 'date': DATE, 'scope': '標準ARAM；本版差異校正與配置推論，不含AAA限定機制。',
        'tierReason': h['tierReason'], 'tierBefore': before_tier, 'tierAfter': h['tier'],
        'fields': common_fields + [field('balance','模式專屬倍率','partial-official' if hid=='sylas' else 'source-retained',h['balance']['note'] if hid=='sylas' else h['balance']['patch73gStatus']), field('tier','本站保守Tier','editorial-reviewed',h['tierReason'])],
        'itemNotes': standard_notes, 'source': SOURCE, 'confidence': '官方已公布差異可核對；配置與Tier為本站推論；未公告全量數值保留舊來源。',
    }
    aaa['patch73gReview'] = {
        'patch': PATCH, 'date': DATE, 'scope': '符文大亂鬥；一般改動、模式限定改動與增幅觸發條件分開。',
        'tierReason': '不設固定總Tier。' + aaa['pilotNote'], 'globalTier': None,
        'fields': copy.deepcopy(common_fields[:3]) + [
            field('buildPlans','條件式出裝','editorial-reviewed','；'.join(p['title'] + '：' + p.get('trigger','依實際增幅') for p in aaa['buildPlans']) + '。所有路線維持五件成裝；一般裝備削弱與AAA專屬道具改動分開套用。'),
            field('runes','一般符文','editorial-reviewed',names(h['runes']) + '；與標準ARAM共用，增幅卡另外選擇。'),
            field('spells','召喚師技能','editorial-reviewed',names(h['spells']) + '；按進場／保命目的選擇，本版未公告改動。'),
            field('playstyle','打法與增幅條件','editorial-reviewed',aaa['pilotNote']),
            field('balance','模式專屬倍率','partial-official' if hid in aaa_deltas else 'pending-full-baseline',AAA_IMPACT.get(hid,'本版未公告此英雄AAA倍率；沒有完整最新總表，不假設與標準ARAM相同。')),
            field('seasonal','賽季限定機制','official-delta-applied' if hid in seasonal else 'no-change-announced',AAA_IMPACT[hid] if hid in seasonal else '本版僅巴德、伊瑞莉雅有賽季限定機制，不套用到此英雄。'),
            field('augments','增幅相容表','partial-review','已檢查全部既有卡片ID、分類與重大觸發錯誤；剩餘單卡排序保留原版來源，未完成每張卡的新環境重評或實機測試。'),
            field('tier','模式強度判斷','conditional-editorial','本模式按卡片、敵方陣容與路線評估，不把標準ARAM的' + h['tier'] + '當作AAA總Tier。'),
        ], 'itemNotes': aaa_notes, 'source': SOURCE, 'confidence': '公告變更已套用；組合強度為條件式推論，未取得實測勝率與全量模式倍率。',
    }
    for obj in [h, aaa]:
        obj['sourceNote'] = '7.3g以Riot繁中公告差異校正；出裝、符文與打法由本站獨立推論。歷史外站來源保留供追溯，未作本輪Tier依據。未公告的完整數值、所有英雄×增幅實測與勝率仍待補足。'
        obj.setdefault('sources', []).append({'label':'Riot 7.3g 官方公告（繁中）','url':SOURCE})
    after_build = [x['id'] for x in h['items']]
    after_runes = [x['id'] for x in h['runes']]
    if h['tier'] != before_tier:
        report['tierChanges'].append({'id':hid,'before':before_tier,'after':h['tier'],'reason':h['tierReason']})
    if after_build != before_build:
        report['buildChanges'].append({'id':hid,'before':before_build,'after':after_build})
    if after_runes != before_runes:
        report['runeChanges'].append({'id':hid,'before':before_runes,'after':after_runes})

# Additional AAA-only routes; never copied into standard builds or general hero skills.
by_id = {h['id']:h for h in data['heroes']}
def add_plan(hid, id, title, trigger, description, ids):
    h = by_id[hid]
    plan = {'id':id,'title':title,'badge':'7.3g條件式','trigger':trigger,'description':description,'starterItems':copy.deepcopy(h['starterItems']), 'items':[item_ref(cid, title + '：' + description) for cid in ids], 'boots':copy.deepcopy(h['boots'])}
    h['aaaAram']['buildPlans'].append(plan)
    report['buildChanges'].append({'id':hid,'mode':'aaa','addedPlan':id,'items':ids})

add_plan('bard','bard-73g-attack-speed','米普攻速魔攻','已取得普攻／攻速增幅，而且隊伍能保護持續普攻空間','納什攻速利用普攻縮短米普充能，巫妖放大技能後的單次普攻；長戰才選峽谷製造者。被切入時以中婭替換死亡之帽或虛空格，不能無條件站樁。',['wr73-9064','wr73-9187','wr73-9217','wr73-9219','wr73-9200'])
add_plan('irelia','irelia-73g-ap','適性一技魔攻','已取得魔攻／技能增幅，且能利用標記或殘血目標刷新一技','僅本賽季AAA一技有60%魔攻且改適性傷害。納什兼顧普攻，峽谷製造者補生命，停滯處理進場集火；不把魔攻Q當成無條件刷新。',['wr73-9064','wr73-9217','wr73-9157','wr73-9219','wr73-9200'])
add_plan('irelia','irelia-73g-crit','被動暴擊','取得暴擊增幅／實際暴擊率，能接觸目標而不被立刻控死','被動可以暴擊不代表自帶暴擊率；先取得盾弓與無盡的暴擊來源，殞落維持普攻續戰。盾弓與史特拉克擇一，脆弱時先補防禦。',['wr73-8942','wr73-9078','wr73-9101','wr73-8961','wr73-8954'])

# Reconcile current AAA explanations that were previously incorrectly generated from category labels.
CARD_REASON = {
 'augment-001':'技能命中英雄才會疊加治療／護盾強度與技能、增幅及符文傷害；原生護盾不是啟動條件，短戰需評估堆層時間。',
 'augment-003':'只強化有生命值的召喚物；單純控場、植物圖案或技能特效不等於符合召喚物條件。沒有合格召喚物或增幅配套時跳過。',
 'augment-016':'技能傷害降低50%換取護盾，普攻另獲魔攻附傷；純技能爆發路線會失去直接傷害，需確定能安全普攻才轉型。',
 'augment-024':'必須選到原本不能拖曳瞄準且符合卡片條件的技能，才新增衝刺與40技能加速；英雄本來就有位移不代表這張卡必然適用。',
 'augment-028':'需鄰近敵方英雄受到持續傷害才縮短冷卻；一次性技能命中不等於持續傷害，先確認英雄、道具或其他增幅有合格來源。',
 'augment-030':'近距離受到普攻才會隱形並放煙；衝刺只是縮短這張卡的冷卻，不是普攻附傷卡。',
 'augment-034':'讓治療暴擊；只有護盾或普攻暴擊並不足以啟動。必須有可觸發的治療來源，吸血／道具治療能否聯動仍以實際卡面及遊戲判定為準。',
 'augment-049':'週期性抵擋控場；衝刺可縮短本卡與大絕冷卻。自己有控場不會觸發縮冷卻，瞬移也不能逕視為衝刺。',
 'augment-054':'必須實際累積20次暴擊，才使下一次普攻生成束縛法陣；一般普攻頻率或原生控場不能取代暴擊來源。',
 'augment-070':'基礎技能必須命中卡片圓圈外的敵軍，才會把該技能冷卻降至0.5秒並縮短大絕冷卻；只靠大絕強度不能評為高適配。',
 'augment-076':'先造成相當於目標15%最大生命的傷害累積能量，達4層才召喚法陣；自己的控場技能不是觸發條件。',
 'augment-086':'普攻觸發四把飛劍，該次普攻暴擊才增加為六把；無暴擊路線仍有基礎效果，不把暴擊當成唯一啟動條件。',
 'augment-088':'依受到傷害的充能條件取得卡面護盾／重置收益；英雄原本有護盾並非唯一判準，也不能為了充能白吃致命傷害。',
 'augment-090':'先完成15秒充能才獲攻擊距離、跑速和傷害加成；應圍繞充能窗口換血，不能當作全程常駐跑速。',
 'augment-097':'只有規劃雄心之鋼路線且能安全觸發時才有完整收益；一般魔攻／暴擊配置不可只因分類相容就優先選。',
 'augment-116':'只對符合控場條件的技能提供75技能加速，不能視為全技能常駐加速。',
 'augment-138':'自己獲得護盾時才對3.5單位內敵軍造成傷害；替遠處隊友上盾或一直遠距輸出不能保證命中。',
 'augment-141':'需實際打出暴擊才縮短大絕冷卻；大絕重要只是收益面，仍須暴擊來源與安全普攻窗口。',
 'augment-150':'僅道具或技能的持續傷害可藉此暴擊；一次性技能爆發不會因此全部暴擊，需先備妥持續傷害來源。',
}
NATIVE_PET = {'annie','heimerdinger','zyra','wukong'}
NO_NATIVE_HEAL = {'karma','miss-fortune','akshan','ashe','caitlyn','jhin','jinx','lulu','samira','sivir','xayah','corki','draven','graves','lucian','tristana','twitch','yasuo','yone','zeri'}
BLINK_ONLY = {'ezreal','katarina','kassadin','lissandra','zed'}
NO_RANGED_BASIC = {'garen','master-yi','warwick','alistar','jax','vi'}
for h in data['heroes']:
    aaa = h['aaaAram']
    compatibility = aaa['augmentCompatibility']
    for rating in compatibility.get('ratings', []):
        rid = rating['id']
        if rid in CARD_REASON:
            rating['reasonBefore73g'] = rating.get('reason','')
            rating['reason'] = h['name'] + '：' + CARD_REASON[rid]
            if augcatalog[rid].get('officialTags'):
                rating['tagBefore73g'] = rating.get('tag','')
                rating['tag'] = '／'.join(augcatalog[rid]['officialTags'])
            rating['triggerReview73g'] = 'trigger-corrected-ranking-unmeasured'
            report['augmentReasonCorrections'].append({'hero':h['id'],'augment':rid})
            if rid == 'augment-003' and h['id'] not in NATIVE_PET:
                rating['tierBefore73g'] = rating['tier']
                rating['tier'] = 'C'
                rating['tag'] = '需額外召喚物來源'
            elif rid == 'augment-034' and h['id'] in NO_NATIVE_HEAL:
                rating['tierBefore73g'] = rating['tier']; rating['tier'] = 'C'
                rating['tag'] = '需額外治療來源'
            elif rid == 'augment-049' and h['id'] in BLINK_ONLY:
                rating['tierBefore73g'] = rating['tier']; rating['tier'] = 'B'
                rating['reason'] += ' 本英雄的主要位移屬瞬移，先只計抗控效益，未確認的縮冷卻聯動不列入。'
            elif rid == 'augment-070' and h['id'] in NO_RANGED_BASIC:
                rating['tierBefore73g'] = rating['tier']; rating['tier'] = 'C'
                rating['reason'] += ' 目前近身路線缺乏可靠圈外基礎技能命中，優先其他卡。'
            elif rid == 'augment-070' and h['id'] in {'irelia','bard'}:
                rating['tierBefore73g'] = rating['tier']; rating['tier'] = 'B' if h['id']=='irelia' else 'A'
                rating['reason'] += (' 三技遠距命中仍須確認圈外距離，一技位移貼近目標不預設觸發。' if h['id']=='irelia' else ' 一技需實際命中圈外目標，普攻和米普不當作基礎技能觸發。')
        rating['review73gStatus'] = 'trigger-reviewed-ranking-unmeasured' if rid in CARD_REASON else 'id-checked-ranking-retained'
    compatibility['review73g'] = {'date':DATE,'idCheck':'all-existing-ids-valid','scope':'已修正重大觸發解釋；未重評所有卡片排序。','source':SOURCE}
    compatibility['note'] = '分類表是條件式參考。7.3g已檢查卡片ID並修正重大觸發錯誤；其他單卡排序保留原有版本，沒有每組實測或勝率樣本。'
    if h['id'] == 'bard':
        for r in compatibility.get('ratings', []):
            if r['id'] == 'augment-107':
                r['tierBefore73g'] = r['tier']; r['tier'] = 'S'
                r['reason'] = '巴德：7.3g僅AAA射程增加100，普攻縮短米普充能；有安全連續普攻窗口時提高攻速增幅價值。受控或只能打一發就退時不保證S級收益。'
                r['review73gStatus'] = 'conditional-editorial'
        aaa['augmentCategoryDecision']['note'] = '7.3g取消巴德攻速增幅取得限制；普攻／攻速路線可選，但仍須先看當局站位與卡面條件。'
        for c in aaa['augmentCategoryDecision']['categories']:
            if c['tag']=='普攻':
                c['level']='核心'; c['note']='本賽季AAA普攻減少米普充能2秒，射程增加100；有連續命中空間時優先。'
    if h['id'] == 'irelia':
        existing = {r['id']:r for r in compatibility['ratings']}
        for rid in ['augment-009','augment-095','augment-147','augment-149']:
            new = {'id':rid,'tier':'A','tag':'暴擊條件式','reason':'伊瑞莉雅：本賽季AAA被動能暴擊；先取得實際暴擊率再評估「'+augcatalog[rid]['name']+'」。標記刷新與生存條件不足時，不能只為暴擊換掉整套鬥士裝。','review73gStatus':'conditional-editorial'}
            if rid in existing:
                existing[rid].update(new)
            else:
                compatibility['ratings'].append(new)
        aaa['augmentCategoryDecision']['categories'].append({'tag':'暴擊','level':'條件式','hint':'有實際暴擊率再選','note':'僅本賽季AAA被動可暴擊；不等於免費暴擊率，也不改動標準ARAM。'})
    if h['id'] == 'sylas':
        for rid, reason in [('augment-001','技能命中可累積收益，三技第二段與二技近身需先保證安全；不是只看有回血就選。'),('augment-034','二技是實際治療來源，可考慮治療暴擊；重創與無法接近英雄時收益下降。'),('augment-107','被動普攻會穿插技能，但純攻速不是預設核心；只有已取得普攻配套且可持續近身才考慮。')]:
            compatibility['ratings'].append({'id':rid,'tier':'A','tag':'條件式初評','reason':'賽勒斯：'+reason,'review73gStatus':'conditional-editorial'})
    compatibility['total'] = len(compatibility.get('ratings', []))
    # Keep S+ shortcuts consistent with any conservative downgrade.
    ratings_by_id = {r['id']:r for r in compatibility.get('ratings', [])}
    decision = aaa.get('augmentCategoryDecision', {})
    decision['sPlusIds'] = [rid for rid in decision.get('sPlusIds', []) if ratings_by_id.get(rid,{}).get('tier') in {'S','S+'}]
    for f in aaa['patch73gReview']['fields']:
        if f['key'] == 'buildPlans':
            f['reason'] = '；'.join(p['title']+'：'+p.get('trigger','依實際增幅') for p in aaa['buildPlans']) + '。每套五件成裝，新增路線為條件式推論。'
    # Include the newly added route references in the same 7.3g item annotation pass.
    refs = list(walk_items(aaa['buildPlans']))
    for ref in refs:
        if ref['id'] in ITEM_NOTES:
            ref['reason'] = h['name'] + '：' + ITEM_NOTES[ref['id']]
            ref['itemSourcePatch'] = PATCH
        if ref['id'] in AAA_ITEM_NOTES:
            ref['reason'] = h['name'] + '：' + AAA_ITEM_NOTES[ref['id']]
            ref['aaaSourcePatch'] = PATCH
    aaa['patch73gReview']['itemNotes'] = list(dict.fromkeys([ITEM_NOTES[r['id']] for r in refs if r['id'] in ITEM_NOTES]+[AAA_ITEM_NOTES[r['id']] for r in refs if r['id'] in AAA_ITEM_NOTES]))
    if any(r['id']=='wr73-9306' for r in refs) or any(r['id']=='augment-097' for r in compatibility.get('ratings', [])):
        aaa['patch73gReview']['itemNotes'].append('若透過當局增幅取得「原版雄心之鋼」，7.3g衝刺傷害為140＋5%最大生命；這是AAA特殊道具差異，不把普通雄心之鋼或同名增幅卡的整段效果一起覆蓋。')
    if h['id'] in {'irelia','sion','chogath','sett','dr-mundo'}:
        aaa['patch73gReview']['itemNotes'].append('若當局商店／增幅提供終末戰戟，其7.3g效果為每100生命給1.5%暴擊率、上限45%；先確認取得條件和配套，不預設一般商店可直接購買。')
    report['heroes'].append({'id':h['id'],'name':h['name'],'standard':copy.deepcopy(h['patch73gReview']),'aaa':copy.deepcopy(aaa['patch73gReview']),'augmentRatings':compatibility['total']})

# Fail on structural problems; unresolved source coverage is separately recorded, not hidden as success.
base_by_id = {h['id']:h for h in read(BASE / 'assets/data/aram/heroes.json')['heroes']}
for h in data['heroes']:
    hid = h['id']
    for label, items in [('standard',h['items'])] + [(p['id'],p['items']) for p in h['aaaAram']['buildPlans']]:
        ids = [x['id'] for x in items]
        for cid in ids:
            if cid not in catalog:
                report['validationErrors'].append(f'{hid}/{label}: unknown item {cid}')
        if len(ids)!=5 or len(ids)!=len(set(ids)):
            report['validationErrors'].append(f'{hid}/{label}: expected five distinct items')
        for conflict in [{'wr73-9072','wr73-9096','wr73-8945'}, {'wr73-9078','wr73-8958','wr73-8936'}]:
            if len(conflict.intersection(ids))>1:
                report['validationErrors'].append(f'{hid}/{label}: mutually exclusive core items {conflict.intersection(ids)}')
    for ref in list(walk_items({k:h[k] for k in ['starterItems','items','boots','situationalItems']})) + list(walk_items(h['aaaAram']['buildPlans'])):
        if ref['id'] not in catalog:
            report['validationErrors'].append(f'{hid}: unknown item {ref["id"]}')
    if hid != 'sylas':
        for k in ['damageDealt','damageTaken','healing','shielding']:
            if h['balance'].get(k) != base_by_id[hid]['balance'].get(k):
                report['validationErrors'].append(f'{hid}: AAA-only change leaked into standard {k}')
    for r in h['runes']:
        if r['id'] not in runecatalog:
            report['validationErrors'].append(f'{hid}: unknown rune {r["id"]}')
    ids = [r['id'] for r in h['aaaAram']['augmentCompatibility']['ratings']]
    if len(ids)!=len(set(ids)) or any(i not in augcatalog for i in ids):
        report['validationErrors'].append(f'{hid}: invalid/duplicate augment')
    visual_items = h['starterItems']+h['items']+h['boots']+h['runes']+h['spells']+h['situationalItems']
    visual_items += [x for p in h['aaaAram']['buildPlans'] for k in ['starterItems','items','boots'] for x in p.get(k,[])]
    for ref in [h.get('avatar')] + h.get('skillIcons',[]) + [x.get('icon') for x in visual_items]:
        if isinstance(ref, str) and ref and not ref.startswith(('http','data:')):
            if not (ROOT/ref.removeprefix('../')).exists():
                report['validationErrors'].append(f'{hid}: missing image {ref}')

data.update({'gameVersion':PATCH,'standardGameVersion':PATCH,'aaaGameVersion':PATCH,'dataVersion':'7.3g-v130','updated':DATE,'status':'7.3g官方差異與286份模式攻略逐欄複核','aaaOfficialPatch':PATCH,'aaaOfficialUpdated':'2026-11-25'})
data['tierCounts'] = dict(Counter(h['tier'] for h in data['heroes']))
data['tierMethodology'] = '7.3g官方差異與現有技能條件獨立推論，標準ARAM依穩定團戰貢獻保守分級；AAA不設固定總Tier。不是勝率排名，未公告數值與全部增幅組合仍待實測。'
data['review73g'] = {'patch':PATCH,'release':'v130','date':DATE,'standardGuides':len(data['heroes']),'aaaGuides':len(data['heroes']),'officialGeneralHeroChanges':len(hero_deltas),'officialAaaHeroChanges':len(aaa_deltas),'standardBalanceChanges':['sylas'],'seasonalAaaOnly':['bard','irelia'],'source':SOURCE,'externalRankingsUsed':False,'unverifiedScope':['未公告的完整英雄逐級數值','所有英雄最新模式倍率總表','所有英雄×增幅的新環境排序與實測勝率']}
augments['gameVersion'] = PATCH
augments['dataVersion'] = '7.3g-v130'
augments['versionLabel'] = '7.3g公告差異核對；卡面內容保留逐項來源'
augments['official73g'] = {'date':DATE,'source':SOURCE,'directAugmentNumericalChanges':[],'heroConditionalChanges':['巴德攻速增幅取得限制解除','伊瑞莉雅被動可暴擊與一技魔攻／適性傷害，影響選卡前提'],'note':'本版未在增幅段落公布全體151張卡的新數值；原版雄心之鋼、幻影武器按官方道具調整分類存於版本差異，不篡改同名增幅卡效果。','easterEggStatus':'靈風利刃仍標日後開放，不宣稱已上線。'}
report['counts'] = {'standardGuides':len(data['heroes']),'aaaGuides':len(data['heroes']),'standardFieldsReviewed':sum(len(h['patch73gReview']['fields']) for h in data['heroes']),'aaaFieldsReviewed':sum(len(h['aaaAram']['patch73gReview']['fields']) for h in data['heroes']),'augmentReferencesIdChecked':sum(h['aaaAram']['augmentCompatibility']['total'] for h in data['heroes']),'augmentReasonCorrections':len(report['augmentReasonCorrections']),'tiersChanged':len(report['tierChanges']),'validationErrors':len(report['validationErrors'])}
report['pending'] = data['review73g']['unverifiedScope']
assert len(data['heroes']) == 143
save(ROOT / 'reports/aram-review-v130.json', report)
if report['validationErrors']:
    raise SystemExit(json.dumps(report['validationErrors'],ensure_ascii=False,indent=2))
save(ROOT / 'assets/data/aram/heroes.json', data)
save(ROOT / 'assets/data/aram/augments.json', augments)
print(json.dumps(report['counts'],ensure_ascii=False))
