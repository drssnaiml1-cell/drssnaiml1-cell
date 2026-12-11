// Dr S Satyanarayana · 3D portfolio. One Three.js world the page scrolls through:
//   0 hero      the AlgoProfessor core with nine projects in orbit
//   1 about     close to the core
//   2 scholars  a constellation of 56 scholars (8 Ph.D., 38 international and 10 national postdocs)
//   3 projects  the orbits up close: hover and click a planet
//   4 build     seven domains around a gold ring
//   5 research  a helix of 75 papers, 11 patents and 11 books
// Projects are read from the cards in the page (#grid .proj), so the HTML is the single source of truth.
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

// ───────── page behaviour that does not need WebGL ─────────
const drawer = $("#drawer");
const CAT = { lang: ["AI systems", "#c9a227"], learn: ["Learning", "#3b82c4"], policy: ["Education policy", "#3f9e65"], quant: ["Quant finance", "#d98a26"] };
let selected = null;
function openProject(card) {
  $("#d-tag").textContent = card.querySelector(".tag").textContent;
  $("#d-title").textContent = card.querySelector("h3").textContent;
  $("#d-text").textContent = card.querySelector("p").textContent;
  const links = $("#d-links"); links.innerHTML = "";
  card.querySelectorAll(".links a").forEach((a, i) => {
    const b = document.createElement("a"); b.href = a.href; b.textContent = a.textContent;
    b.className = "btn " + (i === 0 ? "gold" : "line"); links.appendChild(b);
  });
  drawer.style.setProperty("--c", CAT[card.dataset.cat][1]);
  drawer.hidden = false; selected = card;
}
function closeProject() { drawer.hidden = true; selected = null; }
$("#d-close").addEventListener("click", closeProject);
addEventListener("keydown", e => { if (e.key === "Escape") closeProject(); });
$$("#grid .proj").forEach(card => {
  card.tabIndex = 0;
  card.addEventListener("click", e => { if (!e.target.closest("a")) openProject(card); });
  card.addEventListener("keydown", e => { if (e.key === "Enter" && e.target === card) openProject(card); });
});
for (const el of $$("[data-count]")) {                         // counters in the hero count up once
  const end = +el.dataset.count;
  if (reduce) continue;
  const t0 = performance.now();
  (function tick(now) { const u = Math.min(1, (now - t0) / 1400), e = 1 - Math.pow(1 - u, 3); el.textContent = Math.round(end * e); if (u < 1) requestAnimationFrame(tick); })(t0);
}

// ───────── WebGL ─────────
const canvas = $("#webgl"), labelLayer = $("#labels");
const small = innerWidth < 768 || (navigator.hardwareConcurrency || 8) <= 4;
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: !small, alpha: true, powerPreference: "high-performance" });
  if (!renderer.getContext()) throw new Error("no WebGL");
} catch (e) {
  document.documentElement.classList.add("no-webgl");
  throw e;
}
document.documentElement.classList.add("webgl");
renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 2));
renderer.setSize(innerWidth, innerHeight, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;

const DEEP = 0x08152b, GOLD = 0xc9a227, GOLD2 = 0xe2c25a, ICE = 0x8ec3ff, PAPER = 0xf4f1e8, GREEN = 0x7fd49b, AMBER = 0xf0a040;
const CATCOL = { lang: GOLD2, learn: ICE, policy: GREEN, quant: AMBER };
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(DEEP, 0.02);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(renderer), 0.04).texture;
const camera = new THREE.PerspectiveCamera(42, innerWidth / innerHeight, 0.1, 220);
scene.add(new THREE.AmbientLight(0x9fb4d8, 0.35));
const key = new THREE.DirectionalLight(0xffe2a0, 2.0); key.position.set(4, 6, 8); scene.add(key);
const rim = new THREE.PointLight(0x4f7cff, 45, 50); rim.position.set(-8, -3, -5); scene.add(rim);

const glowTex = (() => {
  const c = document.createElement("canvas"); c.width = c.height = 64;
  const g = c.getContext("2d"), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(.25, "rgba(255,255,255,.5)"); r.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
})();
const glow = (color, size) => {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.scale.setScalar(size); return s;
};
const matGold = new THREE.MeshPhysicalMaterial({ color: GOLD, metalness: 1, roughness: .22, clearcoat: .6 });
const matNavy = new THREE.MeshPhysicalMaterial({ color: 0x1c3a6e, metalness: .55, roughness: .3, clearcoat: 1 });

