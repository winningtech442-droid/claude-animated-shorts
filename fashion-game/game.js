/* Screens, tools and saving. */
{
const $ = s => document.querySelector(s), app = $('#app'), esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const KEY = 'chair-to-runway-1';
let save = { best: {}, open: false }; try { save = Object.assign(save, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { }
const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { } };
let G = null, reg = null, tick = 0, braid = null;
const IC = { cut: 'M6 4L16 17M18 4L8 17M7 20a2.6 2.6 0 1 0 0-5a2.6 2.6 0 0 0 0 5M17 20a2.6 2.6 0 1 0 0-5a2.6 2.6 0 0 0 0 5', style: 'M4 6H20V10H4ZM6 10V19M9 10V19M12 10V19M15 10V19M18 10V19', dress: 'M9 3L8 9L4 21H20L16 9L15 3L12 6Z', makeup: 'M8 21V12H16V21ZM10 12V6L14 3V12', nails: 'M7 21V12H17V21ZM10 12V3H14V12' };
const SN = { cut: 'Cut', style: 'Hair', dress: 'Dress', makeup: 'Makeup', nails: 'Nails' };
const ic = k => `<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="${IC[k]}"/></svg>`;
const star = on => `<svg class="star${on ? ' on' : ''}" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l3 6.6 7 .8-5.200 4.800 1.400 7L12 17.700 5.800 21.200l1.400-7L2 9.400l7-.8z"/></svg>`;
const stars = n => `<span class="stars" role="img" aria-label="${n} of 3 stars">${[1, 2, 3].map(i => star(n >= i)).join('')}</span>`;
const lvl = i => i === 'free' ? FREE : LV[i], open = i => save.open || i === 0 || (save.best[i - 1] || {}).stars > 0;
const fit = (id, c, p) => ({ id, c: C[c] || c, p: p || 'solid' });

function look(cl, L) {
  const mode = L && L.cut && L.cut.s === 'afro' ? 'coily' : cl.tex, st = { hc: HC[cl.hc], style: cl.cover ? 'hijab' : cl.tex === 'coily' ? 'afro' : cl.tex === 'curly' ? 'curls' : 'loose', wrap: C.fuchsia, cutMode: cl.tex, len: startLen(mode), liner: 'none', base: '', eyes: { c: MK.eyes.taupe, s: [] }, cheeks: { c: MK.cheeks.rose, s: [] }, lips: { c: MK.lips.rose, s: [] }, nails: { c: NC.nude, s: [], shape: 'square', art: 'plain' } };
  if (!L || !L.do.includes('dress')) { const it = fit(...cl.def); st[W[it.id].s] = it; st.shoes = fit('flats', 'black'); }
  if (L && L.style && L.do.includes('style') && !cl.cover && cl.tex !== 'coily') st.style = 'loose';
  return st;
}

/* ---------- home ---------- */
function hero() {
  const D = new Defs(), one = (k, x, s, o) => { const cl = CL[k], st = Object.assign(look(cl), { dress: null, top: null, bottom: null }, o); st.lips = { c: o.lip, s: [[[172, 305], [200, 302], [228, 305]], [[178, 313], [200, 320], [222, 313]]] }; return `<g transform="translate(${x} ${40 - (s - 1) * 60}) scale(${s})">${figure(cl, st, D)}</g>`; };
  const g = one('mei', 10, 1, { style: 'bob', top: fit('roll', 'white'), bottom: fit('pleat', 'red'), shoes: fit('boots', 'black'), bag: fit('cross', 'black'), lip: MK.lips.red, outer: fit('biker', 'black') })
    + one('priya', 640, 1, { style: 'plait', dress: fit('maxi', 'cobalt', 'floral'), shoes: fit('heels', 'gold'), jewel: fit('hoops', 'gold'), lip: MK.lips.rose, liner: 'wing' })
    + one('nneka', 305, 1.12, { style: 'gele', wrap: C.orange, dress: fit('ball', 'orange', 'ankara'), shoes: fit('heels', 'gold'), jewel: fit('collar', 'gold'), lip: MK.lips.berry, liner: 'wing', eyes: { c: MK.eyes.gold, s: [[[142, 214], [162, 200], [186, 214]], [[214, 214], [238, 200], [258, 214]]] } });
  return svg('0 20 1040 560', `<g transform="translate(330 0)">${BG.salon()}</g>` + g, D, 'class="heroart" preserveAspectRatio="xMidYMin slice" role="img" aria-label="Three clients dressed and styled in the salon"');
}
function thumb(i) {
  const L = LV[i], cl = CL[L.c], b = save.best[i], D = new Defs();
  if (b && b.look) return svg('70 0 260 360', BG[L.bg]() + figure(cl, b.look, D), D, 'preserveAspectRatio="xMidYMin slice" aria-hidden="true"');
  return svg('20 0 360 498', big(['#f7b7c6', '#e6ef45', '#ffd2c4', '#a9cbe0'][i % 4]) + closeup(cl, look(cl)), D, 'preserveAspectRatio="xMidYMin slice" aria-hidden="true"');
}
function home() {
  stop(); G = null; document.body.className = 'home';
  const got = Object.values(save.best).reduce((a, b) => a + b.stars, 0), next = Math.max(0, LV.findIndex((_, i) => !((save.best[i] || {}).stars > 0)));
  app.innerHTML = `<header class="hero">${hero()}<div class="title"><h1>Chair to Runway</h1><p>Cut it, braid it, paint it, dress her. Twenty-two clients, and every one of them has opinions.</p><div class="row"><button class="go" id="play" data-lv="${next}">${got ? 'Carry on: ' : 'Start: '}${LV[next].n}</button><button class="alt" id="free" data-lv="free">Open studio</button></div><p class="tally">${stars(got ? 3 : 0)} <b>${got}</b> of 66 stars</p></div></header>
  <main>${STAGES.map((s, k) => { const end = (STAGES[k + 1] || { at: LV.length }).at; return `<section class="stage s${k}"><h2>${s.n}</h2><p>${s.t}</p><div class="cards">${LV.slice(s.at, end).map((L, j) => { const i = s.at + j, o = open(i), b = save.best[i]; return `<button class="card" id="lv${i}" data-lv="${i}" ${o ? '' : 'disabled'}><span class="pic">${thumb(i)}</span><b>${i + 1}. ${L.n}</b><span class="sub">${CL[L.c].n}, ${CL[L.c].job}</span><span class="foot"><span class="skills">${L.do.map(d => ic(d)).join('')}</span>${o ? stars(b ? b.stars : 0) : '<em>Locked</em>'}</span></button>`; }).join('')}</div></section>`; }).join('')}
  <footer><label><input type="checkbox" id="unlock" ${save.open ? 'checked' : ''}> Unlock every level (for testing)</label><button class="alt" id="wipe">Reset my progress</button><span id="wiped" role="status"></span><p>Progress is kept in this browser only.</p></footer></main>`;
  scrollTo(0, 0);
}

/* ---------- a level ---------- */
function start(i) {
  const L = lvl(i); G = { lv: i, si: 0, st: look(CL[L.c], L), t: 0, hint: i < 7, tab: null, tool: 'base', hist: [] }; play();
}
const nowK = () => lvl(G.lv).do[G.si];
function play() {
  document.body.className = 'play'; const L = lvl(G.lv), cl = CL[L.c];
  app.innerHTML = `<div class="bar"><button class="alt" id="quit">Leave</button><h1>${L.n}</h1><ol>${L.do.map((d, k) => `<li class="${k === G.si ? 'now' : k < G.si ? 'done' : ''}">${ic(d)}<span>${SN[d]}</span></li>`).join('')}</ol><span id="clock"></span></div>
  <div class="work"><div id="view"></div><aside><div class="brief"><p class="say">“${esc(L.say)}”</p><p class="who">${cl.n}, ${cl.age}, ${cl.job}</p><div id="check"></div></div><div id="tray"></div><div class="next"><button class="go" id="next">${G.si < L.do.length - 1 ? 'Next: ' + SN[L.do[G.si + 1]] : L.free ? 'See the look' : 'Send her out'}</button></div></aside></div>`;
  check(); setup(); stop(); if (L.time) { clock(); tick = setInterval(() => { G.t++; clock(); }, 1000); }
}
function stop() { clearInterval(tick); tick = 0; if (braid) { cancelAnimationFrame(braid.raf); braid = null; } }
const over = () => { const t = lvl(G.lv).time; return t ? clamp(Math.floor((G.t - t) / 4), 0, 20) : 0; };
function clock() { const L = lvl(G.lv), r = L.time - G.t, a = Math.abs(r), e = $('#clock'); if (!e) return; e.className = r < 0 ? 'late' : ''; e.textContent = `${r < 0 ? 'Late ' : ''}${Math.floor(a / 60)}:${String(a % 60).padStart(2, '0')}${over() ? `, −${over()}` : ''}`; }
function check() { const L = lvl(G.lv); $('#check').innerHTML = L.free ? '' : G.hint ? `<ul>${checklist(L).map(x => `<li>${x}</li>`).join('')}</ul>` : `<button class="alt" id="hint">Show the checklist, −5 points</button>`; }

function setup() { const k = nowK(); if (k === 'makeup') G.tool = G.tool || 'base'; if (k === 'nails') G.tool = 'nails'; if (k === 'dress' && !G.tab) G.tab = 'dress'; if (k === 'makeup' && G.tool === 'nails') G.tool = 'base'; G.hist = []; tray(); draw(); }
const sw = (g, set, cur) => `<div class="sw" role="group" aria-label="${g}">${Object.entries(set).map(([n, c]) => `<button id="${g}-${n.replace(" ", "")}" data-${g}="${c}" aria-label="${n}" title="${n}" aria-pressed="${c === cur}" style="--c:${c}"></button>`).join('')}</div><p class="cur">${Object.keys(set).find(n => set[n] === cur) || ''}</p>`;
const seg = (g, o, cur) => `<div class="seg">${Object.entries(o).map(([k, n]) => `<button id="${g}-${k}" data-${g}="${k}" aria-pressed="${k === cur}">${n}</button>`).join('')}</div>`;
const VB = { dress: '55 135 290 600', top: '95 135 210 215', bottom: '95 280 210 440', outer: '75 145 250 480', shoes: '140 530 120 205', bag: '215 340 130 160', jewel: '145 88 110 165' };
const TIPS = {
  cut: L => L.cut.s === 'afro' ? 'Drag the scissors around the outside edge. Hair outside your stroke comes off. It does not go back on.' : 'You are standing behind her. Drag the scissors across the hair; everything below comes off. Go long first, then tidy.',
  dress: () => 'Neutrals go with everything. For loud colours, stay close on the wheel or go opposite.',
  makeup: () => 'Match foundation to her neck, not her cheek. Then keep each colour inside its own shape.',
  nails: () => 'Shape first, because reshaping moves the edge. Then three strokes per nail: middle, side, side.',
  style: () => 'Pick the style she described. Braided styles need braiding by hand on some jobs.'
};
function tray() {
  const k = nowK(), st = G.st, L = lvl(G.lv), T = $('#tray'), sc = T.scrollTop; let h = `<p class="tip">${TIPS[k](L)}</p>`;
  if (k === 'dress') {
    const t = G.tab, cur = st[t];
    h += seg('tab', SLOT_N, t) + `<div class="rail">${Object.entries(W).filter(([, w]) => w.s === t).map(([id, w]) => { const D = new Defs(), c = cur && cur.id === id ? cur : { c: G.last || C.black, p: 'solid' }; return `<button id="it-${id}" data-item="${id}" aria-pressed="${!!cur && cur.id === id}">${svg(VB[t], w.d(D.fabric(c.c, c.p), c.c), D, 'aria-hidden="true"')}<span>${w.n}</span><small>$${w.p}</small></button>`; }).join('')}</div>`;
    if (cur && t !== 'jewel') h += sw('col', C, cur.c) + (t === 'shoes' || t === 'bag' ? '' : seg('print', { solid: 'Plain', stripe: 'Stripe', floral: 'Floral', ankara: 'Ankara' }, cur.p));
    const c = cost(st), b = L.dress.budget; h += `<p class="money${b && c > b ? ' late' : ''}">Total $${c}${b ? ` of $${b}` : ''}</p>`;
  } else if (k === 'cut') h += `<div class="row"><button class="alt" id="recut">Start again on fresh hair</button>${L.free ? '' : '<button class="alt" id="assist">Let the assistant cut, max 80</button>'}</div>`;
  else if (k === 'style') {
    const cv = CL[L.c].cover; if (braid) h = ''; else h += seg('sty', cv ? { hijab: STY.hijab } : STY, st.style);
    if (!braid) h += st.style === 'hijab' || st.style === 'gele' ? sw('wrap', C, st.wrap) : sw('hc', HC, st.hc);
    if (BRAIDS.includes(st.style) && (L.free || L.style.braid)) h += braid ? `<div class="braid"><p id="bsay" role="status"></p><div class="meter"><i></i><b id="needle"></b></div><div class="row"><button class="go" id="bl">Left over</button><button class="go" id="br">Right over</button></div></div>` : `<div class="row"><button class="go" id="bgo">${st.q ? `Braid again (${Math.round(avg(st.q) * 100)}% even)` : 'Braid it'}</button></div>`;
  } else {
    if (k === 'makeup') h += seg('tool', { base: 'Foundation', eyes: 'Eyes', liner: 'Liner', cheeks: 'Cheeks', lips: 'Lips' }, G.tool); const p = G.tool;
    if (p === 'base') h += sw('base', bases(), st.base);
    else if (p === 'liner') h += seg('liner', { none: 'Bare', soft: 'Soft', wing: 'Winged' }, st.liner);
    else { if (p === 'nails') h += seg('shape', { square: 'Square', oval: 'Oval', almond: 'Almond', coffin: 'Coffin' }, st.nails.shape); h += sw('paint', p === 'nails' ? NC : MK[p], st[p].c); if (p === 'nails') h += seg('art', { plain: 'Plain', french: 'French tip', dots: 'Dots', foil: 'Gold foil' }, st.nails.art); h += `<p id="q" class="cur"></p><div class="row"><button class="alt" id="undo">Undo stroke</button><button class="alt" id="clear">Wipe clean</button><button class="alt" id="assist">Assistant paints, max 80</button></div>`; }
  }
  T.innerHTML = h; T.scrollTop = sc; quality();
}
function bases() { const s = CL[lvl(G.lv).c].skin, o = [['Shade A', lt(s, .24)], ['Shade B', s], ['Shade C', dk(s, .26)], ['Shade D', mix(s, '#d2402f', .24)], ['Shade E', mix(s, '#8f958c', .36)]], r = s.charCodeAt(2) % 5; return Object.fromEntries(o.map((_, i) => ['Shade ' + 'ABCDE'[i], o[(i + r) % 5][1]])); }

/* ---------- the stage ---------- */
const ZOOM = { base: '60 60 280 400', liner: '100 160 200 110', eyes: '116 172 168 78', cheeks: '96 180 208 180', lips: '144 268 112 80', nails: '20 0 380 440' };
function draw() {
  const k = nowK(), L = lvl(G.lv), cl = CL[L.c], st = G.st, D = new Defs(); let vb = '0 0 400 560', s = '';
  if (k === 'dress') { vb = '20 0 360 745'; s = BG[L.bg]() + figure(cl, st, D); }
  else if (k === 'cut') { s = big('#f59db4') + cutView(cl, st, L.cut); }
  else if (k === 'style') s = big('#f59db4') + (braid ? braidView(st) : `<g transform="translate(0 30)">${closeup(cl, st)}</g>`);
  else if (k === 'makeup') { vb = ZOOM[G.tool]; s = big('#f7b7c6') + closeup(cl, { ...st, style: cl.cover ? 'hijab' : 'bun' }) + (G.tool !== 'base' && G.tool !== 'liner' ? `<g fill="none" stroke="#fff" stroke-width="1" stroke-dasharray="3 3" opacity=".9">${[].concat(P[G.tool]).map(d => `<path d="${d}"/>`).join('')}</g>` : ''); }
  else { vb = ZOOM.nails; s = big('#f59db4') + `<rect x="-2000" y="250" width="4400" height="3000" fill="#fff1f0"/>` + hand(cl, st, D); }
  const paint = k === 'cut' || (k === 'makeup' && P[G.tool]) || k === 'nails';
  $('#view').innerHTML = svg(vb, s, D, `id="art" role="img" aria-label="${cl.n} at the ${SN[k]} station" class="${paint ? 'touch' : ''}"`);
  reg = (k === 'makeup' && P[G.tool]) || k === 'nails' ? region(G.tool) : null; quality();
}
function cutView(cl, st, b) {
  const af = st.cutMode === 'coily', t = target(b.s); let g = '';
  if (af) { const [bk, f] = hair(cl, { ...st, style: 'afro' }); g = bk + bust(cl, '#fff4ee') + features(cl, st) + f; if (b.g) g += `<circle cx="200" cy="205" r="152" fill="none" stroke="#e6ef45" stroke-width="3" stroke-dasharray="${b.g > 1 ? '8 7' : '10 149.200'}"/>`; }
  else { g = bust(cl, '#fff4ee', 1) + `<ellipse cx="200" cy="180" rx="97" ry="104" fill="${st.hc}"/>` + loose(st.len, st.hc, cl.tex) + `<path d="M200 78Q196 130 200 176M150 96Q120 130 112 190M250 96Q280 130 288 190" stroke="${lt(st.hc, .25)}" stroke-width="3" fill="none" opacity=".6"/>`; if (t && b.g > 1) g += `<path d="M${Array.from({ length: N }, (_, i) => `${colX(i)} ${t(colX(i))}`).join('L')}" fill="none" stroke="#e6ef45" stroke-width="3.500" stroke-dasharray="9 7"/>`; else if (t && b.g) g += `<path d="M66 ${t(84)}H92M308 ${t(316)}H334" stroke="#e6ef45" stroke-width="5"/>`; g += [[350, 'Jaw'], [440, 'Collarbone']].map(([y, n]) => `<path d="M-200 ${y}H52" stroke="#4a0d24" stroke-width="1.500"/><text x="-6" y="${y - 6}" font-size="14" fill="#3a0a1e" font-family="Figtree,sans-serif" font-weight="600">${n}</text>`).join(''); }
  return `<g data-cut>${g}</g>`;
}
function braidView(st) { const c = st.hc, n = braid.q.length, y = 40, e = y + n * 32; return [-1, 0, 1].map(m => `<path d="M${200 + m * 26} ${e - 10}Q${200 + m * 70} ${e + 90} ${200 + m * 92} 620" stroke="${dk(c, .45)}" stroke-width="42" fill="none" stroke-linecap="round"/><path d="M${200 + m * 26} ${e - 10}Q${200 + m * 70} ${e + 90} ${200 + m * 92} 620" stroke="${lt(c, m ? .08 : .16)}" stroke-width="36" fill="none" stroke-linecap="round"/>`).join('') + lobes(200, y, n, 52, c, braid.wob) + `<rect x="150" y="6" width="100" height="26" rx="13" fill="#e6ef45"/>`; }

/* ---------- painting ---------- */
const ctx = document.createElement('canvas').getContext('2d');
function region(k) {
  const p = new Path2D();
  if (k === 'nails') FING.forEach(f => p.addPath(new Path2D(NAIL[G.st.nails.shape]), new DOMMatrix().translate(f[0], f[1]).rotate(f[5]))); else [].concat(P[k]).forEach(d => p.addPath(new Path2D(d)));
  const tol = { lips: 4, eyes: 4.5, cheeks: 15, nails: 6 }[k], r = { k, r: BR[k] / 2, in: [], out: [] }, step = k === 'cheeks' ? 4 : k === 'nails' ? 3.5 : 2.2, box = k === 'nails' ? [40, 10, 400, 280] : [100, 170, 300, 340];
  for (let y = box[1]; y < box[3]; y += step) for (let x = box[0]; x < box[2]; x += step) { if (ctx.isPointInPath(p, x, y)) r.in.push([x, y, 0]); else { ctx.lineWidth = tol * 2; if (!ctx.isPointInStroke(p, x, y)) { ctx.lineWidth = (tol + 11) * 2; if (ctx.isPointInStroke(p, x, y)) r.out.push([x, y, 0]); } } }
  G.st[k].s.forEach(s => s.forEach((q, i) => stamp(r, s[Math.max(0, i - 1)], q))); return r;
}
function stamp(r, a, b) { const n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / r.r * 1.5)), R2 = (r.r + .8) ** 2; for (let i = 0; i <= n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, y = a[1] + (b[1] - a[1]) * i / n; for (const l of [r.in, r.out]) for (const p of l) if (!p[2] && (p[0] - x) ** 2 + (p[1] - y) ** 2 < R2) p[2] = 1; } }
function quality() { if (!reg || !$('#q')) return; const f = l => l.length ? l.filter(p => p[2]).length / l.length : 0, p = G.st[reg.k]; p.cov = f(reg.in); p.sp = f(reg.out); $('#q').textContent = p.s.length ? `${Math.round(p.cov * 100)}% covered, ${Math.round(p.sp * 100)}% smudged` : 'Nothing painted yet'; }
function assist() {
  const k = nowK(), st = G.st;
  if (k === 'cut') { const t = target(lvl(G.lv).cut.s); st.len = st.len.map((v, i) => Math.min(v, t(colX(i)))); st.asCut = 1; }
  else { const rows = {}; reg.in.forEach(([x, y]) => (rows[y] = rows[y] || []).push(x)); const S = []; for (const y in rows) { let run = []; rows[y].forEach((x, i) => { if (i && x - rows[y][i - 1] > 8) { S.push(run); run = []; } run.push([x, +y]); }); S.push(run); } st[reg.k].s = S.map(r => [r[0], r[r.length - 1]]); st[reg.k].as = 1; G.hist = []; }
  draw();
}
let pen = null;
const at = e => { const v = $('#art'), p = new DOMPoint(e.clientX, e.clientY).matrixTransform(v.getScreenCTM().inverse()); return [Math.round(p.x * 10) / 10, Math.round(p.y * 10) / 10]; };
function snip(a, b) {
  const st = G.st, af = st.cutMode === 'coily', n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2)); let hit = 0;
  for (let i = 0; i <= n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, y = a[1] + (b[1] - a[1]) * i / n; let c, v; if (af) { let g = Math.atan2(y - AFRO[1], x - AFRO[0]) * 180 / Math.PI; if (g > 60) g -= 360; c = Math.round((g + 205) / 230 * (N - 1)); v = Math.max(108, Math.hypot(x - AFRO[0], y - AFRO[1])); } else { c = Math.round((x - 84) / 232 * (N - 1)); v = Math.max(300, y); } if (c >= 0 && c < N && v < st.len[c]) { hit += st.len[c] - v; st.len[c] = Math.round(v * 10) / 10; } }
  if (hit) { st.asCut = 0; const L = lvl(G.lv); $('#art [data-cut]').outerHTML = cutView(CL[L.c], st, L.cut); if (hit > 25) { const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); g.setAttribute('class', 'fall'); g.innerHTML = Array.from({ length: 5 }, (_, i) => `<path d="M${b[0] + i * 6 - 12} ${b[1] + 6}q6 14 -2 28" stroke="${st.hc}" stroke-width="4" fill="none" stroke-linecap="round"/>`).join(''); $('#art').append(g); setTimeout(() => g.remove(), 600); } }
}
app.addEventListener('pointerdown', e => { if (!e.target.closest('#art.touch') || e.button) return; e.preventDefault(); const p = at(e), k = nowK(); pen = { id: e.pointerId, p }; try { $('#art').setPointerCapture(e.pointerId); } catch (x) { } if (k === 'cut') snip(p, p); else { const o = G.st[reg.k]; if (o.as) { o.s = []; o.as = 0; reg = region(reg.k); } o.s.push([p]); stamp(reg, p, p); live(); } });
app.addEventListener('pointermove', e => { if (!pen || pen.id !== e.pointerId) return; const p = at(e); if (Math.hypot(p[0] - pen.p[0], p[1] - pen.p[1]) < 1.2) return; if (nowK() === 'cut') snip(pen.p, p); else { const s = G.st[reg.k].s; s[s.length - 1].push(p); stamp(reg, pen.p, p); live(); } pen.p = p; });
for (const t of ['pointerup', 'pointercancel']) addEventListener(t, () => { pen = null; });
function live() { const k = reg.k, p = G.st[k]; $(`#art [data-live=${k}]`).innerHTML = strokes(p.s, p.c, BR[k], OP[k]); quality(); }

