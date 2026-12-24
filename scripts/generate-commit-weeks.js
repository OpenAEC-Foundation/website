#!/usr/bin/env node
// Telt per week de wijzigingen (commits) op de hoofdtak van alle openbare repo's van de organisatie:
// data/commit-weeks.json. Privé-repo's tellen niet mee. Zonder GITHUB_TOKEN blijft het bestand zoals het is.
const fs = require('fs'), path = require('path');
const UIT = path.join(__dirname, '..', 'data', 'commit-weeks.json'), ORG = 'OpenAEC-Foundation', AANTAL = 10;
const token = process.env.GITHUB_TOKEN;
if (!token) { console.log('commit-weeks: geen GITHUB_TOKEN, overgeslagen'); process.exit(0); }
const ma = new Date(); ma.setUTCHours(0, 0, 0, 0); ma.setUTCDate(ma.getUTCDate() - (ma.getUTCDay() + 6) % 7);
const weken = Array.from({ length: AANTAL }, (_, i) => new Date(+ma - i * 6048e5));
const velden = weken.map((w, i) => `w${i}:history(since:"${w.toISOString()}",until:"${new Date(+w + 6048e5 - 1000).toISOString()}"){totalCount}`).join(' ');
(async () => {
  const som = weken.map(() => 0); let na = null;
  do {
    const r = await fetch('https://api.github.com/graphql', { method: 'POST', headers: { authorization: `bearer ${token}`, 'user-agent': 'website-stats' }, body: JSON.stringify({ query: `query($na:String){organization(login:"${ORG}"){repositories(first:25,after:$na,privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){pageInfo{hasNextPage endCursor}nodes{pushedAt defaultBranchRef{target{...on Commit{${velden}}}}}}}}`, variables: { na } }) });
    const d = await r.json();
    if (!r.ok || d.errors) throw new Error(JSON.stringify(d.errors || d).slice(0, 300));
    const b = d.data.organization.repositories;
    for (const n of b.nodes) { const t = n.defaultBranchRef && n.defaultBranchRef.target; if (t) som.forEach((_, i) => { som[i] += t['w' + i].totalCount; }); }
    const oud = b.nodes.length && new Date(b.nodes[b.nodes.length - 1].pushedAt) < weken[AANTAL - 1];
    na = b.pageInfo.hasNextPage && !oud ? b.pageInfo.endCursor : null;
  } while (na);
  fs.writeFileSync(UIT, JSON.stringify(Object.fromEntries(weken.map((w, i) => [w.toISOString().slice(0, 10), som[i]])), null, 1) + '\n');
  console.log('✓ commit-weeks.json:', som.join(' '));
})().catch(e => { console.error('commit-weeks:', e.message); process.exit(1); });
