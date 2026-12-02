// Scene 2 (Quantum Darwinism Bloch Sphere & Redundancy) & Scene 3 (Wigner's Friend & Axiom Pillars)

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function smoothstep(edge0, edge1, x) {
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

function createVectorArrow(THREE, colorHex, emissiveHex) {
  const arrowGroup = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({
    color: colorHex,
    emissive: emissiveHex,
    emissiveIntensity: 1.4,
    roughness: 0.2,
    metalness: 0.3,
  });

  const shaftLen = 1.28;
  const shaft = new THREE.Mesh(
    new THREE.CylinderGeometry(0.036, 0.036, shaftLen, 12),
    mat
  );
  shaft.position.y = shaftLen * 0.5;
  arrowGroup.add(shaft);

  const head = new THREE.Mesh(new THREE.ConeGeometry(0.11, 0.28, 16), mat);
  head.position.y = shaftLen + 0.12;
  arrowGroup.add(head);

  return arrowGroup;
}

function createLabelSprite(THREE, text, colorCss) {
  if (typeof document === 'undefined') return null;
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 64;
  const ctx = canvas.getContext('2d');
  if (!ctx) return null;

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = 'rgba(15, 23, 42, 0.72)';
  ctx.strokeStyle = colorCss;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.roundRect(8, 8, 240, 48, 12);
  ctx.fill();
  ctx.stroke();

  ctx.font = 'bold 24px Inter, Segoe UI, sans-serif';
  ctx.fillStyle = '#f8fafc';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 128, 33);

  const tex = new THREE.CanvasTexture(canvas);
  const mat = new THREE.SpriteMaterial({
    map: tex,
    transparent: true,
    depthWrite: false,
  });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(1.18, 0.3, 1);
  return sprite;
}