/* ---------- braiding ---------- */
function braidGo() { const L = lvl(G.lv), lv = L.style.braid || 1; braid = { q: [], wob: [], lv, side: 'l', t0: performance.now(), n: 12 }; tray(); draw(); $('.braid').scrollIntoView({ block: 'center' }); bsay('Left strand over the centre. Tap when the marker is in the yellow.'); loop(); }
const bsay = s => { const e = $('#bsay'); if (e) e.textContent = s; }, bpos = () => .5 + .5 * Math.sin((performance.now() - braid.t0) / 1000 * (2.1 + braid.lv * .55));
function loop() { if (!braid) return; const e = $('#needle'); if (e) e.style.left = bpos() * 100 + '%'; braid.raf = requestAnimationFrame(loop); }
function cross(s) {
  if (!braid) return; const er = Math.abs(bpos() - .5), ok = s === braid.side, q = ok ? clamp(1 - Math.max(0, er - .11) / .38) : 0; braid.q.push(q); braid.wob.push((1 - q) * (braid.q.length % 2 ? .55 : -.45)); braid.side = s === 'l' ? 'r' : 'l';
  if (braid.q.length >= braid.n) { G.st.q = braid.q; G.st.wob = braid.wob; cancelAnimationFrame(braid.raf); braid = null; tray(); draw(); return; }
  draw(); const nx = braid.side === 'l' ? 'Left' : 'Right', v = !ok ? 'Same side twice, that is a knot.' : q > .9 ? 'Even.' : q > .5 ? 'A bit loose.' : 'Way off centre.'; bsay(`${v} ${braid.lv < 3 ? nx + ' next. ' : ''}${braid.q.length} of ${braid.n}`);
}

