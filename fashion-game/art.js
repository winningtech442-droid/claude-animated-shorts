/* Everything drawn in the game: clients, hair, clothes, hand, backdrops. All SVG strings. */
const h2r = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, t) => { const A = h2r(a), B = h2r(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join(''); };
const dk = (c, t = .22) => mix(c, '#1c0612', t), lt = (c, t = .25) => mix(c, '#ffffff', t);
const rnd = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const N = 48;                                  // hair is cut in 48 columns
const colX = i => 84 + 232 * i / (N - 1);
const colA = i => (-205 + 230 * i / (N - 1)) * Math.PI / 180;   // same columns, wrapped round an afro
const AFRO = [200, 205];
let uid = 0;

/* ---------- fabric ---------- */
class Defs {
  constructor() { this.d = ''; }
  add(f) { const id = 'g' + (++uid); this.d += f(id); return `url(#${id})`; }
  fabric(c, p) {
    if (!p || p === 'solid') return c;
    const a = lt(c, .62), b = dk(c, .5);
    if (p === 'stripe') return this.add(i => `<pattern id="${i}" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="${c}"/><rect width="5" height="14" fill="${a}"/></pattern>`);
    if (p === 'floral') return this.add(i => `<pattern id="${i}" width="34" height="34" patternUnits="userSpaceOnUse"><rect width="34" height="34" fill="${c}"/>${[[9, 9], [26, 25]].map(([x, y]) => [0, 72, 144, 216, 288].map(r => `<ellipse cx="${x}" cy="${y - 4.5}" rx="2.8" ry="4" fill="${a}" transform="rotate(${r} ${x} ${y})"/>`).join('') + `<circle cx="${x}" cy="${y}" r="2.2" fill="${b}"/>`).join('')}</pattern>`);
    return this.add(i => `<pattern id="${i}" width="44" height="44" patternUnits="userSpaceOnUse"><rect width="44" height="44" fill="${c}"/><circle cx="22" cy="22" r="17" fill="${b}"/><circle cx="22" cy="22" r="13" fill="#f2b632"/><circle cx="22" cy="22" r="8" fill="${c}"/><circle cx="22" cy="22" r="3.4" fill="${a}"/><path d="M0 0l9 3-6 6zM44 0l-9 3 6 6zM0 44l9-3-6-6zM44 44l-9-3 6-6z" fill="#f2b632"/></pattern>`);
  }
}

/* ---------- face, in a 400 x 560 box ---------- */
const P = {
  face: 'M200 108C255 108 286 150 284 212C283 262 268 305 236 335C222 348 210 354 200 354C190 354 178 348 164 335C132 305 117 262 116 212C114 150 145 108 200 108Z',
  lips: 'M166 304Q185 290 195 294Q200 297 205 294Q215 290 234 304Q219 327 200 328Q181 327 166 304Z',
  eyes: ['M133 226C141 196 180 192 191 229C176 205 151 206 139 229Z', 'M267 226C259 196 220 192 209 229C224 205 249 206 261 229Z'],
  cheeks: ['M122 262C132 248 164 256 168 270C166 286 140 292 128 282C122 276 120 268 122 262Z', 'M278 262C268 248 236 256 232 270C234 286 260 292 272 282C278 276 280 268 278 262Z']
};
const line = s => 'M' + s.map(p => p.join(' ')).join('L') + (s.length < 2 ? 'l.1 0' : '');
const strokes = (s, c, w, o = 1, x = '') => s.length ? `<path d="${s.map(line).join('')}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity="${o}" ${x}/>` : '';
const BR = { lips: 9, eyes: 9, cheeks: 26, nails: 12 }, OP = { lips: .93, eyes: .78, cheeks: .42, nails: 1 };

function features(cl, st, live) {
  const sk = cl.skin, d = dk(sk, .28), skin = st.base || sk, fill = st.base ? mix(sk, skin, .8) : sk, brow = cl.brow || '#1d1013', L = st.liner || 'none';
  const eye = m => {
    const lash = L === 'none' ? 2.4 : L === 'soft' ? 3.6 : 4.6;
    return `<g ${m ? 'transform="matrix(-1 0 0 1 400 0)"' : ''}><path d="M139 229Q160 203 187 231Q162 246 139 229Z" fill="#fffaf5"/><circle cx="163" cy="225" r="10.5" fill="${cl.eye || '#3a2015'}"/><circle cx="163" cy="225" r="5" fill="#120709"/><path d="M137 230Q160 200 189 232" fill="none" stroke="#170a0e" stroke-width="${lash}" stroke-linecap="round"/>${L === 'wing' ? '<path d="M141 228Q132 222 124 213Q134 230 143 232Z" fill="#170a0e"/>' : ''}${L !== 'none' ? '<path d="M141 222l-7-7M147 215l-5-8M155 210l-3-9M164 208v-9M173 210l3-8" stroke="#170a0e" stroke-width="2.2" stroke-linecap="round"/>' : ''}<path d="M145 236Q162 246 183 234" fill="none" stroke="${dk(sk, .45)}" stroke-width="1.6"/><path d="M130 202Q147 176 190 187Q155 187 131 206Z" fill="${brow}"/></g>`;
  };
  const glint = '<circle cx="167" cy="221" r="3" fill="#fff"/><circle cx="241" cy="221" r="3" fill="#fff"/>';
  const paint = k => `<g data-live="${k}">${st[k] ? strokes(st[k].s, st[k].c, BR[k], OP[k]) : ''}</g>`;
  const lip = cl.lip || mix(sk, '#a8374a', .42), n = cl.nose || 11;
  return `<ellipse cx="114" cy="238" rx="11" ry="21" fill="${dk(sk, .12)}"/><ellipse cx="286" cy="238" rx="11" ry="21" fill="${dk(sk, .12)}"/>
<path d="${P.face}" fill="${fill}"/><path d="M284 212C283 262 268 305 236 335C222 348 210 354 200 354C196 354 191 353 186 351C232 338 258 280 262 180C264 160 262 145 258 134C276 150 285 180 284 212Z" fill="${dk(fill, .13)}"/>
<path d="M200 214Q196 246 ${200 - n * .5} 258" stroke="${lt(fill, .28)}" stroke-width="7" stroke-linecap="round" fill="none" opacity=".45"/>
${paint('cheeks')}<path d="M${200 - n - 3} 262Q${200 - n} 271 ${200 - 5} 268Q200 273 205 268Q${200 + n} 271 ${200 + n + 3} 262" fill="none" stroke="${d}" stroke-width="3" stroke-linecap="round"/><path d="M210 226Q214 244 ${203 + n} 256" fill="none" stroke="${d}" stroke-width="2" opacity=".5"/>
<path d="${P.lips}" fill="${lip}"/>${paint('lips')}<path d="M164 301Q182 311 195 307Q200 310 205 307Q218 311 236 301" fill="none" stroke="${dk(lip, .5)}" stroke-width="2.4" stroke-linecap="round"/><path d="M189 317Q200 321 212 316" stroke="#fff" stroke-width="3" opacity=".35" fill="none" stroke-linecap="round"/>
${paint('eyes')}${eye(0)}${eye(1)}${glint}${cl.age > 55 ? `<path d="M146 266Q156 278 154 292M254 266Q244 278 246 292M128 240l-8 4M272 240l8 4" stroke="${d}" stroke-width="1.8" fill="none" opacity=".6"/>` : ''}`;
}

/* ---------- hair ---------- */
const CAP = 'M106 244C90 118 138 74 200 74C262 74 310 118 294 244L285 238C287 180 250 160 200 124C150 160 113 180 115 238Z';
const SLICK = 'M112 222C98 126 142 80 200 80C258 80 302 126 288 222C284 168 250 134 200 133C150 134 116 168 112 222Z';
const startLen = tex => Array.from({ length: N }, (_, i) => tex === 'coily' ? 172 + 13 * Math.sin(i * .9) + 9 * rnd(i) : 505 + 16 * Math.sin(i * .7) + 14 * rnd(i));
const lobes = (x, y, n, w, c, wob = []) => Array.from({ length: n }, (_, i) => {
  const s = i % 2 ? 1 : -1, k = w * (1 + (wob[i] || 0)) * (1 - i / n * .3), yy = y + i * w * .62;
  return `<path d="M${x + s * k * .75} ${yy - k * .5}C${x + s * k} ${yy + k * .2} ${x + s * k * .2} ${yy + k * .8} ${x - s * k * .45} ${yy + k * .75}C${x - s * k * .5} ${yy + k * .1} ${x} ${yy - k * .5} ${x + s * k * .75} ${yy - k * .5}Z" fill="${i % 2 ? c : lt(c, .1)}" stroke="${dk(c, .5)}" stroke-width="${w / 14}"/>`;
}).join('');
const rope = (d, c, w) => `<path d="${d}" fill="none" stroke="${dk(c, .45)}" stroke-width="${w + 1.5}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${lt(c, .13)}" stroke-width="${w - 1}" stroke-linecap="butt" stroke-dasharray="${w * .85} 1.8"/>`;
function afro(r, c) {
  const p = r.map((v, i) => [AFRO[0] + v * Math.cos(colA(i)), AFRO[1] + v * Math.sin(colA(i))]);
  const poly = 'M' + p.map(q => q.map(v => v.toFixed(1)).join(' ')).join('L') + `Q200 340 ${p[0][0].toFixed(1)} ${p[0][1].toFixed(1)}Z`;
  let s = `<path d="${poly}" fill="${c}"/>` + p.map(q => `<circle cx="${q[0].toFixed(1)}" cy="${q[1].toFixed(1)}" r="8" fill="${c}"/>`).join('');
  for (let i = 0; i < 90; i++) { const k = Math.floor(rnd(i) * N), f = .62 + .36 * rnd(i + 200), a = colA(k), x = AFRO[0] + r[k] * f * Math.cos(a), y = AFRO[1] + r[k] * f * Math.sin(a); s += `<path d="M${x.toFixed(1)} ${y.toFixed(1)}q5 -7 9 0t-3 7" fill="none" stroke="${lt(c, .2)}" stroke-width="2" opacity=".6"/>`; }
  return s;
}
function loose(len, c, tex) {
  const amp = tex === 'wavy' ? 7 : tex === 'curly' ? 12 : 0, top = i => 104 + 192 * i / (N - 1);
  const side = (i, up) => { const pts = []; for (let k = 0; k <= 10; k++) { const t = k / 10; pts.push([(top(i) + (colX(i) - top(i)) * Math.sqrt(t) + amp * Math.sin(t * 11 + i * .3)).toFixed(1), (170 + (len[i] - 170) * t).toFixed(1)]); } return up ? pts.reverse() : pts; };
  const pts = [...side(0), ...len.map((y, i) => [(colX(i) + amp * Math.sin(11 + i * .3)).toFixed(1), y.toFixed(1)]), ...side(N - 1, 1)];
  let s = `<path d="M${pts.map(p => p.join(' ')).join('L')}Z" fill="${c}"/>`;
  if (tex === 'curly') s += [0, 1, 2, N - 3, N - 2, N - 1].map(i => side(i).slice(2).map((p, k) => `<circle cx="${p[0]}" cy="${p[1]}" r="${11 + 4 * rnd(i + k)}" fill="${k % 2 ? c : lt(c, .07)}"/>`).join('')).join('') + len.map((y, i) => i % 3 ? '' : `<circle cx="${colX(i)}" cy="${y - 7}" r="10" fill="${lt(c, .05)}"/>`).join('');
  for (let i = 1; i < N; i += 3) s += `<path d="M${side(i).map(p => p.join(' ')).join('L')}" fill="none" stroke="${i % 2 ? lt(c, .18) : dk(c, .35)}" stroke-width="1.8" opacity=".6"/>`;
  return s;
}
const shine = c => `<path d="M130 160Q150 106 196 98M212 98Q252 106 270 158" fill="none" stroke="${lt(c, .4)}" stroke-width="6" stroke-linecap="round" opacity=".32"/>`;
const slick = c => `<path d="${SLICK}" fill="${c}"/><path d="M124 178Q150 116 196 92M276 178Q250 116 204 92M142 150Q164 112 198 92M258 150Q236 112 202 92" fill="none" stroke="${lt(c, .24)}" stroke-width="2" opacity=".6"/>`;
function hair(cl, st) {
  const c = st.hc, s = st.style, cap = `<path d="${CAP}" fill="${c}"/>${shine(c)}`, len = st.len;
  switch (s) {
    case 'afro': return [afro(st.cutMode === 'coily' ? len : Array(N).fill(150), c), `<path d="${SLICK}" fill="${c}"/>` + Array.from({ length: 22 }, (_, i) => { const a = Math.PI * (1 + i / 21); return `<circle cx="${200 + 84 * Math.cos(a)}" cy="${210 + 80 * Math.sin(a)}" r="9" fill="${c}"/>`; }).join('')];
    case 'curls': return [loose(Array.from({ length: N }, (_, i) => Math.min(len[i] > 260 ? len[i] : 400, 420)), c, 'curly'), cap + Array.from({ length: 15 }, (_, i) => { const a = Math.PI * (1 + i / 14); return `<circle cx="${200 + 92 * Math.cos(a)}" cy="${190 + 100 * Math.sin(a)}" r="${15 + 5 * rnd(i)}" fill="${i % 2 ? c : lt(c, .07)}"/>`; }).join('')];
    case 'box': case 'locs': {
      const w = s === 'box' ? 8 : 13, n = s === 'box' ? 19 : 13, B = [], F = [];
      for (let i = 0; i < n; i++) { const t = i / (n - 1), x = 100 + 200 * t, y = (s === 'box' ? 515 : 420) + 16 * rnd(i + 5), d = `M${108 + 184 * t} ${170 - 60 * Math.sin(Math.PI * t)}C${x - 4 + (t - .5) * 34} 260 ${x + (t - .5) * 46} 360 ${x + (t - .5) * 34} ${y}`; B.push(s === 'box' ? rope(d, c, w) : `<path d="${d}" fill="none" stroke="${dk(c, .4)}" stroke-width="${w + 2}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${lt(c, .1)}" stroke-width="${w - 2}" stroke-linecap="round" stroke-dasharray="1 ${w * .7}"/>`); }
      for (const m of [-1, 1]) for (let i = 0; i < 3; i++) { const d = `M${200 + m * (14 + i * 22)} ${104 + i * 9}C${200 + m * (70 + i * 14)} 150 ${200 + m * (96 + i * 5)} 230 ${200 + m * (98 + i * 7)} ${s === 'box' ? 440 : 370}`; F.push(rope(d, c, w)); }
      return [B.join(''), `<path d="${CAP}" fill="${c}"/><path d="M200 76V124M168 82L152 150M232 82L248 150M138 104L122 180M262 104L278 180" stroke="${lt(cl.skin, .05)}" stroke-width="2" opacity=".55"/>` + F.join('')];
    }
    case 'cornrows': return [`<g>${afro(Array(N).fill(56), c).replace(/^/, '<g transform="translate(0 -138)">')}</g></g>`, `<path d="${SLICK}" fill="${dk(cl.skin, .25)}"/>` + [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5].map(i => rope(`M${200 + i * 16.5} ${134 + i * i * 3.1}Q${200 + i * 17} ${104 + i * i * 1.6} ${200 + i * 4} 78`, c, 10)).join('')];
    case 'bun': return [`<circle cx="200" cy="60" r="42" fill="${c}"/><path d="M168 66Q196 30 230 56M176 80Q206 52 236 74M182 38Q206 26 224 40" fill="none" stroke="${lt(c, .25)}" stroke-width="3" opacity=".7"/>`, slick(c)];
    case 'pony': return [`<path d="M206 70C300 30 352 130 330 230C322 280 340 330 306 380C312 320 272 300 280 220C284 160 262 104 206 92Z" fill="${c}"/><path d="M230 72C310 70 326 160 312 240C306 290 318 320 308 350M222 84C290 90 304 170 296 240" fill="none" stroke="${lt(c, .25)}" stroke-width="3" opacity=".6"/>`, slick(c) + `<ellipse cx="206" cy="82" rx="17" ry="9" fill="#e6ef45"/>`];
    case 'plait': return ['', slick(c) + lobes(292, 262, 13, 25, c, st.wob || [])];
    case 'gele': { const g = st.wrap || '#c2185b', a = lt(g, .22), b = dk(g, .25); return [`<path d="M92 176C20 60 90 -30 206 -24C330 -20 384 60 306 178Z" fill="${b}"/><path d="M100 170C44 70 110 -8 200 -6C160 40 150 110 160 160Z" fill="${g}"/><path d="M300 170C360 76 300 -4 206 -6C250 40 256 110 244 160Z" fill="${a}"/><path d="M70 90Q120 100 158 150M96 30Q140 70 170 148M330 90Q280 100 244 150M306 30Q262 70 234 148" stroke="${dk(g, .45)}" stroke-width="3" fill="none"/>`, `<path d="M106 214C98 130 150 92 200 100C250 92 302 130 294 214C284 164 250 142 200 142C150 142 116 164 106 214Z" fill="${g}"/><path d="M108 190C150 120 230 104 290 176C250 130 170 130 108 206Z" fill="${a}"/><path d="M112 170C160 112 240 112 288 168" stroke="${b}" stroke-width="3" fill="none"/>`]; }
    case 'hijab': { const g = st.wrap || '#c2185b', a = lt(g, .16), b = dk(g, .28); return [`<path d="M92 210C82 100 134 60 200 60C266 60 318 100 308 210C316 320 330 400 356 470L44 470C70 400 84 320 92 210Z" fill="${b}"/>`, `<path fill-rule="evenodd" d="M92 214C82 100 134 60 200 60C266 60 318 100 308 214C314 300 312 340 322 400C290 470 180 500 96 452C84 380 92 300 92 214ZM200 126C152 126 126 162 126 214C126 270 150 330 200 344C250 330 274 270 274 214C274 162 248 126 200 126Z" fill="${g}"/><path d="M300 270C290 350 200 392 96 372C92 420 96 452 96 452C180 500 290 470 322 400C312 340 314 320 300 270Z" fill="${a}"/><path d="M110 170C120 104 160 84 206 82M296 300C270 370 190 400 100 392M300 330C270 400 190 436 100 422" stroke="${dk(g, .4)}" stroke-width="2.6" fill="none" opacity=".7"/>`]; }
    case 'bob': return [loose(Array(N).fill(362), c, 'straight'), cap];
    case 'waves': return [loose(len.map(v => v > 260 ? v : 440), c, 'wavy'), cap];
    default: return cl.tex === 'coily' ? hair(cl, { ...st, style: 'afro' }) : [loose(len, c, cl.tex), cap];
  }
}
const bust = (cl, c, back) => `<path d="M168 318L168 392Q166 414 120 426Q58 440 34 600H366Q342 440 280 426Q234 414 232 392L232 318Z" fill="${cl.skin}"/><path d="M168 336Q200 372 232 336V360Q204 392 168 372Z" fill="${dk(cl.skin, .24)}"/><path d="${back ? 'M150 470Q168 500 164 530M250 470Q232 500 236 530' : 'M130 440Q164 446 184 462M270 440Q236 446 216 462'}" stroke="${dk(cl.skin, .22)}" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M96 434L130 600H270L304 434Q286 520 200 520Q114 520 96 434Z" fill="${c}"/>`;
function closeup(cl, st) { const [b, f] = hair(cl, st); return `<g data-hair="b">${b}</g>${bust(cl, '#fff4ee')}${features(cl, st)}<g data-hair="f">${f}</g>`; }

/* ---------- full figure, 400 x 740 ---------- */
const ARM = m => m ? 'M250 190Q272 236 275 288Q282 336 288 380' : 'M150 190Q128 236 125 288Q118 336 112 380';
const ARMS = m => m ? 'M250 190Q264 214 268 242' : 'M150 190Q136 214 132 242';
const body = s => { const d = dk(s, .16); return `<path d="M184 128V158Q182 170 160 175Q140 179 140 196C148 214 157 226 157 242C157 264 170 276 168 298C164 322 149 338 147 368C146 424 158 470 163 520C157 560 163 612 171 680H191C193 612 196 560 192 520C195 470 199 430 200 392C201 430 205 470 208 520C204 560 207 612 209 680H229C237 612 243 560 237 520C242 470 254 424 253 368C251 338 236 322 232 298C230 276 243 264 243 242C243 226 252 214 260 196C260 179 240 175 240 175Q218 170 216 158V128Z" fill="${s}"/><path d="M184 138Q200 152 216 138V150Q200 166 184 152Z" fill="${d}"/><path d="M182 512q-8 8-14 2M218 512q8 8 14 2" stroke="${d}" stroke-width="2" fill="none"/>${[0, 1].map(m => `<path d="${ARM(m)}" fill="none" stroke="${s}" stroke-width="19" stroke-linecap="round"/><path d="${m ? 'M288 380q8 14 3 34q-4 8-10 1q-7-16-3-34' : 'M112 380q-8 14-3 34q4 8 10 1q7-16 3-34'}Z" fill="${s}"/>`).join('')}<path d="M171 676Q164 698 163 708Q172 716 190 708L191 676ZM229 676Q236 698 237 708Q228 716 210 708L209 676Z" fill="${s}"/>`; };
const BOD = {
  crew: 'M174 170Q200 190 226 170L254 180C256 206 243 224 243 242C243 264 231 276 233 302H167C169 276 157 264 157 242C157 224 144 206 146 180Z',
  vee: 'M170 171L200 232L230 171L254 180C256 206 243 224 243 242C243 264 231 276 233 302H167C169 276 157 264 157 242C157 224 144 206 146 180Z',
  high: 'M182 146Q200 154 218 146L220 166Q240 172 254 180C256 206 243 224 243 242C243 264 231 276 233 302H167C169 276 157 264 157 242C157 224 144 206 146 180Q160 172 180 166Z',
  strap: 'M158 210Q180 196 200 212Q220 196 242 210C247 226 243 232 243 242C243 264 231 276 233 302H167C169 276 157 264 157 242C157 232 153 226 158 210Z'
};
const skirt = (h, w) => { const k = Math.max(55, w * .8); return `M167 298H233C247 322 ${200 + k} 350 ${200 + k} 380L${200 + w} ${h}Q200 ${h + 14} ${200 - w} ${h}L${200 - k} 380C${200 - k} 350 153 322 167 298Z`; };
const folds = (h, w, n = 5) => Array.from({ length: n }, (_, i) => { const t = (i + 1) / (n + 1) - .5; return `M${200 + t * 50} 316Q${200 + t * w * 1.3} ${h * .62} ${200 + t * w * 1.8} ${h - 4}`; }).join('');
const pa = (d, f, x = '') => `<path d="${d}" fill="${f}" ${x}/>`;
const ln = (d, c, w = 2, o = .5) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" opacity="${o}" stroke-linecap="round"/>`;
const slv = (f, w = 25, short) => [0, 1].map(m => `<path d="${short ? ARMS(m) : ARM(m)}" fill="none" stroke="${f}" stroke-width="${w}" ${short ? 'stroke-linecap="butt"' : ''}/>`).join('') + `<circle cx="151" cy="191" r="${w / 2}" fill="${f}"/><circle cx="249" cy="191" r="${w / 2}" fill="${f}"/>`;
const STR = f => `<path d="M163 208L170 172M237 208L230 172" stroke="${f}" stroke-width="5"/>`;
const legs = (o, i, h = 684) => `M167 294H233C247 318 254 344 254 374L${200 + o} ${h}H${200 + i}L200 402L${200 - i} ${h}H${200 - o}L146 374C146 344 153 318 167 294Z`;
/* id: name, slot, formality 0-5, warmth, cover (modest), price, draw(fill, colour) */
const W = {
  slip: { n: 'Slip dress', s: 'dress', f: 3, w: 1, p: 70, d: (f, c) => STR(c) + pa(BOD.strap, f) + pa(skirt(570, 66), f) + ln(folds(570, 60, 3), dk(c, .4)) + ln('M172 226Q200 244 228 226', dk(c, .4)) },
  sun: { n: 'Sundress', s: 'dress', f: 1, w: 0, p: 45, d: (f, c) => pa(BOD.vee, f) + pa(skirt(500, 98), f) + ln(folds(500, 92), dk(c, .4)) + pa('M166 294H234V304H166Z', dk(c, .35)) },
  shift: { n: 'Shift dress', s: 'dress', f: 3, w: 1, p: 85, cover: 0, d: (f, c) => slv(f, 26, 1) + pa(BOD.crew, f) + pa(skirt(522, 57), f) + ln('M178 214L184 298L178 420M222 214L216 298L222 420', dk(c, .4)) },
  wrap: { n: 'Puff-sleeve wrap', s: 'dress', f: 3, w: 1, p: 95, d: (f, c) => `<ellipse cx="143" cy="212" rx="27" ry="33" fill="${f}"/><ellipse cx="257" cy="212" rx="27" ry="33" fill="${f}"/>` + pa(BOD.vee, f) + pa(skirt(600, 92), f) + ln('M200 232L232 298M216 302Q206 440 180 604', dk(c, .55), 3) + pa('M165 290H235V305H165Z', dk(c, .5)) },
  ball: { n: 'Ball gown', s: 'dress', f: 5, w: 1, p: 320, d: (f, c) => pa(BOD.strap, f) + pa(skirt(712, 176), f) + pa('M200 300Q250 470 330 708Q350 706 372 700L334 400Q290 340 233 298Z', dk(c, .3), 'opacity=".22"') + ln(folds(712, 165, 7), dk(c, .4)) + ln('M164 222Q200 252 236 222M168 240Q200 268 232 240', lt(c, .5), 3) },
  mermaid: { n: 'Mermaid gown', s: 'dress', f: 5, w: 1, p: 280, d: (f, c) => STR(c) + pa(BOD.strap, f) + pa('M167 298H233C247 322 256 345 255 378C254 440 240 500 238 540C250 610 280 660 316 708Q200 726 84 708C120 660 150 610 162 540C160 500 146 440 145 378C144 345 153 322 167 298Z', f) + ln('M200 540L200 712M178 540Q160 640 132 710M222 540Q240 640 268 710', dk(c, .4)) + ln('M160 236Q200 262 240 236', lt(c, .5), 3) },
  maxi: { n: 'Long-sleeve maxi', s: 'dress', f: 3, w: 2, p: 110, cover: 1, d: (f, c) => slv(f, 28) + pa(BOD.high, f) + pa(skirt(700, 92), f) + ln(folds(700, 88), dk(c, .4)) + pa('M165 290H235V303H165Z', dk(c, .35)) },
  abaya: { n: 'Embroidered abaya', s: 'dress', f: 4, w: 2, p: 150, cover: 1, d: (f, c) => slv(f, 40) + pa(BOD.high, f) + pa('M150 178H250L262 300L298 700Q200 716 102 700L138 300Z', f) + ln('M200 170V706M190 170V706', '#e0b14a', 3, .95) + ln(folds(700, 92, 4), dk(c, .5)) },
  tee: { n: 'Plain tee', s: 'top', f: 1, w: 0, p: 15, d: (f, c) => slv(f, 27, 1) + pa(BOD.crew, f) + ln('M176 173Q200 191 224 173', dk(c, .35)) },
  blouse: { n: 'Silk blouse', s: 'top', f: 3, w: 1, p: 55, cover: 1, d: (f, c) => slv(f, 28) + pa(BOD.vee.replace('200 232', '200 206'), f) + pa('M170 171L200 206L186 214L163 178ZM230 171L200 206L214 214L237 178Z', lt(c, .25)) + ln('M200 210V300M180 240L190 296M220 240L210 296', dk(c, .35)) },
  roll: { n: 'Roll-neck knit', s: 'top', f: 2, w: 3, p: 48, cover: 1, over: 1, d: (f, c) => slv(f, 29) + pa(BOD.high, f) + pa('M167 296H233L240 332Q200 340 160 332Z', f) + ln('M176 200V326M188 190V330M200 180V330M212 190V330M224 200V326', dk(c, .3), 2, .35) },
  corset: { n: 'Corset top', s: 'top', f: 4, w: 0, p: 75, d: (f, c) => pa(BOD.strap, f) + pa('M167 298H233L200 326Z', f) + ln('M178 214L184 304M222 214L216 304M200 216V320', lt(c, .4), 2.5, .8) },
  jeans: { n: 'Straight jeans', s: 'bottom', f: 1, w: 1, p: 50, cover: 1, d: (f, c) => pa(legs(39, 9), f) + ln('M200 300V402M170 308H230M160 320q12 14 6 32M240 320q-12 14-6 32M172 420V670M228 420V670', dk(c, .4)) },
  wide: { n: 'Wide-leg trousers', s: 'bottom', f: 3, w: 1, p: 65, cover: 1, d: (f, c) => pa(legs(72, 6, 704), f) + ln('M176 320L160 700M224 320L240 700M200 300V402', dk(c, .45)) + pa('M166 292H234V304H166Z', dk(c, .2)) },
  pencil: { n: 'Pencil skirt', s: 'bottom', f: 3, w: 1, p: 45, d: (f, c) => pa(skirt(528, 50), f) + ln('M200 304V460M200 490V532', dk(c, .4)) },
  pleat: { n: 'Pleated midi', s: 'bottom', f: 2, w: 1, p: 58, cover: 1, d: (f, c) => pa(skirt(610, 98), f) + ln(folds(610, 96, 9), dk(c, .45), 2.5) + pa('M166 292H234V304H166Z', dk(c, .3)) },
  leather: { n: 'Leather trousers', s: 'bottom', f: 3, w: 2, p: 120, cover: 1, d: (f, c) => pa(legs(36, 10), f) + ln('M168 400Q160 520 170 660M232 400Q240 520 230 660', lt(c, .6), 5, .4) + ln('M200 300V402', dk(c, .4)) },
  blazer: { n: 'Blazer', s: 'outer', f: 3, w: 2, p: 90, cover: 1, d: (f, c) => slv(f, 32) + pa('M170 168L196 300L194 372Q160 372 140 364C146 330 158 304 154 262C148 232 138 210 138 188ZM230 168L204 300L206 372Q240 372 260 364C254 330 242 304 246 262C252 232 262 210 262 188Z', f) + pa('M170 168L160 214L176 220L196 300L184 230ZM230 168L240 214L224 220L204 300L216 230Z', dk(c, .28)) },
  trench: { n: 'Trench coat', s: 'outer', f: 3, w: 3, p: 140, cover: 1, rain: 1, d: (f, c) => slv(f, 35) + pa('M168 166L190 300L172 566Q140 566 116 556L154 300C156 250 134 214 134 188ZM232 166L210 300L228 566Q260 566 284 556L246 300C244 250 266 214 266 188Z', f) + pa('M168 166L152 212L186 236ZM232 166L248 212L214 236Z', dk(c, .2)) + pa('M150 290H250V306H150Z', dk(c, .3)) + `<rect x="190" y="286" width="20" height="24" fill="none" stroke="#3b2413" stroke-width="4"/>` },
  coat: { n: 'Wool long coat', s: 'outer', f: 3, w: 5, p: 180, cover: 1, d: (f, c) => slv(f, 38) + pa('M164 160L194 330L190 610Q140 612 106 598L146 300C146 250 130 214 130 188ZM236 160L206 330L210 610Q260 612 294 598L254 300C254 250 270 214 270 188Z', f) + pa('M164 160L142 226L188 270ZM236 160L258 226L212 270Z', dk(c, .25)) + `<circle cx="222" cy="350" r="5" fill="${dk(c, .6)}"/><circle cx="222" cy="390" r="5" fill="${dk(c, .6)}"/>` },
  biker: { n: 'Biker jacket', s: 'outer', f: 2, w: 3, p: 130, cover: 1, d: (f, c) => slv(f, 32) + pa('M170 168L186 306H150C156 270 138 214 138 188ZM230 168L214 306H250C244 270 262 214 262 188Z', f) + pa('M170 168L150 220L184 246ZM230 168L250 220L216 246Z', lt(c, .12)) + ln('M186 250L186 304M160 262L174 254M240 262L226 254', '#d9dde0', 3, 1) },
  heels: { n: 'Heels', s: 'shoes', f: 4, w: 0, p: 60, d: (f, c) => pa('M168 690Q162 704 168 718Q180 730 187 714L191 690Q184 706 168 690ZM232 690Q238 704 232 718Q220 730 213 714L209 690Q216 706 232 690Z', f) + ln('M165 700V726M235 700V726', c, 3, 1) },
  flats: { n: 'Pointed flats', s: 'shoes', f: 3, w: 1, p: 35, d: f => pa('M165 696Q160 716 176 722Q190 718 191 696Q178 706 165 696ZM235 696Q240 716 224 722Q210 718 209 696Q222 706 235 696Z', f) },
  trainers: { n: 'Trainers', s: 'shoes', f: 1, w: 1, p: 50, d: (f, c) => pa('M168 680H192L194 712Q176 720 160 712ZM232 680H208L206 712Q224 720 240 712Z', f) + pa('M158 710Q176 718 195 710V721H158ZM242 710Q224 718 205 710V721H242Z', '#fff', `stroke="${dk(c, .3)}" stroke-width="1.5"`) + ln('M172 690H190M171 698H190M228 690H210M229 698H210', lt(c, .7), 2.5, 1) },
  boots: { n: 'Knee boots', s: 'shoes', f: 2, w: 3, p: 110, d: (f, c) => pa('M160 540H195L193 690L196 720H160L168 680ZM240 540H205L207 690L204 720H240L232 680Z', f) + ln('M166 552Q172 620 174 684M234 552Q228 620 226 684', lt(c, .4), 3, .5) + pa('M158 717H197V724H158ZM203 717H242V724H203Z', '#1b0d12') },
  sandals: { n: 'Strappy sandals', s: 'shoes', f: 2, w: -1, p: 30, d: (f, c) => ln('M168 684L190 700M191 684L168 702M232 684L210 700M209 684L232 702', c, 4, 1) + pa('M160 708H192V716H160ZM208 708H240V716H208Z', f) },
  tote: { n: 'Leather tote', s: 'bag', f: 2, w: 0, p: 45, d: (f, c) => ln('M272 420Q290 384 308 420', dk(c, .2), 5, 1) + pa('M258 418H322L330 492H250Z', f) + ln('M262 432H318', dk(c, .4)) },
  clutch: { n: 'Clutch', s: 'bag', f: 4, w: 0, p: 40, d: (f, c) => `<rect x="258" y="396" width="62" height="36" rx="5" fill="${f}"/>` + ln('M260 398L289 418L318 398', dk(c, .45), 2.5, .8) + '<circle cx="289" cy="418" r="4" fill="#f0cf6a"/>' },
  cross: { n: 'Crossbody', s: 'bag', f: 1, w: 0, p: 30, d: (f, c) => ln('M160 178L252 350', dk(c, .2), 4, 1) + `<rect x="232" y="346" width="50" height="40" rx="10" fill="${f}"/>` + pa('M232 354Q257 380 282 354V346H232Z', dk(c, .25)) },
  hoops: { n: 'Gold hoops', s: 'jewel', f: 2, w: 0, p: 20, metal: 1, d: () => '<circle cx="158" cy="110" r="10" fill="none" stroke="#e3b341" stroke-width="3.4"/><circle cx="242" cy="110" r="10" fill="none" stroke="#e3b341" stroke-width="3.4"/>' },
  pearls: { n: 'Pearl strand', s: 'jewel', f: 4, w: 0, p: 35, metal: 1, d: () => Array.from({ length: 13 }, (_, i) => { const t = i / 12; return `<circle cx="${174 + 52 * t}" cy="${168 + 26 * Math.sin(Math.PI * t)}" r="3.8" fill="#fffaf0" stroke="#cdbfae"/>`; }).join('') },
  collar: { n: 'Statement necklace', s: 'jewel', f: 4, w: 0, p: 55, metal: 1, d: () => '<path d="M168 168Q200 232 232 168L238 176Q200 256 162 176Z" fill="#e3b341"/>' + [178, 189, 200, 211, 222].map((x, i) => `<circle cx="${x}" cy="${[194, 208, 214, 208, 194][i]}" r="4.6" fill="${i % 2 ? '#fff' : '#d81e5b'}"/>`).join('') },
  drops: { n: 'Crystal drops', s: 'jewel', f: 5, w: 0, p: 45, metal: 1, d: () => '<path d="M158 102l5 20l-5 9l-5-9zM242 102l5 20l-5 9l-5-9z" fill="#e8f6ff" stroke="#8fb3c8"/>' }
};
function figure(cl, st, D, o = {}) {
  const w = cl.size || 1, wear = k => st[k] ? W[st[k].id].d(D.fabric(st[k].c, st[k].p), st[k].c) : '';
  const [b, f] = hair(cl, st), T = 'translate(128 12) scale(.36)';
  const base = st.dress || (st.top && st.bottom) ? '' : pa('M166 206Q200 222 234 206L240 226C243 250 231 276 233 300C246 320 254 340 253 372L250 440H202L200 400L198 440H150L147 372C146 340 154 320 167 300C169 276 157 250 160 226Z', '#fff4ee') + (st.top ? '' : ln('M168 208L172 174M232 208L228 174', '#fff4ee', 7, 1));
  const top = st.top && W[st.top.id].over, clo = st.dress ? wear('dress') : top ? wear('bottom') + wear('top') : wear('top') + wear('bottom');
  const drape = st.style === 'hijab' || st.style === 'plait' || st.style === 'box' || st.style === 'locs';
  return `<g transform="${T}">${b}</g><g transform="translate(${200 - 200 * w} 0) scale(${w} 1)">${body(cl.skin)}${base}${wear('shoes')}${clo}${wear('outer')}${st.jewel && !/hoops|drops/.test(st.jewel.id) && st.style !== 'hijab' ? wear('jewel') : ''}${nailsMini(st)}${wear('bag')}</g><g transform="${T}">${features(cl, st)}${f}</g>${st.jewel && /hoops|drops/.test(st.jewel.id) && st.style !== 'hijab' ? wear('jewel') : ''}`;
}
const nailsMini = st => st.nails && st.nails.s.length ? [[106, 414], [112, 417], [118, 413], [282, 413], [288, 417], [294, 414]].map(p => `<ellipse cx="${p[0]}" cy="${p[1]}" rx="2" ry="4" fill="${st.nails.c}"/>`).join('') : '';

/* ---------- hand, 400 x 440 ---------- */
const FING = [[84, 158, 118, 300, 40, -13], [146, 98, 160, 300, 46, -4], [208, 72, 206, 300, 48, 0], [270, 98, 254, 300, 46, 5], [356, 236, 268, 372, 48, 34]];
const NAIL = { square: 'M-15 18Q-15 27 0 27Q15 27 15 18V-28H-15Z', oval: 'M-15 16Q-15 27 0 27Q15 27 15 16V-14Q13 -34 0 -34Q-13 -34 -15 -14Z', almond: 'M-15 16Q-15 27 0 27Q15 27 15 16V-12Q12 -34 0 -48Q-12 -34 -15 -12Z', coffin: 'M-15 16Q-15 27 0 27Q15 27 15 16V-14L8 -48H-8L-15 -14Z' };
function hand(cl, st, D) {
  const s = cl.skin, d = dk(s, .2), sh = NAIL[st.nails.shape], t = f => `translate(${f[0]} ${f[1]}) rotate(${f[5]})`;
  const clip = D.add(i => `<clipPath id="${i}"><path d="${sh}"/></clipPath>`), art = st.nails.art;
  const deco = i => art === 'french' ? `<path d="M-20 -60H20V-15Q0 -6 -20 -15Z" fill="#fffdf8"/>` : art === 'dots' ? '<circle cx="0" cy="12" r="3.4" fill="#fff"/><circle cx="0" cy="-1" r="3" fill="#fff"/><circle cx="0" cy="-13" r="2.4" fill="#fff"/>' : art === 'foil' && i % 2 ? '<path d="M-15 -4L-3 -14L6 -4L-4 8ZM4 -28L14 -20L6 -12ZM2 12L12 6L15 20Z" fill="#f0cf6a"/>' : '';
  return `<path d="M96 292Q90 360 122 402L126 640H284L286 420Q302 392 276 292Z" fill="${s}"/>${FING.map(f => `<path d="M${f[0]} ${f[1]}L${f[2]} ${f[3]}" stroke="${s}" stroke-width="${f[4]}" stroke-linecap="round"/>`).join('')}<path d="M138 296V262M183 290V246M230 290V256" stroke="${d}" stroke-width="3" stroke-linecap="round"/>${FING.slice(0, 4).map(f => { const x = (f[0] + f[2]) / 2, y = (f[1] + f[3]) / 2; return `<path d="M${x - 10} ${y}q10 6 20 0M${x - 8} ${y + 8}q8 5 16 0" fill="none" stroke="${d}" stroke-width="2"/>`; }).join('')}
${FING.map(f => `<path transform="${t(f)}" d="${sh}" fill="${mix(s, '#ffd9d2', .55)}" stroke="${d}" stroke-width="1.5"/>`).join('')}<g data-live="nails">${strokes(st.nails.s, st.nails.c, BR.nails)}</g>${FING.map((f, i) => `<g transform="${t(f)}"><g clip-path="${clip}">${deco(i)}</g><path d="M-8 -14V8" stroke="#fff" stroke-width="3.5" stroke-linecap="round" opacity=".5"/></g>`).join('')}`;
}

/* ---------- backdrops, each fills far past the frame ---------- */
const big = c => `<rect x="-2000" y="-1500" width="4400" height="4400" fill="${c}"/>`, flo = c => `<rect x="-2000" y="690" width="4400" height="1500" fill="${c}"/>`;
const rep = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join('');
const BG = {
  salon: () => big('#f59db4') + flo('#4a0d24') + rep(9, i => `<g transform="translate(${-620 + i * 180} 0)"><rect x="6" y="120" width="128" height="250" rx="64" fill="#fbd3dc"/><rect x="16" y="130" width="108" height="230" rx="54" fill="#fff1f0"/><path d="M30 300L104 170M50 330L112 222" stroke="#fff" stroke-width="9"/><rect x="-6" y="420" width="152" height="14" fill="#8c1c46"/><rect x="18" y="384" width="18" height="36" rx="4" fill="#e6ef45"/><rect x="42" y="372" width="14" height="48" rx="4" fill="#c2185b"/><rect x="98" y="390" width="26" height="30" rx="13" fill="#fff1f0"/></g>`),
  runway: () => big('#3a0a1e') + `<path d="M120 420H280L560 2000H-160Z" fill="#f59db4"/><path d="M120 420H132L-60 2000H-160ZM280 420H268L460 2000H560Z" fill="#fff1f0"/>` + rep(7, i => `<path d="M${-400 + i * 200} -200L${-520 + i * 210} 460H${-330 + i * 200}Z" fill="#f59db4" opacity=".13"/><circle cx="${-400 + i * 200}" cy="-190" r="20" fill="#e6ef45"/>`) + rep(14, i => `<g transform="translate(${i < 7 ? -330 + i * 62 : 300 + (i - 7) * 62} ${i < 7 ? 480 - i * 7 : 440 + (i - 7) * 7})"><circle r="17" fill="#6b1838"/><path d="M-30 90Q-28 20 0 18Q28 20 30 90Z" fill="#6b1838"/></g>`),
  office: () => big('#f3e3dc') + flo('#8a5a4a') + rep(8, i => `<g transform="translate(${-560 + i * 180} 40)"><rect width="150" height="360" fill="#a9cbe0"/><path d="M0 360V210H40V150H78V240H110V190H150V360Z" fill="#7ba5c0"/><path d="M75 0V360M0 130H150" stroke="#fff" stroke-width="8"/></g>`),
  snow: () => big('#8fb4d6') + `<circle cx="330" cy="60" r="46" fill="#fff7e2"/>` + rep(9, i => `<path d="M${-560 + i * 160} 690V${240 + 80 * rnd(i)}h110V690Z" fill="#5f86b0"/><rect x="${-534 + i * 160}" y="380" width="22" height="34" fill="#ffd877"/><rect x="${-496 + i * 160}" y="440" width="22" height="34" fill="#ffd877"/>`) + flo('#f5fafd') + rep(70, i => `<circle cx="${-600 + 1600 * rnd(i)}" cy="${700 * rnd(i + 90)}" r="${3 + 3 * rnd(i + 30)}" fill="#fff"/>`),
  garden: () => big('#ffd2c4') + `<circle cx="70" cy="190" r="80" fill="#fff0d9"/>` + rep(12, i => `<ellipse cx="${-600 + i * 130}" cy="640" rx="110" ry="${150 + 70 * rnd(i)}" fill="${i % 2 ? '#3f7a55' : '#569468'}"/>`) + rep(50, i => `<circle cx="${-600 + 1500 * rnd(i + 4)}" cy="${500 + 180 * rnd(i + 60)}" r="9" fill="${['#fff1f0', '#e23d6d', '#e6ef45'][i % 3]}"/>`) + flo('#7fae72') + `<path d="M40 700V260Q40 60 200 60Q360 60 360 260V700" fill="none" stroke="#fffaf5" stroke-width="16"/>` + rep(24, i => { const a = Math.PI * (1 + i / 23); return `<circle cx="${200 + 160 * Math.cos(a)}" cy="${240 + 178 * Math.sin(a)}" r="${13 + 8 * rnd(i)}" fill="${['#fff1f0', '#e23d6d', '#f59db4'][i % 3]}"/>`; }),
  city: () => big('#2a1140') + rep(12, i => `<rect x="${-640 + i * 120}" y="${120 + 200 * rnd(i)}" width="104" height="700" fill="${i % 2 ? '#45195c' : '#5b2270'}"/>` + rep(10, k => rnd(i * 9 + k) > .4 ? `<rect x="${-624 + i * 120 + (k % 2) * 44}" y="${370 + Math.floor(k / 2) * 54}" width="22" height="26" fill="#f7b7c6"/>` : '')) + flo('#1a0a28') + `<ellipse cx="200" cy="722" rx="220" ry="20" fill="#c2185b" opacity=".6"/>`,
  sea: () => big('#ffc56e') + `<circle cx="310" cy="250" r="74" fill="#fff0c2"/><rect x="-2000" y="380" width="4400" height="320" fill="#1f8fa3"/>` + rep(16, i => `<rect x="${-600 + 90 * i}" y="${410 + 240 * rnd(i)}" width="80" height="6" rx="3" fill="#bfe8e4"/>`) + flo('#f7dca6') + `<path d="M-120 700Q-90 420 -40 250" stroke="#7a4a2b" stroke-width="24" fill="none"/>` + [-150, -110, -60, -20, 30].map(r => `<path transform="translate(-40 250) rotate(${r})" d="M0 0Q90 -40 170 30Q90 -4 0 0Z" fill="#2f7d4f"/>`).join(''),
  rain: () => big('#6d8599') + rep(9, i => `<path d="M${-560 + i * 160} 690V${160 + 120 * rnd(i)}h130V690Z" fill="#546b80"/>`) + flo('#3d5063') + rep(60, i => { const x = -600 + 1600 * rnd(i), y = 700 * rnd(i + 40); return `<path d="M${x} ${y}l-9 30" stroke="#c9d8e4" stroke-width="3"/>`; }) + `<ellipse cx="200" cy="722" rx="170" ry="16" fill="#8fa6b8"/>`
};
const svg = (vb, inner, D = new Defs(), at = '') => `<svg viewBox="${vb}" ${at}><defs>${D.d}</defs>${inner}</svg>`;
