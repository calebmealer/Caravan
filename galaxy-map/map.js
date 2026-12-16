{
// ---------- setup ----------
const $ = id => document.getElementById(id);
const C = $('map'), X = C.getContext('2d');
const KEY = 'galaxy-map.v1';
const FR = window.FRAME;
const RIM = 54000;                       // galaxy radius in light-years
const SOL = { x: FR.solar.x, y: FR.solar.y }, SOL_R = FR.solar.r;
const SEGS = Object.entries(FR.segments).map(([k, pts]) => ({ name: 'Segmentum ' + k[0].toUpperCase() + k.slice(1), pts }));
const RIFT = FR.rift;
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const INK = '#ebe0c6', BRASS = '#c9a45c', HB_IVORY = '#e8e0cf', HB_GOLD = '#b69a59', HB_LABEL = '#e6c67e', CRIMSON = '#c8453a';

const KINDS = ['Throne world','Hive world','Forge world','Knight world','Fortress world','Death world','Feral world','Agri world','Shrine world','Civilised world','Xenos world','Daemon world','Dead world','Craftworld','Station','Fleet','Warp storm','Region','Other'];
const SIDES = { 'Imperium':'#e2bb62', 'Adeptus Mechanicus':'#e0583f', 'Chaos':'#d54fa6', 'Aeldari':'#5fd0c6', 'Drukhari':'#9a85e6', 'Orks':'#8fcf4e', 'Necrons':'#55e38c', "T'au":'#62a8f0', 'Tyranids':'#b06cff', 'Leagues of Votann':'#c27c45', 'Unaligned':'#bdb8ac', 'Contested':'#ee9440' };
const AREA = k => k === 'Region' || k === 'Warp storm';
const LAYERS = [['galaxy','Starfield'],['astro','Astronomican & the Nihilus dark'],['segs','Segmentums'],['rift','Great Rift & storms'],['shimmer','Warp shimmer'],['regions','Regions'],['canon','Canon worlds'],['unsure','Uncertain places (estimates)'],['homebrew','My homebrew'],['labels','Labels'],['threats','Hive fleet paths'],['grid','Distance rings']];

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = n => Math.round(n).toLocaleString('en-US').replace('-', '−');

// ---------- saved state ----------
let S;
function loadState() {
  let s = {};
  try { s = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
  S = Object.assign({ places: [], deleted: [], moved: {}, notes: {}, prom: {}, layers: {} }, s);
  if (S.promScale !== 10) { toTen(S.places, S.prom); S.promScale = 10; }
  for (const [k] of LAYERS) if (S.layers[k] === undefined) S.layers[k] = k !== 'grid' && !(k === 'shimmer' && (REDUCED || matchMedia('(pointer: coarse)').matches));
}
// prominence used to run 1-5; it now runs 1-10. Old saves and files are moved across: 1-5 -> 1,3,5,7,9.
function toTen(places, prom) {
  for (const p of places || []) if (p.tier) p.tier = Math.min(10, p.tier * 2 - 1);
  for (const k in prom || {}) prom[k] = Math.min(10, prom[k] * 2 - 1);
}
function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
loadState();

const BASE = Object.assign({ places: [], routes: [], moved: {}, notes: {}, prominence: {} }, window.HOMEBREW || {});
if (BASE.promScale !== 10) toTen(BASE.places, BASE.prominence);
const canonRank = p => [1, 1, 5, 9][p.tier || 2] || 9;   // canon tier 1-3 -> prominence 1, 5, 9
let ALL = [];
function rebuild() {
  const mine = new Map(S.places.map(p => [p.id, p]));
  const moved = Object.assign({}, BASE.moved, S.moved);
  const notes = Object.assign({}, BASE.notes, S.notes);
  const canon = (window.CANON || []).map(c => {
    const m = moved[c.id];
    return Object.assign({}, c, { canon: true, mine: notes[c.id] || '', x: m ? m.x : c.x, y: m ? m.y : c.y, wasMoved: !!m });
  });
  const hb = BASE.places.filter(p => !mine.has(p.id) && !S.deleted.includes(p.id)).concat(S.places)
    .map(p => Object.assign({ kind: 'Other', side: 'Unaligned', tier: 3, notes: '', tags: '' }, p, { canon: false }));
  ALL = canon.concat(hb);
  const prom = Object.assign({}, BASE.prominence, S.prom);
  for (const p of ALL) p.rk = Math.max(1, Math.min(10, Math.round(p.canon ? (prom[p.id] || canonRank(p)) : (p.tier || 3))));
  IDX = new Map(ALL.map(p => [p.id, p]));
  PARENTS = new Set(ALL.filter(p => p.in).map(p => p.in));
}
let IDX = new Map(), PARENTS = new Set();
rebuild();
const byId = id => IDX.get(id);
// Prominence 1-10: how soon a place shows as you zoom in (1 = always, 10 = only very close)
const PROM = ['', 'Always shown', 'Almost always', 'Very early', 'Early', 'Fairly early', 'Midway', 'Later', 'Late', 'Only up close', 'Only very close'];
const ZOOM_AT = [0, 0, 0.4, 0.8, 1.4, 2.2, 3.1, 4, 5, 6, 8];              // zoom (times the whole-galaxy view) where each level appears
const OPEN_AT = [0, 70, 70, 70, 90, 110, 140, 170, 205, 240, 280];        // inside a homebrew region: how big the region must be on screen (radius, px)
const DOT = [0, 5, 4.8, 4.5, 4.25, 4, 3.8, 3.6, 3.4, 3.2, 3];             // marker size by prominence
const closed = (p, need = OPEN_AT[1]) => !!p && PARENTS.has(p.id) && (p.r || 2000) * V.s < need;

function segOf(x, y) {
  if (Math.hypot(x - SOL.x, y - SOL.y) < SOL_R) return 'Segmentum Solar';
  for (const g of SEGS) if (inPoly(x, y, g.pts)) return g.name;
  return Math.hypot(x, y) > RIM * 0.8 ? 'Beyond the segmentums, near the rim' : 'Between the segmentums';
}
function inPoly(x, y, P) {
  let c = false;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
    const [xi, yi] = P[i], [xj, yj] = P[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c;
  }
  return c;
}
function riftY(x) { // y of the rift at x, or null outside it
  const R = RIFT;
  for (let i = 1; i < R.length; i++) {
    const [x0, y0] = R[i - 1], [x1, y1] = R[i];
    if (x >= x0 && x <= x1) return y0 + (y1 - y0) * (x - x0) / (x1 - x0);
  }
  return null;
}
function halfOf(x, y) {
  const ry = riftY(x);
  if (ry == null) return '';
  return y < ry ? 'Imperium Nihilus' : 'Imperium Sanctus';
}

// ---------- seeded random ----------
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function gauss(r) { return (r() + r() + r() - 1.5) / 1.5; }

// ---------- galaxy picture (drawn once) ----------
const GSPAN = 112000, GPX = 2048, gScale = GPX / GSPAN;
const gal = document.createElement('canvas'); gal.width = gal.height = GPX;
const STARS = [];
(function paintGalaxy() {
  const g = gal.getContext('2d'), r = rng(40000);
  const toG = v => (v + GSPAN / 2) * gScale;
  g.globalCompositeOperation = 'lighter';
  // halo
  let grd = g.createRadialGradient(toG(0), toG(0), 0, toG(0), toG(0), RIM * 1.05 * gScale);
  grd.addColorStop(0, 'rgba(120,110,160,.20)'); grd.addColorStop(.6, 'rgba(50,50,90,.10)'); grd.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = grd; g.fillRect(0, 0, GPX, GPX);
  // spiral arms: dust and stars
  const arms = 4, pitch = 0.24;
  for (let i = 0; i < 90000; i++) {
    const arm = i % arms;
    const t = Math.pow(r(), 0.75);
    const rad = 2500 + t * (RIM - 2500);
    const theta = arm * (Math.PI * 2 / arms) + Math.log(rad / 2500) / pitch + 0.6;
    const spread = (0.16 + 0.1 * (arm % 2)) * rad * (0.5 + 0.5 * t);
    const x = Math.cos(theta) * rad + gauss(r) * spread * 0.55;
    const y = Math.sin(theta) * rad + gauss(r) * spread * 0.55;
    const warm = 1 - t;
    const a = 0.05 + 0.10 * r();
    g.fillStyle = `rgba(${170 + 80 * warm | 0},${150 + 60 * warm | 0},${210 - 90 * warm | 0},${a})`;
    const s = 1 + r() * 2.4;
    g.fillRect(toG(x), toG(y), s, s);
    if (i % 22 === 0) STARS.push([x, y, 0.5 + r() * 1.3, warm]);
  }
  // scattered disc stars
  for (let i = 0; i < 25000; i++) {
    const a = r() * Math.PI * 2, d = Math.pow(r(), 0.6) * RIM * 1.02;
    g.fillStyle = `rgba(210,205,230,${0.04 + 0.08 * r()})`;
    g.fillRect(toG(Math.cos(a) * d), toG(Math.sin(a) * d), 1.2, 1.2);
  }
  // bright core
  grd = g.createRadialGradient(toG(0), toG(0), 0, toG(0), toG(0), 11000 * gScale);
  grd.addColorStop(0, 'rgba(255,244,214,.95)'); grd.addColorStop(.15, 'rgba(255,214,150,.55)');
  grd.addColorStop(.5, 'rgba(210,150,110,.18)'); grd.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = grd; g.fillRect(0, 0, GPX, GPX);
})();

// ---------- view ----------
let W = 0, H = 0, DPR = 1;
const V = { x: 0, y: 0, s: 0.01 };
let fitS = 0.01;
const minS = () => fitS * 0.5, maxS = () => 0.6;
function resize() {
  DPR = Math.min(window.devicePixelRatio || 1, 2);
  W = C.clientWidth; H = C.clientHeight;
  C.width = W * DPR; C.height = H * DPR;
  fitS = Math.min(W, H - 100) / (RIM * 2.15);
  draw();
}
const sx = x => W / 2 + (x - V.x) * V.s, sy = y => H / 2 + (y - V.y) * V.s;
const wx = px => V.x + (px - W / 2) / V.s, wy = py => V.y + (py - H / 2) / V.s;
function clampView() {
  V.s = Math.min(maxS(), Math.max(minS(), V.s));
  const lim = RIM * 1.3;
  V.x = Math.max(-lim, Math.min(lim, V.x)); V.y = Math.max(-lim, Math.min(lim, V.y));
}
function zoomAt(px, py, f) {
  const x = wx(px), y = wy(py);
  V.s *= f; clampView();
  V.x = x - (px - W / 2) / V.s; V.y = y - (py - H / 2) / V.s;
  clampView(); draw();
}
let anim = 0;
function flyTo(x, y, s) {
  cancelAnimationFrame(anim);
  s = Math.min(maxS(), Math.max(minS(), s));
  if (REDUCED) { V.x = x; V.y = y; V.s = s; draw(); return; }
  const a = { x: V.x, y: V.y, s: V.s }, t0 = performance.now(), D = 700;
  const step = now => {
    const t = Math.min(1, (now - t0) / D), e = t < .5 ? 2 * t * t : 1 - ((-2 * t + 2) ** 2) / 2;
    V.x = a.x + (x - a.x) * e; V.y = a.y + (y - a.y) * e;
    V.s = Math.exp(Math.log(a.s) + (Math.log(s) - Math.log(a.s)) * e);
    draw(); if (t < 1) anim = requestAnimationFrame(step);
  };
  anim = requestAnimationFrame(step);
}
function fitAll() { flyTo(0, 0, fitS); }

// ---------- drawing ----------
let queued = false;
function draw() { if (!queued) { queued = true; requestAnimationFrame(render); } }

const LOW = []; // big background labels, placed after place names if there is room
let sel = null, hover = null, mode = null; // mode: 'add' | {move:id}
let mouse = null;

function render() {
  queued = false;
  X.setTransform(DPR, 0, 0, DPR, 0, 0);
  X.fillStyle = '#050811'; X.fillRect(0, 0, W, H);
  const bg = X.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, Math.max(W, H) * 0.75);
  bg.addColorStop(0, 'rgba(24,36,66,.55)'); bg.addColorStop(1, 'rgba(0,0,0,0)');
  X.fillStyle = bg; X.fillRect(0, 0, W, H);
  LOW.length = 0;
  const L = S.layers, now = performance.now(), shimmer = L.shimmer && L.rift && !REDUCED;

  if (L.galaxy) {
    const gx = sx(-GSPAN / 2), gy = sy(-GSPAN / 2), gs = GSPAN * V.s;
    X.imageSmoothingEnabled = true;
    X.globalAlpha = Math.max(0.12, Math.min(1, 1 - (V.s / fitS - 4) / 14)) * (S.campaign ? 0.6 : 1);
    X.drawImage(gal, gx, gy, gs, gs);
    X.globalAlpha = 1;
    drawStars();
  }
  if (L.astro) drawAstro();
  drawChart();
  if (L.grid) drawGrid();
  if (L.segs) drawSegs();
  if (hiSeg) drawHiSeg();
  if (L.rift) drawRift(now, shimmer);
  drawAreas(L, now, shimmer);
  if (L.threats) { if (S.campaign) X.globalAlpha = 0.3; drawThreats(); X.globalAlpha = 1; }
  if (L.homebrew) drawRoutes(L);
  drawPoints(L);
  if (mode && mouse) drawGhost();
  drawCompass();
  updateScale();
  clearTimeout(shTimer);
  if (shimmer && !document.hidden) shTimer = setTimeout(draw, 70);
}
let shTimer = 0;

// the Astronomican's light from Terra, and the dark beyond the Rift
function drawAstro() {
  const cx = sx(SOL.x), cy = sy(SOL.y), R = 50000 * V.s;
  X.save(); X.globalCompositeOperation = 'lighter';
  const g = X.createRadialGradient(cx, cy, 0, cx, cy, R);
  g.addColorStop(0, 'rgba(255,228,165,.22)'); g.addColorStop(.12, 'rgba(255,214,140,.10)');
  g.addColorStop(.55, 'rgba(220,180,120,.04)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  X.fillStyle = g; X.fillRect(0, 0, W, H); X.restore();
  // Imperium Nihilus: north of the Rift, cut off from the light
  const R0 = RIFT[0], R1 = RIFT[RIFT.length - 1], F = RIM * 2;
  X.beginPath(); X.moveTo(sx(-F), sy(R0[1]));
  for (const [x, y] of RIFT) X.lineTo(sx(x), sy(y));
  X.lineTo(sx(F), sy(R1[1])); X.lineTo(sx(F), sy(-F)); X.lineTo(sx(-F), sy(-F)); X.closePath();
  X.fillStyle = 'rgba(3,6,18,.45)'; X.fill();
  if (S.layers.labels && V.s / fitS < 3) LOW.push(['The Astronomican', cx, cy + 34, 'italic 13px Alegreya, serif', 'rgba(255,224,160,.55)']);
}

// chart graticule: rings and bearings around the galactic core
function drawChart() {
  const cx = sx(0), cy = sy(0), z = V.s / fitS;
  X.save(); X.strokeStyle = 'rgba(201,164,92,.09)'; X.lineWidth = 1;
  for (let d = 10000; d <= 60000; d += 10000) { X.beginPath(); X.arc(cx, cy, d * V.s, 0, Math.PI * 2); X.stroke(); }
  X.beginPath();
  for (let a = 0; a < 360; a += 30) { const r = a * Math.PI / 180; X.moveTo(cx + Math.sin(r) * 10000 * V.s, cy - Math.cos(r) * 10000 * V.s); X.lineTo(cx + Math.sin(r) * 60000 * V.s, cy - Math.cos(r) * 60000 * V.s); }
  X.stroke();
  // bearing ticks on the outer ring
  X.strokeStyle = 'rgba(201,164,92,.35)'; X.beginPath();
  for (let a = 0; a < 360; a += 5) {
    const r = a * Math.PI / 180, o = 60000 * V.s, i = o - (a % 30 ? 5 : 11);
    X.moveTo(cx + Math.sin(r) * i, cy - Math.cos(r) * i); X.lineTo(cx + Math.sin(r) * o, cy - Math.cos(r) * o);
  }
  X.stroke();
  if (z < 2.5) {
    X.fillStyle = 'rgba(201,164,92,.6)'; X.font = '11px Alegreya, serif'; X.textAlign = 'center';
    for (let a = 0; a < 360; a += 30) { const r = a * Math.PI / 180, o = 60000 * V.s + 12; X.fillText(a + '°', cx + Math.sin(r) * o, cy - Math.cos(r) * o + 4); }
  }
  X.restore();
}

// compass rose, in screen space
function drawCompass() {
  if (W < 720 || H < 640) return;
  const x = 64, y = H - 118, r = 26;
  X.save(); X.translate(x, y);
  X.strokeStyle = 'rgba(201,164,92,.55)'; X.lineWidth = 1;
  X.beginPath(); X.arc(0, 0, r + 6, 0, Math.PI * 2); X.stroke();
  X.beginPath(); X.arc(0, 0, r + 9, 0, Math.PI * 2); X.stroke();
  for (let i = 0; i < 8; i++) {
    const a = i * Math.PI / 4, l = i % 2 ? r * 0.55 : r, w = i % 2 ? 3 : 5;
    X.beginPath(); X.moveTo(Math.sin(a) * l, -Math.cos(a) * l);
    X.lineTo(Math.sin(a + Math.PI / 2) * w, -Math.cos(a + Math.PI / 2) * w); X.lineTo(0, 0); X.closePath();
    X.fillStyle = i === 0 ? '#e6c67e' : 'rgba(201,164,92,.75)'; X.fill();
    X.beginPath(); X.moveTo(Math.sin(a) * l, -Math.cos(a) * l);
    X.lineTo(Math.sin(a - Math.PI / 2) * w, -Math.cos(a - Math.PI / 2) * w); X.lineTo(0, 0); X.closePath();
    X.fillStyle = 'rgba(60,48,28,.95)'; X.fill();
  }
  X.fillStyle = '#e6c67e'; X.font = '600 11px Cinzel, serif'; X.textAlign = 'center';
  X.fillText('N', 0, -r - 14);
  X.font = 'italic 11px Alegreya, serif'; X.fillStyle = 'rgba(201,164,92,.8)'; X.fillText('galactic north', 0, r + 24);
  X.restore();
}

function drawStars() {
  const k = Math.min(1, V.s / (fitS * 3));
  if (k < 0.15) return;
  X.globalAlpha = k;
  for (const [x, y, m, w] of STARS) {
    const px = sx(x), py = sy(y);
    if (px < -2 || py < -2 || px > W + 2 || py > H + 2) continue;
    X.fillStyle = w > .6 ? '#ffe7c4' : '#dfe4ff';
    const z = m * Math.min(2.2, 0.7 + V.s / fitS * 0.06);
    X.fillRect(px - z / 2, py - z / 2, z, z);
  }
  // fine detail when close: stars generated per tile so they stay put
  if (V.s > fitS * 8) {
    const T = 2000, x0 = Math.floor(wx(0) / T), x1 = Math.floor(wx(W) / T), y0 = Math.floor(wy(0) / T), y1 = Math.floor(wy(H) / T);
    if ((x1 - x0 + 1) * (y1 - y0 + 1) < 500) {
      X.globalAlpha = Math.min(1, (V.s / fitS - 8) / 8);
      for (let tx = x0; tx <= x1; tx++) for (let ty = y0; ty <= y1; ty++) {
        const cx = tx * T + T / 2, cy = ty * T + T / 2, d = Math.hypot(cx, cy);
        if (d > RIM * 1.05) continue;
        const r = rng(tx * 7919 + ty * 104729), n = Math.round(14 * (1.2 - d / RIM));
        for (let i = 0; i < n; i++) {
          const px = sx(tx * T + r() * T), py = sy(ty * T + r() * T), z = 0.6 + r() * 1.4;
          X.fillStyle = r() > .7 ? '#ffd9a8' : '#e8ecff';
          X.fillRect(px, py, z, z);
        }
      }
    }
  }
  X.globalAlpha = 1;
}

function drawGrid() {
  X.strokeStyle = 'rgba(216,173,85,.16)'; X.lineWidth = 1; X.setLineDash([3, 6]);
  X.fillStyle = 'rgba(216,173,85,.55)'; X.font = '12px "Alegreya Sans", sans-serif'; X.textAlign = 'left';
  for (let d = 10000; d <= 50000; d += 10000) {
    X.beginPath(); X.arc(sx(SOL.x), sy(SOL.y), d * V.s, 0, Math.PI * 2); X.stroke();
    X.fillText(fmt(d) + ' ly from Terra', sx(SOL.x) + 4, sy(SOL.y - d) - 4);
  }
  X.setLineDash([]);
}

// the segmentum an unplaced world belongs to, lit while its record is open
let hiSeg = null;
function segShape(name) {
  X.beginPath();
  if (name === 'Segmentum Solar') { X.arc(sx(SOL.x), sy(SOL.y), SOL_R * V.s, 0, Math.PI * 2); return true; }
  const g = SEGS.find(g => g.name === name); if (!g) return false;
  g.pts.forEach(([x, y], i) => i ? X.lineTo(sx(x), sy(y)) : X.moveTo(sx(x), sy(y))); X.closePath(); return true;
}
function segCentre(name) {
  if (name === 'Segmentum Solar') return [SOL.x, SOL.y];
  const g = SEGS.find(g => g.name === name); if (!g) return null;
  return [g.pts.reduce((a, p) => a + p[0], 0) / g.pts.length, g.pts.reduce((a, p) => a + p[1], 0) / g.pts.length];
}
function drawHiSeg() {
  if (!segShape(hiSeg)) return;
  X.save(); X.fillStyle = 'rgba(230,198,126,.10)'; X.fill();
  X.strokeStyle = 'rgba(240,210,140,.95)'; X.lineWidth = 2.5; X.setLineDash([]); X.shadowColor = '#e6c67e'; X.shadowBlur = 12; X.stroke(); X.restore();
}
function drawSegs() {
  X.strokeStyle = 'rgba(201,164,92,.42)'; X.lineWidth = 1.2; X.setLineDash([8, 6]);
  X.beginPath(); X.arc(sx(SOL.x), sy(SOL.y), SOL_R * V.s, 0, Math.PI * 2); X.stroke();
  for (const g of SEGS) {
    X.beginPath(); g.pts.forEach(([x, y], i) => i ? X.lineTo(sx(x), sy(y)) : X.moveTo(sx(x), sy(y))); X.closePath();
    X.fillStyle = SEGFILL[g.name] || 'transparent'; X.fill(); X.stroke();
  }
  X.setLineDash([]);
  if (!S.layers.labels) return;
  const big = Math.max(13, Math.min(30, V.s / fitS * 15));
  const lab = [['Segmentum Obscurus', -28000, -27000], ['Segmentum Ultima', 18000, 14500], ['Segmentum Tempestus', -22000, 28500], ['Segmentum Pacificus', -46000, -1500], ['Segmentum Solar', SOL.x, SOL.y + SOL_R * 0.6]];
  for (const [t, x, y] of lab) LOW.push([t, sx(x), sy(y), `700 ${big}px Cinzel, serif`, 'rgba(201,164,92,.6)']);
  LOW.push(['Galactic core', sx(0), sy(2600), `italic ${big * 0.62}px Alegreya, serif`, 'rgba(255,240,210,.55)']);
}
const SEGFILL = { 'Segmentum Obscurus': 'rgba(200,60,60,.06)', 'Segmentum Pacificus': 'rgba(60,170,90,.06)', 'Segmentum Tempestus': 'rgba(70,90,220,.07)', 'Segmentum Ultima': 'rgba(200,200,210,.035)' };

// the Great Rift and other storms, from a greyscale picture tinted once
let warpImg = null;
(function loadWarp() {
  const im = new Image();
  im.onload = () => {
    const c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
    const g = c.getContext('2d'); g.drawImage(im, 0, 0);
    try {
      const d = g.getImageData(0, 0, c.width, c.height), a = d.data;
      for (let i = 0; i < a.length; i += 4) { const v = a[i]; a[i] = 190; a[i + 1] = 40; a[i + 2] = 130; a[i + 3] = v * 0.62; }
      g.putImageData(d, 0, 0);
    } catch (e) {}
    warpImg = c; draw();
  };
  im.src = FR.warp.src;
})();

function drawRift(t, shimmer) {
  const R = RIFT, w = FR.warp;
  if (warpImg) {
    X.save(); X.globalCompositeOperation = 'lighter'; X.imageSmoothingEnabled = true;
    const base = Math.max(0.25, Math.min(0.8, 1 - (V.s / fitS - 1.5) / 6));
    X.globalAlpha = base * (shimmer ? 0.86 + 0.14 * Math.sin(t / 1300) : 1);
    X.drawImage(warpImg, sx(w.x0), sy(w.y0), w.w * V.s, w.h * V.s);
    if (shimmer) {
      const dx = Math.sin(t / 2300) * 350, dy = Math.cos(t / 2900) * 260;
      X.globalAlpha = base * (0.22 + 0.12 * Math.sin(t / 1700 + 1));
      X.drawImage(warpImg, sx(w.x0 + dx), sy(w.y0 + dy), w.w * V.s, w.h * V.s);
    }
    X.restore();
  }
  if (S.layers.labels) {
    const big = Math.max(12, Math.min(24, V.s / fitS * 12));
    X.font = `italic 700 ${big}px Cinzel, serif`; X.textAlign = 'center'; X.fillStyle = 'rgba(255,170,220,.9)';
    X.save(); const [ax, ay] = R[11], [bx, by] = R[13];
    X.translate(sx((ax + bx) / 2), sy((ay + by) / 2)); X.rotate(Math.atan2(by - ay, bx - ax));
    X.fillText('The Great Rift', 0, -big * 0.9); X.restore();
    const f = `italic ${Math.max(13, big * 0.7)}px Alegreya, serif`;
    LOW.push(['Imperium Nihilus', sx(9000), sy(-20000), f, 'rgba(255,200,230,.6)'], ['Imperium Sanctus', sx(-6000), sy(20000), f, 'rgba(255,200,230,.6)']);
  }
}

function visible(p, L) {
  if (p.canon ? !L.canon : !L.homebrew) return false;
  if (p.uncertain && !L.unsure) return false;
  if (p.in && p !== sel && closed(byId(p.in), OPEN_AT[p.rk])) return false;
  if (AREA(p.kind)) return p.kind === 'Warp storm' ? L.rift : L.regions;
  return true;
}

function drawAreas(L, t, shimmer) {
  for (const p of ALL) {
    if (!AREA(p.kind) || !visible(p, L)) continue;
    X.globalAlpha = S.campaign && p.canon ? 0.3 : 1;
    const x = sx(p.x), y = sy(p.y), r = (p.r || 2000) * V.s;
    if (x + r < 0 || y + r < 0 || x - r > W || y - r > H) continue;
    if (p.kind === 'Warp storm') {
      X.save(); X.globalCompositeOperation = 'lighter';
      const g = X.createRadialGradient(x, y, r * .1, x, y, r);
      g.addColorStop(0, 'rgba(255,120,200,.55)'); g.addColorStop(.45, 'rgba(190,40,140,.30)'); g.addColorStop(1, 'rgba(90,10,80,0)');
      X.fillStyle = g; X.beginPath(); X.arc(x, y, r, 0, Math.PI * 2); X.fill();
      X.strokeStyle = 'rgba(255,150,220,.35)'; X.lineWidth = 1.5;
      const spin = shimmer ? t / 5000 : 0;
      for (let k = 0; k < 3; k++) { const a0 = k * 1.7 + spin * (k % 2 ? -1 : 1); X.beginPath(); X.arc(x, y, r * (.35 + k * .2), a0, a0 + Math.PI * 1.2); X.stroke(); }
      X.restore();
    } else if (closed(p)) { // zoomed out: one beacon mark for the whole region
      const z = 5.5;
      X.fillStyle = HB_IVORY; X.strokeStyle = '#04050a'; X.lineWidth = 1.2; X.beginPath();
      for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 - Math.PI / 2, rr = i % 2 ? z * .35 : z * 1.6; X.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); }
      X.closePath(); X.fill(); X.stroke();
      X.strokeStyle = HB_GOLD; X.lineWidth = 1.5; X.beginPath(); X.arc(x, y, z + 5, 0, Math.PI * 2); X.stroke();
      if (p === sel) { X.strokeStyle = '#fff'; X.setLineDash([4, 3]); X.beginPath(); X.arc(x, y, z + 12, 0, Math.PI * 2); X.stroke(); X.setLineDash([]); }
    } else if (!p.wide && (p === sel || p === hover || shownAt(p.rk))) {
      const c = p.canon ? (SIDES[p.side] || '#bbb') : HB_GOLD, on = p === sel || p === hover;
      X.strokeStyle = c + (p === sel ? 'ee' : on ? '99' : '3c');
      X.lineWidth = p === sel ? 2 : 1; X.setLineDash(p.canon ? [5, 6] : [2, 4]);
      X.beginPath(); X.arc(x, y, r, 0, Math.PI * 2);
      if (on) { X.fillStyle = c + '12'; X.fill(); }
      X.stroke(); X.setLineDash([]);
    }
  }
  X.globalAlpha = 1;
}

