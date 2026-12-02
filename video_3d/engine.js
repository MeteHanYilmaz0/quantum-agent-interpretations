import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";

import { createIntroScene, createBornTreeScene } from "./scenes/scene_intro_born.js";
import { createDarwinismScene, createWignerScene } from "./scenes/scene_darwinism_wigner.js";
import { createDoubleSlitScene, createBellScene } from "./scenes/scene_slit_bell.js";

const CHAPTER_DURATION = 6.0;
const CHAPTER_COUNT = 6;
const TOTAL_DURATION = CHAPTER_DURATION * CHAPTER_COUNT; // 36.0s

window.__VIDEO_DURATION__ = TOTAL_DURATION;
window.__VIDEO_READY__ = false;

const urlParams = new URLSearchParams(window.location.search);
const isRenderMode = urlParams.get("render") === "1";
if (isRenderMode) {
  document.body.classList.add("render-mode");
}

let currentLang = urlParams.get("lang") === "tr" ? "tr" : "en";
const data = window.QUANTUM_LAB_RESULTS || {};

const UI_STRINGS = {
  en: {
    metricLabel: "LIVE METRIC",
    play: "Play",
    pause: "Pause",
    orbitOn: "Orbit: On",
    orbitOff: "Orbit: Off",
    record: "Download WebM",
    recording: "Recording (36s)...",
    langBtn: "Lang: EN",
    chapters: [
      "1. Intro",
      "2. Born & Everett",
      "3. Darwinism",
      "4. Wigner & GRW",
      "5. Double-Slit & Bohm",
      "6. Bell & CHSH"
    ]
  },
  tr: {
    metricLabel: "CANLI ÖLÇÜM",
    play: "Oynat",
    pause: "Duraklat",
    orbitOn: "Orbit: Açık",
    orbitOff: "Orbit: Kapalı",
    record: "WebM İndir",
    recording: "Kaydediliyor (36s)...",
    langBtn: "Dil: TR",
    chapters: [
      "1. Giriş",
      "2. Born & Everett",
      "3. Darwinizm",
      "4. Wigner & GRW",
      "5. Çift Yarık & Bohm",
      "6. Bell & CHSH"
    ]
  }
};

