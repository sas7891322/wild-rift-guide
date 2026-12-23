(() => {
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const labels = {
    confirmed:'官方改動已核對',reviewed:'配置已複核',retained:'維持配置',editorial:'本站判斷',pending:'待遊戲內確認',unchanged:'本版未公告改動',
    'editorial-retained':'本站複核後保留','editorial-updated':'本站判斷已更新','official-updated':'官方差異已同步',
    'baseline-carried':'沿用既有來源','structural-checked':'結構與引用已檢查','reference-checked':'名稱與引用已檢查',
    'editorial-reviewed':'本站配置已複核','source-retained':'保留原來源','official-delta-applied':'官方差異已套用',
    'partial-official':'部分官方差異已核對','pending-full-baseline':'完整模式數值待確認','no-change-announced':'本版未公告改動',
    'partial-review':'部分內容已複核','conditional-editorial':'本站條件式判斷'
  };
  const confidenceLabels = {low:'保守暫定；仍有待確認項目','editorial-moderate':'本站編輯判斷，未以統計勝率驗證'};
  const detail = value => value && typeof value === 'object' ? (value.reason || value.detail || value.note || value.message || value.title || '') : value;
  window.WRGReview130 = {
    render(review, numbers = [], prefix = '../') {
      if (!review) return '';
      const patch = ['7.3i','7.3h'].includes(review.patch) ? review.patch : '7.3g';
      const fields = Array.isArray(review.fields) ? review.fields : Object.entries(review.fields || {}).map(([key, value]) => typeof value === 'string' ? {key, label:key, reason:value} : {key,...value});
      const rows = fields.map(f => `<div class="sg-check" data-review-field="${esc(f.key)}" data-review-status="${esc(f.status)}"><strong>${esc(f.label || f.key)}</strong><p>${esc(detail(f))}</p>${f.status ? `<small>${esc(labels[f.status] || f.status)}</small>` : ''}</div>`).join('');
      const groups = Array.isArray(numbers) ? numbers : (numbers?.groups || []);
      const changes = groups.map(g => `<h4>${esc(g.title)}</h4>${(g.rows || []).map(r => `<p>${esc(r.label)}：${esc(r.before)} → <strong>${esc(r.after)}</strong></p>`).join('')}`).join('');
      const impact = review.impact && review.impact !== review.tierReason ? `<p>${esc(review.impact)}</p>` : '';
      const pending = review.pending?.length ? `<div class="sg-warning" data-review-pending="true"><strong>待確認明細</strong><ul>${review.pending.map(t=>`<li>${esc(detail(t))}</li>`).join('')}</ul></div>` : '';
      const limitation = review.limitation ? `<p class="sg-warning"><strong>資料限制：</strong>${esc(review.limitation)}</p>` : '';
      const confidence = review.confidence ? `<p><strong>判斷依據：</strong>${esc(confidenceLabels[review.confidence] || review.confidence)}</p>` : '';
      const labelsForLinks = ['Riot 英雄頁', 'Riot 重製公告', 'Riot 後續平衡'];
      const sources = (review.kitSources || []).map((url, index) => `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(patch === '7.3i' ? (index ? 'Riot 7.3i 英文' : 'Riot 7.3i 繁中') : patch === '7.3h' ? 'Riot 7.3h 官方公告' : labelsForLinks[index] || 'Riot 資料')}</a>`).join(' · ');
      return `<details class="hero-section aram-detail-section" data-review-patch="${patch}"><summary><strong>${patch} ${patch === '7.3i' ? '逐項核對' : '歷史複核'}</strong></summary><p>${esc(review.tierReason || review.summary || '')}</p>${impact}${changes}${rows}${(review.itemNotes || []).map(t=>`<p>${esc(t)}</p>`).join('')}${pending}${limitation}${confidence}${review.scope ? `<p>${esc(review.scope)}</p>` : ''}${sources ? `<p>${sources}</p>` : ''}<a href="${prefix}pages/review-7-3${patch.slice(-1)}.html">全英雄分項紀錄與待確認項目</a></details>`;
    }
  };
})();
