"""Render existing check records. No build-time dependency on the historic publisher."""
import html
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
    if review.get('patch')=='7.3i':
        out+='<p>'+' · '.join('<a href="'+e(u)+'" target="_blank" rel="noopener">'+label+'</a>' for u,label in zip(review['kitSources'],['繁中公告','英文公告']))+'</p>'
    return out