export function createDarwinismScene(THREE, data) {
  const group = new THREE.Group();

  // Lighting
  group.add(new THREE.AmbientLight(0x94a3b8, 0.95));
  const keyLight = new THREE.PointLight(0x38bdf8, 3.8, 25);
  keyLight.position.set(3.5, 4.5, 5.0);
  group.add(keyLight);

  const emLight = new THREE.PointLight(0x10b981, 3.0, 20);
  emLight.position.set(-4.0, -2.0, 3.5);
  group.add(emLight);

  // Extract data with analytic fallbacks
  const sweep = Array.isArray(data?.phase2?.coupling_sweep)
    ? data.phase2.coupling_sweep
    : [];
  const lastEntry = sweep.length > 0 ? sweep[sweep.length - 1] : null;
  const nTrueRaw = Array.isArray(lastEntry?.n_true) && lastEntry.n_true.length === 3
    ? lastEntry.n_true
    : [0.57735, 0.57735, 0.57735];
  const nTrueVec = new THREE.Vector3(nTrueRaw[0], nTrueRaw[1], nTrueRaw[2]).normalize();

  const curveData = Array.isArray(lastEntry?.darwinism_curve) && lastEntry.darwinism_curve.length >= 6
    ? lastEntry.darwinism_curve.slice(1, 7)
    : [1, 2, 3, 4, 5, 6].map((k) => ({
        fragment_size: k,
        mutual_info_bits: k === 6 ? 2.0 : 1.0,
      }));

  // Bloch sphere assembly on the left
  const blochGroup = new THREE.Group();
  blochGroup.position.set(-1.15, 0.1, 0);
  group.add(blochGroup);

  const sphereRadius = 1.55;
  const glassSphere = new THREE.Mesh(
    new THREE.SphereGeometry(sphereRadius, 36, 28),
    new THREE.MeshPhysicalMaterial({
      color: 0x0ea5e9,
      emissive: 0x082f49,
      emissiveIntensity: 0.35,
      roughness: 0.12,
      metalness: 0.05,
      transparent: true,
      opacity: 0.2,
      side: THREE.DoubleSide,
      depthWrite: false,
    })
  );
  blochGroup.add(glassSphere);

  // Wireframe meridians
  const wireSphere = new THREE.Mesh(
    new THREE.SphereGeometry(sphereRadius * 1.005, 16, 12),
    new THREE.MeshBasicMaterial({
      color: 0x38bdf8,
      wireframe: true,
      transparent: true,
      opacity: 0.22,
    })
  );
  blochGroup.add(wireSphere);

  // Bright equator ring
  const eqRing = new THREE.Mesh(
    new THREE.TorusGeometry(sphereRadius * 1.01, 0.016, 10, 72),
    new THREE.MeshBasicMaterial({
      color: 0x7dd3fc,
      transparent: true,
      opacity: 0.65,
    })
  );
  eqRing.rotation.x = Math.PI / 2;
  blochGroup.add(eqRing);

  // XYZ axes inside Bloch sphere
  const axisMat = new THREE.LineBasicMaterial({
    color: 0x64748b,
    transparent: true,
    opacity: 0.65,
  });
  const axisLen = sphereRadius * 1.18;
  const axesCoords = [
    [new THREE.Vector3(-axisLen, 0, 0), new THREE.Vector3(axisLen, 0, 0)],
    [new THREE.Vector3(0, -axisLen, 0), new THREE.Vector3(0, axisLen, 0)],
    [new THREE.Vector3(0, 0, -axisLen), new THREE.Vector3(0, 0, axisLen)],
  ];
  for (const pts of axesCoords) {
    blochGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), axisMat));
  }

  // Two 3D arrow vectors inside Bloch sphere: n_true (emerald) & n_learned (cyan)
  const upVec = new THREE.Vector3(0, 1, 0);
  const trueQuat = new THREE.Quaternion().setFromUnitVectors(upVec, nTrueVec);

  const arrowTrue = createVectorArrow(THREE, 0x34d399, 0x10b981);
  arrowTrue.quaternion.copy(trueQuat);
  blochGroup.add(arrowTrue);

  // Misaligned start vector (~115 deg away)
  const misVec = new THREE.Vector3(-0.75, -0.45, 0.48).normalize();
  const misQuat = new THREE.Quaternion().setFromUnitVectors(upVec, misVec);
  const arrowLearned = createVectorArrow(THREE, 0x22d3ee, 0x06b6d4);
  arrowLearned.quaternion.copy(misQuat);
  blochGroup.add(arrowLearned);

  // 6 glowing environment photon spheres expanding radially outward as g grows 0 -> pi/4
  const photonCount = 6;
  const photons = [];
  const photonLines = [];
  const photonGeom = new THREE.SphereGeometry(0.13, 16, 16);
  const photonMat = new THREE.MeshStandardMaterial({
    color: 0xfbbf24,
    emissive: 0xf59e0b,
    emissiveIntensity: 1.5,
    roughness: 0.2,
  });
  const linkMat = new THREE.LineBasicMaterial({
    color: 0xfbbf24,
    transparent: true,
    opacity: 0.55,
  });

  const photonDirs = [];
  for (let i = 0; i < photonCount; i++) {
    const phi = (i / photonCount) * Math.PI * 2;
    const elev = ((i % 2 === 0 ? 1 : -1) * 0.42);
    const dir = new THREE.Vector3(
      Math.cos(phi) * Math.cos(elev),
      Math.sin(elev),
      Math.sin(phi) * Math.cos(elev)
    ).normalize();
    photonDirs.push(dir);

    const pMesh = new THREE.Mesh(photonGeom, photonMat);
    blochGroup.add(pMesh);
    photons.push(pMesh);

    const lineGeom = new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(0, 0, 0),
      dir.clone().multiplyScalar(0.5),
    ]);
    const line = new THREE.Line(lineGeom, linkMat);
    blochGroup.add(line);
    photonLines.push(line);
  }

  // 3D miniature redundancy bar chart on the right
  const chartGroup = new THREE.Group();
  chartGroup.position.set(2.35, -1.15, 0);
  group.add(chartGroup);

  const basePlate = new THREE.Mesh(
    new THREE.BoxGeometry(2.5, 0.08, 0.8),
    new THREE.MeshStandardMaterial({
      color: 0x1e293b,
      roughness: 0.4,
      metalness: 0.5,
    })
  );
  basePlate.position.set(0, -0.04, 0);
  chartGroup.add(basePlate);

  // 1.0 bit threshold plane
  const threshPlane = new THREE.Mesh(
    new THREE.BoxGeometry(2.45, 0.02, 0.72),
    new THREE.MeshBasicMaterial({
      color: 0x34d399,
      transparent: true,
      opacity: 0.55,
    })
  );
  const oneBitHeight = 1.25;
  threshPlane.position.set(0, oneBitHeight, 0);
  chartGroup.add(threshPlane);

  const bars = [];
  const barHeights = curveData.map((d) => clamp(d.mutual_info_bits ?? 1.0, 0.05, 2.0) * oneBitHeight);
  for (let i = 0; i < 6; i++) {
    const bGeom = new THREE.BoxGeometry(0.24, 1.0, 0.24);
    bGeom.translate(0, 0.5, 0);
    const isFull = i === 5;
    const bMat = new THREE.MeshStandardMaterial({
      color: isFull ? 0x34d399 : 0x22d3ee,
      emissive: isFull ? 0x10b981 : 0x06b6d4,
      emissiveIntensity: 1.25,
      roughness: 0.25,
    });
    const bar = new THREE.Mesh(bGeom, bMat);
    bar.position.set(-0.95 + i * 0.38, 0, 0);
    chartGroup.add(bar);
    bars.push(bar);
  }

  const chartLabel = createLabelSprite(THREE, 'I(S:E_k) -> 1.0 bit', '#22d3ee');
  if (chartLabel) {
    chartLabel.position.set(0, 2.75, 0);
    chartGroup.add(chartLabel);
  }

  function update(localT, elapsed, camera) {
    // Coupling g grows 0 -> pi/4
    const gProgress = smoothstep(0.05, 0.85, localT);

    // Align n_learned smoothly to n_true (locks at 1.0000)
    const alignProgress = smoothstep(0.08, 0.76, localT);
    arrowLearned.quaternion.slerpQuaternions(misQuat, trueQuat, alignProgress);

    // Pulse n_true gently
    const truePulse = 1.0 + 0.04 * Math.sin(elapsed * 4.0);
    arrowTrue.scale.setScalar(truePulse);

    // Expand 6 environment photons radially outward
    const photonRadius = 0.55 + gProgress * 2.25;
    for (let i = 0; i < photonCount; i++) {
      const dir = photonDirs[i];
      const orbitAngle = elapsed * 0.55 + i * 0.35;
      const rotatedDir = dir
        .clone()
        .applyAxisAngle(new THREE.Vector3(0, 1, 0), orbitAngle * 0.35);
      const pos = rotatedDir.multiplyScalar(photonRadius);
      photons[i].position.copy(pos);
      photons[i].scale.setScalar(0.75 + 0.35 * gProgress + 0.1 * Math.sin(elapsed * 5 + i));

      const posAttr = photonLines[i].geometry.getAttribute('position');
      posAttr.setXYZ(1, pos.x, pos.y, pos.z);
      posAttr.needsUpdate = true;
    }

    // Rotate Bloch wireframe slowly
    blochGroup.rotation.y = elapsed * 0.22;

    // Redundancy bar chart rises to 1.0 bit
    for (let i = 0; i < bars.length; i++) {
      const stagger = i * 0.05;
      const hProg = smoothstep(0.15 + stagger, 0.78 + stagger, localT);
      const targetH = barHeights[i] * Math.max(0.02, hProg);
      bars[i].scale.set(1, targetH, 1);
    }

    if (camera && !camera.userData?.manualOrbit) {
      const cx = 0.3 + Math.sin(localT * Math.PI * 0.7) * 0.9;
      const cy = 0.75 + 0.25 * Math.sin(localT * Math.PI);
      camera.position.set(cx, cy, 7.2);
      camera.lookAt(0.25, 0.05, 0);
    }
  }

  return { group, update };
}