// hive fleets: living tendrils in bio-violet, with thorny ribs, a scything talon at the head and spore clusters at the root
const HIVE = '#b06cff', HIVE_GLOW = 'rgba(150,70,255,', HIVE_FONT = '15px Metamorphous, "Alegreya Sans", serif';
function smooth(pts, step = 6) { // Catmull-Rom through the points, sampled every few pixels
  const out = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    const n = Math.max(2, Math.ceil(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step));
    for (let j = 0; j < n; j++) {
      const t = j / n, t2 = t * t, t3 = t2 * t, f = (a, b, c, d) => 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      out.push([f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
}
function drawThreats() {
  const named = new Set();
  for (const t of window.THREATS || []) {
    const P = smooth(t.path.map(([x, y]) => [sx(x), sy(y)]));
    const len = [0]; for (let i = 1; i < P.length; i++) len.push(len[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
    const L = len[len.length - 1]; if (L < 8) continue;
    X.save(); X.lineCap = 'round'; X.lineJoin = 'round';
    // glow
    X.strokeStyle = HIVE_GLOW + '.13)'; X.lineWidth = 14; X.beginPath(); P.forEach(([x, y], i) => i ? X.lineTo(x, y) : X.moveTo(x, y)); X.stroke();
    // tapering body: thick at the root, thin towards the head
    X.strokeStyle = HIVE;
    for (let i = 1; i < P.length; i++) { X.lineWidth = 5.5 - 3.5 * (len[i] / L); X.beginPath(); X.moveTo(P[i - 1][0], P[i - 1][1]); X.lineTo(P[i][0], P[i][1]); X.stroke(); }
    // thorny ribs, swept back, alternating sides
    X.lineWidth = 1.6; X.strokeStyle = 'rgba(205,160,255,.9)';
    let next = 22, side = 1;
    for (let i = 1; i < P.length - 1 && len[i] < L - 26; i++) {
      if (len[i] < next) continue; next += 22; side = -side;
      const dx = P[i + 1][0] - P[i - 1][0], dy = P[i + 1][1] - P[i - 1][1], d = Math.hypot(dx, dy) || 1, ux = dx / d, uy = dy / d, w = 6 - 3 * (len[i] / L);
      X.beginPath(); X.moveTo(P[i][0], P[i][1]);
      X.quadraticCurveTo(P[i][0] - uy * side * w, P[i][1] + ux * side * w, P[i][0] - uy * side * (w + 3) - ux * 6, P[i][1] + ux * side * (w + 3) - uy * 6);
      X.stroke();
    }
    // scything talon at the head
    const [hx, hy] = P[P.length - 1], [bx, by] = P[Math.max(0, P.length - 4)], a = Math.atan2(hy - by, hx - bx);
    X.save(); X.translate(hx, hy); X.rotate(a); X.fillStyle = HIVE; X.strokeStyle = '#04050a'; X.lineWidth = 1.2;
    X.beginPath(); X.moveTo(6, 0);
    X.quadraticCurveTo(-4, -4, -14, -11); X.quadraticCurveTo(-9, -4, -10, 0); X.quadraticCurveTo(-9, 4, -14, 11); X.quadraticCurveTo(-4, 4, 6, 0);
    X.closePath(); X.fill(); X.stroke(); X.restore();
    // spore cluster at the root
    const [ox, oy] = P[0]; X.fillStyle = HIVE;
    for (const [dx, dy, r] of [[0, 0, 4], [-6, -4, 2.4], [5, -6, 2], [-3, 6, 2.2], [7, 3, 1.6]]) { X.beginPath(); X.arc(ox + dx, oy + dy, r, 0, Math.PI * 2); X.fill(); }
    if (S.layers.labels && !named.has(t.name) && named.add(t.name)) LOW.unshift([t.name.toUpperCase(), ox, oy - 14, HIVE_FONT, '#d9b8ff', 2]);
    X.restore();
  }
}

function drawRoutes(L) {
  X.save(); X.strokeStyle = 'rgba(201,164,92,.7)'; X.lineWidth = 1.5; X.setLineDash([5, 5]);
  for (const [a, b, name] of BASE.routes || []) {
    const p = byId(a), q = byId(b); if (!p || !q || !visible(p, L) || !visible(q, L)) continue;
    const x1 = sx(p.x), y1 = sy(p.y), x2 = sx(q.x), y2 = sy(q.y);
    if (Math.hypot(x2 - x1, y2 - y1) < 24) continue;
    X.beginPath(); X.moveTo(x1, y1); X.lineTo(x2, y2); X.stroke();
    if (L.labels && name && Math.hypot(x2 - x1, y2 - y1) > 140) LOW.push([name, (x1 + x2) / 2, (y1 + y2) / 2 - 6, 'italic 13px Alegreya, serif', 'rgba(230,198,126,.85)']);
  }
  X.restore();
}

function glyph(p, x, y, z, g = X) {
  const c = SIDES[p.side] || '#bbb', k = p.kind, T = Math.PI * 2;
  const shape = () => {
    g.beginPath();
    if (k === 'Forge world') { for (let i = 0; i < 16; i++) { const a = i * T / 16, rr = i % 2 ? z * 0.95 : z * 1.3; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); }
    else if (k === 'Station') g.rect(x - z * .9, y - z * .9, z * 1.8, z * 1.8);
    else if (k === 'Other') { g.rect(x - z * .75, y - z * .75, z * 1.5, z * 1.5); }
    else if (k === 'Fortress world') { g.moveTo(x, y - z * 1.3); g.lineTo(x + z * 1.2, y + z * .9); g.lineTo(x - z * 1.2, y + z * .9); g.closePath(); }
    else if (k === 'Knight world') { g.moveTo(x - z * 1.1, y - z); g.lineTo(x + z * 1.1, y - z); g.lineTo(x + z * 1.1, y + z * .1); g.quadraticCurveTo(x + z, y + z, x, y + z * 1.4); g.quadraticCurveTo(x - z, y + z, x - z * 1.1, y + z * .1); g.closePath(); }
    else if (k === 'Shrine world') { const a = z * .45, b = z * 1.3; g.moveTo(x - a, y - b); g.lineTo(x + a, y - b); g.lineTo(x + a, y - a); g.lineTo(x + b, y - a); g.lineTo(x + b, y + a); g.lineTo(x + a, y + a); g.lineTo(x + a, y + b); g.lineTo(x - a, y + b); g.lineTo(x - a, y + a); g.lineTo(x - b, y + a); g.lineTo(x - b, y - a); g.lineTo(x - a, y - a); g.closePath(); }
    else if (k === 'Death world') { for (let i = 0; i < 12; i++) { const a = i * T / 12, rr = i % 2 ? z * .7 : z * 1.4; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); }
    else if (k === 'Daemon world') { for (let i = 0; i < 16; i++) { const a = i * T / 16, rr = i % 2 ? z * .5 : z * 1.45; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); }
    else if (k === 'Xenos world') { g.moveTo(x, y - z * 1.3); g.lineTo(x + z * 1.1, y); g.lineTo(x, y + z * 1.3); g.lineTo(x - z * 1.1, y); g.closePath(); }
    else if (k === 'Craftworld') { g.moveTo(x, y - z * 1.6); g.lineTo(x + z * .7, y); g.lineTo(x, y + z * 1.6); g.lineTo(x - z * .7, y); g.closePath(); }
    else if (k === 'Fleet') { g.moveTo(x + z * 1.4, y); g.lineTo(x - z, y - z); g.lineTo(x - z * .4, y); g.lineTo(x - z, y + z); g.closePath(); }
    else g.arc(x, y, k === 'Civilised world' ? z * .85 : z, 0, T);
  };
  g.lineWidth = 1.5; g.strokeStyle = '#04050a';
  shape();
  const hollow = p.status || k === 'Dead world' || k === 'Feral world';
  if (hollow) { g.fillStyle = '#04050a'; g.fill(); g.strokeStyle = c; g.lineWidth = k === 'Feral world' ? 2 : 1.5; g.stroke(); }
  else {
    g.fillStyle = p.side === 'Contested' ? BRASS : c; g.fill();
    if (p.side === 'Contested') { g.save(); g.beginPath(); g.rect(x, y - z * 2, z * 2, z * 4); g.clip(); shape(); g.fillStyle = CRIMSON; g.fill(); g.restore(); shape(); }
    g.stroke();
  }
  if (p.status || k === 'Dead world') { g.strokeStyle = c; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x - z * .7, y - z * .7); g.lineTo(x + z * .7, y + z * .7); g.moveTo(x + z * .7, y - z * .7); g.lineTo(x - z * .7, y + z * .7); g.stroke(); }
  if (k === 'Hive world') { g.fillStyle = '#04050a'; g.beginPath(); g.arc(x, y, z * .38, 0, T); g.fill(); }
  if (k === 'Forge world') { g.fillStyle = '#04050a'; g.beginPath(); g.arc(x, y, z * .4, 0, T); g.fill(); }
  if (k === 'Agri world') { g.strokeStyle = '#04050a'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x - z * .8, y - z * .25); g.lineTo(x + z * .8, y - z * .25); g.moveTo(x - z * .8, y + z * .3); g.lineTo(x + z * .8, y + z * .3); g.stroke(); }
  if (k === 'Throne world') {
    g.strokeStyle = c; g.lineWidth = 1.2; g.beginPath(); g.arc(x, y, z + 4, 0, T); g.stroke();
    g.beginPath(); for (let i = 0; i < 4; i++) { const a = i * T / 4; g.moveTo(x + Math.cos(a) * (z + 6), y + Math.sin(a) * (z + 6)); g.lineTo(x + Math.cos(a) * (z + 11), y + Math.sin(a) * (z + 11)); } g.stroke();
  } else if (p.canon && p.rk === 1 && g === X) { // cog ring for the great worlds
    g.strokeStyle = 'rgba(201,164,92,.85)'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, z + 4, 0, T); g.stroke();
    g.beginPath(); for (let i = 0; i < 12; i++) { const a = i * T / 12; g.moveTo(x + Math.cos(a) * (z + 4), y + Math.sin(a) * (z + 4)); g.lineTo(x + Math.cos(a) * (z + 6.5), y + Math.sin(a) * (z + 6.5)); } g.stroke();
  }
  if (!p.canon) { // homebrew: Castellan ivory and antique gold
    g.strokeStyle = HB_IVORY; g.lineWidth = 1; g.beginPath(); g.arc(x, y, z + 3, 0, T); g.stroke();
    g.strokeStyle = HB_GOLD; g.lineWidth = 1.6; g.beginPath(); g.arc(x, y, z + 5, 0, T); g.stroke();
  }
}

function shownAt(r) { return r <= 1 || V.s / fitS > ZOOM_AT[Math.min(10, r)]; }
const labelAt = p => shownAt(p.kind === 'Warp storm' ? p.rk - 4 : p.rk);

function drawPoints(L) {
  const labels = [], dots = [];
  const order = ALL.slice().sort((a, b) => (b === sel) - (a === sel) || a.rk - b.rk);
  for (const p of order) {
    if (!visible(p, L)) continue;
    const x = sx(p.x), y = sy(p.y);
    if (AREA(p.kind)) {
      if (L.labels && labelAt(p) && !(S.campaign && p.canon && p !== sel)) labels.push([p, x, y, true]);
      continue;
    }
    if (x < -20 || y < -20 || x > W + 20 || y > H + 20) continue;
    const show = labelAt(p) || p === sel || p === hover;
    if (!show && !shownAt(p.rk - 4)) continue;
    if (p !== sel && dots.some(([a, b]) => Math.abs(a - x) < 7 && Math.abs(b - y) < 7)) continue; // too close to a bigger marker at this zoom
    dots.push([x, y]);
    const z = DOT[p.rk] * (show ? 1 : .7), dim = S.campaign && p.canon;
    X.globalAlpha = (dim ? 0.3 : 1) * (p.uncertain ? 0.6 : 1);
    glyph(p, x, y, z);
    X.globalAlpha = 1;
    if (p.uncertain) { X.strokeStyle = 'rgba(201,164,92,.75)'; X.lineWidth = 1; X.setLineDash([1.5, 2.5]); X.beginPath(); X.arc(x, y, z + 4, 0, Math.PI * 2); X.stroke(); X.setLineDash([]); }
    if (p === sel) { X.strokeStyle = '#fff'; X.lineWidth = 1.5; X.setLineDash([4, 3]); X.beginPath(); X.arc(x, y, z + 9, 0, Math.PI * 2); X.stroke(); X.setLineDash([]); }
    if (L.labels && show && !(dim && p.rk !== 1 && p !== sel)) labels.push([p, x, y, false, z]);
  }
  const pri = l => (l[0] === sel ? -3 : 0) + (l[0].rk === 1 && !l[3] ? -1 : 0) + l[0].rk / 4 + (l[3] ? (l[0].kind === 'Warp storm' ? -.6 : .6) : 0);
  labels.sort((a, b) => pri(a) - pri(b));
  const boxes = [];
  for (const [p, x, y, area, z] of labels) {
    const t1 = p.rk === 1;
    let lx, ly = y + (area && closed(p) ? 30 : 5);
    if (area) {
      X.font = `italic ${p.kind === 'Warp storm' ? 700 : 500} ${t1 ? 17 : 15}px Cinzel, serif`; X.textAlign = 'center';
      X.fillStyle = p.kind === 'Warp storm' ? '#ffc0e4' : !p.canon ? HB_LABEL : p.side === 'Imperium' ? '#cdbb92' : (SIDES[p.side] || '#ddd');
      lx = x;
    } else {
      X.font = `${t1 || !p.canon ? 700 : 500} ${t1 ? 16 : 15}px ${t1 ? 'Cinzel, serif' : 'Alegreya, serif'}`;
      if (p.uncertain) X.font = `italic 500 15px Alegreya, serif`;
      X.textAlign = 'left'; X.fillStyle = !p.canon ? HB_LABEL : p.uncertain ? '#b9b09b' : INK;
      lx = x + z + (p.canon ? (t1 ? 10 : 6) : 9);
    }
    const w = X.measureText(p.name).width, major = t1 && !area;
    const hits = b => boxes.some(o => (!major || o[4]) && b[0] < o[0] + o[2] && o[0] < b[0] + b[2] && b[1] < o[1] + o[3] && o[1] < b[1] + b[3]);
    let b = [(area ? lx - w / 2 : lx) - 4, ly - 15, w + 8, 20, major];
    if (hits(b)) {
      if (area) continue;
      lx = x - (lx - x); b = [lx - w - 4, ly - 15, w + 8, 20, major]; // try the left side
      if (hits(b)) continue;
      X.textAlign = 'right';
    }
    boxes.push(b); outline(p.name, lx, ly);
  }
  X.textAlign = 'center';
  for (const [t, x, y, font, col, sp] of LOW) {
    X.font = font; X.letterSpacing = (sp || 0) + 'px'; const w = X.measureText(t).width, b = [x - w / 2, y - 16, w, 20];
    if (boxes.some(o => b[0] < o[0] + o[2] && o[0] < b[0] + b[2] && b[1] < o[1] + o[3] && o[1] < b[1] + b[3])) { X.letterSpacing = '0px'; continue; }
    boxes.push(b); X.fillStyle = col;
    if (sp) outline(t, x, y); else X.fillText(t, x, y);
    X.letterSpacing = '0px';
  }
}
function outline(t, x, y) { const f = X.fillStyle; X.lineWidth = 4; X.strokeStyle = 'rgba(4,5,10,.85)'; X.lineJoin = 'round'; X.strokeText(t, x, y); X.fillStyle = f; X.fillText(t, x, y); }

function drawGhost() {
  X.strokeStyle = HB_LABEL; X.lineWidth = 1.5; X.setLineDash([3, 3]);
  X.beginPath(); X.arc(mouse[0], mouse[1], 9, 0, Math.PI * 2); X.stroke(); X.setLineDash([]);
}

function updateScale() {
  const target = 120 / V.s; const p = 10 ** Math.floor(Math.log10(target));
  const n = [1, 2, 5, 10].map(m => m * p).filter(v => v <= target).pop() || p;
  $('scaleBar').style.width = (n * V.s) + 'px';
  $('scaleTxt').textContent = fmt(n) + ' light-years';
}

// ---------- hit testing ----------
function hit(px, py) {
  const L = S.layers; let best = null, bd = 14;
  for (const p of ALL) {
    if (!visible(p, L) || AREA(p.kind)) continue;
    const d = Math.hypot(sx(p.x) - px, sy(p.y) - py);
    if (d < bd) { bd = d; best = p; }
  }
  if (best) return best;
  const x = wx(px), y = wy(py); let small = Infinity;
  for (const p of ALL) {
    if (!visible(p, L) || !AREA(p.kind)) continue;
    const r = p.r || 2000;
    if (Math.hypot(p.x - x, p.y - y) < r && r < small) { small = r; best = p; }
  }
  return best;
}

// ---------- pointer: pan, pinch, click ----------
const ptrs = new Map(); let downAt = null, moved = false, pinch = null;
C.addEventListener('pointerdown', e => {
  C.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, [e.offsetX, e.offsetY]);
  cancelAnimationFrame(anim);
  if (ptrs.size === 1) { downAt = [e.offsetX, e.offsetY]; moved = false; }
  if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), m: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] }; moved = true; }
});
C.addEventListener('pointermove', e => {
  mouse = [e.offsetX, e.offsetY];
  const x = wx(e.offsetX), y = wy(e.offsetY);
  $('coord').textContent = `x ${fmt(x)}, y ${fmt(y)} ly · ${segOf(x, y)}${halfOf(x, y) ? ' · ' + halfOf(x, y) : ''}`;
  const prev = ptrs.get(e.pointerId);
  if (!prev) {
    const h = mode ? null : hit(e.offsetX, e.offsetY);
    if (h !== hover) { hover = h; C.classList.toggle('over', !!h); draw(); }
    if (mode) draw();
    return;
  }
  ptrs.set(e.pointerId, [e.offsetX, e.offsetY]);
  if (ptrs.size === 2 && pinch) {
    const [a, b] = [...ptrs.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    V.x -= (m[0] - pinch.m[0]) / V.s; V.y -= (m[1] - pinch.m[1]) / V.s;
    zoomAt(m[0], m[1], d / pinch.d); pinch = { d, m };
  } else if (ptrs.size === 1) {
    if (!moved && Math.hypot(e.offsetX - downAt[0], e.offsetY - downAt[1]) > 5) { moved = true; C.classList.add('drag'); }
    if (moved) { V.x -= (e.offsetX - prev[0]) / V.s; V.y -= (e.offsetY - prev[1]) / V.s; clampView(); draw(); }
  }
});
function up(e) {
  const was = ptrs.has(e.pointerId); ptrs.delete(e.pointerId);
  if (ptrs.size < 2) pinch = null;
  if (ptrs.size === 0) C.classList.remove('drag');
  if (was && e.type === 'pointerup' && ptrs.size === 0 && !moved) clickAt(e.offsetX, e.offsetY);
}
C.addEventListener('pointerup', up); C.addEventListener('pointercancel', up);
C.addEventListener('pointerleave', () => { mouse = null; if (mode) draw(); });
C.addEventListener('wheel', e => { e.preventDefault(); zoomAt(e.offsetX, e.offsetY, Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0018))); }, { passive: false });
C.addEventListener('dblclick', e => zoomAt(e.offsetX, e.offsetY, 2));