// labels: real DOM text pinned to a 3D point (fixed Vector3, or an Object3D's world position)
const labels = [];
function label(title, sub, anchor, steps, cls = "", offY = 0) {
  const el = document.createElement("div");
  el.className = "lbl " + cls;
  el.innerHTML = `<b></b>${sub ? "<span></span>" : ""}`;
  el.querySelector("b").textContent = title;
  if (sub) el.querySelector("span").textContent = sub;
  labelLayer.appendChild(el);
  const L = { el, anchor, steps: new Set(steps), offY };
  labels.push(L); return L;
}

// star dust
{
  const N = small ? 900 : 2200, pos = new Float32Array(N * 3), col = new Float32Array(N * 3);
  const a = new THREE.Color(PAPER), b = new THREE.Color(GOLD2);
  for (let i = 0; i < N; i++) {
    const r = 25 + Math.random() * 50, th = Math.random() * 6.283, ph = Math.acos(2 * Math.random() - 1);
    pos.set([r * Math.sin(ph) * Math.cos(th), r * Math.cos(ph) * .6, r * Math.sin(ph) * Math.sin(th)], i * 3);
    (Math.random() < .2 ? b : a).toArray(col, i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const dust = new THREE.Points(g, new THREE.PointsMaterial({ size: .1, vertexColors: true, map: glowTex, transparent: true, opacity: .7, depthWrite: false, blending: THREE.AdditiveBlending }));
  dust.name = "dust"; scene.add(dust);
}

// ───────── station: the AlgoProfessor core and the project orbits ─────────
const sys = new THREE.Group(); scene.add(sys);
const core = new THREE.Group(); sys.add(core);
const coreSolid = new THREE.Mesh(new THREE.IcosahedronGeometry(1.05, 1), matNavy); core.add(coreSolid);
core.add(new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(1.12, 1)), new THREE.LineBasicMaterial({ color: GOLD2, transparent: true, opacity: .85 })));
const coreHeart = new THREE.Mesh(new THREE.OctahedronGeometry(.42), matGold); core.add(coreHeart);
core.add(glow(GOLD2, 5));
const coreRing = new THREE.Mesh(new THREE.TorusGeometry(1.7, .035, 12, 140), matGold); coreRing.rotation.x = 1.25; core.add(coreRing);
label("AlgoProfessor", "AlgoLang · ASTRA · agentic AI", new THREE.Vector3(0, 1.9, 0), [1], "gold");

const ORBITS = [{ r: 3.2, tilt: [.35, 0, .1] }, { r: 4.7, tilt: [-.25, 0, -.18] }, { r: 6.2, tilt: [.18, 0, .3] }];
const orbitGroups = ORBITS.map(o => {
  const g = new THREE.Group(); g.rotation.set(...o.tilt); sys.add(g);
  g.add(new THREE.Mesh(new THREE.TorusGeometry(o.r, .012, 6, 200), new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: .32 })).rotateX(Math.PI / 2));
  return g;
});
const planets = [];
$$("#grid .proj").forEach((card, i) => {
  const oi = i === 0 ? 0 : 1 + (i % 2), og = orbitGroups[oi];
  const big = i === 0, col = CATCOL[card.dataset.cat];
  const mat = new THREE.MeshPhysicalMaterial({ color: col, metalness: .35, roughness: .3, clearcoat: 1, emissive: col, emissiveIntensity: .12 });
  const m = new THREE.Mesh(new THREE.SphereGeometry(big ? .5 : .32, 32, 18), mat);
  m.add(glow(col, big ? 2.6 : 1.7));
  if (big) { const ring = new THREE.Mesh(new THREE.TorusGeometry(.78, .03, 8, 80), matGold); ring.rotation.x = 1.2; m.add(ring); }
  const sel = new THREE.Mesh(new THREE.TorusGeometry(big ? .78 : .55, .025, 8, 60), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0 }));
  m.add(sel);
  og.add(m);
  const p = { card, mesh: m, sel, orbit: ORBITS[oi], angle: i * 2.39 + oi, speed: (big ? .12 : .06 + (i % 3) * .02) * (oi === 2 ? -1 : 1) };
  m.userData.p = p;
  p.label = label(card.dataset.short, CAT[card.dataset.cat][0], m, [3], card.dataset.cat === "lang" ? "gold" : "", big ? .85 : .65);
  planets.push(p);
});