export function createWignerScene(THREE, data) {
  const group = new THREE.Group();

  // Lighting
  group.add(new THREE.AmbientLight(0x94a3b8, 0.95));
  const keyLight = new THREE.PointLight(0x38bdf8, 4.0, 26);
  keyLight.position.set(-2.5, 4.5, 5.0);
  group.add(keyLight);

  const goldLight = new THREE.PointLight(0xfbbf24, 3.2, 22);
  goldLight.position.set(2.5, 3.0, 3.5);
  group.add(goldLight);

  // Main Everett Lab Cube (stays luminous)
  const everettGroup = new THREE.Group();
  everettGroup.position.set(-0.65, 0.55, 0);
  group.add(everettGroup);

  const labBoxGeom = new THREE.BoxGeometry(2.05, 2.05, 2.05);
  const labGlass = new THREE.Mesh(
    labBoxGeom,
    new THREE.MeshPhysicalMaterial({
      color: 0x0ea5e9,
      emissive: 0x0369a1,
      emissiveIntensity: 0.4,
      roughness: 0.15,
      transparent: true,
      opacity: 0.26,
      side: THREE.DoubleSide,
      depthWrite: false,
    })
  );
  everettGroup.add(labGlass);

  const labWire = new THREE.LineSegments(
    new THREE.EdgesGeometry(labBoxGeom),
    new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.9 })
  );
  everettGroup.add(labWire);

  // Pulsing dual-state Friend core inside
  const coreA = new THREE.Mesh(
    new THREE.IcosahedronGeometry(0.36, 2),
    new THREE.MeshStandardMaterial({
      color: 0x22d3ee,
      emissive: 0x06b6d4,
      emissiveIntensity: 1.5,
      roughness: 0.2,
    })
  );
  everettGroup.add(coreA);

  const coreB = new THREE.Mesh(
    new THREE.IcosahedronGeometry(0.36, 2),
    new THREE.MeshStandardMaterial({
      color: 0xe879f9,
      emissive: 0xc026d3,
      emissiveIntensity: 1.5,
      roughness: 0.2,
    })
  );
  everettGroup.add(coreB);

  // Orbiting golden Wigner scanner rings outside
  const scannerMat = new THREE.MeshStandardMaterial({
    color: 0xfbbf24,
    emissive: 0xf59e0b,
    emissiveIntensity: 1.35,
    roughness: 0.2,
    metalness: 0.7,
  });
  const scannerRing1 = new THREE.Mesh(
    new THREE.TorusGeometry(1.62, 0.03, 14, 84),
    scannerMat
  );
  everettGroup.add(scannerRing1);

  const scannerRing2 = new THREE.Mesh(
    new THREE.TorusGeometry(1.78, 0.025, 14, 84),
    scannerMat
  );
  scannerRing2.rotation.x = Math.PI / 2.4;
  everettGroup.add(scannerRing2);

  // Expanding decoherence fog particle cloud (gamma: 0 -> 1)
  const fogCount = 240;
  const fogPos = new Float32Array(fogCount * 3);
  const fogBase = [];
  for (let i = 0; i < fogCount; i++) {
    const u = (i + 0.5) / fogCount;
    const phi = Math.acos(1 - 2 * u);
    const theta = Math.PI * (1 + Math.sqrt(5)) * i;
    const dir = new THREE.Vector3(
      Math.sin(phi) * Math.cos(theta),
      Math.cos(phi),
      Math.sin(phi) * Math.sin(theta)
    );
    const baseR = 0.5 + 0.4 * (((i * 29) % 100) / 100);
    fogBase.push({ dir, baseR, phase: i * 0.23 });
  }
  const fogGeom = new THREE.BufferGeometry();
  fogGeom.setAttribute('position', new THREE.BufferAttribute(fogPos, 3));
  const fogMat = new THREE.PointsMaterial({
    color: 0x7dd3fc,
    size: 0.065,
    transparent: true,
    opacity: 0.75,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const fogCloud = new THREE.Points(fogGeom, fogMat);
  everettGroup.add(fogCloud);

  // Miniature GRW lab cube on the right (collapses & dims as N grows)
  const grwGroup = new THREE.Group();
  grwGroup.position.set(2.55, 0.55, 0);
  group.add(grwGroup);

  const grwBoxGeom = new THREE.BoxGeometry(1.05, 1.05, 1.05);
  const grwBoxMat = new THREE.MeshStandardMaterial({
    color: 0xf87171,
    emissive: 0xdc2626,
    emissiveIntensity: 1.0,
    roughness: 0.3,
    transparent: true,
    opacity: 0.48,
  });
  const grwCube = new THREE.Mesh(grwBoxGeom, grwBoxMat);
  grwGroup.add(grwCube);

  const grwWireMat = new THREE.LineBasicMaterial({
    color: 0xfca5a5,
    transparent: true,
    opacity: 0.9,
  });
  const grwWire = new THREE.LineSegments(new THREE.EdgesGeometry(grwBoxGeom), grwWireMat);
  grwGroup.add(grwWire);

  const grwLabel = createLabelSprite(THREE, 'GRW (N -> collapse)', '#f87171');
  if (grwLabel) {
    grwLabel.position.set(0, 0.92, 0);
    grwGroup.add(grwLabel);
  }

  // 5 glowing vertical axiom pillars at the base
  const pillarsSpec = [
    { label: 'Everett: S', color: 0x10b981, css: '#10b981' },
    { label: 'GRW: Q', color: 0xf43f5e, css: '#f43f5e' },
    { label: 'Bohm: M', color: 0x38bdf8, css: '#38bdf8' },
    { label: 'QBism: C', color: 0xa855f7, css: '#a855f7' },
    { label: 'Kopenhag: Kesim', color: 0xfbbf24, css: '#fbbf24' },
  ];

  const pillarMeshes = [];
  const pillarBaseY = -1.95;
  for (let i = 0; i < pillarsSpec.length; i++) {
    const spec = pillarsSpec[i];
    const px = -2.6 + i * 1.3;
    const pGroup = new THREE.Group();
    pGroup.position.set(px, pillarBaseY, 0.45);
    group.add(pGroup);

    const pGeom = new THREE.CylinderGeometry(0.16, 0.2, 1.0, 16);
    pGeom.translate(0, 0.5, 0);
    const pMat = new THREE.MeshStandardMaterial({
      color: spec.color,
      emissive: spec.color,
      emissiveIntensity: 1.25,
      roughness: 0.25,
      metalness: 0.4,
    });
    const pMesh = new THREE.Mesh(pGeom, pMat);
    pGroup.add(pMesh);
    pillarMeshes.push(pMesh);

    const lbl = createLabelSprite(THREE, spec.label, spec.css);
    if (lbl) {
      lbl.position.set(0, -0.26, 0.2);
      lbl.scale.set(1.08, 0.28, 1);
      pGroup.add(lbl);
    }
  }

  // Check kripke data if present (fallback all valid)
  const kripke = data?.kripke_verification;
  const everettOk = kripke?.everett?.consistent ?? true;

  function update(localT, elapsed, camera) {
    const gamma = smoothstep(0.05, 0.9, localT);

    // Everett cube stays luminous and rotates gently
    everettGroup.rotation.y = elapsed * 0.28;
    const sep = 0.26 * Math.sin(elapsed * 2.8);
    coreA.position.set(sep, 0.1 * Math.cos(elapsed * 3.1), 0);
    coreB.position.set(-sep, -0.1 * Math.cos(elapsed * 3.1), 0);
    coreA.scale.setScalar((everettOk ? 1.0 : 0.7) + 0.12 * Math.sin(elapsed * 4.2));
    coreB.scale.setScalar((everettOk ? 1.0 : 0.7) + 0.12 * Math.cos(elapsed * 4.2));

    // Golden Wigner scanner rings
    scannerRing1.rotation.x = elapsed * 0.9;
    scannerRing1.rotation.y = elapsed * 0.55;
    scannerRing2.rotation.y = -elapsed * 0.8;
    scannerRing2.rotation.z = elapsed * 0.45;

    // Decoherence fog cloud expands as gamma: 0 -> 1
    const fogAttr = fogGeom.getAttribute('position');
    for (let i = 0; i < fogCount; i++) {
      const fb = fogBase[i];
      const r = fb.baseR + gamma * 1.45 + 0.08 * Math.sin(elapsed * 2.5 + fb.phase);
      fogAttr.setXYZ(i, fb.dir.x * r, fb.dir.y * r, fb.dir.z * r);
    }
    fogAttr.needsUpdate = true;
    fogMat.opacity = 0.25 + 0.6 * gamma;

    // Miniature GRW cube collapses/dims as N grows
    const grwCollapse = smoothstep(0.22, 0.88, localT);
    const grwScale = 1.0 - 0.58 * grwCollapse;
    grwCube.scale.setScalar(grwScale);
    grwWire.scale.setScalar(grwScale);
    grwBoxMat.opacity = 0.55 - 0.42 * grwCollapse;
    grwBoxMat.emissiveIntensity = 1.15 - 0.95 * grwCollapse;
    grwWireMat.opacity = 0.95 - 0.65 * grwCollapse;
    grwGroup.rotation.y = -elapsed * 0.5;

    // 5 Axiom pillars rise smoothly
    for (let i = 0; i < pillarMeshes.length; i++) {
      const pGrow = smoothstep(0.08 + i * 0.07, 0.42 + i * 0.07, localT);
      const height = 0.85 * Math.max(0.04, pGrow) + 0.06 * Math.sin(elapsed * 2.5 + i);
      pillarMeshes[i].scale.set(1, height, 1);
    }

    if (camera && !camera.userData?.manualOrbit) {
      const camX = Math.sin((localT - 0.5) * 0.65) * 1.1;
      const camY = 0.65 + 0.2 * Math.sin(localT * Math.PI);
      camera.position.set(camX, camY, 7.6);
      camera.lookAt(0.25, -0.15, 0);
    }
  }

  return { group, update };
}