function buildChapterMetadata(d, lang = "en") {
  const zurekMse = d?.phase1?.phase1a?.zurek_envariance?.mse_vs_born;
  const darwinLast = Array.isArray(d?.phase2?.coupling_sweep)
    ? d.phase2.coupling_sweep[d.phase2.coupling_sweep.length - 1]
    : null;
  const bellS = d?.phase5?.quantum_learned?.S;
  const bellN = d?.phase5?.grw_critical_N_bell;
  const grwNote = typeof bellN === "number" ? ` · GRW N_c ≈ ${bellN.toFixed(2)}` : "";

  if (lang === "tr") {
    const bornStr =
      typeof zurekMse === "number"
        ? `Born MSE: ${zurekMse.toExponential(2)}`
        : "Born Kuralı: cos²(θ/2)";
    const alignStr =
      typeof darwinLast?.axis_alignment === "number"
        ? `Hizalama: ${darwinLast.axis_alignment.toFixed(4)} · I: 1.00 bit`
        : "Hizalama: 1.0000 · I: 1.00 bit";
    const bellStr =
      typeof bellS === "number"
        ? `CHSH S = ${bellS.toFixed(4)} (Klasik ≤ 2.00)`
        : "CHSH S = 2.8284 (Klasik ≤ 2.00)";

    return [
      {
        num: "BÖLÜM 01 / 06",
        title: "Kuantum Ajan Laboratuvarı",
        metric: "5 Yorum · 5 Deney Fazı · Tek Çekirdek",
        subtitles: [
          "Kuantum mekaniğinin aynı matematiksel çekirdeği, farklı gerçeklik yorumlarında bambaşka dünyalar kurar.",
          "Everett, Bohm, GRW, QBism ve Kopenhag; beş deney fazında gerçek zamanlı olarak sınanıyor."
        ]
      },
      {
        num: "BÖLÜM 02 / 06",
        title: "Everett Çoklu Dünyalar & Born Kuralı",
        metric: `Zurek Envaryansı · ${bornStr}`,
        subtitles: [
          "Naif dal sayımı olasılıkları 1/2'ye kilitlerken, Zurek envaryansı eşit normlu 16 mikro-dal üretir.",
          "Bu simetri altında ajan bahisleri kendiliğinden cos²(θ/2) Born kuralına yakınsar."
        ]
      },
      {
        num: "BÖLÜM 03 / 06",
        title: "Kuantum Darwinizm & Çevre Seçilimi",
        metric: alignStr,
        subtitles: [
          "Çevre fotonları sistem bilgisini çoğaltarak işaretçi durumlarını uzaya kopyalar.",
          "Eşleşme arttıkça ajanlar gizli ekseni 1.0000 doğrulukla öğrenir ve nesnellik doğar."
        ]
      },
      {
        num: "BÖLÜM 04 / 06",
        title: "Wigner'ın Arkadaşı & GRW Çöküşü",
        metric: "Kripke Aksiyomları · Everett vs. GRW",
        subtitles: [
          "Wigner'ın laboratuvarı büyüdükçe dekoherans yayılır; GRW ölçek arttıkça süperpozisyonu söndürür.",
          "Beş yorum aynı anda tekil aksiyomlarla tutarlı kalsa da farklı fiziksel ilkelerden vazgeçer."
        ]
      },
      {
        num: "BÖLÜM 05 / 06",
        title: "Çift Yarık, Bohm Yörüngeleri & Silgi",
        metric: "Englert V² + D² = 1 · Kesişimsiz Bohm",
        subtitles: [
          "Bohmian pilot dalga yörüngeleri birbirini asla kesmeden ekranda girişim desenini örer.",
          "Yol dedektörü girişimi yok eder; kuantum silgisi faz bilgisini geri çağırarak saçakları diriltir."
        ]
      },
      {
        num: "BÖLÜM 06 / 06",
        title: "Bell Eşitsizliği & CHSH Oyunu",
        metric: `${bellStr}${grwNote}`,
        subtitles: [
          "Klasik yerel gizli değişken stratejileri CHSH skorunda S = 2.00 sınırını aşamaz.",
          "Dolanık |Φ+⟩ çiftiyle öğrenen Alice ve Bob, Tsirelson sınırı S = 2.8284'e ulaşır."
        ]
      }
    ];
  }

  const bornStr =
    typeof zurekMse === "number"
      ? `Born MSE: ${zurekMse.toExponential(2)}`
      : "Born Rule: cos²(θ/2)";
  const alignStr =
    typeof darwinLast?.axis_alignment === "number"
      ? `Alignment: ${darwinLast.axis_alignment.toFixed(4)} · I: 1.00 bit`
      : "Alignment: 1.0000 · I: 1.00 bit";
  const bellStr =
    typeof bellS === "number"
      ? `CHSH S = ${bellS.toFixed(4)} (Classical ≤ 2.00)`
      : "CHSH S = 2.8284 (Classical ≤ 2.00)";

  return [
    {
      num: "CHAPTER 01 / 06",
      title: "Quantum Agent Laboratory",
      metric: "5 Interpretations · 5 Verified Phases",
      subtitles: [
        "The same mathematical core of quantum mechanics builds radically different realities under each interpretation.",
        "Everett, Bohm, GRW, QBism, and Copenhagen are tested head-to-head across five zero-circularity experiments."
      ]
    },
    {
      num: "CHAPTER 02 / 06",
      title: "Everett Many-Worlds & Born's Rule",
      metric: `Zurek Envariance · ${bornStr}`,
      subtitles: [
        "Naive branch counting traps agents at 1/2, while Zurek envariance splits the state into 16 equal-norm micro-branches.",
        "Under symmetry or diachronic consistency, agents autonomously discover the exact cos²(θ/2) Born rule."
      ]
    },
    {
      num: "CHAPTER 03 / 06",
      title: "Quantum Darwinism & Pointer States",
      metric: alignStr,
      subtitles: [
        "Environment photons redundantly copy pointer-state information outward into the surrounding space.",
        "As coupling grows, blind agents lock onto the hidden classical axis with 1.0000 alignment."
      ]
    },
    {
      num: "CHAPTER 04 / 06",
      title: "Wigner's Friend & GRW Collapse",
      metric: "Kripke Axioms · Everett vs. GRW",
      subtitles: [
        "As Wigner's lab leaks to the environment or grows in scale N, GRW spontaneous collapse destroys superposition.",
        "To escape the Frauchiger-Renner 1/12 paradox, each interpretation must surrender a different core axiom."
      ]
    },
    {
      num: "CHAPTER 05 / 06",
      title: "Double-Slit, Bohmian Paths & Eraser",
      metric: "Englert V² + D² = 1 · Non-Crossing Bohm",
      subtitles: [
        "24 continuous Bohmian pilot-wave trajectories weave the interference fringes without ever crossing.",
        "A which-way detector erases fringes (V² + D² = 1); the quantum eraser revives them—unless GRW collapses the detector."
      ]
    },
    {
      num: "CHAPTER 06 / 06",
      title: "Bell Inequality & CHSH Game",
      metric: `${bellStr}${grwNote}`,
      subtitles: [
        "Classical local hidden-variable strategies are strictly trapped at the CHSH limit S = 2.00 (75% win rate).",
        "Entangled agents Alice and Bob learn optimal angles on |Φ+⟩, reaching the Tsirelson bound S = 2.8284 (85.4%)."
      ]
    }
  ];
}

