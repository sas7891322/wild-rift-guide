#!/usr/bin/env python3
"""Build a two-file Wild Rift Guide v132 update from the verified v131 source.
Usage: python build_update.py [path-to-repository]
Without a path, download the pinned public GitHub files. No upload/deploy occurs.
"""
from pathlib import Path
import hashlib
import sys
import urllib.request
import zipfile

BASE = '39589bbbacbf97a56e92d1f85573ea5e85c8517e'
RAW = f'https://raw.githubusercontent.com/sas7891322/wild-rift-guide/{BASE}/'
FILES = {
    'assets/js/heroes.js': '9946f3d3f885ff700b5c7f4227fe3d149db5fe98',
    'pages/heroes.html': 'ee0dfabc11e1484ac1ce32875a5953b858f747b8',
}

def blob_sha(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()

def get_source(path, folder):
    data = (folder / path).read_bytes() if folder else urllib.request.urlopen(RAW+path, timeout=30).read()
    if blob_sha(data) != FILES[path]:
        # Git checkout on Windows may convert LF to CRLF; normalize only if verified.
        data = data.replace(b'\r\n', b'\n')
    if blob_sha(data) != FILES[path]:
        raise ValueError(f'{path}: source does not match the verified v131 version; no files overwritten.')
    return data.decode('utf-8')

def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f'Expected exactly one occurrence: {old[:100]}')
    return s.replace(old, new, 1)

def patch_js(js):
    js=once(js,"    setHeroListSeo();\n    const heroes = roleHeroes();","    $('.hero-page')?.setAttribute('data-view','list');\n    setHeroListSeo();\n    const heroes = roleHeroes();")
    js=once(js,"    setHeroDetailSeo(hero);\n    const runes=","    $('.hero-page')?.setAttribute('data-view','detail');\n    setHeroDetailSeo(hero);\n    const runes=")
    js=once(js,'''      <div class="yone-subheading">技能說明</div>
      ${renderStructuredSkillInfo(hero)}
      ${hero.skillSequence?.length?renderStructuredSkillGrid(hero):`<p>${safeText(hero.skillOrder)}；大絕可升時優先。逐級加點待確認。</p>`}
      ${hero.skillSequenceNote?`<p>${safeText(hero.skillSequenceNote)}</p>`:''}''','''      <div class="yone-subheading">技能說明</div>
      ${renderStructuredSkillInfo(hero)}''')
    js=once(js,'''    const defaultSkillSection=`
      <section class="hero-section"><div class="hero-section-title"><h3>技能優先級</h3><span>Skill Priority</span></div>${renderSkillPriority(hero)}</section>
      <section class="hero-section"><div class="hero-section-title"><h3>技能加點</h3><span>Lv.1 ～ Lv.15</span></div>${renderSkillGrid(hero)}</section>''','''    const quickSkillSection=useStructuredYone
      ? `<section class="hero-section yone-structured-skills" id="hero-skill-order"><div class="hero-section-title"><h3>技能加點</h3><span>Lv.1 ～ Lv.15</span></div>${hero.skillSequence?.length?renderStructuredSkillGrid(hero):`<p>${safeText(hero.skillOrder)}；大絕可升時優先。逐級加點待確認。</p>`}${hero.skillSequenceNote?`<p>${safeText(hero.skillSequenceNote)}</p>`:''}</section>`
      : `<section class="hero-section" id="hero-skill-order"><div class="hero-section-title"><h3>技能優先級</h3><span>Skill Priority</span></div>${renderSkillPriority(hero)}<div class="hero-section-title"><h3>技能加點</h3><span>Lv.1 ～ Lv.15</span></div>${renderSkillGrid(hero)}</section>`;

    const defaultSkillSection=`''')
    js=once(js,"    const matchupAdjustmentSection=renderMatchupAdjustments(hero);\n\n    $('#heroContent').innerHTML=","    const matchupAdjustmentSection=renderMatchupAdjustments(hero);\n    const reviewHistory=[(window.WRGReview130?.render(hero.patch73gReview,hero.patch73gNumbers)||'').replace(' open data-review-patch=', ' data-review-patch='),renderPatch73fReview(hero),renderPatch73eReview(hero),renderPatch73dReview(hero),renderPatchReview(hero)].join('');\n\n    $('#heroContent').innerHTML=")
    js=once(js,'''        ${buildSection}
        ${window.WRGReview130?.render(hero.patch73gReview,hero.patch73gNumbers)||''}${renderPatch73fReview(hero)}${renderPatch73eReview(hero)}${renderPatch73dReview(hero)}${renderPatchReview(hero)}
        ${renderBuildVariants(hero)}
        ${matchupAdjustmentSection}
        ${skillSection}
        ${matchupSection}
        ${suitableSupportSection}''','''        ${buildSection}
        ${quickSkillSection}
        ${matchupSection}
        ${suitableSupportSection}
        <details class="hero-section hero-extra-details"><summary><strong>完整技能說明與連招</strong></summary>${skillSection}</details>
        ${renderBuildVariants(hero)}
        ${matchupAdjustmentSection}''')
    js=once(js,'''        <div class="hero-source-note">${hero.sourceNote}</div>''','''        ${reviewHistory?`<details class="hero-section hero-review-history"><summary><strong>版本校正與歷史紀錄</strong> <small>點擊展開</small></summary>${reviewHistory}</details>`:''}
        <div class="hero-source-note">${hero.sourceNote}</div>''')
    js=once(js,'class="ability-patch-values" open><summary>7.3d','class="ability-patch-values"><summary>7.3d')
    js=once(js,'class="ability-patch-values patch73b-values" open>','class="ability-patch-values patch73b-values">')
    return js

