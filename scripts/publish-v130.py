from pathlib import Path
import re, json, html, importlib.util
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1]
e=lambda s:html.escape('' if s is None else str(s),quote=True)

REVIEW_STATUSES = {
    'confirmed':'官方改動已核對', 'reviewed':'配置已複核',
    'retained':'維持配置', 'editorial':'本站判斷',
    'pending':'待遊戲內確認', 'unchanged':'本版未公告改動',
    'editorial-retained':'本站複核後保留', 'editorial-updated':'本站判斷已更新',
    'official-updated':'官方差異已同步', 'baseline-carried':'沿用既有來源',
    'structural-checked':'結構與引用已檢查', 'reference-checked':'名稱與引用已檢查',
    'editorial-reviewed':'本站配置已複核', 'source-retained':'保留原來源',
    'official-delta-applied':'官方差異已套用', 'partial-official':'部分官方差異已核對',
    'pending-full-baseline':'完整模式數值待確認', 'no-change-announced':'本版未公告改動',
    'partial-review':'部分內容已複核', 'conditional-editorial':'本站條件式判斷',
}
REVIEW_CONFIDENCE = {'low':'保守暫定；仍有待確認項目', 'editorial-moderate':'本站編輯判斷，未以統計勝率驗證'}

def review_detail(value):
    if isinstance(value,dict):
        return value.get('reason') or value.get('detail') or value.get('note') or value.get('message') or value.get('title') or ''
    return value

def review_html(review,numbers=None):
    if not review:return ''
    fields=review.get('fields',[])
    if isinstance(fields,dict):fields=[dict(key=k,**v) if isinstance(v,dict) else dict(key=k,reason=v) for k,v in fields.items()]
    out='<p>'+e(review.get('tierReason',review.get('summary','')))+'</p>'
    if review.get('impact') and review['impact'] != review.get('tierReason'):
        out+='<p>'+e(review['impact'])+'</p>'
    groups=numbers.get('groups',[]) if isinstance(numbers,dict) else (numbers or [])
    for g in groups:
        out+='<h3>'+e(g.get('title'))+'</h3>'+''.join('<p>'+e(x.get('label'))+'：'+e(x.get('before'))+' → <strong>'+e(x.get('after'))+'</strong></p>' for x in g.get('rows',[]))
    out+=''.join('<div class="sg-check" data-review-field="'+e(f.get('key'))+'" data-review-status="'+e(f.get('status'))+'"><strong>'+e(f.get('label',f.get('key')) )+'</strong><p>'+e(review_detail(f))+'</p><small>'+e(REVIEW_STATUSES.get(f.get('status'),f.get('status','')))+'</small></div>' for f in fields)
    out+=''.join('<p>'+e(t)+'</p>' for t in review.get('itemNotes',[]))
    pending=review.get('pending',[])
    if pending:
        out+='<div class="sg-warning" data-review-pending="true"><strong>待確認明細</strong><ul>'+''.join('<li>'+e(review_detail(t))+'</li>' for t in pending)+'</ul></div>'
    if review.get('limitation'):
        out+='<p class="sg-warning"><strong>資料限制：</strong>'+e(review['limitation'])+'</p>'
    if review.get('confidence'):
        out+='<p><strong>判斷依據：</strong>'+e(REVIEW_CONFIDENCE.get(review['confidence'],review['confidence']))+'</p>'
    if review.get('scope'):
        out+='<p>'+e(review['scope'])+'</p>'
    return out

