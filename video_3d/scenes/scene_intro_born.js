// Scene 0 (Intro Quantum Core) & Scene 1 (Everett Multiverse & Zurek Envariance Born Tree)

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function smoothstep(edge0, edge1, x) {
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

function makeLimb(THREE, p0, p1, radiusTop, radiusBot, material) {
  const dir = new THREE.Vector3().subVectors(p1, p0);
  const len = dir.length();
  const geom = new THREE.CylinderGeometry(radiusTop, radiusBot, len, 12, 1);
  // Shift cylinder so base is at origin and tip is at +Y
  geom.translate(0, len * 0.5, 0);
  const mesh = new THREE.Mesh(geom, material);
  mesh.position.copy(p0);
  const up = new THREE.Vector3(0, 1, 0);
  if (len > 1e-6) {
    mesh.quaternion.setFromUnitVectors(up, dir.clone().normalize());
  }
  mesh.userData.fullLength = len;
  return mesh;
}

export function createIntroScene(THREE, data) {
  const group = new THREE.Group();

  // Self-contained lighting
  const ambient = new THREE.AmbientLight(0x94a3b8, 0.9);
  group.add(ambient);

  const keyLight = new THREE.PointLight(0x38bdf8, 4.5, 25);
  keyLight.position.set(4.5, 4.0, 4.5);
  group.add(keyLight);

  const rimLight = new THREE.PointLight(0xa855f7, 3.8, 25);
  rimLight.position.set(-4.5, -3.0, 3.5);
  group.add(rimLight);

  const coreLight = new THREE.PointLight(0x22d3ee, 3.2, 12);
  coreLight.position.set(0, 0, 0);
  group.add(coreLight);

  // Outer rotating glowing glass cube
  const cubeGroup = new THREE.Group();
  group.add(cubeGroup);

  const cubeGeom = new THREE.BoxGeometry(2.5, 2.5, 2.5);
  const glassMat = new THREE.MeshPhysicalMaterial({
    color: 0x0ea5e9,
    emissive: 0x082f49,
    emissiveIntensity: 0.45,
    roughness: 0.12,
    metalness: 0.1,
    transmission: 0.65,
    transparent: true,
    opacity: 0.32,
    ior: 1.45,
    thickness: 0.6,
    side: THREE.DoubleSide,
    depthWrite: false,
  });
  const glassCube = new THREE.Mesh(cubeGeom, glassMat);
  cubeGroup.add(glassCube);

  const edgesGeom = new THREE.EdgesGeometry(cubeGeom);
  const edgesMat = new THREE.LineBasicMaterial({
    color: 0x38bdf8,
    transparent: true,
    opacity: 0.9,
  });
  const cubeWire = new THREE.LineSegments(edgesGeom, edgesMat);
  cubeGroup.add(cubeWire);

  // Corner luminous nodes on the cube
  const cornerGeom = new THREE.SphereGeometry(0.065, 12, 12);
  const cornerMat = new THREE.MeshBasicMaterial({ color: 0x7dd3fc });
  const half = 1.25;
  for (const sx of [-1, 1]) {
    for (const sy of [-1, 1]) {
      for (const sz of [-1, 1]) {
        const corner = new THREE.Mesh(cornerGeom, cornerMat);
        corner.position.set(sx * half, sy * half, sz * half);
        cubeGroup.add(corner);
      }
    }
  }

  // Inner luminous quantum core
  const coreGroup = new THREE.Group();
  group.add(coreGroup);

  const coreGeom = new THREE.IcosahedronGeometry(0.56, 3);
  const coreMat = new THREE.MeshStandardMaterial({
    color: 0x67e8f9,
    emissive: 0x06b6d4,
    emissiveIntensity: 1.65,
    roughness: 0.18,
    metalness: 0.25,
  });
  const coreMesh = new THREE.Mesh(coreGeom, coreMat);
  coreGroup.add(coreMesh);

  const innerShellGeom = new THREE.IcosahedronGeometry(0.76, 1);
  const innerShellMat = new THREE.MeshBasicMaterial({
    color: 0xc084fc,
    wireframe: true,
    transparent: true,
    opacity: 0.55,
  });
  const innerShell = new THREE.Mesh(innerShellGeom, innerShellMat);
  coreGroup.add(innerShell);

  // 3 orthogonal phase rings
  const ringColors = [0x22d3ee, 0x34d399, 0xc084fc];
  const ringRadii = [1.58, 1.72, 1.86];
  const rings = [];
  for (let i = 0; i < 3; i++) {
    const rGeom = new THREE.TorusGeometry(ringRadii[i], 0.026, 16, 96);
    const rMat = new THREE.MeshStandardMaterial({
      color: ringColors[i],
      emissive: ringColors[i],
      emissiveIntensity: 1.35,
      roughness: 0.2,
      metalness: 0.6,
    });
    const ring = new THREE.Mesh(rGeom, rMat);
    if (i === 1) ring.rotation.x = Math.PI / 2;
    if (i === 2) ring.rotation.y = Math.PI / 2;
    group.add(ring);
    rings.push(ring);
  }

  // Floating particle halo
  const particleCount = 320;
  const positions = new Float32Array(particleCount * 3);
  const colors = new Float32Array(particleCount * 3);
  const baseParticles = [];
  const palette = [
    new THREE.Color(0x38bdf8),
    new THREE.Color(0x34d399),
    new THREE.Color(0xc084fc),
    new THREE.Color(0xfbbf24),
  ];

  for (let i = 0; i < particleCount; i++) {
    // Deterministic Fibonacci-like distribution
    const u = (i + 0.5) / particleCount;
    const phi = Math.acos(1 - 2 * u);
    const theta = Math.PI * (1 + Math.sqrt(5)) * i;
    const radius = 2.25 + 1.45 * ((i * 73) % 100) / 100;
    const speed = 0.22 + 0.35 * (((i * 37) % 100) / 100);
    const bobAmp = 0.08 + 0.14 * (((i * 19) % 100) / 100);
    baseParticles.push({ phi, theta, radius, speed, bobAmp, phase: i * 0.31 });

    const c = palette[i % palette.length];
    colors[i * 3] = c.r;
    colors[i * 3 + 1] = c.g;
    colors[i * 3 + 2] = c.b;
  }

  const particleGeom = new THREE.BufferGeometry();
  particleGeom.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  particleGeom.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  const particleMat = new THREE.PointsMaterial({
    size: 0.065,
    vertexColors: true,
    transparent: true,
    opacity: 0.88,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const particleCloud = new THREE.Points(particleGeom, particleMat);
  group.add(particleCloud);

  // Subtle metric-reactive halo scale from data if available
  const chshS = data?.phase5?.learned_chsh?.S ?? 2.8284;
  const energyBoost = clamp(chshS / 2.8284, 0.85, 1.15);

  function update(localT, elapsed, camera) {
    const t = elapsed;

    // Cube rotation
    cubeGroup.rotation.x = t * 0.32 + 0.35;
    cubeGroup.rotation.y = t * 0.48;
    cubeGroup.rotation.z = Math.sin(t * 0.4) * 0.18;

    // Core pulse
    const pulse = (1.0 + 0.12 * Math.sin(t * 3.2)) * energyBoost;
    coreMesh.scale.setScalar(pulse);
    coreMesh.rotation.y = -t * 0.7;
    coreMesh.rotation.x = t * 0.4;
    innerShell.rotation.y = t * 0.9;
    innerShell.rotation.z = -t * 0.55;
    coreLight.intensity = 2.8 + 1.1 * Math.sin(t * 3.2);

    // Phase rings
    rings[0].rotation.z = t * 0.65;
    rings[0].rotation.x = 0.4 + Math.sin(t * 0.5) * 0.35;

    rings[1].rotation.x = Math.PI / 2 + t * 0.45;
    rings[1].rotation.y = t * 0.55;

    rings[2].rotation.y = Math.PI / 2 - t * 0.6;
    rings[2].rotation.z = t * 0.38;

    // Particle halo deterministic orbit
    const posAttr = particleGeom.getAttribute('position');
    for (let i = 0; i < particleCount; i++) {
      const p = baseParticles[i];
      const ang = p.theta + t * p.speed;
      const r = p.radius + Math.sin(t * 1.4 + p.phase) * p.bobAmp;
      const x = r * Math.sin(p.phi) * Math.cos(ang);
      const y = r * Math.cos(p.phi) + Math.cos(t * 1.1 + p.phase) * 0.12;
      const z = r * Math.sin(p.phi) * Math.sin(ang);
      posAttr.setXYZ(i, x, y, z);
    }
    posAttr.needsUpdate = true;

    // Smooth orbiting camera
    if (camera && !camera.userData?.manualOrbit) {
      const camAngle = localT * Math.PI * 0.85 - 0.35;
      const camRadius = 6.2 - 0.5 * Math.sin(localT * Math.PI);
      camera.position.set(
        Math.sin(camAngle) * camRadius,
        1.15 + 0.55 * Math.sin(localT * Math.PI * 2),
        Math.cos(camAngle) * camRadius
      );
      camera.lookAt(0, 0, 0);
    }
  }

  return { group, update };
}

export function createBornTreeScene(THREE, data) {
  const group = new THREE.Group();

  // Lighting
  const ambient = new THREE.AmbientLight(0x94a3b8, 0.95);
  group.add(ambient);

  const dirLight = new THREE.DirectionalLight(0xffffff, 1.4);
  dirLight.position.set(3, 6, 5);
  group.add(dirLight);

  const cyanLight = new THREE.PointLight(0x22d3ee, 3.2, 20);
  cyanLight.position.set(0, 2.2, 3.0);
  group.add(cyanLight);

  const emeraldLight = new THREE.PointLight(0x10b981, 2.8, 18);
  emeraldLight.position.set(0, -0.5, 2.5);
  group.add(emeraldLight);

  // Materials
  const trunkMat = new THREE.MeshStandardMaterial({
    color: 0xe2e8f0,
    emissive: 0x38bdf8,
    emissiveIntensity: 0.55,
    roughness: 0.3,
  });

  const redBranchMat = new THREE.MeshStandardMaterial({
    color: 0xf87171,
    emissive: 0xef4444,
    emissiveIntensity: 1.1,
    roughness: 0.25,
    transparent: true,
    opacity: 1.0,
  });

  const redBarMat = new THREE.MeshStandardMaterial({
    color: 0xfca5a5,
    emissive: 0xdc2626,
    emissiveIntensity: 0.9,
    transparent: true,
    opacity: 0.9,
  });

  const emeraldBranchMat = new THREE.MeshStandardMaterial({
    color: 0x34d399,
    emissive: 0x10b981,
    emissiveIntensity: 1.05,
    roughness: 0.22,
    transparent: true,
    opacity: 0.95,
  });

  const emeraldNodeMat = new THREE.MeshStandardMaterial({
    color: 0x6ee7b7,
    emissive: 0x10b981,
    emissiveIntensity: 1.6,
    roughness: 0.15,
    transparent: true,
    opacity: 1.0,
  });

  // Root trunk
  const rootPos = new THREE.Vector3(0, -2.55, 0);
  const splitPos = new THREE.Vector3(0, -1.55, 0);
  const trunk = makeLimb(THREE, rootPos, splitPos, 0.08, 0.12, trunkMat);
  group.add(trunk);

  const splitNode = new THREE.Mesh(
    new THREE.SphereGeometry(0.14, 16, 16),
    new THREE.MeshStandardMaterial({
      color: 0x7dd3fc,
      emissive: 0x0ea5e9,
      emissiveIntensity: 1.5,
    })
  );
  splitNode.position.copy(splitPos);
  group.add(splitNode);

  // Naive 2-branch red splitting (localT = 0..0.42)
  const naiveGroup = new THREE.Group();
  group.add(naiveGroup);

  const naiveTargets = [
    new THREE.Vector3(-1.45, -0.35, 0),
    new THREE.Vector3(1.45, -0.35, 0),
  ];
  const naiveLimbs = [];
  const naiveNodes = [];
  const naiveBars = [];

  for (const tgt of naiveTargets) {
    const limb = makeLimb(THREE, splitPos, tgt, 0.055, 0.075, redBranchMat);
    naiveGroup.add(limb);
    naiveLimbs.push(limb);

    const node = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 16), redBranchMat);
    node.position.copy(tgt);
    naiveGroup.add(node);
    naiveNodes.push(node);

    // 1/2 flat bar above each red node
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.14, 0.14), redBarMat);
    bar.position.set(tgt.x, tgt.y + 0.34, 0);
    naiveGroup.add(bar);
    naiveBars.push(bar);
  }

  // 16 emerald Zurek equal-norm micro-branches (localT = 0.42..1.0)
  const zurekGroup = new THREE.Group();
  group.add(zurekGroup);

  const microLimbs = [];
  const microNodes = [];
  const microBars = [];

  // 2 macro-branches -> 4 -> 16 leaves, or 16 branches fanning cleanly from the 2 macro hubs
  const hubTargets = [
    new THREE.Vector3(-1.45, -0.55, 0),
    new THREE.Vector3(1.45, -0.55, 0),
  ];
  const hubLimbs = [];
  const hubNodes = [];
  for (const hub of hubTargets) {
    const hLimb = makeLimb(THREE, splitPos, hub, 0.05, 0.07, emeraldBranchMat);
    zurekGroup.add(hLimb);
    hubLimbs.push(hLimb);

    const hNode = new THREE.Mesh(new THREE.SphereGeometry(0.1, 14, 14), emeraldNodeMat);
    hNode.position.copy(hub);
    zurekGroup.add(hNode);
    hubNodes.push(hNode);
  }

  for (let i = 0; i < 16; i++) {
    const hubIdx = i < 8 ? 0 : 1;
    const localIdx = i % 8;
    const hubPos = hubTargets[hubIdx];
    const xSpread = -3.1 + (i / 15) * 6.2;
    const zOffset = ((localIdx % 2 === 0 ? 1 : -1) * (0.28 + 0.38 * Math.sin((localIdx / 7) * Math.PI)));
    const leafPos = new THREE.Vector3(xSpread, 0.65, zOffset);

    const mLimb = makeLimb(THREE, hubPos, leafPos, 0.022, 0.036, emeraldBranchMat);
    zurekGroup.add(mLimb);
    microLimbs.push(mLimb);

    const mNode = new THREE.Mesh(new THREE.SphereGeometry(0.068, 12, 12), emeraldNodeMat);
    mNode.position.copy(leafPos);
    zurekGroup.add(mNode);
    microNodes.push(mNode);

    // Equal-norm 1/sqrt(16) bar above each leaf
    const mBar = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.24, 0.12), emeraldNodeMat);
    mBar.position.set(leafPos.x, leafPos.y + 0.24, leafPos.z);
    zurekGroup.add(mBar);
    microBars.push(mBar);
  }

  // Luminous cyan 3D cos^2(theta/2) curve ribbon above the tree
  const zurekData = data?.phase1?.phase1a?.zurek_envariance;
  const thetas = Array.isArray(zurekData?.thetas) && zurekData.thetas.length > 4
    ? zurekData.thetas
    : Array.from({ length: 65 }, (_, idx) => (idx / 64) * Math.PI);
  const probs = Array.isArray(zurekData?.learned_bets) && zurekData.learned_bets.length === thetas.length
    ? zurekData.learned_bets
    : thetas.map((th) => Math.cos(th * 0.5) ** 2);

  const curvePts = thetas.map((th, idx) => {
    const u = idx / (thetas.length - 1);
    const x = -3.15 + u * 6.3;
    const p = clamp(probs[idx] ?? Math.cos(th * 0.5) ** 2, 0, 1);
    const y = 1.35 + p * 1.45;
    const z = 0.2 * Math.sin(u * Math.PI);
    return new THREE.Vector3(x, y, z);
  });

  const bornCurve = new THREE.CatmullRomCurve3(curvePts);
  const tubularSegments = 128;
  const radialSegments = 12;
  const tubeGeom = new THREE.TubeGeometry(bornCurve, tubularSegments, 0.055, radialSegments, false);
  const totalIndexCount = tubeGeom.index ? tubeGeom.index.count : tubeGeom.attributes.position.count;
  const tubeMat = new THREE.MeshStandardMaterial({
    color: 0x22d3ee,
    emissive: 0x06b6d4,
    emissiveIntensity: 1.55,
    roughness: 0.15,
    metalness: 0.3,
  });
  const bornRibbon = new THREE.Mesh(tubeGeom, tubeMat);
  group.add(bornRibbon);

  // Subtle baseline axis for the Born curve
  const axisGeom = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(-3.25, 1.35, 0),
    new THREE.Vector3(3.25, 1.35, 0),
  ]);
  const axisLine = new THREE.Line(
    axisGeom,
    new THREE.LineBasicMaterial({ color: 0x475569, transparent: true, opacity: 0.65 })
  );
  group.add(axisLine);

  // Glowing tracer sphere riding the Born curve tip
  const tracer = new THREE.Mesh(
    new THREE.SphereGeometry(0.11, 16, 16),
    new THREE.MeshBasicMaterial({ color: 0x67e8f9 })
  );
  group.add(tracer);

  function update(localT, elapsed, camera) {
    // Phase 1: Naive red 2-branch splitting (0 .. 0.42)
    const naiveGrow = smoothstep(0.02, 0.28, localT);
    const naiveFade = 1.0 - 0.72 * smoothstep(0.42, 0.62, localT);
    redBranchMat.opacity = naiveFade;
    redBarMat.opacity = 0.9 * naiveFade;

    for (let i = 0; i < naiveLimbs.length; i++) {
      naiveLimbs[i].scale.set(1, Math.max(0.001, naiveGrow), 1);
      naiveNodes[i].scale.setScalar(smoothstep(0.15, 0.3, localT));
      naiveBars[i].scale.set(1, smoothstep(0.22, 0.38, localT), 1);
    }

    // Phase 2: 16 emerald Zurek micro-branches (0.42 .. 1.0)
    const hubGrow = smoothstep(0.40, 0.54, localT);
    const leafGrow = smoothstep(0.48, 0.74, localT);
    const barGrow = smoothstep(0.65, 0.85, localT);

    for (let i = 0; i < hubLimbs.length; i++) {
      hubLimbs[i].visible = hubGrow > 0.01;
      hubLimbs[i].scale.set(1, Math.max(0.001, hubGrow), 1);
      hubNodes[i].visible = hubGrow > 0.2;
      hubNodes[i].scale.setScalar(hubGrow);
    }

    for (let i = 0; i < 16; i++) {
      const stagger = (i / 16) * 0.12;
      const g = smoothstep(0.46 + stagger, 0.72 + stagger, localT);
      microLimbs[i].visible = g > 0.01;
      microLimbs[i].scale.set(1, Math.max(0.001, g), 1);
      microNodes[i].visible = g > 0.2;
      microNodes[i].scale.setScalar(g);
      microBars[i].visible = barGrow > 0.01;
      microBars[i].scale.set(1, Math.max(0.001, barGrow * (1 + 0.08 * Math.sin(elapsed * 3 + i))), 1);
    }

    // Luminous cyan cos^2(theta/2) curve ribbon draws in from localT = 0.42 -> 0.96
    const curveProgress = smoothstep(0.42, 0.96, localT);
    const drawCount = Math.floor(curveProgress * totalIndexCount);
    tubeGeom.setDrawRange(0, drawCount);
    bornRibbon.visible = drawCount > 0;

    if (curveProgress > 0.01) {
      tracer.visible = true;
      const pt = bornCurve.getPointAt(clamp(curveProgress, 0, 1));
      tracer.position.copy(pt);
      tracer.scale.setScalar(0.9 + 0.2 * Math.sin(elapsed * 5));
    } else {
      tracer.visible = false;
    }

    // Gentle camera motion
    if (camera && !camera.userData?.manualOrbit) {
      const camX = Math.sin((localT - 0.5) * 0.7) * 1.35;
      const camY = 0.55 + 0.25 * Math.sin(localT * Math.PI);
      camera.position.set(camX, camY, 7.9);
      camera.lookAt(0, 0.25, 0);
    }
  }

  return { group, update };
}