let CHAPTERS = buildChapterMetadata(data, currentLang);

// DOM references
const canvas = document.getElementById("webgl-canvas");
const hudChapterNum = document.getElementById("hud-chapter-num");
const hudTimecode = document.getElementById("hud-timecode");
const hudChapterTitle = document.getElementById("hud-chapter-title");
const hudMetricLabel = document.getElementById("hud-metric-label");
const hudMetricValue = document.getElementById("hud-metric-value");
const hudSubtitleText = document.getElementById("hud-subtitle-text");
const btnPlay = document.getElementById("btn-play");
const btnPlayIcon = document.getElementById("btn-play-icon");
const btnPlayLabel = document.getElementById("btn-play-label");
const scrubber = document.getElementById("timeline-scrubber");
const btnLang = document.getElementById("btn-lang");
const btnOrbit = document.getElementById("btn-orbit");
const btnRecord = document.getElementById("btn-record");
const chapterBtns = Array.from(document.querySelectorAll(".chap-btn"));

// Three.js Renderer
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  powerPreference: "high-performance",
  preserveDrawingBuffer: true
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x040712, 1);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x040712);
scene.fog = new THREE.FogExp2(0x040712, 0.022);

const camera = new THREE.PerspectiveCamera(
  48,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);
camera.position.set(0, 2.2, 9.5);

// Dummy camera used when OrbitControls is active so scenes still animate without hijacking user view
const dummyCamera = new THREE.PerspectiveCamera(48, 16 / 9, 0.1, 200);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.enabled = false;

// Global cosmic lighting
const ambientLight = new THREE.AmbientLight(0x93c5fd, 0.55);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xe0f2fe, 1.4);
keyLight.position.set(8, 12, 10);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x8b5cf6, 0.9);
rimLight.position.set(-10, -4, -8);
scene.add(rimLight);

// Starfield particle backdrop
function createStarfield() {
  const starCount = 1800;
  const positions = new Float32Array(starCount * 3);
  const colors = new Float32Array(starCount * 3);
  const palette = [
    new THREE.Color(0xe0f2fe),
    new THREE.Color(0x38bdf8),
    new THREE.Color(0xa78bfa),
    new THREE.Color(0x94a3b8)
  ];

  // Deterministic pseudo-random for reproducible renders
  let seed = 1337;
  const rand = () => {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  };

  for (let i = 0; i < starCount; i++) {
    const r = 22 + rand() * 58;
    const theta = rand() * Math.PI * 2;
    const phi = Math.acos(2 * rand() - 1);
    positions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
    positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
    positions[i * 3 + 2] = r * Math.cos(phi);

    const c = palette[Math.floor(rand() * palette.length)];
    const brightness = 0.55 + rand() * 0.45;
    colors[i * 3] = c.r * brightness;
    colors[i * 3 + 1] = c.g * brightness;
    colors[i * 3 + 2] = c.b * brightness;
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));

  const mat = new THREE.PointsMaterial({
    size: 0.14,
    vertexColors: true,
    transparent: true,
    opacity: 0.78,
    depthWrite: false
  });

  return new THREE.Points(geo, mat);
}

const starfield = createStarfield();
scene.add(starfield);

// Post-processing with safe fallback
let composer = null;
let bloomPass = null;
let useComposer = false;