// ───────── station: 56 scholars ─────────
const schG = new THREE.Group(); schG.position.set(-30, 1, -8); scene.add(schG);
const mentor = new THREE.Mesh(new THREE.IcosahedronGeometry(.6, 0), matGold); mentor.add(glow(GOLD2, 3.4)); schG.add(mentor);
const CLUSTERS = [
  { n: 8, c: new THREE.Vector3(0, 3.1, .4), r: 1.0, col: GOLD2, t: "08 Ph.D. scholars", s: "research scholars" },
  { n: 38, c: new THREE.Vector3(3.6, -1.4, -.6), r: 1.9, col: ICE, t: "38 international postdocs", s: "NYUST & NKUST, Taiwan" },
  { n: 10, c: new THREE.Vector3(-3.4, -1.6, .5), r: 1.1, col: GREEN, t: "10 national postdocs", s: "India" },
];
const scholarPts = [];
{
  const linePts = [], dotsGeo = new THREE.SphereGeometry(.11, 10, 8);
  for (const C of CLUSTERS) {
    const inst = new THREE.InstancedMesh(dotsGeo, new THREE.MeshBasicMaterial({ color: C.col }), C.n);
    const d = new THREE.Object3D();
    for (let i = 0; i < C.n; i++) {
      const u = (i + .5) / C.n, ph = Math.acos(1 - 2 * u), th = i * 2.399;
      const p = new THREE.Vector3(Math.sin(ph) * Math.cos(th), Math.cos(ph), Math.sin(ph) * Math.sin(th)).multiplyScalar(C.r).add(C.c);
      d.position.copy(p); d.updateMatrix(); inst.setMatrixAt(i, d.matrix); scholarPts.push(p);
      linePts.push(new THREE.Vector3(), p);
    }
    schG.add(inst);
    const halo = glow(C.col, C.r * 4.2); halo.position.copy(C.c); halo.material.opacity = .35; schG.add(halo);
    label(C.t, C.s, C.c.clone().add(new THREE.Vector3(0, C.r + .55, 0)).add(schG.position), [2], C.col === GOLD2 ? "gold" : "");
  }
  schG.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(linePts), new THREE.LineBasicMaterial({ color: GOLD, transparent: true, opacity: .18 })));
}
const pulses = Array.from({ length: small ? 8 : 16 }, (_, i) => {
  const m = new THREE.Mesh(new THREE.SphereGeometry(.06, 8, 6), new THREE.MeshBasicMaterial({ color: GOLD2 }));
  m.add(glow(GOLD2, .6)); schG.add(m);
  return { m, target: scholarPts[(i * 7) % scholarPts.length], off: i / 16 };
});

// ───────── station: what I build ─────────
const buildG = new THREE.Group(); buildG.position.set(30, 0, -8); scene.add(buildG);
const DOMAINS = ["Agentic AI", "Programming languages", "Trustworthy AI", "LLM & SLM systems", "Graph ML & deep learning", "Quantum AI", "Quant finance"];
const crystals = DOMAINS.map((d, i) => {
  const a = i / DOMAINS.length * Math.PI * 2, p = new THREE.Vector3(Math.cos(a) * 3.4, Math.sin(a) * 3.4, 0);
  const m = new THREE.Mesh(new THREE.OctahedronGeometry(.48), i % 2 ? matNavy : matGold);
  m.position.copy(p); m.add(glow(i % 2 ? ICE : GOLD2, 1.9)); buildG.add(m);
  label(d, "", p.clone().add(new THREE.Vector3(0, .85, 0)), [4], i % 2 ? "" : "gold");
  return m;
});
const buildRing = new THREE.Mesh(new THREE.TorusGeometry(3.4, .03, 8, 160), new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: .45 })); buildG.add(buildRing);
const buildCore = new THREE.Mesh(new THREE.TorusKnotGeometry(.9, .26, 160, 24), matGold); buildCore.add(glow(GOLD2, 3)); buildG.add(buildCore);