def prepare_renderers():
    p=R/'scripts/generate-rift-readable-v130.py'
    s=(R/'scripts/generate-rift-readable-v127.py').read_text()
    s=s.replace('import re\n','import re\nfrom importlib.machinery import SourceFileLoader\nreview_html=SourceFileLoader("publish130",str(Path(__file__).with_name("publish-v130.py"))).load_module().review_html\n')
    s=s.replace("    rv=hero.get('patch73fReview',{})","    out.append(section('7.3g 逐項複核', review_html(hero.get('patch73gReview'),hero.get('patch73gNumbers')), 'review73g'))\n    rv=hero.get('patch73fReview',{})")
    s=s.replace("[('patch73fValues','7.3f')","[('patch73gValues','7.3g'),('patch73fValues','7.3f')")
    s=s.replace("version=='7.3f'","version=='7.3g'")
    s=s.replace('7.3f 本站邏輯複核','7.3f 歷史複核').replace('7.3f 官方數值校正','7.3f 歷史官方數值')
    for a,b in [('｜7.3f 出裝','｜7.3g 出裝'),(' 7.3f 攻略',' 7.3g 攻略'),('PATCH 7.3f','PATCH 7.3g'),('7.3f完整','7.3g完整'),('7.3f 完整','7.3g 完整'),('7.3f 本站邏輯','7.3g 本站分項'),('7.3f英雄','7.3g英雄'),('7.3f：','7.3g：'),('review-7-3f.html','review-7-3g.html'),('2026/11/13','2026/11/30'),('123.0.0','130.0.0')]:s=s.replace(a,b)
    p.write_text(s)
    s=(R/'scripts/generate-aram-readable-v127.py').read_text().replace('generate-rift-readable-v127.py','generate-rift-readable-v130.py')
    s=s.replace('    out.append(review_note(hero))',"    out.append(section('7.3g 逐項複核', h.review_html(hero.get('patch73gReview'),hero.get('patch73gNumbers')), 'review73g'))\n    out.append(review_note(hero))")
    s=s.replace("        content=p(aaa.get('logicReview127',{}).get('scope'))", "        content=h.review_html(aaa.get('patch73gReview'),aaa.get('patch73gNumbers'))+p(aaa.get('logicReview127',{}).get('scope'))")
    for a,b in [('校正至 7.3f','7.3f 歷史複核'),('7.3f數值與攻略差異','7.3f歷史數值與攻略差異'),('符文大亂鬥 7.3f獨立策略','符文大亂鬥 7.3g獨立策略'),('7.3f ARAM完整','7.3g ARAM完整'),('的7.3f標準','的7.3g標準'),('PATCH 7.3f','PATCH 7.3g'),('2026/11/12','2026/11/30'),('已核對7.3f公告','已核對7.3g公告')]:s=s.replace(a,b)
    s=s.replace('本輪校正與使用前提','7.3f 歷史校正與使用前提')
    (R/'scripts/generate-aram-readable-v130.py').write_text(s)

def interactive():
    p=R/'assets/js/heroes.js';s=p.read_text()
    s=s.replace('${renderPatch73fReview(hero)}','${window.WRGReview130?.render(hero.patch73gReview,hero.patch73gNumbers)||\'\'}${renderPatch73fReview(hero)}')
    start=s.index('  function renderPatch73fReview');end=s.index('  function renderPatch73eReview',start)
    historical=s[start:end].replace('hero-section" open','hero-section"').replace('7.3f 本站邏輯複核','7.3f 歷史複核')
    s=s[:start].replace('7.3f','7.3g')+historical+s[end:]
    # The ability panel uses the newest available version and retains older fields as history.
    s=s.replace('ability.patch73fValues','ability.patch73gValues')
    s=s.replace("hero.patch||'7.3f'","hero.patch||'7.3g'")
    s=s.replace("&&h.patch73fReview","&&h.patch73gReview")
    s=s.replace('7.3f 本站獨立邏輯評級','7.3g 本站獨立邏輯評級')
    p.write_text(s)
    p=R/'assets/js/aram-hero.js';s=p.read_text()
    s=s.replace('${render73f()}','${window.WRGReview130?.render(hero.patch73gReview,hero.patch73gNumbers,\'\')||\'\'}${render73f()}')
    s=s.replace('7.3f 本站邏輯複核','7.3f 歷史複核').replace('aram-detail-section" open><summary><strong>7.3f','aram-detail-section"><summary><strong>7.3f')
    s=s.replace('return `<section class="aram-detail-section"><h2>7.3f 增幅選用提醒',"return `${window.WRGReview130?.render(aaa.patch73gReview,aaa.patch73gNumbers,'')||''}<section class=\"aram-detail-section\"><h2>7.3f 歷史增幅選用提醒")
    s=s.replace('7.3f適用｜7.3c公告的符文大亂鬥官方倍率','最近官方符文大亂鬥調整（依來源版本）')
    p.write_text(s)
    for file in ['pages/heroes.html','aram-hero.html']:
        p=R/file;s=p.read_text();prefix='../' if file.startswith('pages/') else ''
        if 'js/review130.js' not in s:s=s.replace('</head>',f'<script src="{prefix}assets/js/review130.js?v=130.0.0"></script></head>')
        p.write_text(s)

if __name__=='__main__':
    print('v130 renderers are maintained directly. Run generate-rift-readable-v130.py, generate-aram-readable-v130.py and finalize-v130.py; legacy renderer preparation is disabled.')