try {
  composer = new EffectComposer(renderer);
  const renderPass = new RenderPass(scene, camera);
  bloomPass = new UnrealBloomPass(
    new THREE.Vector2(window.innerWidth, window.innerHeight),
    0.42, // subtle bloom strength
    0.55, // radius
    0.72  // threshold
  );
  composer.addPass(renderPass);
  composer.addPass(bloomPass);
  useComposer = true;
} catch (err) {
  console.warn("EffectComposer/UnrealBloomPass fallback to direct render:", err);
  useComposer = false;
}

function renderFrame() {
  if (useComposer && composer) {
    try {
      composer.render();
      return;
    } catch (err) {
      console.warn("Composer render failed, falling back to direct renderer:", err);
      useComposer = false;
    }
  }
  renderer.render(scene, camera);
}

// Build the 6 chapter scenes
const chapterScenes = [
  createIntroScene(THREE, data),
  createBornTreeScene(THREE, data),
  createDarwinismScene(THREE, data),
  createWignerScene(THREE, data),
  createDoubleSlitScene(THREE, data),
  createBellScene(THREE, data)
];

chapterScenes.forEach((sc, idx) => {
  if (sc && sc.group) {
    sc.group.visible = idx === 0;
    scene.add(sc.group);
  }
});

let currentTime = 0;
let isPlaying = !isRenderMode;
let orbitEnabled = false;
let lastChapterIdx = -1;

function formatSec(sec) {
  const s = Math.max(0, Math.min(TOTAL_DURATION, sec));
  const whole = Math.floor(s);
  const tenths = Math.floor((s - whole) * 10);
  const mm = String(Math.floor(whole / 60)).padStart(2, "0");
  const ss = String(whole % 60).padStart(2, "0");
  return `${mm}:${ss}.${tenths}`;
}

function updateHUD(timeSec, chapterIdx, localT) {
  const meta = CHAPTERS[chapterIdx];
  hudTimecode.textContent = `${formatSec(timeSec)} / ${formatSec(TOTAL_DURATION)}`;

  if (chapterIdx !== lastChapterIdx) {
    hudChapterNum.textContent = meta.num;
    hudChapterTitle.textContent = meta.title;
    hudMetricValue.textContent = meta.metric;
    chapterBtns.forEach((btn, idx) => {
      btn.classList.toggle("active", idx === chapterIdx);
    });
    lastChapterIdx = chapterIdx;
  }

  const subIdx = localT < 0.5 ? 0 : 1;
  const targetSub = meta.subtitles[subIdx];
  if (hudSubtitleText.textContent !== targetSub) {
    hudSubtitleText.textContent = targetSub;
  }

  if (scrubber && document.activeElement !== scrubber) {
    scrubber.value = timeSec.toFixed(2);
  }
}

function renderAt(timeSec) {
  const clamped = Math.max(0, Math.min(TOTAL_DURATION, Number(timeSec) || 0));
  currentTime = clamped;

  const chapterIdx = Math.min(CHAPTER_COUNT - 1, Math.floor(clamped / CHAPTER_DURATION));
  const elapsed = clamped - chapterIdx * CHAPTER_DURATION;
  const localT = Math.max(0, Math.min(1, elapsed / CHAPTER_DURATION));

  for (let i = 0; i < chapterScenes.length; i++) {
    if (chapterScenes[i]?.group) {
      chapterScenes[i].group.visible = i === chapterIdx;
    }
  }

  starfield.rotation.y = clamped * 0.015;
  starfield.rotation.x = Math.sin(clamped * 0.08) * 0.04;

  const activeScene = chapterScenes[chapterIdx];
  if (activeScene && typeof activeScene.update === "function") {
    const camTarget = orbitEnabled ? dummyCamera : camera;
    activeScene.update(localT, elapsed, camTarget);
    if (!orbitEnabled) {
      camera.updateMatrixWorld();
    }
  }

  if (orbitEnabled) {
    controls.update();
  }

  updateHUD(clamped, chapterIdx, localT);
  renderFrame();
}

window.__VIDEO_RENDER_AT__ = renderAt;

// Interactive playback loop (disabled in ?render=1 deterministic mode)
let lastRafTs = performance.now();
function animate(now) {
  requestAnimationFrame(animate);
  const dt = Math.min(0.1, (now - lastRafTs) / 1000);
  lastRafTs = now;

  if (isPlaying) {
    currentTime += dt;
    if (currentTime >= TOTAL_DURATION) {
      currentTime = 0;
    }
  }
  renderAt(currentTime);
}