// ───────── station: research helix ─────────
const resG = new THREE.Group(); resG.position.set(0, -1, 30); scene.add(resG);
const NP = 75, NPAT = 11, NB = 11, NT = NP + NPAT + NB;
const plates = new THREE.InstancedMesh(new THREE.BoxGeometry(.62, .07, .42), new THREE.MeshStandardMaterial({ metalness: .5, roughness: .35 }), NT);
const order = Array(NT).fill("paper");                         // patents and books spread through the years
for (let j = 0; j < NPAT; j++) order[Math.floor((j + .3) * NT / NPAT)] = "pat";
for (let j = 0; j < NB; j++) order[Math.floor((j + .75) * NT / NB)] = "book";
{
  const d = new THREE.Object3D(), c = new THREE.Color();
  for (let i = 0; i < NT; i++) {
    const t = i / NT, a = t * Math.PI * 7, y = -4 + t * 8.4;
    d.position.set(Math.cos(a) * 2.2, y, Math.sin(a) * 2.2); d.lookAt(0, y, 0); d.updateMatrix();
    plates.setMatrixAt(i, d.matrix);
    plates.setColorAt(i, c.set(order[i] === "pat" ? GOLD2 : order[i] === "book" ? AMBER : 0x2a4f8f));
  }
}
resG.add(plates);
resG.add(new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, 9, 8), new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: .4 })));
const resTop = glow(GOLD2, 2.4); resTop.position.y = 4.7; resG.add(resTop);
label("75+ papers", "SCI · Scopus · IEEE", new THREE.Vector3(2.9, -1.2, 0).add(resG.position), [5]);
label("11+ patents", "gold plates", new THREE.Vector3(-2.9, .9, 0).add(resG.position), [5], "gold");
label("11 books", "amber plates", new THREE.Vector3(2.9, 2.6, 0).add(resG.position), [5], "gold");

// ───────── camera stations ─────────
const wide = innerWidth / innerHeight < .9;
const V = (pos, look) => ({ pos: new THREE.Vector3(...pos), look: new THREE.Vector3(...look) });
function station(t, dist, h, side) {
  return wide ? V([t.x, t.y + h, t.z + dist * 1.6], [t.x, t.y - 2.6, t.z]) : V([t.x - side, t.y + h, t.z + dist], [t.x - side, t.y, t.z]);
}
const VIEWS = [
  wide ? V([0, 2, 26], [0, -4.5, 0]) : V([-7.6, 2.4, 22.5], [-7.6, .3, 0]),
  station(new THREE.Vector3(0, 0, 0), 12, 2.2, 3.4),
  station(schG.position, 16.5, 1, 3.8),
  wide ? V([0, 7, 22], [0, -3.4, 0]) : V([-4.6, 6.5, 14.5], [-4.6, -.4, 0]),
  station(buildG.position, 13, .5, 4.4),
  station(resG.position, 16.5, 1.2, 3.8),
];

// ───────── state, scroll, input ─────────
const state = { step: 0, tx: 0, ty: 0, mx: 0, my: 0, hovered: null };
const camPos = VIEWS[0].pos.clone(), camLook = VIEWS[0].look.clone();
camera.position.copy(camPos); camera.lookAt(camLook);
const steps = $$("[data-step]");
const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && setStep(+e.target.dataset.step)), { rootMargin: "-45% 0px -45% 0px" });
steps.forEach(s => io.observe(s));
function setStep(n) {
  if (n !== state.step && n !== 3 && selected && !$("#project-list").contains(document.activeElement)) closeProject();
  state.step = n;
  steps.forEach(s => s.classList.toggle("on", +s.dataset.step === n));
  $$(".dots button").forEach(b => b.setAttribute("aria-current", +b.dataset.go === n ? "step" : "false"));
}
$$(".dots button").forEach(b => b.addEventListener("click", () =>
  $(`.chapter[data-step="${b.dataset.go}"]`).scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "center" })));

const ray = new THREE.Raycaster(), ptr = new THREE.Vector2(9, 9);
let pendingHover = false;
const overUI = t => t.closest && t.closest("a,button,.card,.proj,.drawer,.bar,.band,input");
addEventListener("pointermove", e => {
  state.tx = e.clientX / innerWidth - .5; state.ty = e.clientY / innerHeight - .5;
  ptr.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  pendingHover = !overUI(e.target);
  if (!pendingHover && state.hovered) { state.hovered = null; document.body.style.cursor = ""; }
}, { passive: true });
addEventListener("click", e => {
  if (overUI(e.target) || !zoneOn) return;
  ptr.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  ray.setFromCamera(ptr, camera);
  const hit = ray.intersectObjects(planets.map(p => p.mesh), false)[0];
  if (hit) openProject(hit.object.userData.p.card); else if (!drawer.hidden) closeProject();
});

// pause when the 3D zone is off-screen or the tab is hidden
let zoneOn = true, running = true, looping = false;
new IntersectionObserver(([e]) => { zoneOn = e.isIntersecting; canvas.style.visibility = labelLayer.style.visibility = zoneOn ? "" : "hidden"; wake(); }).observe($(".zone"));
document.addEventListener("visibilitychange", () => { running = !document.hidden; wake(); });

