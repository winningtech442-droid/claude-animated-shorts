/* Judging. Each scorer returns [{t: label, v: 0..1, w: weight, no: what went wrong}] */
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), avg = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0;
const SLOTS = ['dress', 'top', 'bottom', 'outer', 'shoes', 'bag', 'jewel'];
const SLOT_N = { dress: 'Dresses', top: 'Tops', bottom: 'Bottoms', outer: 'Coats', shoes: 'Shoes', bag: 'Bags', jewel: 'Jewellery' };
const worn = st => SLOTS.filter(k => st[k]).map(k => ({ k, ...st[k], ...W[st[k].id], id: st[k].id }));
const cost = st => worn(st).reduce((a, x) => a + x.p, 0);
const or = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' or ' + a[a.length - 1];
const cname = h => Object.keys(C).find(k => C[k] === h);
const hue = h => { const [r, g, b] = h2r(h).map(v => v / 255), M = Math.max(r, g, b), d = M - Math.min(r, g, b); if (!d) return 0; return ((M === r ? (g - b) / d : M === g ? 2 + (b - r) / d : 4 + (r - g) / d) * 60 + 360) % 360; };
const hueOK = (a, b) => { let d = Math.abs(hue(a) - hue(b)); d = Math.min(d, 360 - d); return d <= 45 || d >= 105; };
function scoreDress(st, b) {
  const it = worn(st), main = it.filter(x => x.s !== 'jewel'), cl = it.filter(x => !x.metal && !['bag', 'shoes'].includes(x.k)), R = [], dressed = st.dress || (st.top && st.bottom);
  const add = (t, v, w, no) => R.push({ t, v, w, no });
  add('A finished outfit', dressed && st.shoes ? 1 : 0, 4, !dressed ? 'She is not dressed. You need a dress, or a top and a bottom.' : 'You sent her out with no shoes.');
  if (!dressed) return R;
  if (b.f) { const off = main.map(x => Math.max(b.f[0] - x.f, x.f - b.f[1], 0)), i = off.indexOf(Math.max(...off)), m = main[i]; add('Right for the occasion', clamp(1 - avg(off) * .55 - Math.max(...off) * .22), 3, `The ${m.n.toLowerCase()} is too ${m.f > b.f[1] ? 'dressy' : 'casual'}. The brief was ${b.ft}.`); }
  if (b.w) { const w = it.reduce((a, x) => a + x.w, 0), d = Math.max(b.w[0] - w, w - b.w[1], 0); add('Right for the weather', clamp(1 - d * .3), 2, `She will ${w < b.w[0] ? 'freeze' : 'overheat'}. It needed to be ${b.wt}.`); }
  if (b.cols) { const n = cl.filter(x => b.cols.includes(cname(x.c))).length; add('The colour she asked for', n ? 1 : 0, 3, `She asked for ${or(b.cols)}. You gave her ${or([...new Set(cl.map(x => cname(x.c)))])}.`); }
  if (b.no) { const bad = main.find(x => b.no.includes(cname(x.c))); add('No banned colours', bad ? 0 : 1, 2, bad && `You used ${cname(bad.c)}. That was the one thing to avoid.`); }
  if (b.mono) { const s = new Set(main.map(x => x.c)); add('One colour, head to foot', clamp(1 - (s.size - 1) * .5), 4, `${s.size} colours is not one colour.`); }
  if (b.need) for (const k of b.need) add(({ bag: 'A bag', jewel: 'Jewellery', outer: 'A jacket or coat', bottom: 'Trousers, not a dress' })[k], k === 'bottom' ? (st.bottom && ['wide', 'jeans', 'leather'].includes(st.bottom.id) ? 1 : 0) : st[k] ? 1 : 0, 1.5, `You forgot ${({ bag: 'the bag', jewel: 'the jewellery', outer: 'the jacket', bottom: 'that she asked for trousers' })[k]}.`);
  if (b.cover) { const ok = (st.dress ? W[st.dress.id].cover : W[st.bottom.id].cover && (W[st.top.id].cover || st.outer)); add('Full coverage', ok ? 1 : 0, 4, 'Arms or legs are showing. She was explicit about coverage.'); }
  if (b.ban) { const x = it.find(x => b.ban.includes(x.id)); add(b.bt[0].toUpperCase() + b.bt.slice(1), x ? 0 : 1, 2, x && `${x.n}? She said ${b.bt}.`); }
  if (b.any) add(b.at[0].toUpperCase() + b.at.slice(1), it.some(x => b.any.includes(x.id)) ? 1 : 0, 3, `The brief needed ${b.at}. It is missing.`);
  if (b.any2) add(b.at2[0].toUpperCase() + b.at2.slice(1), it.some(x => b.any2.includes(x.id)) ? 1 : 0, 2, `You left out ${b.at2}. She will notice.`);
  if (b.print) add('Bold print', it.some(x => b.print.includes(x.p2 || st[x.k].p)) ? 1 : 0, 2, 'She asked for print. Ankara was right there.');
  if (b.budget) { const c = cost(st); add(`Under $${b.budget}`, clamp(1 - Math.max(0, c - b.budget) / 60), 2.5, `You spent $${c} of a $${b.budget} budget.`); }
  const loud = [...new Set(main.map(x => x.c))].filter(c => !NEUTRAL.includes(cname(c))); let clash = null;
  loud.forEach((a, i) => loud.slice(i + 1).forEach(c => { if (!hueOK(a, c)) clash = [a, c]; }));
  const pr = main.filter(x => st[x.k].p && st[x.k].p !== 'solid').length;
  add('Colours that work together', clamp(1 - Math.max(0, loud.length - 2) * .35 - (clash ? .45 : 0) - Math.max(0, pr - 1) * .3), 2, pr > 1 ? 'Two prints are fighting each other.' : loud.length > 2 ? `${loud.length} loud colours at once. Pick two.` : clash && `${cname(clash[0])} and ${cname(clash[1])} sit awkwardly close. Go nearer or go opposite.`);
  return R;
}
const target = s => ({ bob: () => 350, lob: () => 440, aline: x => 360 + 80 * Math.abs(x - 200) / 116, afro: () => 152 })[s];
function scoreCut(st, b) {
  if (!target(b.s)) return [];
  const t = target(b.s), e = st.len.map((v, i) => v - t(colX(i))), m = avg(e.map(Math.abs)), mean = avg(e), sd = Math.sqrt(avg(e.map(v => (v - mean) ** 2))), af = b.s === 'afro';
  const cap = st.asCut ? .8 : 1;
  return [{ t: af ? 'Size of the shape' : 'Length', v: cap * clamp(1 - (m - (af ? 3 : 5)) / (af ? 15 : 38)), w: 3, no: mean > 0 ? `Still about ${Math.round(Math.abs(mean) / 9 * 10) / 10 || 1} cm too long.` : 'You took off too much. That grows back in months, not minutes.' },
  { t: af ? 'Roundness' : 'Clean line', v: cap * clamp(1 - (sd - (af ? 2.5 : 3)) / (af ? 11 : 20)), w: 2, no: af ? 'It has corners. Hair should not have corners.' : 'The line is a staircase. Fewer, longer strokes.' }];
}
const qual = p => p && p.s.length ? clamp(p.cov * 1.12 - p.sp * .9) * (p.as ? .8 : 1) : 0;
const paintNote = (p, n) => !p || !p.s.length ? `You never touched the ${n}.` : p.as ? `The assistant did the ${n}. Capped at 80.` : p.sp > .18 ? `${n[0].toUpperCase() + n.slice(1)}: ${Math.round(p.sp * 100)}% smudge outside the line.` : `${n[0].toUpperCase() + n.slice(1)}: patchy, only ${Math.round(p.cov * 100)}% covered.`;
const pname = (k, h) => Object.keys(MK[k]).find(n => MK[k][n] === h);
function scoreMakeup(st, b, cl) {
  const R = [{ t: 'Foundation match', v: st.base === cl.skin ? 1 : st.base ? .15 : 0, w: 2, no: st.base ? 'Wrong foundation. Her face and neck belong to two different people.' : 'You skipped foundation.' }];
  for (const k of ['eyes', 'cheeks', 'lips']) {
    R.push({ t: k[0].toUpperCase() + k.slice(1) + ', finish', v: qual(st[k]), w: 1.6, no: paintNote(st[k], k) });
    if (b[k]) R.push({ t: k[0].toUpperCase() + k.slice(1) + ', shade', v: st[k].s.length && b[k].includes(pname(k, st[k].c)) ? 1 : 0, w: 1.3, no: st[k].s.length ? `${pname(k, st[k].c)} on the ${k} was not the brief. Try ${or(b[k])}.` : `No colour on the ${k}.` });
  }
  if (b.liner) R.push({ t: 'Lashes and liner', v: b.liner.includes(st.liner || 'none') ? 1 : 0, w: 1, no: `The liner is wrong for this. It wanted ${or(b.liner.map(x => ({ none: 'bare', soft: 'soft', wing: 'winged' })[x]))}.` });
  if (b.one) { const f = ['red', 'berry', 'plum'].includes(pname('lips', st.lips.c)) && ['smoke', 'cobalt', 'emerald', 'plum'].includes(pname('eyes', st.eyes.c)); R.push({ t: 'One focal point', v: f ? 0 : 1, w: 1.5, no: 'Strong eye and strong lip. They are shouting over each other.' }); }
  return R;
}
function scoreNails(st, b) {
  const n = st.nails, c = Object.keys(NC).find(k => NC[k] === n.c);
  return [{ t: 'Polish finish', v: qual(n), w: 3, no: paintNote(n, 'nails') }, { t: 'Shape', v: b.sh.includes(n.shape) ? 1 : 0, w: 1, no: `${n.shape} was the wrong shape. It wanted ${or(b.sh)}.` }, { t: 'Polish colour', v: b.c.includes(c) ? 1 : 0, w: 1.5, no: `${c} polish was off brief. Try ${or(b.c)}.` }, { t: 'Nail art', v: b.a.includes(n.art) ? 1 : 0, w: 1, no: `Nail art: it wanted ${or(b.a)}.` }];
}
const BRAIDS = ['plait', 'box', 'cornrows', 'locs'];
function scoreStyle(st, b) {
  const R = [{ t: 'The right style', v: b.ok.includes(st.style) ? 1 : 0, w: 3, no: `${STY[st.style]} is not what she asked for.` }];
  if (b.cols) R.push({ t: 'Hair colour', v: b.cols.some(c => HC[c] === st.hc) ? 1 : 0, w: 1.5, no: `She asked for ${or(b.cols)} hair.` });
  if (b.match) { const cs = worn(st).filter(x => ['dress', 'top', 'bottom', 'outer'].includes(x.k)).map(x => x.c), ok = cs.includes(st.wrap), nr = cs.some(c => NEUTRAL.includes(cname(st.wrap)) || hueOK(c, st.wrap)); R.push({ t: 'Wrap goes with the outfit', v: ok ? 1 : nr ? .75 : .2, w: 1.5, no: 'The wrap and the outfit do not belong together.' }); }
  if (b.braid) R.push({ t: 'Braiding', v: BRAIDS.includes(st.style) && st.q ? avg(st.q) : st.style === 'afro' ? .6 : 0, w: 2.5, no: st.q ? 'Uneven tension. Cross at the centre, one side then the other.' : 'You did not braid it.' });
  return R;
}
const grade = (k, st, L) => ({ dress: scoreDress, cut: scoreCut, makeup: scoreMakeup, nails: scoreNails, style: scoreStyle })[k](st, L[k], CL[L.c]);
const total = R => Math.round(100 * R.reduce((a, r) => a + r.v * r.w, 0) / (R.reduce((a, r) => a + r.w, 0) || 1));
const starsOf = s => s >= 90 ? 3 : s >= 75 ? 2 : s >= 60 ? 1 : 0;
function checklist(L) {
  const o = [], b = L.dress, m = L.makeup, n = L.nails, s = L.style;
  if (L.do.includes('cut') && target(L.cut.s)) o.push('Cut: ' + ({ bob: 'straight across at the jaw', lob: 'straight across at the collarbone', aline: 'jaw length at the centre back, dropping to the collarbone at the sides', afro: 'an even circle, just taking off the bumps' })[L.cut.s]);
  if (b && L.do.includes('dress')) { if (b.ft) o.push('Outfit: ' + b.ft); if (b.wt) o.push('Weather: ' + b.wt); if (b.cols) o.push('Colour: ' + or(b.cols)); if (b.no) o.push('Avoid: ' + or(b.no)); if (b.mono) o.push('One single colour everywhere, bag and shoes too'); if (b.need) o.push('Must have: ' + b.need.map(k => ({ bag: 'a bag', jewel: 'jewellery', outer: 'a jacket', bottom: 'trousers' })[k]).join(', ')); if (b.cover) o.push('Covered arms and legs'); if (b.bt) o.push('Watch for: ' + b.bt); if (b.at) o.push('Needs ' + b.at + (b.at2 ? ' and ' + b.at2 : '')); if (b.print) o.push('Ankara print'); if (b.budget) o.push('Spend under $' + b.budget); }
  if (s && L.do.includes('style')) { o.push('Hair: ' + or(s.ok.map(x => STY[x].toLowerCase()))); if (s.cols) o.push('Hair colour: ' + or(s.cols)); if (s.match) o.push('Wrap matches the outfit'); if (s.braid) o.push('Braid it with even tension'); }
  if (m && L.do.includes('makeup')) { o.push('Foundation that matches her neck'); if (m.lips) o.push('Lips: ' + or(m.lips)); if (m.eyes) o.push('Eyes: ' + or(m.eyes)); if (m.cheeks) o.push('Cheeks: ' + or(m.cheeks)); if (m.liner) o.push('Liner: ' + or(m.liner.map(x => ({ none: 'bare', soft: 'soft', wing: 'winged' })[x]))); if (m.one) o.push('Strong eyes or strong lips, not both'); }
  if (n && L.do.includes('nails')) o.push('Nails: ' + or(n.sh) + ', ' + or(n.c) + ', ' + or(n.a));
  return o;
}