function clickAt(px, py) {
  const x = Math.round(wx(px) / 10) * 10, y = Math.round(wy(py) / 10) * 10;
  if (mode === 'add') {
    const p = { id: 'hb-' + Date.now().toString(36), name: 'New place', x, y, kind: 'Civilised world', side: 'Imperium', tier: 3, tags: '', notes: '' };
    S.places.push(p); save(); rebuild(); setMode(null);
    select(byId(p.id)); openEditor(byId(p.id)); return;
  }
  if (mode && mode.move) {
    const p = byId(mode.move);
    if (p.canon) S.moved[p.id] = { x, y };
    else Object.assign(ownCopy(p), { x, y });
    save(); rebuild(); setMode(null); select(byId(p.id)); return;
  }
  select(hit(px, py));
}

// keyboard: arrows pan, +/- zoom
addEventListener('keydown', e => {
  if (e.target.closest('input,textarea,select')) return;
  const step = 80 / V.s;
  const k = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] }[e.key];
  if (k) { V.x += k[0]; V.y += k[1]; clampView(); draw(); e.preventDefault(); }
  else if (e.key === '+' || e.key === '=') zoomAt(W / 2, H / 2, 1.4);
  else if (e.key === '-' || e.key === '_') zoomAt(W / 2, H / 2, 1 / 1.4);
  else if (e.key === 'Escape') { if (mode) setMode(null); else select(null); }
});
$('zin').onclick = () => zoomAt(W / 2, H / 2, 1.6);
$('zout').onclick = () => zoomAt(W / 2, H / 2, 1 / 1.6);
$('zfit').onclick = fitAll;