function applyLanguage(lang) {
  currentLang = lang === "tr" ? "tr" : "en";
  CHAPTERS = buildChapterMetadata(data, currentLang);
  const s = UI_STRINGS[currentLang];
  document.documentElement.lang = currentLang;
  if (hudMetricLabel) hudMetricLabel.textContent = s.metricLabel;
  if (btnLang) btnLang.textContent = s.langBtn;
  if (btnPlayLabel) btnPlayLabel.textContent = isPlaying ? s.pause : s.play;
  if (btnOrbit) btnOrbit.textContent = orbitEnabled ? s.orbitOn : s.orbitOff;
  if (btnRecord && !btnRecord.disabled) btnRecord.textContent = s.record;
  chapterBtns.forEach((btn, idx) => {
    if (s.chapters[idx]) btn.textContent = s.chapters[idx];
  });
  lastChapterIdx = -1;
  renderAt(currentTime);
}

// UI event bindings
if (!isRenderMode) {
  btnPlay?.addEventListener("click", () => {
    const s = UI_STRINGS[currentLang];
    isPlaying = !isPlaying;
    btnPlayIcon.textContent = isPlaying ? "❚❚" : "▶";
    btnPlayLabel.textContent = isPlaying ? s.pause : s.play;
  });

  scrubber?.addEventListener("input", (e) => {
    const s = UI_STRINGS[currentLang];
    isPlaying = false;
    btnPlayIcon.textContent = "▶";
    btnPlayLabel.textContent = s.play;
    renderAt(parseFloat(e.target.value));
  });

  chapterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = parseInt(btn.dataset.chapter || "0", 10);
      renderAt(idx * CHAPTER_DURATION + 0.01);
    });
  });

  btnLang?.addEventListener("click", () => {
    applyLanguage(currentLang === "en" ? "tr" : "en");
  });

  btnOrbit?.addEventListener("click", () => {
    const s = UI_STRINGS[currentLang];
    orbitEnabled = !orbitEnabled;
    controls.enabled = orbitEnabled;
    btnOrbit.classList.toggle("active", orbitEnabled);
    btnOrbit.textContent = orbitEnabled ? s.orbitOn : s.orbitOff;
  });

  btnRecord?.addEventListener("click", () => {
    const s = UI_STRINGS[currentLang];
    if (typeof MediaRecorder === "undefined" || !canvas.captureStream) {
      alert("WebM MediaRecorder is not supported in this browser.");
      return;
    }
    const stream = canvas.captureStream(30);
    const mimeCandidates = [
      "video/webm;codecs=vp9",
      "video/webm;codecs=vp8",
      "video/webm"
    ];
    const mimeType = mimeCandidates.find((m) => MediaRecorder.isTypeSupported(m)) || "";
    const recorder = new MediaRecorder(stream, mimeType ? { mimeType } : undefined);
    const chunks = [];

    recorder.ondataavailable = (ev) => {
      if (ev.data && ev.data.size > 0) chunks.push(ev.data);
    };
    recorder.onstop = () => {
      const blob = new Blob(chunks, { type: mimeType || "video/webm" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `quantum_interpretations_3d_${currentLang}.webm`;
      a.click();
      URL.revokeObjectURL(url);
      btnRecord.textContent = UI_STRINGS[currentLang].record;
      btnRecord.disabled = false;
    };

    btnRecord.disabled = true;
    btnRecord.textContent = s.recording;
    currentTime = 0;
    isPlaying = true;
    btnPlayIcon.textContent = "❚❚";
    btnPlayLabel.textContent = s.pause;
    recorder.start();

    setTimeout(() => {
      if (recorder.state === "recording") {
        recorder.stop();
      }
    }, TOTAL_DURATION * 1000);
  });
}

window.addEventListener("resize", () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h, false);
  if (composer) {
    composer.setSize(w, h);
  }
  if (bloomPass) {
    bloomPass.resolution.set(w, h);
  }
  renderAt(currentTime);
});

// Initial render and readiness flag
applyLanguage(currentLang);
window.__VIDEO_READY__ = true;

if (!isRenderMode) {
  requestAnimationFrame(animate);
}
