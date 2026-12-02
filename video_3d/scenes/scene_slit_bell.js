/**
 * scene_slit_bell.js
 * Three.js scene factories for Chapter 4 (Double-Slit & Quantum Eraser)
 * and Chapter 5 (Bell / CHSH Nonlocality & Tsirelson Bound).
 *
 * Contract: createXScene(THREE, data) -> { group: THREE.Group, update(localT, elapsed, camera) }
 */

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function smoothstep(edge0, edge1, x) {
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

function lerp(a, b, t) {
  return a + (b - a) * t;
}

function makeLabelSprite(THREE, text, options = {}) {
  const {
    fontSize = 34,
    color = '#e2f8ff',
    bgColor = 'rgba(8, 16, 32, 0.72)',
    borderColor = 'rgba(56, 189, 248, 0.65)',
    scaleX = 3.2,
    scaleY = 0.7,
  } = options;

  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 224;
  const ctx = canvas.getContext('2d');

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // Rounded pill background
  const pad = 16;
  const r = 28;
  const w = canvas.width - pad * 2;
  const h = canvas.height - pad * 2;
  ctx.beginPath();
  ctx.moveTo(pad + r, pad);
  ctx.lineTo(pad + w - r, pad);
  ctx.quadraticCurveTo(pad + w, pad, pad + w, pad + r);
  ctx.lineTo(pad + w, pad + h - r);
  ctx.quadraticCurveTo(pad + w, pad + h, pad + w - r, pad + h);
  ctx.lineTo(pad + r, pad + h);
  ctx.quadraticCurveTo(pad, pad + h, pad, pad + h - r);
  ctx.lineTo(pad, pad + r);
  ctx.quadraticCurveTo(pad, pad, pad + r, pad);
  ctx.closePath();

  ctx.fillStyle = bgColor;
  ctx.fill();
  ctx.lineWidth = 4;
  ctx.strokeStyle = borderColor;
  ctx.stroke();

  ctx.font = `700 ${fontSize}px "Inter", "Segoe UI", system-ui, sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = color;
  ctx.fillText(text, canvas.width / 2, canvas.height / 2);

  const tex = new THREE.CanvasTexture(canvas);
  tex.needsUpdate = true;
  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthWrite: false,
  });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(scaleX, scaleY, 1);
  return sprite;
}

function buildAnalyticBohmTrajectories(nTraj = 24, nFrames = 40) {
  const half = Math.floor(nTraj / 2);
  const slitX = 1.5;
  const sigma0 = 0.5;
  const trajs = [];

  for (let i = 0; i < nTraj; i++) {
    const isRight = i >= half;
    const localIdx = isRight ? i - half : i;
    const localCount = isRight ? nTraj - half : half;
    const frac = localCount > 1 ? localIdx / (localCount - 1) : 0.5;
    const offset = (-1.2 + 2.4 * frac) * sigma0;
    const x0 = (isRight ? slitX : -slitX) + offset;

    const row = [];
    for (let f = 0; f < nFrames; f++) {
      const s = f / (nFrames - 1);
      // Non-crossing spreading with subtle interference bunching
      const spread = x0 * (1.0 + 2.3 * s * s);
      const bunch = 0.28 * Math.sin(spread * 1.45) * s * s;
      row.push(spread + bunch);
    }
    trajs.push(row);
  }
  return trajs;
}

/**
 * Chapter 4: Double-Slit Complementarity & Delayed-Choice Quantum Eraser
 */
export function createDoubleSlitScene(THREE, data) {
  const group = new THREE.Group();

  // Subtle dark floor grid for spatial depth
  const grid = new THREE.GridHelper(22, 22, 0x1e3a5f, 0x0f1e33);
  grid.position.y = -2.15;
  group.add(grid);

  // Ambient + directional/point lights
  const amb = new THREE.AmbientLight(0x334155, 1.3);
  group.add(amb);

  const emitterLight = new THREE.PointLight(0x22d3ee, 3.5, 14);
  emitterLight.position.set(0, 0.2, -5.0);
  group.add(emitterLight);

  const screenLight = new THREE.PointLight(0x38bdf8, 2.2, 12);
  screenLight.position.set(0, 0.6, 2.5);
  group.add(screenLight);

  const detectorLight = new THREE.PointLight(0xef4444, 0, 9);
  detectorLight.position.set(0, 1.8, -2.0);
  group.add(detectorLight);

  const eraserLight = new THREE.PointLight(0xa855f7, 0, 10);
  eraserLight.position.set(0, 2.8, 0.2);
  group.add(eraserLight);

  // 1. Glowing Emitter Source behind the double-slit wall (z = -5.0)
  const emitterGroup = new THREE.Group();
  emitterGroup.position.set(0, 0, -5.0);

  const emitterCore = new THREE.Mesh(
    new THREE.SphereGeometry(0.38, 28, 28),
    new THREE.MeshBasicMaterial({ color: 0x67e8f9 })
  );
  emitterGroup.add(emitterCore);

  const emitterHalo = new THREE.Mesh(
    new THREE.SphereGeometry(0.65, 24, 24),
    new THREE.MeshBasicMaterial({
      color: 0x06b6d4,
      transparent: true,
      opacity: 0.28,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    })
  );
  emitterGroup.add(emitterHalo);

  const emitterRing = new THREE.Mesh(
    new THREE.TorusGeometry(0.85, 0.035, 12, 48),
    new THREE.MeshBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.75 })
  );
  emitterGroup.add(emitterRing);

  // Expanding wavefront cones from emitter to barrier
  const waveRingMat = new THREE.MeshBasicMaterial({
    color: 0x38bdf8,
    transparent: true,
    opacity: 0.45,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const waveRings = [];
  for (let i = 0; i < 4; i++) {
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.32, 0.38, 40), waveRingMat.clone());
    ring.position.set(0, 0, -4.7);
    group.add(ring);
    waveRings.push(ring);
  }
  group.add(emitterGroup);

  // 2. Dark metallic 3D Double-Slit Barrier Wall (z = -2.2)
  const SLIT_Z = -2.2;
  const SLIT_X = 0.825; // matches 1.5 * 0.55 trajectory scale
  const SLIT_W = 0.46;
  const WALL_H = 3.8;
  const WALL_THICK = 0.28;

  const wallMat = new THREE.MeshStandardMaterial({
    color: 0x162032,
    metalness: 0.85,
    roughness: 0.28,
  });

  const barrierGroup = new THREE.Group();
  barrierGroup.position.set(0, 0, SLIT_Z);

  // Left wing: x from -4.8 to -(SLIT_X + SLIT_W/2) = -1.055
  const outerEdge = 4.8;
  const slitOuter = SLIT_X + SLIT_W / 2;
  const slitInner = SLIT_X - SLIT_W / 2;
  const wingW = outerEdge - slitOuter;

  const leftWing = new THREE.Mesh(new THREE.BoxGeometry(wingW, WALL_H, WALL_THICK), wallMat);
  leftWing.position.x = -(slitOuter + wingW / 2);
  barrierGroup.add(leftWing);

  const rightWing = new THREE.Mesh(new THREE.BoxGeometry(wingW, WALL_H, WALL_THICK), wallMat);
  rightWing.position.x = slitOuter + wingW / 2;
  barrierGroup.add(rightWing);

  const centerPillar = new THREE.Mesh(
    new THREE.BoxGeometry(slitInner * 2, WALL_H, WALL_THICK),
    wallMat
  );
  barrierGroup.add(centerPillar);

  // Glowing vertical slit frames
  const slitGlowMat = new THREE.MeshBasicMaterial({
    color: 0x38bdf8,
    transparent: true,
    opacity: 0.9,
  });
  const slitPlaneMat = new THREE.MeshBasicMaterial({
    color: 0x22d3ee,
    transparent: true,
    opacity: 0.28,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });

  const slitPlanes = [];
  for (const sx of [-SLIT_X, SLIT_X]) {
    const frameGeo = new THREE.BoxGeometry(0.05, WALL_H - 0.3, WALL_THICK + 0.05);
    const frameL = new THREE.Mesh(frameGeo, slitGlowMat);
    frameL.position.set(sx - SLIT_W / 2, 0, 0);
    const frameR = new THREE.Mesh(frameGeo, slitGlowMat);
    frameR.position.set(sx + SLIT_W / 2, 0, 0);
    barrierGroup.add(frameL, frameR);

    const glowPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(SLIT_W, WALL_H - 0.35),
      slitPlaneMat.clone()
    );
    glowPlane.position.set(sx, 0, 0);
    barrierGroup.add(glowPlane);
    slitPlanes.push(glowPlane);
  }
  group.add(barrierGroup);

  // 3. 24 Real 3D Bohmian Pilot-Wave Trajectories (slit -> screen)
  const SCREEN_Z = 3.6;
  const TRAJ_SCALE_X = 0.55;
  const rawNoDet =
    data?.phase4?.bohm_regimes?.no_detector?.trajectories ??
    data?.phase4?.bohm_trajectories?.no_detector?.trajectories;
  const trajs =
    Array.isArray(rawNoDet) && rawNoDet.length >= 2 && Array.isArray(rawNoDet[0])
      ? rawNoDet
      : buildAnalyticBohmTrajectories(24, 40);

  const nTraj = Math.min(24, trajs.length);
  const TUBULAR_SEGMENTS = 64;
  const RADIAL_SEGMENTS = 6;
  const ribbonEntries = [];

  for (let i = 0; i < nTraj; i++) {
    const row = trajs[i];
    const nPts = row.length;
    const isUpper = i >= Math.floor(nTraj / 2);
    const pts = [];
    for (let k = 0; k < nPts; k++) {
      const s = k / (nPts - 1);
      const x = clamp(row[k] * TRAJ_SCALE_X, -5.1, 5.1);
      const z = lerp(SLIT_Z + 0.12, SCREEN_Z, s);
      // Gentle 3D vertical wave undulation unique to each trajectory
      const y = 0.25 * Math.sin(s * Math.PI * 2.5 + i * 0.42) * Math.sin(s * Math.PI);
      pts.push(new THREE.Vector3(x, y, z));
    }

    const curve = new THREE.CatmullRomCurve3(pts);
    const tubeGeo = new THREE.TubeGeometry(curve, TUBULAR_SEGMENTS, 0.024, RADIAL_SEGMENTS, false);
    const baseColor = isUpper ? 0x22d3ee : 0x38bdf8;
    const tubeMat = new THREE.MeshBasicMaterial({
      color: baseColor,
      transparent: true,
      opacity: 0.85,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const tubeMesh = new THREE.Mesh(tubeGeo, tubeMat);
    tubeGeo.setDrawRange(0, 0);
    group.add(tubeMesh);

    const headDot = new THREE.Mesh(
      new THREE.SphereGeometry(0.055, 10, 10),
      new THREE.MeshBasicMaterial({ color: 0xe0f2fe })
    );
    headDot.position.copy(pts[0]);
    group.add(headDot);

    ribbonEntries.push({
      curve,
      tubeGeo,
      tubeMat,
      headDot,
      isUpper,
      baseColor: new THREE.Color(baseColor),
      phaseOffset: (i / nTraj) * 0.06,
    });
  }

  // 4. Back Detector Screen + Glowing 3D Interference Wave Relief Mesh (z = 3.85)
  const screenGroup = new THREE.Group();
  screenGroup.position.set(0, 0, SCREEN_Z + 0.25);

  const screenBacking = new THREE.Mesh(
    new THREE.BoxGeometry(10.8, 3.9, 0.16),
    new THREE.MeshStandardMaterial({
      color: 0x0b1324,
      metalness: 0.5,
      roughness: 0.4,
    })
  );
  screenBacking.position.z = 0.12;
  screenGroup.add(screenBacking);

  const reliefSegX = 96;
  const reliefSegY = 18;
  const reliefGeo = new THREE.PlaneGeometry(10.2, 3.4, reliefSegX, reliefSegY);
  const reliefPos = reliefGeo.attributes.position;
  const reliefColors = new Float32Array(reliefPos.count * 3);
  reliefGeo.setAttribute('color', new THREE.BufferAttribute(reliefColors, 3));

  const reliefMat = new THREE.MeshStandardMaterial({
    vertexColors: true,
    emissive: new THREE.Color(0x0ea5e9),
    emissiveIntensity: 0.55,
    roughness: 0.25,
    metalness: 0.2,
    side: THREE.DoubleSide,
  });
  const reliefMesh = new THREE.Mesh(reliefGeo, reliefMat);
  reliefMesh.position.z = -0.02;
  screenGroup.add(reliefMesh);
  group.add(screenGroup);

  // 5. Red Which-Way Detector Beam (active during localT = 0.55 .. 0.78)
  const detectorBeamMat = new THREE.MeshBasicMaterial({
    color: 0xff2a55,
    transparent: true,
    opacity: 0,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const detectorEmitter = new THREE.Mesh(
    new THREE.CylinderGeometry(0.18, 0.26, 0.4, 20),
    new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.8, roughness: 0.2 })
  );
  detectorEmitter.position.set(0, 2.55, SLIT_Z);
  group.add(detectorEmitter);

  const detectorBeams = [];
  for (const sx of [-SLIT_X, SLIT_X]) {
    const beam = new THREE.Mesh(
      new THREE.CylinderGeometry(0.06, 0.34, 2.6, 20, 1, true),
      detectorBeamMat.clone()
    );
    beam.position.set(sx * 0.5, 1.35, SLIT_Z);
    beam.rotation.z = sx > 0 ? 0.31 : -0.31;
    group.add(beam);
    detectorBeams.push(beam);
  }

  // 6. Violet Quantum Eraser Beam (active during localT = 0.78 .. 1.0)
  const eraserModule = new THREE.Mesh(
    new THREE.OctahedronGeometry(0.34, 1),
    new THREE.MeshBasicMaterial({ color: 0xc084fc, wireframe: true })
  );
  eraserModule.position.set(0, 2.95, 0.5);
  group.add(eraserModule);

  const eraserBeamMat = new THREE.MeshBasicMaterial({
    color: 0xa855f7,
    transparent: true,
    opacity: 0,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const eraserBeam = new THREE.Mesh(
    new THREE.ConeGeometry(1.9, 3.6, 32, 1, true),
    eraserBeamMat
  );
  eraserBeam.position.set(0, 1.25, 0.5);
  group.add(eraserBeam);

  // Regime status label
  const labelInterference = makeLabelSprite(THREE, 'BOHM PILOT-WAVE  |  V = 1.00  INTERFERENCE', {
    borderColor: 'rgba(34, 211, 238, 0.8)',
    color: '#cffafe',
  });
  labelInterference.position.set(0, 2.55, SCREEN_Z + 0.25);
  group.add(labelInterference);

  const cyanCol = new THREE.Color(0x22d3ee);
  const amberCol = new THREE.Color(0xf97316);
  const violetCol = new THREE.Color(0xc084fc);
  const darkCol = new THREE.Color(0x0a192f);
  const tmpCol = new THREE.Color();

  function updateReliefMesh(visibility, eraserFactor, elapsed) {
    const pos = reliefGeo.attributes.position;
    const col = reliefGeo.attributes.color;

    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const y = pos.getY(i);
      // Gaussian envelope from the two slits
      const env = Math.exp(-(x * x) / 11.5);
      const yEnv = Math.exp(-(y * y) / 2.2);
      // Interference fringes: cos^2(k * x)
      const fringe = 0.5 * (1.0 + Math.cos(x * 2.85));
      // Blend between incoherent flat sum (0.55) and full interference (fringe)
      const intensity = env * yEnv * lerp(0.55, fringe * 1.15, visibility);

      // 3D relief height protruding toward the viewer (-Z)
      const zRelief = -intensity * 1.35;
      pos.setZ(i, zRelief);

      // Color blend: cyan (normal) -> amber/red (which-way) -> violet-cyan (eraser)
      tmpCol.copy(cyanCol).lerp(amberCol, 1.0 - visibility);
      if (eraserFactor > 0.01) {
        tmpCol.lerp(violetCol, eraserFactor * 0.55);
      }
      const glow = clamp(intensity * 1.15, 0.06, 1.0);
      const finalCol = darkCol.clone().lerp(tmpCol, glow);
      col.setXYZ(i, finalCol.r, finalCol.g, finalCol.b);
    }
    pos.needsUpdate = true;
    col.needsUpdate = true;
    reliefGeo.computeVertexNormals();
    reliefMat.emissive.copy(cyanCol).lerp(amberCol, 1.0 - visibility).lerp(violetCol, eraserFactor * 0.45);
    reliefMat.emissiveIntensity = 0.35 + 0.35 * visibility + 0.1 * Math.sin(elapsed * 4.0);
  }

  function update(localT, elapsed, camera) {
    const t = clamp(localT, 0, 1);

    // Phase envelopes:
    // 0.00..0.55: full interference (V = 1)
    // 0.55..0.78: red detector beam flashes & fringes flatten (V -> 0)
    // 0.78..1.00: violet quantum eraser restores fringes (V -> 1)
    const detectorOn = smoothstep(0.54, 0.60, t) * (1.0 - smoothstep(0.74, 0.79, t));
    const eraserOn = smoothstep(0.77, 0.83, t);

    let visibility = 1.0;
    if (t >= 0.54 && t < 0.78) {
      const collapse = smoothstep(0.55, 0.63, t);
      const hold = 1.0 - smoothstep(0.74, 0.78, t);
      visibility = 1.0 - 0.96 * Math.max(collapse * hold, detectorOn);
    } else if (t >= 0.78) {
      visibility = smoothstep(0.78, 0.90, t);
    }

    // Emitter pulse & wavefront rings
    const pulse = 1.0 + 0.12 * Math.sin(elapsed * 5.0);
    emitterCore.scale.setScalar(pulse);
    emitterRing.rotation.z = elapsed * 1.4;
    for (let i = 0; i < waveRings.length; i++) {
      const phase = ((elapsed * 0.65 + i / waveRings.length) % 1.0);
      const z = lerp(-4.7, SLIT_Z - 0.15, phase);
      const s = lerp(0.5, 2.4, phase);
      waveRings[i].position.z = z;
      waveRings[i].scale.setScalar(s);
      waveRings[i].material.opacity = (1.0 - phase) * 0.5;
    }

    // Trajectories progress from slit to screen during 0..0.50, stay full thereafter
    const baseProg = smoothstep(0.03, 0.50, t);
    const totalIndices = TUBULAR_SEGMENTS * RADIAL_SEGMENTS * 6;
    for (let i = 0; i < ribbonEntries.length; i++) {
      const entry = ribbonEntries[i];
      const p = clamp(baseProg - entry.phaseOffset * (1.0 - baseProg), 0.01, 1.0);
      const segCount = Math.max(1, Math.floor(p * TUBULAR_SEGMENTS));
      entry.tubeGeo.setDrawRange(0, segCount * RADIAL_SEGMENTS * 6);

      const headPt = entry.curve.getPointAt(p);
      entry.headDot.position.copy(headPt);
      entry.headDot.visible = p > 0.02;

      entry.tubeMat.color
        .copy(entry.baseColor)
        .lerp(amberCol, detectorOn * 0.75)
        .lerp(violetCol, eraserOn * 0.65);
      entry.tubeMat.opacity = 0.65 + 0.25 * visibility;
    }

    // Red detector beams
    detectorLight.intensity = detectorOn * (4.5 + 1.5 * Math.sin(elapsed * 22.0));
    for (const beam of detectorBeams) {
      beam.material.opacity = detectorOn * (0.55 + 0.2 * Math.sin(elapsed * 20.0));
    }
    for (const sp of slitPlanes) {
      sp.material.color.copy(cyanCol).lerp(amberCol, detectorOn).lerp(violetCol, eraserOn * 0.6);
      sp.material.opacity = 0.25 + 0.35 * detectorOn + 0.25 * eraserOn;
    }

    // Violet quantum eraser beam
    eraserModule.rotation.y = elapsed * 1.8;
    eraserModule.rotation.x = elapsed * 0.9;
    eraserLight.intensity = eraserOn * 5.0;
    eraserBeam.material.opacity = eraserOn * (0.36 + 0.1 * Math.sin(elapsed * 10.0));

    // Update 3D interference wave relief mesh
    updateReliefMesh(visibility, eraserOn, elapsed);

    if (camera) {
      const camAngle = lerp(0.58, 0.34, t);
      const radius = lerp(10.8, 9.8, smoothstep(0.2, 0.9, t));
      camera.position.set(
        Math.sin(camAngle) * radius,
        lerp(3.5, 2.9, t),
        Math.cos(camAngle) * radius * 0.82
      );
      camera.lookAt(0, 0.15, 0.55);
    }
  }

  return { group, update };
}

/**
 * Chapter 5: Bell / CHSH Nonlocality Game & Tsirelson Bound (S = 2.8284)
 */
export function createBellScene(THREE, data) {
  const group = new THREE.Group();

  // Floor grid
  const grid = new THREE.GridHelper(24, 24, 0x1e3a5f, 0x0b1526);
  grid.position.y = -2.2;
  group.add(grid);

  group.add(new THREE.AmbientLight(0x334155, 1.4));

  const aliceLight = new THREE.PointLight(0x38bdf8, 3.2, 12);
  aliceLight.position.set(-4.5, 1.2, 1.0);
  group.add(aliceLight);

  const bobLight = new THREE.PointLight(0xec4899, 3.2, 12);
  bobLight.position.set(4.5, 1.2, 1.0);
  group.add(bobLight);

  const centerLight = new THREE.PointLight(0xa855f7, 2.8, 14);
  centerLight.position.set(0, 2.2, 0.5);
  group.add(centerLight);

  // Extract learned Tsirelson angles and S from Phase 5 data
  const learned = data?.phase5?.quantum_learned;
  const angles = learned?.angles ?? {
    a0: 0.0,
    a1: Math.PI / 2,
    b0: Math.PI / 4,
    b1: -Math.PI / 4,
  };
  const targetS = typeof learned?.S === 'number' ? learned.S : 2.828427;
  const targetPWin = typeof learned?.p_win === 'number' ? learned.p_win : 0.85355;

  // Helper to build a quantum measurement station (Alice or Bob)
  function createStation(xPos, primaryHex, secondaryHex, labelText, theta0, theta1) {
    const station = new THREE.Group();
    station.position.set(xPos, -0.35, 0);

    // Metallic base pedestal
    const base = new THREE.Mesh(
      new THREE.CylinderGeometry(1.05, 1.28, 0.36, 32),
      new THREE.MeshStandardMaterial({ color: 0x111c33, metalness: 0.85, roughness: 0.25 })
    );
    base.position.y = -1.65;
    station.add(base);

    // Floating luminous core
    const core = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.45, 1),
      new THREE.MeshBasicMaterial({ color: primaryHex })
    );
    core.position.y = 0.25;
    station.add(core);

    const halo = new THREE.Mesh(
      new THREE.SphereGeometry(0.7, 24, 24),
      new THREE.MeshBasicMaterial({
        color: primaryHex,
        transparent: true,
        opacity: 0.2,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      })
    );
    halo.position.y = 0.25;
    station.add(halo);

    // Two rotating 3D angle indicator rings with pointers
    function makeAngleRing(radius, colHex) {
      const ringGroup = new THREE.Group();
      ringGroup.position.y = 0.25;
      const torus = new THREE.Mesh(
        new THREE.TorusGeometry(radius, 0.04, 14, 48),
        new THREE.MeshBasicMaterial({ color: colHex, transparent: true, opacity: 0.9 })
      );
      ringGroup.add(torus);

      // Radial angle pointer needle
      const needle = new THREE.Mesh(
        new THREE.BoxGeometry(0.06, radius * 0.92, 0.06),
        new THREE.MeshBasicMaterial({ color: 0xfef08a })
      );
      needle.position.y = radius * 0.46;
      ringGroup.add(needle);

      const tip = new THREE.Mesh(
        new THREE.SphereGeometry(0.09, 12, 12),
        new THREE.MeshBasicMaterial({ color: 0xffffff })
      );
      tip.position.y = radius;
      ringGroup.add(tip);

      station.add(ringGroup);
      return ringGroup;
    }

    const ring0 = makeAngleRing(1.12, primaryHex);
    const ring1 = makeAngleRing(1.42, secondaryHex);
    ring1.rotation.y = 0.22;

    const label = makeLabelSprite(THREE, labelText, {
      fontSize: 38,
      borderColor: primaryHex === 0x38bdf8 ? 'rgba(56,189,248,0.85)' : 'rgba(236,72,153,0.85)',
      scaleX: 2.5,
      scaleY: 0.58,
    });
    label.position.set(0, -1.05, 0);
    station.add(label);

    group.add(station);
    return { station, core, ring0, ring1, theta0, theta1 };
  }

  const alice = createStation(-4.5, 0x38bdf8, 0x22d3ee, 'ALICE (x = -4.5)', angles.a0, angles.a1);
  const bob = createStation(4.5, 0xec4899, 0xc084fc, 'BOB (x = +4.5)', angles.b0, angles.b1);

  // Entanglement double-helix beam |Phi+> connecting Alice (-4.5) and Bob (+4.5)
  const helixGroup = new THREE.Group();
  helixGroup.position.y = -0.1;
  const HELIX_PTS = 90;
  const helixStrands = [];
  for (let sIdx = 0; sIdx < 2; sIdx++) {
    const pts = [];
    for (let i = 0; i < HELIX_PTS; i++) {
      const u = i / (HELIX_PTS - 1);
      const x = lerp(-4.5, 4.5, u);
      const ang = u * Math.PI * 8 + sIdx * Math.PI;
      const y = 0.22 * Math.sin(ang);
      const z = 0.22 * Math.cos(ang);
      pts.push(new THREE.Vector3(x, y, z));
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const geo = new THREE.TubeGeometry(curve, 96, 0.032, 8, false);
    const mat = new THREE.MeshBasicMaterial({
      color: sIdx === 0 ? 0xa855f7 : 0x38bdf8,
      transparent: true,
      opacity: 0.85,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    const mesh = new THREE.Mesh(geo, mat);
    helixGroup.add(mesh);
    helixStrands.push(mesh);
  }
  group.add(helixGroup);

  const bellLabel = makeLabelSprite(THREE, '|Φ+⟩ ENTANGLEMENT CHANNEL', {
    fontSize: 32,
    color: '#f3e8ff',
    borderColor: 'rgba(168, 85, 247, 0.85)',
    scaleX: 3.1,
    scaleY: 0.62,
  });
  bellLabel.position.set(0, -0.78, 0.2);
  group.add(bellLabel);

  // Central Holographic 3D Scoreboard (x = 0, z = -1.2)
  const boardGroup = new THREE.Group();
  boardGroup.position.set(0, -1.8, -1.2);

  // Scoreboard height mapping: S in [0, 3.0] -> y in [0, 4.2]
  const S_MAX_DISPLAY = 3.0;
  const BOARD_H = 4.2;
  const sToY = (s) => (s / S_MAX_DISPLAY) * BOARD_H;

  const backPanel = new THREE.Mesh(
    new THREE.PlaneGeometry(4.6, BOARD_H + 0.6),
    new THREE.MeshBasicMaterial({
      color: 0x071326,
      transparent: true,
      opacity: 0.72,
      side: THREE.DoubleSide,
    })
  );
  backPanel.position.set(0, BOARD_H / 2 + 0.1, -0.35);
  boardGroup.add(backPanel);

  // Glowing Amber Horizontal Classical Barrier Plane at S = 2.00 (75%)
  const barrierY = sToY(2.0);
  const barrierPlane = new THREE.Mesh(
    new THREE.BoxGeometry(4.8, 0.055, 1.35),
    new THREE.MeshBasicMaterial({
      color: 0xf59e0b,
      transparent: true,
      opacity: 0.52,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    })
  );
  barrierPlane.position.set(0, barrierY, 0);
  boardGroup.add(barrierPlane);

  const barrierEdge = new THREE.LineSegments(
    new THREE.EdgesGeometry(new THREE.BoxGeometry(4.82, 0.06, 1.37)),
    new THREE.LineBasicMaterial({ color: 0xfbbf24 })
  );
  barrierEdge.position.copy(barrierPlane.position);
  boardGroup.add(barrierEdge);

  const barrierLabel = makeLabelSprite(THREE, 'CLASSICAL BARRIER  S = 2.00 (75%)', {
    fontSize: 30,
    color: '#fef3c7',
    borderColor: 'rgba(245, 158, 11, 0.9)',
    scaleX: 3.3,
    scaleY: 0.56,
  });
  barrierLabel.position.set(-1.35, barrierY + 0.42, 0.65);
  boardGroup.add(barrierLabel);

  // Classical LHV Bar (left, amber, rises to S = 2.00)
  const classicalGeo = new THREE.BoxGeometry(0.85, 1.0, 0.75);
  classicalGeo.translate(0, 0.5, 0);
  const classicalBar = new THREE.Mesh(
    classicalGeo,
    new THREE.MeshStandardMaterial({
      color: 0xf59e0b,
      emissive: 0xd97706,
      emissiveIntensity: 0.55,
      roughness: 0.3,
    })
  );
  classicalBar.position.set(-1.0, 0, 0);
  boardGroup.add(classicalBar);

  // Quantum Tsirelson Bar (right, glowing cyan, rises to S = 2.8284)
  const quantumGeo = new THREE.BoxGeometry(0.95, 1.0, 0.85);
  quantumGeo.translate(0, 0.5, 0);
  const quantumMat = new THREE.MeshStandardMaterial({
    color: 0x22d3ee,
    emissive: 0x06b6d4,
    emissiveIntensity: 0.85,
    roughness: 0.2,
    metalness: 0.15,
  });
  const quantumBar = new THREE.Mesh(quantumGeo, quantumMat);
  quantumBar.position.set(1.0, 0, 0);
  boardGroup.add(quantumBar);

  const quantumLabel = makeLabelSprite(
    THREE,
    `QUANTUM  S = ${targetS.toFixed(4)} (${(targetPWin * 100).toFixed(1)}%)`,
    {
      fontSize: 31,
      color: '#cffafe',
      borderColor: 'rgba(34, 211, 238, 0.95)',
      scaleX: 3.4,
      scaleY: 0.6,
    }
  );
  quantumLabel.position.set(1.0, sToY(targetS) + 0.48, 0.45);
  boardGroup.add(quantumLabel);

  // Shockwave ring when Quantum bar shatters past S = 2.00
  const shatterRingMat = new THREE.MeshBasicMaterial({
    color: 0x67e8f9,
    transparent: true,
    opacity: 0,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const shatterRing = new THREE.Mesh(new THREE.RingGeometry(0.5, 0.72, 48), shatterRingMat);
  shatterRing.rotation.x = Math.PI / 2;
  shatterRing.position.set(1.0, barrierY + 0.04, 0);
  boardGroup.add(shatterRing);

  group.add(boardGroup);

  function update(localT, elapsed, camera) {
    const t = clamp(localT, 0, 1);

    // 1. Alice & Bob angle rings spin and lock to Tsirelson angles
    const lockProg = smoothstep(0.08, 0.44, t);
    for (const st of [alice, bob]) {
      st.core.rotation.y = elapsed * 1.4;
      st.core.rotation.x = elapsed * 0.7;
      // Start with extra spin (2*PI) and settle onto exact learned angle
      st.ring0.rotation.z = lerp(st.theta0 - Math.PI * 2.0, st.theta0, lockProg);
      st.ring1.rotation.z = lerp(st.theta1 + Math.PI * 2.0, st.theta1, lockProg);
    }

    // 2. Animate |Phi+> entanglement helix rotation
    helixGroup.rotation.x = elapsed * 3.2;
    const pulse = 0.75 + 0.25 * Math.sin(elapsed * 5.0);
    helixStrands[0].material.opacity = 0.65 + 0.3 * pulse;
    helixStrands[1].material.opacity = 0.65 + 0.3 * (1.0 - pulse);

    // 3. Scoreboard bars rise
    const barRise = smoothstep(0.14, 0.72, t);
    const curClassicalS = 2.0 * smoothstep(0.10, 0.48, t);
    const curQuantumS = targetS * barRise;

    classicalBar.scale.y = Math.max(0.01, sToY(curClassicalS));
    quantumBar.scale.y = Math.max(0.01, sToY(curQuantumS));

    const crossed = curQuantumS > 2.0;
    quantumMat.emissiveIntensity = crossed ? 1.15 + 0.25 * Math.sin(elapsed * 8.0) : 0.65;

    // Shatter shockwave when crossing S = 2.00 (around t ~ 0.52)
    const shatterT = clamp((t - 0.50) / 0.28, 0, 1);
    if (shatterT > 0 && shatterT < 1) {
      shatterRing.scale.setScalar(1.0 + shatterT * 3.6);
      shatterRingMat.opacity = (1.0 - shatterT) * 0.85;
    } else {
      shatterRingMat.opacity = 0;
    }

    quantumLabel.material.opacity = smoothstep(0.55, 0.75, t);

    if (camera) {
      const swayX = Math.sin(t * Math.PI * 0.8 - 0.35) * 1.4;
      camera.position.set(swayX, lerp(2.2, 2.7, t), lerp(11.6, 10.6, t));
      camera.lookAt(0, 0.35, -0.35);
    }
  }

  return { group, update };
}