// ---------- modes ----------
function setMode(m) {
  mode = m;
  C.classList.toggle('place', !!m);
  const h = $('hint');
  if (!m) { h.hidden = true; draw(); return; }
  h.hidden = false;
  h.innerHTML = `<span>${m === 'add' ? 'Click the map where the new place goes' : 'Click the new position for ' + esc(byId(m.move).name)}</span><button id="cancelMode">Cancel</button>`;
  $('cancelMode').onclick = () => setMode(null);
  draw();
}
$('addBtn').onclick = () => { select(null); setMode('add'); };

// a homebrew place that came from homebrew.js gets copied into the browser before editing
function ownCopy(p) {
  let mine = S.places.find(q => q.id === p.id);
  if (!mine) { mine = {}; for (const k of ['id','name','x','y','kind','side','tier','r','tags','notes','tithe','img','in']) if (p[k] !== undefined) mine[k] = p[k]; S.places.push(mine); }
  return mine;
}

// ---------- side panel ----------
const panel = $('panel');
function zoomFor(p) { // close enough to see it, and to open the region it sits in
  let z = Math.max(V.s, p.r ? Math.min(W, H) / (p.r * 3.2) : fitS * 9);
  const par = p.in && byId(p.in);
  if (par && par.r) z = Math.max(z, (OPEN_AT[p.rk] + 20) / par.r);
  return z;
}
function select(p) {
  if (p && p.unplaced) { sel = null; hiSeg = p.segmentum; draw(); showUnplaced(p); return; }
  hiSeg = null;
  sel = p || null; draw();
  if (!sel) { panel.hidden = true; return; }
  showPlace(sel);
}
function srcName(u) {
  try {
    const url = new URL(u), h = url.hostname, m = url.pathname.match(/\/wiki\/([^?#]+)/);
    const page = m ? ' · ' + decodeURIComponent(m[1]).replace(/_/g, ' ') : '';
    return h.includes('lexicanum') ? 'Lexicanum' + page : h.includes('fandom') ? 'Fandom wiki' + page : h.includes('warhammer') ? 'Warhammer Community' : h.replace(/^www\./, '');
  } catch (e) { return 'source'; }
}
function icon(p) { // small marker picture for the record and legend
  const c = document.createElement('canvas'), d = 2; c.width = c.height = 22 * d;
  const g = c.getContext('2d'); g.scale(d, d); glyph(Object.assign({}, p, { rk: 2 }), 11, 11, 5, g);
  return c.toDataURL();
}
// ---------- unplaced worlds: canon places the lore doesn't locate closely enough to draw ----------
const SEG_ORDER = ['Segmentum Solar', 'Segmentum Obscurus', 'Segmentum Pacificus', 'Segmentum Tempestus', 'Segmentum Ultima', 'Unknown'];
const UNPL = (window.UNPLACED || []).map(u => Object.assign({ kind: 'Other', side: 'Unaligned', segmentum: 'Unknown' }, u, {
  unplaced: true, canon: true, id: 'u-' + u.name.toLowerCase().replace(/[^a-z0-9]+/g, '-') }))
  .filter(u => !SEG_ORDER.includes(u.segmentum) ? (u.segmentum = 'Unknown') : true)
  .sort((a, b) => SEG_ORDER.indexOf(a.segmentum) - SEG_ORDER.indexOf(b.segmentum) || a.name.localeCompare(b.name));
function showUnplaced(u) {
  const rows = [
    ['Classification', `<img class="ico" alt="" src="${icon(u)}">${esc(u.kind)}`],
    ['Allegiance', esc(u.side)],
    ['Location', u.segmentum === 'Unknown' ? '<i>Not recorded</i>' : esc(u.segmentum) + ' <i>(no closer)</i>'],
    u.status ? ['Status', `<b>${esc(u.status)}</b>`] : null,
    ['Why it isn\'t drawn', esc(u.why || 'The lore gives no closer location.')],
  ].filter(Boolean);
  panel.innerHTML = `
    <button class="close" id="pClose" aria-label="Close">×</button>
    <div class="rec">Administratum record · position unrecorded</div>
    <h2>${esc(u.name)}</h2>
    <dl class="ledger">${rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>
    <p class="note">${esc(u.note)}</p>
    ${u.src && u.src.length ? `<p class="small">Sources: ${[].concat(u.src).map(x => `<a href="${esc(x)}" target="_blank" rel="noopener">${esc(srcName(x))}</a>`).join(', ')}</p>` : ''}
    <p class="small">Unplaced worlds are canon, but the published lore doesn't say where in the galaxy they lie closely enough to draw them. ${u.segmentum === 'Unknown' ? '' : 'Its segmentum is lit on the map.'}</p>
    <div class="row">${segCentre(u.segmentum) ? '<button id="pSeg">Show the segmentum</button>' : ''}</div>`;
  panel.hidden = false; panel.scrollTop = 0;
  $('pClose').onclick = () => select(null);
  if ($('pSeg')) $('pSeg').onclick = () => flySeg(u.segmentum);
  markUnplaced(u.id);
}
function flySeg(name) { const c = segCentre(name); if (c) flyTo(c[0], c[1], fitS * (name === 'Segmentum Solar' ? 3 : 1.7)); }
function markUnplaced(id) { for (const b of document.querySelectorAll('#upList button')) b.setAttribute('aria-pressed', b.dataset.id === id); }
function buildUnplaced() {
  const box = $('unplaced'); if (!box) return;
  if (!UNPL.length) { box.hidden = true; return; }
  $('upCount').textContent = UNPL.length;
  const f = ($('upFind').value || '').trim().toLowerCase();
  const list = UNPL.filter(u => !f || [u.name, u.kind, u.side, u.segmentum].join(' ').toLowerCase().includes(f));
  let html = '', seg = '';
  for (const u of list) {
    if (u.segmentum !== seg) { seg = u.segmentum; html += `<h4>${seg === 'Unknown' ? 'No segmentum recorded' : esc(seg)}</h4>`; }
    html += `<button data-id="${u.id}" aria-pressed="false"><img alt="" src="${icon(u)}"><span>${esc(u.name)}</span></button>`;
  }
  $('upList').innerHTML = html || '<p class="small">Nothing matches.</p>';
}
function showPlace(p) {
  const where = [segOf(p.x, p.y), halfOf(p.x, p.y)].filter(Boolean).join(' · ');
  const dist = Math.hypot(p.x - SOL.x, p.y - SOL.y);
  const tags = String(p.tags || '').split(',').map(t => t.trim()).filter(Boolean);
  const imgs = [].concat(p.img || []).filter(i => i && i.src && /^(https?:|data\/)/.test(i.src));
  const rows = [
    ['Classification', `<img class="ico" alt="" src="${icon(p)}">${esc(p.kind)}`],
    ['Allegiance', esc(p.side)],
    ['Location', esc(where)],
    p.sector ? ['Sector', esc(p.sector)] : null,
    ['From Terra', p.id === 'terra' ? 'Seat of the Imperium' : fmt(dist) + ' light-years' + (p.wasMoved ? ' <i>(your position)</i>' : '')],
    p.r ? ['Extent', 'about ' + fmt(p.r * 2) + ' ly across'] : null,
    p.status ? ['Status', `<b>${esc(p.status)}</b>`] : null,
    p.uncertain ? ['Certainty', '<span><i>Estimate</i>: the name or the spot may be wrong</span>'] : null,
    AREA(p.kind) ? null : ['Tithe grade', p.tithe ? esc(p.tithe) : '<i class="dim">Unrecorded</i>'],
  ].filter(Boolean);
  panel.innerHTML = `
    <button class="close" id="pClose" aria-label="Close">×</button>
    <div class="rec">${p.canon ? 'Administratum record' : 'From your archive · homebrew'}</div>
    <h2>${esc(p.name)}</h2>
    <dl class="ledger">${rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>
    <div class="prom"><span>Prominence</span><div role="group" aria-label="Prominence: how soon it shows as you zoom in">${PROM.slice(1).map((t, i) => `<button data-r="${i + 1}" title="${t}" aria-pressed="${p.rk === i + 1}">${i + 1}</button>`).join('')}</div><small>${PROM[p.rk]}${p.canon && (S.prom[p.id] || BASE.prominence[p.id]) ? ' · your setting' : ''}</small></div>
    ${imgs.map(i => `<figure><a href="${esc(i.src)}" target="_blank" rel="noopener"><img src="${esc(i.src)}" alt="${esc(i.caption || p.name)}" loading="lazy"></a>${i.caption ? `<figcaption>${esc(i.caption)}</figcaption>` : ''}</figure>`).join('')}
    ${p.canon ? `<p class="note">${esc(p.note)}</p>${p.where ? `<p class="small">Placement: ${esc(p.where)}</p>` : ''}${p.src ? `<p class="small">Sources: ${[].concat(p.src).map(u => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(srcName(u))}</a>`).join(', ')}</p>` : ''}` : (p.notes ? `<p class="note">${esc(p.notes)}</p>` : '<p class="note small">No notes yet. Press Edit to write some.</p>')}
    ${tags.length ? '<div>' + tags.map(t => `<span class="tag">${esc(t)}</span>`).join('') + '</div>' : ''}
    ${p.canon ? `<h3>Your notes</h3><textarea id="myNote" rows="6" placeholder="What this world is in your campaign">${esc(p.mine)}</textarea><div class="small" id="noteSaved">Saved as you type.</div>` : ''}
    <div class="row">
      ${p.canon ? '' : '<button id="pEdit" class="gold">Edit</button>'}
      <button id="pMove">Move</button>
      <button id="pZoom">Zoom here</button>
      ${p.canon && p.wasMoved ? '<button id="pReset">Back to canon position</button>' : ''}
      ${p.canon ? '' : '<button id="pDel">Delete</button>'}
    </div>`;
  panel.hidden = false; panel.scrollTop = 0;
  $('pClose').onclick = () => select(null);
  $('pMove').onclick = () => setMode({ move: p.id });
  panel.querySelector('.prom').onclick = e => {
    const r = +(e.target.closest('button[data-r]') || {}).dataset?.r; if (!r) return;
    if (p.canon) { if (r === canonRank(p) && !BASE.prominence[p.id]) delete S.prom[p.id]; else S.prom[p.id] = r; }
    else ownCopy(p).tier = r;
    save(); rebuild(); sel = byId(p.id); showPlace(sel); draw();
  };
  $('pZoom').onclick = () => flyTo(p.x, p.y, zoomFor(p));
  if (p.canon) {
    $('myNote').oninput = e => { S.notes[p.id] = e.target.value; if (!e.target.value) delete S.notes[p.id]; save(); p.mine = e.target.value; };
    if ($('pReset')) $('pReset').onclick = () => { S.moved[p.id] = null; save(); rebuild(); select(byId(p.id)); };
  } else {
    $('pEdit').onclick = () => openEditor(p);
    $('pDel').onclick = () => confirmDelete(p);
  }
}
function confirmDelete(p) {
  const row = $('pDel').parentNode;
  row.innerHTML = `<span style="align-self:center">Delete ${esc(p.name)}?</span><button id="yDel" class="gold">Delete</button><button id="nDel">Keep</button>`;
  $('nDel').onclick = () => showPlace(p);
  $('yDel').onclick = () => {
    S.places = S.places.filter(q => q.id !== p.id);
    if (BASE.places.some(q => q.id === p.id)) S.deleted.push(p.id);
    save(); rebuild(); select(null);
  };
}
function openEditor(p) {
  const opt = (list, v) => list.map(o => `<option${o === v ? ' selected' : ''}>${esc(o)}</option>`).join('');
  panel.innerHTML = `
    <button class="close" id="pClose" aria-label="Close">×</button>
    <div class="hb">Homebrew</div><h2>Edit place</h2>
    <form id="ed">
      <label>Name<input name="name" value="${esc(p.name)}" required></label>
      <div class="two">
        <label>Kind<select name="kind">${opt(KINDS, p.kind)}</select></label>
        <label>Held by<select name="side">${opt(Object.keys(SIDES), p.side)}</select></label>
      </div>
      <div class="two">
        <label>Prominence<select name="tier">${PROM.slice(1).map((t, i) => `<option value="${i + 1}"${p.rk === i + 1 ? ' selected' : ''}>${i + 1} · ${t}</option>`).join('')}</select></label>
        <label id="rWrap">Size across (ly)<input name="r" type="number" min="100" step="100" value="${(p.r || 1000) * 2}"></label>
      </div>
      <div class="two">
        <label>x (ly)<input name="x" type="number" step="10" value="${p.x}"></label>
        <label>y (ly)<input name="y" type="number" step="10" value="${p.y}"></label>
      </div>
      <label>Part of (shown inside it only when zoomed in)<select name="in"><option value="">Nothing</option>${ALL.filter(r => !r.canon && r.kind === 'Region' && r.id !== p.id).map(r => `<option value="${esc(r.id)}"${p.in === r.id ? ' selected' : ''}>${esc(r.name)}</option>`).join('')}</select></label>
      <label>Tithe grade<input name="tithe" value="${esc(p.tithe || '')}" placeholder="e.g. Exactis Extremis, Solutio Tertius"></label>
      <label>Tags, separated by commas<input name="tags" value="${esc(p.tags)}" placeholder="campaign, sector, faction"></label>
      <label>Notes<textarea name="notes" rows="9" placeholder="History, people, threats, hooks…">${esc(p.notes)}</textarea></label>
      <label>Pictures, one per line: link | caption<textarea name="img" rows="3" placeholder="https://… | Coat of arms">${esc([].concat(p.img || []).map(i => i.src + (i.caption ? ' | ' + i.caption : '')).join('\n'))}</textarea></label>
      <div class="row"><button class="gold" type="submit">Save</button><button type="button" id="edCancel">Cancel</button></div>
    </form>`;
  panel.hidden = false; panel.scrollTop = 0;
  const f = $('ed');
  const sync = () => { $('rWrap').style.visibility = AREA(f.kind.value) ? 'visible' : 'hidden'; };
  f.kind.onchange = sync; sync();
  $('pClose').onclick = $('edCancel').onclick = () => select(byId(p.id));
  f.name.focus(); f.name.select();
  f.onsubmit = e => {
    e.preventDefault();
    const m = ownCopy(p);
    Object.assign(m, { name: f.name.value.trim() || 'Unnamed', kind: f.kind.value, side: f.side.value, tier: +f.tier.value,
      x: +f.x.value || 0, y: +f.y.value || 0, tags: f.tags.value.trim(), notes: f.notes.value, tithe: f.tithe.value.trim(), in: f.in.value,
      img: f.img.value.split('\n').map(l => l.trim()).filter(Boolean).map(l => { const [src, ...c] = l.split('|'); return { src: src.trim(), caption: c.join('|').trim() }; }) });
    if (!m.tithe) delete m.tithe; if (!m.in) delete m.in; if (!m.img.length) delete m.img;
    if (AREA(m.kind)) m.r = Math.max(50, (+f.r.value || 2000) / 2); else delete m.r;
    save(); rebuild(); select(byId(p.id));
  };
}

// ---------- search ----------
const q = $('q'), hits = $('hits'); let hitList = [], hitOn = 0;
function runSearch() {
  const t = q.value.trim().toLowerCase();
  if (!t) { hits.hidden = true; return; }
  hitList = ALL.concat(UNPL).filter(p => [p.name, p.tags, p.kind, p.side, p.sector, p.status].join(' ').toLowerCase().includes(t))
    .concat(ALL.filter(p => !p.name.toLowerCase().includes(t) && String(p.notes || p.mine || '').toLowerCase().includes(t)))
    .filter((p, i, a) => a.indexOf(p) === i).slice(0, 10);
  hitOn = 0;
  hits.innerHTML = hitList.length ? hitList.map((p, i) => `<li data-i="${i}"${i ? '' : ' class="on"'}>${esc(p.name)}<small>${esc(p.kind)}${p.unplaced ? ' · unplaced' : p.canon ? '' : ' · homebrew'}</small></li>`).join('') : '<li class="small">Nothing by that name</li>';
  hits.hidden = false;
}
function go(p) {
  if (!p) return;
  q.value = ''; hits.hidden = true; q.blur();
  select(p);
  if (p.unplaced) flySeg(p.segmentum); else flyTo(p.x, p.y, zoomFor(p));
}
q.oninput = runSearch;
q.onkeydown = e => {
  if (e.key === 'Enter') go(hitList[hitOn]);
  else if (e.key === 'Escape') { q.value = ''; hits.hidden = true; }
  else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
    e.preventDefault(); hitOn = (hitOn + (e.key === 'ArrowDown' ? 1 : -1) + hitList.length) % hitList.length;
    [...hits.children].forEach((li, i) => li.classList.toggle('on', i === hitOn));
  }
};
hits.onclick = e => { const li = e.target.closest('li[data-i]'); if (li) go(hitList[+li.dataset.i]); };
q.onblur = () => setTimeout(() => hits.hidden = true, 150);

buildUnplaced();
if ($('upFind')) $('upFind').oninput = buildUnplaced;
if ($('upList')) $('upList').onclick = e => { const b = e.target.closest('button[data-id]'); if (b) { const u = UNPL.find(u => u.id === b.dataset.id); select(u); flySeg(u.segmentum); } };

// ---------- layers ----------
$('layerList').innerHTML = LAYERS.map(([k, t]) => `<label><input type="checkbox" data-k="${k}"${S.layers[k] ? ' checked' : ''}>${t}</label>`).join('');
$('layerList').onchange = e => { S.layers[e.target.dataset.k] = e.target.checked; save(); draw(); };
if (innerWidth < 720) $('layers').open = false;
{
  const kinds = KINDS.filter(k => !AREA(k));
  const row = (img, t) => `<li><img alt="" src="${img}">${t}</li>`;
  const line = (css, t) => `<li><i class="ln" style="${css}"></i>${t}</li>`;
  $('legendList').innerHTML = '<ul>' + kinds.map(k => row(icon({ kind: k, side: 'Imperium', canon: true }), k)).join('') + '</ul>'
    + '<h4>Who holds it</h4><ul>' + Object.keys(SIDES).map(sd => row(icon({ kind: 'Hive world', side: sd, canon: true }), sd)).join('') + '</ul>'
    + '<h4>Marks</h4><ul>' + row(icon({ kind: 'Civilised world', side: 'Imperium', canon: true, status: 'Lost' }), 'Destroyed or lost')
    + row(icon({ kind: 'Civilised world', side: 'Imperium', canon: false }), 'Your homebrew')
    + `<li><i class="unsure"></i>Uncertain (estimate)</li>`
    + line('border-top:2px dashed #c9a45c', 'Your routes') + line('border-top:3px solid #b06cff', 'Hive fleet path') + '</ul>';
}
const campBtn = $('campBtn');
const syncCamp = () => { campBtn.setAttribute('aria-pressed', S.campaign ? 'true' : 'false'); campBtn.classList.toggle('on', !!S.campaign); };
campBtn.onclick = () => { S.campaign = !S.campaign; save(); syncCamp(); draw(); };
syncCamp();

// ---------- save & share ----------
const dlg = $('dataDlg'), txt = $('dataTxt'), msg = $('dataMsg');
function exportText() {
  rebuild();
  const moved = Object.assign({}, BASE.moved, S.moved), notes = Object.assign({}, BASE.notes, S.notes);
  for (const k in moved) if (!moved[k]) delete moved[k];
  const places = ALL.filter(p => !p.canon).map(p => { const o = {}; for (const k of ['id','name','x','y','kind','side','tier','r','tags','notes','tithe','img','in']) if (p[k] !== undefined && p[k] !== '' && !(Array.isArray(p[k]) && !p[k].length)) o[k] = p[k]; return o; });
  const prominence = Object.assign({}, BASE.prominence, S.prom);
  return 'window.HOMEBREW = ' + JSON.stringify(Object.assign({ places }, BASE.routes && BASE.routes.length ? { routes: BASE.routes } : {}, { moved, notes }, Object.keys(prominence).length ? { prominence } : {}, { promScale: 10 }), null, 2) + ';\n';
}
$('dataBtn').onclick = () => { txt.value = exportText(); msg.textContent = ''; dlg.hidden = false; txt.focus(); txt.select(); };
$('closeData').onclick = () => dlg.hidden = true;
dlg.onclick = e => { if (e.target === dlg) dlg.hidden = true; };
$('copyBtn').onclick = async () => {
  try { await navigator.clipboard.writeText(txt.value); msg.textContent = 'Copied.'; }
  catch (e) { txt.focus(); txt.select(); msg.textContent = 'Select all and copy by hand.'; }
};
function loadText(t) {
  try {
    const j = JSON.parse(t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1));
    if (!Array.isArray(j.places)) throw 0;
    if (j.promScale !== 10) toTen(j.places, j.prominence);
    S.places = j.places; S.moved = j.moved || {}; S.notes = j.notes || {}; S.prom = j.prominence || {};
    S.deleted = BASE.places.map(p => p.id).filter(id => !j.places.some(p => p.id === id));
    save(); rebuild(); select(null);
    msg.textContent = `Loaded ${j.places.length} place${j.places.length === 1 ? '' : 's'}.`;
  } catch (e) { msg.textContent = "That text isn't a homebrew file."; }
}
$('loadBtn').onclick = () => loadText(txt.value);
$('fileIn').onchange = async e => { const f = e.target.files[0]; if (f) { txt.value = await f.text(); loadText(txt.value); } e.target.value = ''; };
$('wipeBtn').onclick = () => {
  if ($('wipeBtn').dataset.sure) { try { localStorage.removeItem(KEY); } catch (e) {} loadState(); rebuild(); select(null); txt.value = exportText(); msg.textContent = 'Browser copy cleared.'; delete $('wipeBtn').dataset.sure; $('wipeBtn').textContent = 'clear browser copy'; }
  else { $('wipeBtn').dataset.sure = 1; $('wipeBtn').textContent = 'press again to clear everything you added here'; }
};

// ---------- go ----------
new ResizeObserver(resize).observe(C);
resize(); V.s = fitS; draw();
if (document.fonts) document.fonts.ready.then(draw);
}