def patch_html(html):
    html=once(html,'<section aria-label="路線篩選" class="hero-role-tabs" id="heroRoleTabs">','<div id="heroListControls">\n<section aria-label="路線篩選" class="hero-role-tabs" id="heroRoleTabs">')
    html=once(html,'<section aria-label="英雄條件篩選" class="hero-filter-bar" id="heroFilterBar"></section>','<section aria-label="英雄條件篩選" class="hero-filter-bar" id="heroFilterBar"></section>\n</div>')
    html=once(html,'<script src="../assets/js/review130.js?v=131.0.0"></script></head>','''<script src="../assets/js/review130.js?v=131.0.0"></script>
<style id="hero-mobile-ux-v132">
.hero-extra-details>summary,.hero-review-history>summary{cursor:pointer;line-height:1.6;padding:8px 0}
.hero-review-history>summary small{color:var(--muted);font-weight:400;margin-left:.5em}
.hero-extra-details>section,.hero-review-history>details{margin-top:12px}
@media(max-width:800px){
  .hero-page .hero-page-head{padding-top:12px;padding-bottom:8px;margin-bottom:6px;gap:8px}
  .hero-page .hero-page-head h1{font-size:clamp(1.3rem,5.8vw,1.6rem);margin:4px 0}
  .hero-page .hero-page-head .hero-version-badge,.hero-page #heroPageDescription{display:none}
  .hero-page #readableHeroGuideLink{margin:5px 0;font-size:.8rem;line-height:1.5}
  .hero-page[data-view="detail"] #heroListControls{display:none}
  .hero-page .hero-role-tabs{margin-top:4px;margin-bottom:8px}
  .hero-page .hero-list-search{margin-bottom:8px}
  .hero-page .hero-filter-bar{margin-bottom:8px}
  .hero-page .hero-overview-head{padding-bottom:8px;margin-bottom:8px}
  .hero-page .hero-overview-head h2{font-size:1.2rem}
  .hero-page .hero-overview-head p{font-size:.75rem;line-height:1.5}
  .hero-page .hero-detail-toolbar{margin-top:0}
}
</style></head>''')
    return once(html,'../assets/js/heroes.js?v=131.0.0','../assets/js/heroes.js?v=132.0.0')

def main():
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else None
    src = {p:get_source(p,folder) for p in FILES}
    changes = {'assets/js/heroes.js':patch_js(src['assets/js/heroes.js']), 'pages/heroes.html':patch_html(src['pages/heroes.html'])}
    dest = Path(__file__).resolve().parent / 'wrguide-v132-replacement-files.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for p,s in changes.items():
            z.writestr(p,s.encode('utf-8'))
    print('Created:', dest)
    print('Contains only the two replacement files. Review and upload together. No deployment performed.')

if __name__=='__main__':
    main()