/* ---------- result ---------- */
function finish() {
  stop(); const L = lvl(G.lv), st = G.st;
  if (L.free) { G.res = { free: 1 }; return result(); }
  const parts = L.do.map(k => { const R = grade(k, st, L); return { k, s: total(R), R }; }); let s = Math.round(avg(parts.map(p => p.s))); const pen = (G.hint && G.lv >= 7 ? 5 : 0) + over(); s = Math.max(0, s - pen);
  G.res = { s, pen, late: over(), parts, stars: starsOf(s) }; const o = save.best[G.lv]; if (!o || s >= o.s) { save.best[G.lv] = { s, stars: G.res.stars, look: st }; persist(); } result();
}
function result() {
  document.body.className = 'done'; const L = lvl(G.lv), cl = CL[L.c], r = G.res, D = new Defs(), i = G.lv;
  const art = svg('-20 -20 440 780', BG.runway() + `<g class="walk">${figure(cl, G.st, D)}</g>`, D, `role="img" aria-label="${cl.n} on the runway in the finished look"`);
  if (r.free) { app.innerHTML = `<div class="res"><div class="show">${art}</div><div class="card2"><h1>Your look</h1><p>${worn(G.st).map(x => x.n).join(', ')}.</p><div class="row"><button class="go" id="back">Keep working on it</button><button class="alt" id="quit">All levels</button></div></div></div>`; return; }
  const v = r.stars === 3 ? 'She would book you again. So would I.' : r.stars === 2 ? 'Good work with visible mistakes. Fix them and it is a cover.' : r.stars === 1 ? 'She will pay. She will not tip.' : 'I would not let her leave the building like this.';
  const bad = r.parts.flatMap(p => p.R.filter(x => x.v < .85).map(x => ({ ...x, k: p.k, loss: (1 - x.v) * x.w }))).sort((a, b) => b.loss - a.loss).slice(0, 5);
  app.innerHTML = `<div class="res"><div class="show">${art}</div><div class="card2">${stars(r.stars)}<h1>${r.s} out of 100</h1><p class="verdict">${v}</p><div class="bars">${r.parts.map(p => `<div><span>${SN[p.k]}</span><i><b style="width:${p.s}%"></b></i><em>${p.s}</em></div>`).join('')}</div>${r.pen ? `<p>Minus ${r.pen}: ${[r.late ? `${r.late} for running late` : '', r.pen > r.late ? '5 for the checklist' : ''].filter(Boolean).join(', ')}.</p>` : ''}${bad.length ? `<h2>What cost you</h2><ul>${bad.map(b => `<li><b>${b.t}.</b> ${esc(b.no || '')}</li>`).join('')}</ul>` : '<p>Nothing to correct. Annoying, frankly.</p>'}<div class="row">${i < LV.length - 1 && open(i + 1) ? `<button class="go" id="nextlv" data-lv="${i + 1}">Next: ${LV[i + 1].n}</button>` : ''}<button class="${r.stars ? 'alt' : 'go'}" id="again" data-lv="${i}">Do it again</button><button class="alt" id="quit">All levels</button></div>${r.stars ? '' : '<p>You need 60 to move on.</p>'}</div></div>`; scrollTo(0, 0);
}

