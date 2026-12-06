(() => {
  const input = document.getElementById('review-search');
  const count = document.getElementById('review-count');
  if (!input || !count) return;

  const normalize = value => value.normalize('NFKC').toLocaleLowerCase().replace(/[\s'’.-]+/g, '');
  const groups = Array.from(document.querySelectorAll('.review127-group'), group => ({
    element: group,
    records: Array.from(group.querySelectorAll('.review127-record'), record => ({
      element: record,
      aliases: record.dataset.championTerms.split('|').map(normalize),
      text: normalize(record.textContent)
    }))
  }));

  input.addEventListener('input', () => {
    const query = normalize(input.value);
    const champion = query && groups.some(group => group.records.some(row => row.aliases.includes(query)));
    let total = 0;
    for (const group of groups) {
      let visible = 0;
      for (const row of group.records) {
        const match = champion ? row.aliases.includes(query) : !query || row.text.includes(query);
        row.element.hidden = !match;
        if (match) visible++;
      }
      group.element.hidden = visible === 0;
      if (query && visible) group.element.open = true;
      total += visible;
    }
    count.textContent = total + ' 份紀錄';
  });
})();