// ───────── loop ─────────
const clock = new THREE.Clock(), v3 = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
function frame() {
  if (!running || !zoneOn) { looping = false; return; }
  looping = true;
  const dt = Math.min(clock.getDelta(), .05), t = clock.elapsedTime, k = 1 - Math.pow(.0015, dt);
  state.mx += (state.tx - state.mx) * k * .6; state.my += (state.ty - state.my) * k * .6;
  const Vw = VIEWS[state.step] || VIEWS[0];
  camPos.lerp(Vw.pos, k * .5); camLook.lerp(Vw.look, k * .5);
  const par = reduce ? 0 : 1.2;
  camera.position.set(camPos.x + state.mx * par, camPos.y - state.my * par * .7, camPos.z);
  camera.lookAt(camLook);

  if (!reduce) {
    core.rotation.y = t * .25; coreSolid.rotation.x = t * .12; coreHeart.rotation.set(t * 1.1, t * .7, 0); coreRing.rotation.z = t * .4;
    for (const p of planets) {
      p.angle += dt * p.speed;
      p.mesh.position.set(Math.cos(p.angle) * p.orbit.r, 0, Math.sin(p.angle) * p.orbit.r);
      p.mesh.rotation.y += dt * .6;
    }
    schG.rotation.y = Math.sin(t * .2) * .35;
    pulses.forEach(P => { const u = (t * .35 + P.off) % 1; P.m.position.copy(P.target).multiplyScalar(u); P.m.material.opacity = 1; });
    buildG.rotation.z = t * .08; buildCore.rotation.set(t * .5, t * .3, 0);
    crystals.forEach((m, i) => { m.rotation.set(t * .6 + i, t * .4, 0); m.scale.setScalar(1 + Math.sin(t * 2 + i) * .06); });
    resG.rotation.y = t * .15; resTop.position.y = 4.7 + Math.sin(t * 1.4) * .15;
    scene.getObjectByName("dust").rotation.y = t * .006;
  } else if (planets[0].mesh.position.lengthSq() === 0) {
    for (const p of planets) p.mesh.position.set(Math.cos(p.angle) * p.orbit.r, 0, Math.sin(p.angle) * p.orbit.r);
  }

  // the other stations stay out of the hero, so nothing moves behind the headline
  schG.visible = buildG.visible = resG.visible = state.step !== 0 || camPos.distanceTo(VIEWS[0].pos) > 3;

  // hover a planet: it grows and its label lights up
  if (pendingHover && ![0, 1, 3].includes(state.step)) { pendingHover = false; state.hovered = null; document.body.style.cursor = ""; }
  if (pendingHover) {
    pendingHover = false; ray.setFromCamera(ptr, camera);
    const hit = ray.intersectObjects(planets.map(p => p.mesh), false)[0];
    state.hovered = hit ? hit.object.userData.p : null;
    document.body.style.cursor = state.hovered ? "pointer" : "";
  }
  for (const p of planets) {
    const on = state.hovered === p || (selected === p.card);
    p.mesh.scale.lerp(v3.setScalar(on ? 1.35 : 1), k);
    p.sel.material.opacity += ((selected === p.card ? .9 : 0) - p.sel.material.opacity) * k;
    p.sel.lookAt(camera.position);
  }
  renderer.render(scene, camera);
  placeLabels();
  requestAnimationFrame(frame);
}
function placeLabels() {
  const hw = innerWidth / 2, hh = innerHeight / 2;
  for (const L of labels) {
    if (L.anchor.isObject3D) L.anchor.getWorldPosition(v3); else v3.copy(L.anchor);
    v3.y += L.offY;
    if (L.anchor.isVector3 && L.steps.has(2)) v3.sub(schG.position).applyAxisAngle(up, schG.rotation.y).add(schG.position);
    let show = L.steps.has(state.step);
    const planet = planets.find(p => p.label === L);
    if (planet && [0, 1, 3].includes(state.step) && (state.hovered === planet || selected === planet.card)) show = true;
    v3.project(camera);
    if (v3.z > 1 || Math.abs(v3.x) > 1.2 || Math.abs(v3.y) > 1.2) show = false;
    L.el.style.transform = `translate(-50%,-100%) translate(${(v3.x * hw + hw).toFixed(1)}px,${(-v3.y * hh + hh).toFixed(1)}px)`;
    L.el.classList.toggle("show", show);
    L.el.classList.toggle("hot", !!planet && state.hovered === planet);
  }
}
function wake() { if (running && zoneOn && !looping) { clock.getDelta(); requestAnimationFrame(frame); } }
wake();
addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight, false);
});
window.__portfolio3d = { renderer, scene, camera, setStep, state, planets };