/* ---------- clicks ---------- */
app.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset, st = G && G.st, re = () => { tray(); draw(); const f = b.id && document.getElementById(b.id); if (f) f.focus({ preventScroll: true }); };
  if (d.lv !== undefined) return start(d.lv === 'free' ? 'free' : +d.lv);
  if (d.tab) { G.tab = d.tab; tray(); return; }
  if (d.item) { const s = W[d.item].s, o = st[s]; if (o && o.id === d.item) st[s] = null; else { st[s] = { id: d.item, c: o ? o.c : G.last || C.black, p: o ? o.p : 'solid' }; if (s === 'dress') st.top = st.bottom = null; if (s === 'top' || s === 'bottom') st.dress = null; } return re(); }
  if (d.col) { st[G.tab].c = G.last = d.col; return re(); } if (d.print) { st[G.tab].p = d.print; return re(); }
  if (d.sty) { if (braid) { cancelAnimationFrame(braid.raf); braid = null; } if (st.style !== d.sty) st.q = st.wob = null; st.style = d.sty; return re(); } if (d.hc) { st.hc = d.hc; return re(); } if (d.wrap) { st.wrap = d.wrap; return re(); }
  if (d.tool) { G.tool = d.tool; G.hist = []; return re(); } if (d.base) { st.base = d.base; return re(); } if (d.liner) { st.liner = d.liner; return re(); }
  if (d.paint) { st[G.tool].c = d.paint; return re(); } if (d.shape) { st.nails.shape = d.shape; return re(); } if (d.art) { st.nails.art = d.art; return re(); }
  switch (b.id) {
    case 'quit': return home(); case 'next': stop(); if (G.si < lvl(G.lv).do.length - 1) { G.si++; play(); } else finish(); return;
    case 'hint': G.hint = 1; return check(); case 'undo': st[reg.k].s.pop(); st[reg.k].as = 0; return draw(); case 'clear': st[reg.k].s = []; st[reg.k].as = 0; return draw(); case 'assist': return assist();
    case 'recut': st.len = startLen(st.cutMode); st.asCut = 0; return draw(); case 'bgo': return braidGo(); case 'bl': return cross('l'); case 'br': return cross('r');
    case 'back': G.res = null; G.si = 0; return play();
    case 'wipe': if (b.dataset.sure) { save = { best: {}, open: false }; persist(); home(); } else { b.dataset.sure = 1; b.textContent = 'Tap again to erase all stars'; } return;
  }
});
app.addEventListener('change', e => { if (e.target.id === 'unlock') { save.open = e.target.checked; persist(); const y = scrollY; home(); scrollTo(0, y); } });
addEventListener('keydown', e => { if (braid && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) { e.preventDefault(); cross(e.key === 'ArrowLeft' ? 'l' : 'r'); } });

const hot = window.claude && window.claude.hot;
if (hot && hot.snapshot) hot.snapshot(() => ({ G }));
const boot = d => { if (d && d.G && lvl(d.G.lv)) { G = d.G; G.res ? result() : play(); } else home(); };
hot && hot.ready ? hot.ready(boot) : boot(hot && hot.data);
}
