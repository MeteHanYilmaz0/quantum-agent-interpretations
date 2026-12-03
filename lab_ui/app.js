(function () {
  "use strict";

  const DATA = window.QUANTUM_LAB_RESULTS || null;
  const API_BASE =
    window.location.protocol === "http:" || window.location.protocol === "https:"
      ? ""
      : "http://127.0.0.1:8765";

  let isLiveServer = false;

  // ---------------- HEADER BADGES & HEALTH ----------------
  const auditEl = document.getElementById("audit-badge");
  const serverEl = document.getElementById("server-badge");

  if (!DATA) {
    auditEl.textContent = "Veri bulunamadı: önce `python run_all.py` çalıştırın.";
    auditEl.classList.add("fail-pill");
  } else if (DATA.phase0_audit && DATA.phase0_audit.passed) {
    auditEl.textContent = "Faz 0 Sıfır-Döngüsellik Denetimi: GEÇTİ ✓";
  } else {
    auditEl.textContent = "Faz 0 Denetimi: İHLAL ✗";
    auditEl.classList.add("fail-pill");
  }

  async function checkServerHealth() {
    try {
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 1800);
      const res = await fetch(`${API_BASE}/api/health`, { signal: ctrl.signal });
      clearTimeout(timer);
      if (res.ok) {
        const json = await res.json();
        if (json && json.live_backend) {
          isLiveServer = true;
          serverEl.textContent = "Sunucu: CANLI (Live Backend) ●";
          serverEl.className = "server-pill live";
          return;
        }
      }
    } catch (_) {
      // Offline fallback
    }
    isLiveServer = false;
    serverEl.textContent = "Sunucu: ÇEVRİMDIŞI (Offline Bundle) ○";
    serverEl.className = "server-pill offline";
  }
  checkServerHealth();

  async function postApi(endpoint, payload, statusEl) {
    if (!isLiveServer) {
      await checkServerHealth();
    }
    if (!isLiveServer) {
      if (statusEl) statusEl.textContent = "Çevrimdışı mod: `python lab_server.py` başlatın.";
      return null;
    }
    if (statusEl) statusEl.textContent = "Hesaplanıyor...";
    try {
      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const json = await res.json();
      if (!res.ok) {
        if (statusEl) statusEl.textContent = `Hata: ${json.error || res.status}`;
        return null;
      }
      if (statusEl) statusEl.textContent = "Güncellendi ✓";
      return json;
    } catch (err) {
      if (statusEl) statusEl.textContent = `Bağlantı hatası: ${err.message}`;
      return null;
    }
  }

  // ---------------- TAB SWITCHING ----------------
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
    });
  });

  if (!DATA) return;

  // ---------------- PHASE 1 ----------------
  const p1a = DATA.phase1.phase1a;
  const armColors = {
    naive_branch_counting: "#f87171",
    zurek_envariance: "#34d399",
    deutsch_wallace: "#38bdf8",
    deutsch_wallace_no_diachronic: "#fbbf24",
    copenhagen_baseline: "#a78bfa",
  };
  const activeArms = new Set([
    "naive_branch_counting",
    "zurek_envariance",
    "deutsch_wallace",
    "copenhagen_baseline",
  ]);

  const togglesDiv = document.getElementById("phase1-toggles");
  Object.keys(armColors).forEach((arm) => {
    const label = document.createElement("label");
    label.className = "toggle-chip";
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.checked = activeArms.has(arm);
    cb.addEventListener("change", () => {
      if (cb.checked) activeArms.add(arm);
      else activeArms.delete(arm);
      drawPhase1A();
    });
    const dot = document.createElement("span");
    dot.style.cssText = `width:10px;height:10px;border-radius:50%;background:${armColors[arm]};display:inline-block`;
    label.append(cb, dot, document.createTextNode(arm));
    togglesDiv.appendChild(label);
  });

  const thetaSlider = document.getElementById("theta-slider");
  let treeMode = "2branch";
  let animPhase = 0;

  document.getElementById("tree-mode-2").addEventListener("click", () => {
    treeMode = "2branch";
    document.getElementById("tree-mode-2").classList.add("active");
    document.getElementById("tree-mode-16").classList.remove("active");
  });
  document.getElementById("tree-mode-16").addEventListener("click", () => {
    treeMode = "m16";
    document.getElementById("tree-mode-16").classList.add("active");
    document.getElementById("tree-mode-2").classList.remove("active");
  });

  function drawPhase1A() {
    const theta = parseFloat(thetaSlider.value);
    document.getElementById("theta-val").textContent = theta.toFixed(2);
    document.getElementById("theta-deg").textContent = Math.round((theta * 180) / Math.PI) + "°";

    const p0 = Math.cos(theta / 2) ** 2;
    const p1 = Math.sin(theta / 2) ** 2;
    const k0 = Math.round(16 * p0);
    document.getElementById("branch-tree-box").innerHTML =
      `<strong>Hazırlık:</strong> |ψ(θ)⟩ = √${p0.toFixed(3)}|0⟩ + √${p1.toFixed(3)}|1⟩ &nbsp;|&nbsp; ` +
      `<strong>Dal-Sayma (50/50) vs Born:</strong> <code>0.500</code> vs <code>${p0.toFixed(3)}</code><br>` +
      `<strong>M=16 Zurek Mikro-Dalları:</strong> <code>${k0}</code> adet |0⟩ dalı + <code>${16 - k0}</code> adet |1⟩ dalı (oran: ${(k0 / 16).toFixed(3)})`;

    const canvas = document.getElementById("canvas-phase1a");
    const ctx = canvas.getContext("2d");
    const W = canvas.width, H = canvas.height;
    const pad = { l: 48, r: 18, t: 18, b: 34 };
    ctx.clearRect(0, 0, W, H);

    ctx.strokeStyle = "#222c4a";
    ctx.lineWidth = 1;
    [0, 0.25, 0.5, 0.75, 1.0].forEach((yv) => {
      const y = pad.t + (1 - yv) * (H - pad.t - pad.b);
      ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(W - pad.r, y); ctx.stroke();
      ctx.fillStyle = "#98a6cf"; ctx.font = "11px sans-serif";
      ctx.fillText(yv.toFixed(2), 8, y + 4);
    });

    const refArm = p1a.zurek_envariance || Object.values(p1a)[0];
    if (refArm) {
      ctx.save();
      ctx.setLineDash([5, 4]);
      ctx.strokeStyle = "#ffffff66";
      ctx.beginPath();
      refArm.thetas.forEach((th, i) => {
        const x = pad.l + (th / Math.PI) * (W - pad.l - pad.r);
        const y = pad.t + (1 - refArm.born_reference[i]) * (H - pad.t - pad.b);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();
      ctx.restore();
    }

    activeArms.forEach((arm) => {
      const d = p1a[arm];
      if (!d) return;
      ctx.strokeStyle = armColors[arm];
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      d.thetas.forEach((th, i) => {
        const x = pad.l + (th / Math.PI) * (W - pad.l - pad.r);
        const y = pad.t + (1 - d.learned_bets[i]) * (H - pad.t - pad.b);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();
    });

    const xCur = pad.l + (theta / Math.PI) * (W - pad.l - pad.r);
    ctx.strokeStyle = "#38bdf888";
    ctx.beginPath(); ctx.moveTo(xCur, pad.t); ctx.lineTo(xCur, H - pad.b); ctx.stroke();
    ctx.fillStyle = "#98a6cf";
    ctx.fillText("θ = 0", pad.l, H - 10);
    ctx.fillText("θ = π", W - pad.r - 30, H - 10);
  }

  function animateEverettTree() {
    animPhase = (animPhase + 0.02) % 1.0;
    const canvas = document.getElementById("canvas-everett-tree");
    if (canvas && canvas.offsetParent !== null) {
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      ctx.clearRect(0, 0, W, H);

      const theta = parseFloat(thetaSlider.value);
      const p0 = Math.cos(theta / 2) ** 2;
      const p1 = Math.sin(theta / 2) ** 2;
      const rootX = 52, rootY = H / 2;

      if (treeMode === "2branch") {
        const targets = [
          { y: H * 0.26, p: p0, color: "#34d399", label: `|M=0⟩ (norm²=${p0.toFixed(3)})` },
          { y: H * 0.74, p: p1, color: "#f87171", label: `|M=1⟩ (norm²=${p1.toFixed(3)})` },
        ];
        targets.forEach((t) => {
          const endX = W - 185;
          ctx.strokeStyle = t.color;
          ctx.lineWidth = Math.max(1.5, 1.5 + t.p * 7);
          ctx.beginPath();
          ctx.moveTo(rootX, rootY);
          ctx.bezierCurveTo(rootX + 120, rootY, endX - 120, t.y, endX, t.y);
          ctx.stroke();

          // Animated quantum pulse along Bezier
          const u = animPhase;
          const mu = 1 - u;
          const px = mu ** 3 * rootX + 3 * mu ** 2 * u * (rootX + 120) + 3 * mu * u ** 2 * (endX - 120) + u ** 3 * endX;
          const py = mu ** 3 * rootY + 3 * mu ** 2 * u * rootY + 3 * mu * u ** 2 * t.y + u ** 3 * t.y;
          ctx.fillStyle = "#ffffff";
          ctx.beginPath(); ctx.arc(px, py, 3.5, 0, Math.PI * 2); ctx.fill();

          ctx.fillStyle = t.color;
          ctx.beginPath(); ctx.arc(endX, t.y, 6, 0, Math.PI * 2); ctx.fill();
          ctx.font = "12px sans-serif";
          ctx.fillText(t.label, endX + 14, t.y + 4);
        });
      } else {
        const M = 16;
        const k0 = Math.round(M * p0);
        const midX = W * 0.42;
        const endX = W - 150;
        const y0Mid = H * 0.27;
        const y1Mid = H * 0.73;

        // Primary split
        ctx.strokeStyle = "#34d399"; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(rootX, rootY); ctx.lineTo(midX, y0Mid); ctx.stroke();
        ctx.strokeStyle = "#f87171"; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(rootX, rootY); ctx.lineTo(midX, y1Mid); ctx.stroke();

        for (let i = 0; i < M; i++) {
          const isZero = i < k0;
          const srcY = isZero ? y0Mid : y1Mid;
          const ty = 16 + (i / (M - 1)) * (H - 32);
          const col = isZero ? "#34d399" : "#f87171";
          ctx.strokeStyle = col + "aa";
          ctx.lineWidth = 1.6;
          ctx.beginPath();
          ctx.moveTo(midX, srcY);
          ctx.bezierCurveTo(midX + 60, srcY, endX - 60, ty, endX, ty);
          ctx.stroke();

          const u = (animPhase + i * 0.06) % 1.0;
          const mu = 1 - u;
          const px = mu ** 3 * midX + 3 * mu ** 2 * u * (midX + 60) + 3 * mu * u ** 2 * (endX - 60) + u ** 3 * endX;
          const py = mu ** 3 * srcY + 3 * mu ** 2 * u * srcY + 3 * mu * u ** 2 * ty + u ** 3 * ty;
          ctx.fillStyle = "#e6ecff";
          ctx.beginPath(); ctx.arc(px, py, 2.2, 0, Math.PI * 2); ctx.fill();
        }
        ctx.fillStyle = "#34d399"; ctx.font = "11px sans-serif";
        ctx.fillText(`${k0}/16 |0⟩ mikro-dal`, endX + 10, H * 0.25);
        ctx.fillStyle = "#f87171";
        ctx.fillText(`${M - k0}/16 |1⟩ mikro-dal`, endX + 10, H * 0.78);
      }

      ctx.fillStyle = "#38bdf8";
      ctx.beginPath(); ctx.arc(rootX, rootY, 8, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#e6ecff"; ctx.font = "11px sans-serif";
      ctx.fillText("|ψ(θ)⟩", 8, rootY + 4);
    }
    requestAnimationFrame(animateEverettTree);
  }
  requestAnimationFrame(animateEverettTree);

  function renderPhase1SRTable() {
    const srBody = document.querySelector("#table-phase1-sr tbody");
    srBody.innerHTML = "";
    Object.entries(p1a).forEach(([name, d]) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td><code>${name}</code></td><td><code>${d.symbolic_discovery.formula}</code></td><td>${d.mse_vs_born.toFixed(5)}</td><td>${d.symbolic_discovery.r2.toFixed(4)}</td>`;
      srBody.appendChild(tr);
    });
  }

  thetaSlider.addEventListener("input", drawPhase1A);
  drawPhase1A();
  renderPhase1SRTable();

  document.getElementById("btn-rerun-p1").addEventListener("click", async () => {
    const arm = document.getElementById("p1-arm-select").value;
    const seed = parseInt(document.getElementById("p1-seed-input").value, 10) || 42;
    const statusEl = document.getElementById("p1-live-status");
    const res = await postApi("/api/run/phase1", { arm, seed, n_gens: 120 }, statusEl);
    if (res && res.learned_bets) {
      p1a[arm] = res;
      activeArms.add(arm);
      drawPhase1A();
      renderPhase1SRTable();
    }
  });

  // Multiseed CI table (DATA.stats_benchmark)
  (function renderStatsBenchmark() {
    const sb = DATA.stats_benchmark;
    const tbody = document.querySelector("#table-stats-ci tbody");
    const pvalsDiv = document.getElementById("stats-pvals");
    if (!sb) {
      tbody.innerHTML = `<tr><td colspan="4" class="muted"><code>stats_benchmark</code> henüz üretilmedi (` + "`python run_all.py`" + ` çalıştırın).</td></tr>`;
      return;
    }
    const p1Stats = sb.phase1a || sb.phase1 || sb.arms || {};
    Object.entries(p1Stats).forEach(([arm, st]) => {
      const m = st.mse_vs_born || st;
      if (typeof m.mean !== "number") return;
      const tr = document.createElement("tr");
      tr.innerHTML =
        `<td><code>${arm}</code></td>` +
        `<td>${m.mean.toFixed(5)}</td>` +
        `<td>${(m.std || 0).toFixed(5)}</td>` +
        `<td>[${(m.ci95_low ?? m.mean).toFixed(5)}, ${(m.ci95_high ?? m.mean).toFixed(5)}]</td>`;
      tbody.appendChild(tr);
    });
    const pZ = sb.naive_vs_zurek_p ?? sb.welch_tests?.naive_vs_zurek_p;
    const pDW = sb.naive_vs_dw_p ?? sb.welch_tests?.naive_vs_dw_p;
    if (typeof pZ === "number") {
      pvalsDiv.innerHTML += `<div class="metric-badge">Welch p (Naif vs Zurek): <strong class="ok">${pZ.toExponential(2)}</strong></div>`;
    }
    if (typeof pDW === "number") {
      pvalsDiv.innerHTML += `<div class="metric-badge">Welch p (Naif vs D-W): <strong class="ok">${pDW.toExponential(2)}</strong></div>`;
    }
  })();

  // Phase 1B chart
  (function drawPhase1B() {
    const p1b = DATA.phase1.phase1b;
    const canvas = document.getElementById("canvas-phase1b");
    const ctx = canvas.getContext("2d");
    const W = canvas.width, H = canvas.height;
    const pad = { l: 48, r: 20, t: 18, b: 32 };
    ctx.clearRect(0, 0, W, H);
    const series = [
      { key: "naive_branch_counting", color: "#f87171" },
      { key: "zurek_envariance", color: "#34d399" },
      { key: "copenhagen_baseline", color: "#a78bfa" },
    ];
    [0, 0.5, 1.0].forEach((yv) => {
      const y = pad.t + (1 - yv) * (H - pad.t - pad.b);
      ctx.strokeStyle = "#222c4a"; ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(W - pad.r, y); ctx.stroke();
      ctx.fillStyle = "#98a6cf"; ctx.font = "11px sans-serif"; ctx.fillText(yv.toFixed(1), 10, y + 4);
    });
    series.forEach(({ key, color }) => {
      ctx.strokeStyle = color; ctx.lineWidth = 2.4; ctx.beginPath();
      p1b.k_values.forEach((k, i) => {
        const x = pad.l + (k / p1b.n_trials) * (W - pad.l - pad.r);
        const y = pad.t + (1 - p1b[key][i]) * (H - pad.t - pad.b);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();
    });
    ctx.fillStyle = "#98a6cf";
    ctx.fillText("k = 0 (hep |1⟩)", pad.l, H - 10);
    ctx.fillText("k = 5 (hep |0⟩)", W - pad.r - 85, H - 10);
  })();

  const cf1Ul = document.getElementById("cf-phase1-list");
  DATA.counterfactuals.phase1.forEach((item) => {
    const li = document.createElement("li");
    li.innerHTML = `<strong>${item.intervention}:</strong> ${item.causal_statement}`;
    cf1Ul.appendChild(li);
  });

  // ---------------- PHASE 2 (3D DRAGGABLE BLOCH SPHERE) ----------------
  const sweep = DATA.phase2.coupling_sweep;
  const gSlider = document.getElementById("g-slider");
  let currentPhase2Row = sweep[parseInt(gSlider.value, 10)];
  let blochYaw = 0.55;
  let blochPitch = 0.35;
  let isDraggingBloch = false;
  let dragLastX = 0, dragLastY = 0;

  function project3D(vec) {
    // Rotate around Z (yaw), then around X (pitch)
    const cy = Math.cos(blochYaw), sy = Math.sin(blochYaw);
    const cp = Math.cos(blochPitch), sp = Math.sin(blochPitch);
    const x1 = vec[0] * cy - vec[1] * sy;
    const y1 = vec[0] * sy + vec[1] * cy;
    const z1 = vec[2];
    const y2 = y1 * cp - z1 * sp;
    const z2 = y1 * sp + z1 * cp;
    // Screen X = x1, Screen Y = -z2, Depth = y2
    return { sx: x1, sy: -z2, depth: y2 };
  }

  function drawPhase2() {
    const row = currentPhase2Row;
    document.getElementById("g-val").textContent = row.g.toFixed(3);
    document.getElementById("phase2-metrics").innerHTML =
      `<div class="metric-badge">Eksen Hizalanması: <strong>${row.axis_alignment.toFixed(4)}</strong></div>` +
      `<div class="metric-badge">Pointer Fidelity: <strong>${row.pointer_state_fidelity.toFixed(4)}</strong></div>` +
      `<div class="metric-badge">Latent R²: <strong>${row.latent_r2.toFixed(4)}</strong></div>`;

    const bCanvas = document.getElementById("canvas-bloch");
    const bCtx = bCanvas.getContext("2d");
    const W = bCanvas.width, H = bCanvas.height;
    bCtx.clearRect(0, 0, W, H);
    const cx = W * 0.34, cy = H * 0.52, R = 112;

    // Outer sphere silhouette
    bCtx.strokeStyle = "#33416e"; bCtx.lineWidth = 1.6;
    bCtx.beginPath(); bCtx.arc(cx, cy, R, 0, Math.PI * 2); bCtx.stroke();

    // 3D wireframe circles (equator & 2 meridians)
    function drawCircle3D(pts, color) {
      bCtx.strokeStyle = color; bCtx.lineWidth = 1;
      bCtx.beginPath();
      pts.forEach((p, idx) => {
        const pr = project3D(p);
        const px = cx + pr.sx * R, py = cy + pr.sy * R;
        if (idx === 0) bCtx.moveTo(px, py); else bCtx.lineTo(px, py);
      });
      bCtx.stroke();
    }
    const eq = [], m1 = [], m2 = [];
    for (let i = 0; i <= 48; i++) {
      const a = (i / 48) * Math.PI * 2;
      eq.push([Math.cos(a), Math.sin(a), 0]);
      m1.push([Math.cos(a), 0, Math.sin(a)]);
      m2.push([0, Math.cos(a), Math.sin(a)]);
    }
    drawCircle3D(eq, "#263256");
    drawCircle3D(m1, "#1f2947");
    drawCircle3D(m2, "#1f2947");

    // Axes X, Y, Z
    [
      { v: [1, 0, 0], lbl: "+X" },
      { v: [0, 1, 0], lbl: "+Y" },
      { v: [0, 0, 1], lbl: "|0⟩ (+Z)" },
      { v: [0, 0, -1], lbl: "|1⟩ (-Z)" },
    ].forEach(({ v, lbl }) => {
      const pr = project3D(v);
      bCtx.strokeStyle = "#475569"; bCtx.lineWidth = 1;
      bCtx.beginPath(); bCtx.moveTo(cx, cy); bCtx.lineTo(cx + pr.sx * R, cy + pr.sy * R); bCtx.stroke();
      bCtx.fillStyle = "#64748b"; bCtx.font = "11px sans-serif";
      bCtx.fillText(lbl, cx + pr.sx * (R + 14) - 10, cy + pr.sy * (R + 14) + 4);
    });

    function drawVec3D(vec, color, label) {
      const pr = project3D(vec);
      const ex = cx + pr.sx * R, ey = cy + pr.sy * R;
      bCtx.strokeStyle = color; bCtx.lineWidth = 3;
      bCtx.beginPath(); bCtx.moveTo(cx, cy); bCtx.lineTo(ex, ey); bCtx.stroke();
      bCtx.fillStyle = color;
      bCtx.beginPath(); bCtx.arc(ex, ey, 5, 0, Math.PI * 2); bCtx.fill();
      bCtx.font = "12px sans-serif";
      bCtx.fillText(label, ex + 8, ey + 4);
    }
    drawVec3D(row.n_true, "#34d399", "n_true");
    if (row.axis_alignment > 0.05) drawVec3D(row.n_learned, "#38bdf8", "n_learned");

    bCtx.fillStyle = "#98a6cf"; bCtx.font = "12px sans-serif";
    bCtx.fillText(`n_true = [${row.n_true.map((v) => v.toFixed(2)).join(", ")}]`, W * 0.62, 65);
    bCtx.fillText(`n_learned = [${row.n_learned.map((v) => v.toFixed(2)).join(", ")}]`, W * 0.62, 90);
    bCtx.fillStyle = "#64748b"; bCtx.font = "11px sans-serif";
    bCtx.fillText("İpucu: Küreyi döndürmek için sürükleyin", W * 0.62, H - 18);

    // Darwinism plateau curve
    const dCanvas = document.getElementById("canvas-darwinism");
    const dCtx = dCanvas.getContext("2d");
    const dW = dCanvas.width, dH = dCanvas.height;
    const pad = { l: 52, r: 20, t: 20, b: 34 };
    dCtx.clearRect(0, 0, dW, dH);
    [0, 0.5, 1.0].forEach((yv) => {
      const y = pad.t + (1 - yv / 1.1) * (dH - pad.t - pad.b);
      dCtx.strokeStyle = "#222c4a"; dCtx.beginPath(); dCtx.moveTo(pad.l, y); dCtx.lineTo(dW - pad.r, y); dCtx.stroke();
      dCtx.fillStyle = "#98a6cf"; dCtx.font = "11px sans-serif"; dCtx.fillText(yv.toFixed(1) + " bit", 4, y + 4);
    });
    dCtx.strokeStyle = "#38bdf8"; dCtx.lineWidth = 2.6; dCtx.beginPath();
    row.darwinism_curve.forEach((pt, i) => {
      const x = pad.l + (pt.fragment_size / row.k_env) * (dW - pad.l - pad.r);
      const y = pad.t + (1 - pt.mutual_info_bits / 1.1) * (dH - pad.t - pad.b);
      if (i === 0) dCtx.moveTo(x, y); else dCtx.lineTo(x, y);
    });
    dCtx.stroke();
    dCtx.fillStyle = "#98a6cf";
    dCtx.fillText("Parça Boyutu m / K_env", dW * 0.42, dH - 10);
  }

  const bCanvasEl = document.getElementById("canvas-bloch");
  bCanvasEl.addEventListener("mousedown", (e) => {
    isDraggingBloch = true;
    dragLastX = e.clientX;
    dragLastY = e.clientY;
  });
  window.addEventListener("mousemove", (e) => {
    if (!isDraggingBloch) return;
    blochYaw += (e.clientX - dragLastX) * 0.012;
    blochPitch = Math.max(-1.4, Math.min(1.4, blochPitch + (e.clientY - dragLastY) * 0.012));
    dragLastX = e.clientX;
    dragLastY = e.clientY;
    drawPhase2();
  });
  window.addEventListener("mouseup", () => { isDraggingBloch = false; });

  document.getElementById("btn-bloch-reset").addEventListener("click", () => {
    blochYaw = 0.55;
    blochPitch = 0.35;
    drawPhase2();
  });

  gSlider.addEventListener("input", () => {
    currentPhase2Row = sweep[parseInt(gSlider.value, 10)];
    drawPhase2();
  });
  drawPhase2();
  document.getElementById("cf-phase2-box").textContent = DATA.counterfactuals.phase2.causal_statement;

  document.getElementById("btn-rerun-p2").addEventListener("click", async () => {
    const nx = parseFloat(document.getElementById("p2-nx").value) || 0;
    const ny = parseFloat(document.getElementById("p2-ny").value) || 0;
    const nz = parseFloat(document.getElementById("p2-nz").value) || 1;
    const g = parseFloat(document.getElementById("p2-g").value) || 0.785;
    const statusEl = document.getElementById("p2-live-status");
    const res = await postApi("/api/run/phase2", { n_true: [nx, ny, nz], g }, statusEl);
    if (res && res.n_true) {
      currentPhase2Row = res;
      drawPhase2();
    }
  });

  // ---------------- PHASE 3 ----------------
  const p3a = DATA.phase3.phase3a;
  let kripke = DATA.kripke_verification;
  const gammaSlider = document.getElementById("gamma-slider");
  const nSlider = document.getElementById("n-slider");

  function findClosestPhase3Row(gVal, nVal) {
    let best = p3a.grid[0];
    let bestDist = Infinity;
    p3a.grid.forEach((r) => {
      const d = Math.abs(r.gamma - gVal) * 100 + Math.abs(r.lab_scale_N - nVal);
      if (d < bestDist) { bestDist = d; best = r; }
    });
    return best;
  }

  function drawPhase3A(customRow) {
    const gVal = parseFloat(gammaSlider.value);
    const nVal = parseInt(nSlider.value, 10);
    document.getElementById("gamma-val").textContent = gVal.toFixed(2);
    document.getElementById("n-val").textContent = nVal;
    const row = customRow || findClosestPhase3Row(gVal, nVal);
    if (!row) return;

    const canvas = document.getElementById("canvas-phase3a");
    const ctx = canvas.getContext("2d");
    const W = canvas.width, H = canvas.height;
    ctx.clearRect(0, 0, W, H);
    const keys = Object.keys(row.p_phi_plus);
    const barW = 58, gap = 22, startX = 48, baseY = H - 45, maxH = H - 85;

    const yBench = baseY - p3a.record_read_benchmark * maxH;
    ctx.save(); ctx.setLineDash([5, 4]); ctx.strokeStyle = "#fbbf24";
    ctx.beginPath(); ctx.moveTo(30, yBench); ctx.lineTo(W - 20, yBench); ctx.stroke();
    ctx.restore();
    ctx.fillStyle = "#fbbf24"; ctx.font = "11px sans-serif";
    ctx.fillText("Kayıt Okuma Eşiği (0.75)", W - 150, yBench - 6);

    keys.forEach((k, i) => {
      const p = row.p_phi_plus[k];
      const x = startX + i * (barW + gap);
      const h = p * maxH;
      ctx.fillStyle = p >= p3a.record_read_benchmark ? "#34d399" : "#f87171";
      ctx.fillRect(x, baseY - h, barW, h);
      ctx.fillStyle = "#e6ecff"; ctx.font = "11px sans-serif";
      ctx.fillText(p.toFixed(2), x + 14, baseY - h - 6);
      ctx.fillStyle = "#98a6cf";
      ctx.fillText(k.slice(0, 10), x, baseY + 16);
    });
  }
  gammaSlider.addEventListener("input", () => drawPhase3A());
  nSlider.addEventListener("input", () => drawPhase3A());
  drawPhase3A();
  document.getElementById("cf-phase3-box").textContent = DATA.counterfactuals.phase3.causal_statement;

  function renderKripkeTable() {
    const kBody = document.querySelector("#table-kripke tbody");
    const proofBox = document.getElementById("kripke-proof-box");
    kBody.innerHTML = "";
    function showProof(name) {
      const rep = kripke[name];
      proofBox.innerHTML =
        `<strong>${name} — Kripke İspat İzi:</strong><ul>` +
        rep.proof_trace.map((t) => `<li>${t}</li>`).join("") +
        `</ul>`;
    }
    Object.entries(kripke).forEach(([name, rep], idx) => {
      const tr = document.createElement("tr");
      if (idx === 0) tr.classList.add("selected");
      const cell = (ok) => `<td class="${ok ? "ok" : "fail"}">${ok ? "✓" : "✗"}</td>`;
      tr.innerHTML =
        `<td><code>${name}</code></td>` +
        cell(rep.axioms.Q) + cell(rep.axioms.S) + cell(rep.axioms.C) + cell(rep.axioms.M) +
        `<td><code>${rep.violated_axioms.join(", ") || "Kesim-bağımlı"}</code></td>`;
      tr.addEventListener("click", () => {
        kBody.querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
        tr.classList.add("selected");
        showProof(name);
      });
      kBody.appendChild(tr);
    });
    showProof(Object.keys(kripke)[0]);
  }
  renderKripkeTable();

  document.getElementById("btn-rerun-p3").addEventListener("click", async () => {
    const gamma = parseFloat(gammaSlider.value);
    const grw_scale_N = parseInt(nSlider.value, 10);
    const statusEl = document.getElementById("p3-live-status");
    const res = await postApi("/api/run/phase3", { gamma, grw_scale_N }, statusEl);
    if (res && res.phase3a && res.phase3a.grid && res.phase3a.grid.length > 0) {
      drawPhase3A(res.phase3a.grid[0]);
      if (res.kripke_verification) {
        kripke = res.kripke_verification;
        renderKripkeTable();
      }
    }
  });

  // QBism SIC-POVM Active Inference Card
  (function renderQBismCard() {
    const qb = DATA.qbism_active_inference;
    const metricsDiv = document.getElementById("qbism-metrics");
    if (!qb) {
      metricsDiv.innerHTML = `<div class="metric-badge"><code>qbism_active_inference</code> henüz üretilmedi.</div>`;
      return;
    }
    metricsDiv.innerHTML =
      `<div class="metric-badge">Başlangıç Entropisi: <strong>${qb.initial_entropy.toFixed(4)}</strong></div>` +
      `<div class="metric-badge">Son Entropi: <strong class="ok">${qb.final_entropy.toFixed(4)}</strong></div>` +
      `<div class="metric-badge">Urgleichung Hata: <strong>${qb.urgleichung_max_error.toExponential(2)}</strong></div>` +
      `<div class="metric-badge">Dutch-Book (Urgleichung): <strong class="ok">${qb.dutch_book_urgleichung_margin.toFixed(4)}</strong></div>` +
      `<div class="metric-badge">Dutch-Book (İhlal): <strong class="fail">${qb.dutch_book_violated_margin.toFixed(4)}</strong></div>`;

    // Entropy curve
    const eCan = document.getElementById("canvas-qbism-entropy");
    const eCtx = eCan.getContext("2d");
    const W = eCan.width, H = eCan.height;
    const pad = { l: 48, r: 20, t: 22, b: 30 };
    eCtx.clearRect(0, 0, W, H);
    const steps = qb.steps || [];
    if (steps.length > 0) {
      const ents = steps.map((s) => s.posterior_entropy ?? s.entropy ?? 0);
      const maxE = Math.max(1.0, ...ents);
      eCtx.strokeStyle = "#34d399"; eCtx.lineWidth = 2.4; eCtx.beginPath();
      ents.forEach((ev, i) => {
        const x = pad.l + (i / Math.max(1, steps.length - 1)) * (W - pad.l - pad.r);
        const y = pad.t + (1 - ev / maxE) * (H - pad.t - pad.b);
        if (i === 0) eCtx.moveTo(x, y); else eCtx.lineTo(x, y);
      });
      eCtx.stroke();
      eCtx.fillStyle = "#98a6cf"; eCtx.font = "11px sans-serif";
      eCtx.fillText("Aktif Çıkarım Entropi Düşüşü H(q)", pad.l, 15);
      eCtx.fillText("Adım 0", pad.l, H - 10);
      eCtx.fillText(`Adım ${steps.length}`, W - 65, H - 10);
    }

    // Final SIC-POVM probabilities
    const sCan = document.getElementById("canvas-qbism-sic");
    const sCtx = sCan.getContext("2d");
    const sW = sCan.width, sH = sCan.height;
    sCtx.clearRect(0, 0, sW, sH);
    const probs = qb.final_sic_probs || [];
    const bw = 72, gap = 36, sx0 = 90, baseY = sH - 34, maxH = sH - 68;
    probs.forEach((p, i) => {
      const x = sx0 + i * (bw + gap);
      const h = Math.max(2, p * maxH);
      sCtx.fillStyle = "#38bdf8";
      sCtx.fillRect(x, baseY - h, bw, h);
      sCtx.fillStyle = "#e6ecff"; sCtx.font = "11px sans-serif";
      sCtx.fillText(p.toFixed(3), x + 16, baseY - h - 6);
      sCtx.fillStyle = "#98a6cf";
      sCtx.fillText(`SIC E_${i}`, x + 16, baseY + 16);
    });
    sCtx.fillStyle = "#98a6cf"; sCtx.font = "11px sans-serif";
    sCtx.fillText("Son SIC-POVM İnanç Dağılımı p(E_k)", 20, 15);
  })();

  // ---------------- PHASE 4 ----------------
  let p4Mode = "no_detector";
  let p4CustomData = null;
  const p4cSlider = document.getElementById("p4-c-slider");
  const p4nSlider = document.getElementById("p4-n-slider");

  document.querySelectorAll("#p4-mode-group .seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#p4-mode-group .seg-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      p4Mode = btn.dataset.mode;
      p4CustomData = null;
      drawPhase4();
    });
  });

  function resolvePhase4Traj() {
    if (p4CustomData && p4CustomData.trajectories) return p4CustomData;
    const p4 = DATA.phase4;
    if (!p4) return null;
    if (p4.bohm_modes && p4.bohm_modes[p4Mode]) return p4.bohm_modes[p4Mode];
    if (p4.modes && p4.modes[p4Mode]) return p4.modes[p4Mode];
    if (p4[p4Mode] && p4[p4Mode].trajectories) return p4[p4Mode];
    return null;
  }

  function drawPhase4() {
    const cVal = parseFloat(p4cSlider.value);
    const nVal = parseInt(p4nSlider.value, 10);
    document.getElementById("p4-c-val").textContent = cVal.toFixed(2);
    document.getElementById("p4-n-val").textContent = nVal;

    const trajData = resolvePhase4Traj();
    const metricsDiv = document.getElementById("p4-metrics");

    // Englert gauge
    const effC = p4Mode === "which_way" ? 0.0 : (p4Mode === "no_detector" ? 1.0 : cVal);
    const V_bare = effC;
    const D_val = Math.sqrt(Math.max(0, 1 - V_bare * V_bare));
    const V_grw = V_bare * Math.exp(-0.05 * nVal * 1.0);

    const visDisp = trajData && typeof trajData.visibility === "number" ? trajData.visibility : V_grw;
    const nonCross = trajData ? trajData.non_crossing_verified : true;

    metricsDiv.innerHTML =
      `<div class="metric-badge">Mod: <strong>${p4Mode}</strong></div>` +
      `<div class="metric-badge">Görünürlük V: <strong>${visDisp.toFixed(3)}</strong></div>` +
      `<div class="metric-badge">Ayırt Edilebilirlik D: <strong>${D_val.toFixed(3)}</strong></div>` +
      `<div class="metric-badge">Kesişmeme (Non-Crossing): <strong class="${nonCross ? "ok" : "fail"}">${nonCross ? "DOĞRULANDI ✓" : "İHLAL ✗"}</strong></div>`;

    // Englert V^2 + D^2 canvas
    const eCan = document.getElementById("canvas-phase4-englert");
    const eCtx = eCan.getContext("2d");
    const eW = eCan.width, eH = eCan.height;
    eCtx.clearRect(0, 0, eW, eH);

    // Stacked bar V^2 + D^2 = 1.0
    const barX = 40, barY = 38, barW = eW - 80, barH = 34;
    const v2 = V_bare * V_bare, d2 = D_val * D_val;
    eCtx.fillStyle = "#38bdf8";
    eCtx.fillRect(barX, barY, barW * v2, barH);
    eCtx.fillStyle = "#f87171";
    eCtx.fillRect(barX + barW * v2, barY, barW * d2, barH);
    eCtx.strokeStyle = "#475569"; eCtx.strokeRect(barX, barY, barW, barH);
    eCtx.fillStyle = "#e6ecff"; eCtx.font = "12px sans-serif";
    eCtx.fillText(`V² = ${v2.toFixed(3)} (Girişim)`, barX, barY - 10);
    eCtx.fillText(`D² = ${d2.toFixed(3)} (Yol Bilgisi)`, barX + barW - 165, barY - 10);
    eCtx.fillText(`V² + D² = ${(v2 + d2).toFixed(4)}`, barX, barY + barH + 22);

    // GRW V_erased(N) bar
    eCtx.fillStyle = "#a78bfa";
    eCtx.fillRect(barX, 130, barW * V_grw, 22);
    eCtx.strokeStyle = "#475569"; eCtx.strokeRect(barX, 130, barW, 22);
    eCtx.fillStyle = "#e6ecff";
    eCtx.fillText(`GRW Silgi Görünürlüğü V_erased(N=${nVal}) = ${V_grw.toFixed(3)}`, barX, 122);

    // Bohmian 24-trajectory canvas
    const bCan = document.getElementById("canvas-phase4-bohm");
    const bCtx = bCan.getContext("2d");
    const W = bCan.width, H = bCan.height;
    bCtx.clearRect(0, 0, W, H);

    if (!trajData || !trajData.trajectories) {
      bCtx.fillStyle = "#98a6cf"; bCtx.font = "13px sans-serif";
      bCtx.fillText("Faz 4 yörünge verisi henüz yüklenmedi (`python run_all.py` veya Canlı Simüle Et).", 40, H / 2);
      return;
    }

    const times = trajData.times;
    const trajs = trajData.trajectories;
    const xGrid = trajData.x_grid;
    const density = trajData.screen_density;
    const pad = { l: 48, r: 28, t: 24, b: 30 };
    const splitX = W * 0.72;
    const xMin = xGrid ? Math.min(...xGrid) : -8;
    const xMax = xGrid ? Math.max(...xGrid) : 8;
    const tMax = times ? times[times.length - 1] : 4.0;

    const mapY = (xv) => pad.t + ((xMax - xv) / (xMax - xMin)) * (H - pad.t - pad.b);

    // Center line
    bCtx.strokeStyle = "#1e293b"; bCtx.setLineDash([4, 4]);
    bCtx.beginPath(); bCtx.moveTo(pad.l, mapY(0)); bCtx.lineTo(splitX, mapY(0)); bCtx.stroke();
    bCtx.setLineDash([]);

    trajs.forEach((trj, idx) => {
      const upper = trj[0] >= 0;
      bCtx.strokeStyle = upper ? "#38bdf8cc" : "#34d399cc";
      bCtx.lineWidth = 1.6;
      bCtx.beginPath();
      trj.forEach((xv, ti) => {
        const px = pad.l + (times[ti] / tMax) * (splitX - pad.l - 16);
        const py = mapY(xv);
        if (ti === 0) bCtx.moveTo(px, py); else bCtx.lineTo(px, py);
      });
      bCtx.stroke();
    });

    // Screen density P(x) on right 28%
    if (xGrid && density) {
      const maxD = Math.max(1e-6, ...density);
      const dW = W - splitX - pad.r;
      bCtx.strokeStyle = "#fbbf24"; bCtx.lineWidth = 2.2;
      bCtx.beginPath();
      xGrid.forEach((xv, i) => {
        const px = splitX + (density[i] / maxD) * dW;
        const py = mapY(xv);
        if (i === 0) bCtx.moveTo(px, py); else bCtx.lineTo(px, py);
      });
      bCtx.stroke();
      bCtx.fillStyle = "#fbbf24"; bCtx.font = "11px sans-serif";
      bCtx.fillText("Ekran Yoğunluğu P(x)", splitX + 12, 18);
    }

    bCtx.fillStyle = "#98a6cf"; bCtx.font = "11px sans-serif";
    bCtx.fillText("t = 0 (Yarıklar)", pad.l, H - 8);
    bCtx.fillText(`t = ${tMax.toFixed(1)} (Ekran)`, splitX - 90, H - 8);
  }

  p4cSlider.addEventListener("input", drawPhase4);
  p4nSlider.addEventListener("input", drawPhase4);
  drawPhase4();

  if (DATA.counterfactuals && DATA.counterfactuals.phase4) {
    const cf4 = DATA.counterfactuals.phase4;
    document.getElementById("cf-phase4-box").textContent =
      typeof cf4 === "string" ? cf4 : (cf4.causal_statement || JSON.stringify(cf4));
  }

  document.getElementById("btn-rerun-p4").addEventListener("click", async () => {
    const detector_overlap = parseFloat(p4cSlider.value);
    const grw_scale_N = parseInt(p4nSlider.value, 10);
    const eraser_mode = p4Mode === "eraser_plus" ? "plus" : p4Mode === "eraser_minus" ? "minus" : "off";
    const statusEl = document.getElementById("p4-live-status");
    const res = await postApi("/api/run/phase4", { detector_overlap, grw_scale_N, eraser_mode }, statusEl);
    if (res) {
      p4CustomData = res.bohm || res;
      drawPhase4();
    }
  });

  // ---------------- PHASE 5 ----------------
  let p5State = DATA.phase5 || null;
  let bellAxioms = DATA.bell_axioms || null;
  const p5nSlider = document.getElementById("p5-n-slider");

  function drawPhase5() {
    const nVal = parseInt(p5nSlider.value, 10);
    document.getElementById("p5-n-val").textContent = nVal;
    const metricsDiv = document.getElementById("p5-metrics");
    const snCan = document.getElementById("canvas-phase5-sn");
    const snCtx = snCan.getContext("2d");
    const angCan = document.getElementById("canvas-phase5-angles");
    const angCtx = angCan.getContext("2d");

    if (!p5State) {
      metricsDiv.innerHTML = `<div class="metric-badge"><code>phase5</code> verisi henüz yüklenmedi.</div>`;
      snCtx.clearRect(0, 0, snCan.width, snCan.height);
      angCtx.clearRect(0, 0, angCan.width, angCan.height);
      return;
    }

    const lhvS = p5State.classical_lhv?.max_S ?? 2.0;
    const qLearned = p5State.quantum_learned || {};
    const qS = qLearned.S ?? 2.8284;
    const qPwin = qLearned.p_win ?? 0.8535;
    const sweep5 = p5State.grw_sweep || [];
    const nCrit = p5State.grw_critical_N_bell ?? 6.93;
    const grwPt = p5State.grw_custom || sweep5.reduce((best, r) =>
      Math.abs(r.N - nVal) < Math.abs(best.N - nVal) ? r : best, sweep5[0] || { N: nVal, S: 2.0 });

    metricsDiv.innerHTML =
      `<div class="metric-badge">Klasik LHV Max S: <strong>${lhvS.toFixed(3)}</strong></div>` +
      `<div class="metric-badge">Kuantum Öğrenilen S: <strong class="ok">${qS.toFixed(4)}</strong> (P_win=${qPwin.toFixed(4)})</div>` +
      `<div class="metric-badge">GRW (N=${grwPt.N}) S: <strong class="${grwPt.S > 2 ? "ok" : "fail"}">${grwPt.S.toFixed(4)}</strong></div>`;

    // S(N) chart
    const W = snCan.width, H = snCan.height;
    const pad = { l: 48, r: 24, t: 22, b: 32 };
    snCtx.clearRect(0, 0, W, H);
    const maxS = 3.0;
    const mapY = (s) => pad.t + (1 - s / maxS) * (H - pad.t - pad.b);
    const maxN = sweep5.length > 0 ? Math.max(40, ...sweep5.map((r) => r.N)) : 40;
    const mapX = (n) => pad.l + (n / maxN) * (W - pad.l - pad.r);

    // Reference lines: S=2.0 (Bell), S=2.8284 (Tsirelson)
    [
      { s: 2.0, col: "#fbbf24", lbl: "Bell Sınırı (S = 2.0)" },
      { s: 2 * Math.SQRT2, col: "#34d399", lbl: "Tsirelson Sınırı (2√2 ≈ 2.828)" },
    ].forEach((ref) => {
      const y = mapY(ref.s);
      snCtx.save(); snCtx.setLineDash([5, 4]); snCtx.strokeStyle = ref.col;
      snCtx.beginPath(); snCtx.moveTo(pad.l, y); snCtx.lineTo(W - pad.r, y); snCtx.stroke();
      snCtx.restore();
      snCtx.fillStyle = ref.col; snCtx.font = "11px sans-serif";
      snCtx.fillText(ref.lbl, pad.l + 8, y - 5);
    });

    // Critical N_Bell line
    const xCrit = mapX(nCrit);
    snCtx.strokeStyle = "#f8717188";
    snCtx.beginPath(); snCtx.moveTo(xCrit, pad.t); snCtx.lineTo(xCrit, H - pad.b); snCtx.stroke();
    snCtx.fillStyle = "#f87171";
    snCtx.fillText(`N_Bell ≈ ${nCrit.toFixed(2)}`, xCrit + 5, H - pad.b - 10);

    // GRW S(N) curve
    if (sweep5.length > 0) {
      snCtx.strokeStyle = "#38bdf8"; snCtx.lineWidth = 2.5;
      snCtx.beginPath();
      sweep5.forEach((r, i) => {
        const x = mapX(r.N), y = mapY(r.S);
        if (i === 0) snCtx.moveTo(x, y); else snCtx.lineTo(x, y);
      });
      snCtx.stroke();
      sweep5.forEach((r) => {
        snCtx.fillStyle = r.S > 2.0 ? "#38bdf8" : "#f87171";
        snCtx.beginPath(); snCtx.arc(mapX(r.N), mapY(r.S), 4, 0, Math.PI * 2); snCtx.fill();
      });
    }

    // Alice & Bob Unit Circles
    const aW = angCan.width, aH = angCan.height;
    angCtx.clearRect(0, 0, aW, aH);
    const ang = qLearned.angles || { a0: 0, a1: Math.PI / 2, b0: Math.PI / 4, b1: -Math.PI / 4 };
    function drawUnitCircle(cx, cy, r, title, vecs) {
      angCtx.strokeStyle = "#33416e"; angCtx.lineWidth = 1.5;
      angCtx.beginPath(); angCtx.arc(cx, cy, r, 0, Math.PI * 2); angCtx.stroke();
      angCtx.fillStyle = "#e6ecff"; angCtx.font = "12px sans-serif";
      angCtx.fillText(title, cx - 45, cy - r - 14);
      vecs.forEach(({ th, col, lbl }) => {
        const ex = cx + Math.cos(th) * r;
        const ey = cy - Math.sin(th) * r;
        angCtx.strokeStyle = col; angCtx.lineWidth = 2.6;
        angCtx.beginPath(); angCtx.moveTo(cx, cy); angCtx.lineTo(ex, ey); angCtx.stroke();
        angCtx.fillStyle = col;
        angCtx.beginPath(); angCtx.arc(ex, ey, 4, 0, Math.PI * 2); angCtx.fill();
        angCtx.fillText(`${lbl} (${(th * 180 / Math.PI).toFixed(1)}°)`, ex + 6, ey + 4);
      });
    }
    drawUnitCircle(aW * 0.27, aH * 0.54, 82, "Alice Açıları", [
      { th: ang.a0, col: "#34d399", lbl: "a₀" },
      { th: ang.a1, col: "#38bdf8", lbl: "a₁" },
    ]);
    drawUnitCircle(aW * 0.73, aH * 0.54, 82, "Bob Açıları", [
      { th: ang.b0, col: "#fbbf24", lbl: "b₀" },
      { th: ang.b1, col: "#a78bfa", lbl: "b₁" },
    ]);
  }

  function renderBellAxiomMatrix() {
    const tbody = document.querySelector("#table-bell-axioms tbody");
    const proofBox = document.getElementById("bell-proof-box");
    tbody.innerHTML = "";
    if (!bellAxioms) {
      tbody.innerHTML = `<tr><td colspan="7" class="muted"><code>bell_axioms</code> henüz üretilmedi.</td></tr>`;
      return;
    }
    function showBellProof(name) {
      const rep = bellAxioms[name];
      proofBox.innerHTML =
        `<strong>${name} — Bell Aksiyom İspat İzi:</strong><ul>` +
        rep.proof_trace.map((t) => `<li>${t}</li>`).join("") +
        `</ul>`;
    }
    Object.entries(bellAxioms).forEach(([name, rep], idx) => {
      const tr = document.createElement("tr");
      if (idx === 0) tr.classList.add("selected");
      const cell = (ok) => `<td class="${ok ? "ok" : "fail"}">${ok ? "✓" : "✗"}</td>`;
      tr.innerHTML =
        `<td><code>${name}</code></td>` +
        cell(rep.axioms.L) + cell(rep.axioms.S) + cell(rep.axioms.R) + cell(rep.axioms.I) +
        `<td>${(rep.S_value ?? 0).toFixed(3)}</td>` +
        `<td><code>${rep.violated_axioms.join(", ") || "Yok"}</code></td>`;
      tr.addEventListener("click", () => {
        tbody.querySelectorAll("tr").forEach((r) => r.classList.remove("selected"));
        tr.classList.add("selected");
        showBellProof(name);
      });
      tbody.appendChild(tr);
    });
    showBellProof(Object.keys(bellAxioms)[0]);
  }

  p5nSlider.addEventListener("input", drawPhase5);
  drawPhase5();
  renderBellAxiomMatrix();

  if (DATA.counterfactuals && DATA.counterfactuals.phase5) {
    const cf5 = DATA.counterfactuals.phase5;
    document.getElementById("cf-phase5-box").textContent =
      typeof cf5 === "string" ? cf5 : (cf5.causal_statement || JSON.stringify(cf5));
  }

  document.getElementById("btn-rerun-p5").addEventListener("click", async () => {
    const grw_scale_N = parseInt(p5nSlider.value, 10);
    const seed = parseInt(document.getElementById("p5-seed-input").value, 10) || 42;
    const statusEl = document.getElementById("p5-live-status");
    const res = await postApi("/api/run/phase5", { grw_scale_N, seed }, statusEl);
    if (res && res.quantum_learned) {
      p5State = res;
      drawPhase5();
    }
  });

  // ---------------- PHASE 6 (EVERETT STRESS TEST) ----------------
  const p6 = DATA.phase6;
  if (p6) {
    // 6A: Irrational convergence
    const irr = p6.irrational_envariance;
    document.getElementById("p6-irr-metrics").innerHTML =
      `<div class="metric-badge">Log-Log Eğimi: <strong>${irr.log_log_slope.toFixed(2)}</strong></div>` +
      `<div class="metric-badge">M=64 Maks. Hata: <strong>${irr.by_resolution[irr.by_resolution.length - 1].max_abs_error.toFixed(4)}</strong></div>` +
      `<div class="metric-badge">Durum: <strong class="${irr.passed ? "ok" : "fail"}">${irr.passed ? "GEÇTİ ✓" : "KALDI ✗"}</strong></div>`;

    const cIrr = document.getElementById("canvas-p6-irr").getContext("2d");
    const wI = 620, hI = 240, padI = { l: 50, r: 20, t: 20, b: 32 };
    cIrr.clearRect(0, 0, wI, hI);
    const maxErr = Math.max(0.15, ...irr.by_resolution.map((r) => r.max_abs_error));
    cIrr.strokeStyle = "#34d399"; cIrr.lineWidth = 2.4; cIrr.beginPath();
    irr.by_resolution.forEach((r, i) => {
      const x = padI.l + (i / (irr.by_resolution.length - 1)) * (wI - padI.l - padI.r);
      const y = padI.t + (1 - r.mean_abs_error / maxErr) * (hI - padI.t - padI.b);
      if (i === 0) cIrr.moveTo(x, y); else cIrr.lineTo(x, y);
      cIrr.fillStyle = "#e6ecff"; cIrr.font = "11px sans-serif";
      cIrr.fillText(`M=${r.M}`, x - 12, hI - 10);
    });
    cIrr.stroke();

    // 6B: Utility invariance vs Maximin
    const u = p6.utility_invariance.utilities;
    document.getElementById("p6-util-metrics").innerHTML =
      `<div class="metric-badge">Kelly MSE: <strong>${u.kelly_log.mse_vs_born.toFixed(5)}</strong></div>` +
      `<div class="metric-badge">CRRA Eşleşme MSE: <strong>${p6.utility_invariance.crra_everett_vs_copenhagen_mse.toFixed(5)}</strong></div>` +
      `<div class="metric-badge">Maximin → 1/2 MSE: <strong class="fail">${u.maximin_worst_case.mse_vs_half_interior.toFixed(5)}</strong></div>`;

    const cUtil = document.getElementById("canvas-p6-util").getContext("2d");
    cUtil.clearRect(0, 0, wI, hI);
    const ths = p6.utility_invariance.thetas;
    [
      { vals: p6.utility_invariance.born_reference, color: "#ffffff55", dash: [4, 4] },
      { vals: u.kelly_log.learned_bets, color: "#34d399", dash: [] },
      { vals: u.crra_risk_averse.learned_bets, color: "#38bdf8", dash: [] },
      { vals: u.maximin_worst_case.learned_bets, color: "#f87171", dash: [] },
    ].forEach((s) => {
      cUtil.save(); cUtil.setLineDash(s.dash); cUtil.strokeStyle = s.color; cUtil.lineWidth = 2.2;
      cUtil.beginPath();
      ths.forEach((th, i) => {
        const x = padI.l + (th / Math.PI) * (wI - padI.l - padI.r);
        const y = padI.t + (1 - s.vals[i]) * (hI - padI.t - padI.b);
        if (i === 0) cUtil.moveTo(x, y); else cUtil.lineTo(x, y);
      });
      cUtil.stroke(); cUtil.restore();
    });

    // 6C: Partial decoherence
    const dec = p6.partial_decoherence.overlap_sweep;
    const cDec = document.getElementById("canvas-p6-dec").getContext("2d");
    const hD = 220;
    cDec.clearRect(0, 0, wI, hD);
    cDec.strokeStyle = "#fbbf24"; cDec.lineWidth = 2.4; cDec.beginPath();
    dec.forEach((r, i) => {
      const x = padI.l + r.overlap_eps * (wI - padI.l - padI.r);
      const y = padI.t + (1 - Math.min(1, r.mean_arbitrage_margin / 0.35)) * (hD - padI.t - padI.b);
      if (i === 0) cDec.moveTo(x, y); else cDec.lineTo(x, y);
    });
    cDec.stroke();
    cDec.fillStyle = "#98a6cf"; cDec.font = "11px sans-serif";
    cDec.fillText("ε = 0 (Tam Dekoherans)", padI.l, hD - 10);
    cDec.fillText("ε = 0.95", wI - 70, hD - 10);

    // 6D: Qutrit
    const q = p6.qutrit_gleason;
    document.getElementById("p6-qutrit-metrics").innerHTML =
      `<div class="metric-badge">Naif MSE: <strong class="fail">${q.naive_mean_mse.toFixed(5)}</strong></div>` +
      `<div class="metric-badge">Zurek Envariance MSE: <strong class="ok">${q.zurek_envariance_mean_mse.toFixed(5)}</strong></div>` +
      `<div class="metric-badge">Deutsch-Wallace MSE: <strong class="ok">${q.deutsch_wallace_mean_mse.toFixed(5)}</strong></div>`;
    if (DATA.counterfactuals && DATA.counterfactuals.phase6) {
      document.getElementById("cf-phase6-box").textContent = DATA.counterfactuals.phase6.causal_statement;
    }
  }

  // ===== PHASE 7 =====
  const p7Select = document.getElementById("p7-prior-select");
  const p7RunBtn = document.getElementById("btn-run-p7");
  if (p7Select) {
    p7Select.addEventListener("change", () => renderPhase7());
  }
  if (p7RunBtn) {
    p7RunBtn.addEventListener("click", async () => {
      p7RunBtn.disabled = true;
      p7RunBtn.textContent = "Hesaplanıyor...";
      try {
        const res = await fetch("/api/run/phase7", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({}),
        });
        if (res.ok) {
          DATA.phase7 = await res.json();
          renderPhase7();
        }
      } catch (err) {
        console.warn("Phase 7 live run failed:", err);
      } finally {
        p7RunBtn.disabled = false;
        p7RunBtn.textContent = "Faz 7 Çalıştır";
      }
    });
  }

  function renderPhase7() {
    const p7 = DATA && DATA.phase7;
    if (!p7 || !p7.scorecard) return;
    const profKey = (p7Select && p7Select.value) || "balanced_scientific";
    const prof = p7.scorecard.profiles[profKey] || p7.scorecard.profiles.balanced_scientific;
    const cross = p7.scorecard.falsifiability_sweep.crossover_weight;

    const sumEl = document.getElementById("p7-summary-metrics");
    if (sumEl) {
      sumEl.innerHTML =
        `<div class="metric-badge">Lider Yorum: <strong class="ok">${prof.winner.toUpperCase()}</strong></div>` +
        `<div class="metric-badge">Lider Skor: <strong>${prof.winner_score.toFixed(4)}</strong></div>` +
        `<div class="metric-badge">GRW/Everett Geçiş Eşiği: <strong>w_f* = ${cross.toFixed(4)}</strong></div>`;
    }

    // 7A: 7-interpretation bar chart
    const cRank = document.getElementById("canvas-p7-ranking").getContext("2d");
    const wR = 620, hR = 260;
    cRank.clearRect(0, 0, wR, hR);
    const ranking = prof.ranking || [];
    const barH = 24, gap = 8, startY = 18, leftPad = 140, rightPad = 55;
    ranking.forEach((item, idx) => {
      const y = startY + idx * (barH + gap);
      const barW = Math.max(4, item.score * (wR - leftPad - rightPad));
      cRank.fillStyle = idx === 0 ? "#4ade80" : "#60a5fa";
      cRank.fillRect(leftPad, y, barW, barH);
      cRank.fillStyle = "#e2e8f0";
      cRank.font = "12px sans-serif";
      cRank.fillText(item.interpretation, 12, y + 16);
      cRank.fillText(item.score.toFixed(4), leftPad + barW + 6, y + 16);
    });

    // 7B: Falsifiability sweep (Everett vs GRW)
    const cSd = document.getElementById("canvas-p7-sd").getContext("2d");
    const wS = 620, hS = 260, padS = { l: 46, r: 20, t: 20, b: 36 };
    cSd.clearRect(0, 0, wS, hS);
    const pts = p7.scorecard.falsifiability_sweep.points || [];
    const drawLine = (key, color) => {
      cSd.strokeStyle = color;
      cSd.lineWidth = 2.4;
      cSd.beginPath();
      pts.forEach((pt, i) => {
        const x = padS.l + (pt.falsifiability_weight / 0.8) * (wS - padS.l - padS.r);
        const y = padS.t + (1 - pt[key]) * (hS - padS.t - padS.b);
        if (i === 0) cSd.moveTo(x, y); else cSd.lineTo(x, y);
      });
      cSd.stroke();
    };
    drawLine("everett_score", "#60a5fa");
    drawLine("grw_score", "#4ade80");
    const cx = padS.l + (cross / 0.8) * (wS - padS.l - padS.r);
    cSd.strokeStyle = "#fbbf24";
    cSd.setLineDash([4, 4]);
    cSd.beginPath(); cSd.moveTo(cx, padS.t); cSd.lineTo(cx, hS - padS.b); cSd.stroke();
    cSd.setLineDash([]);
    cSd.fillStyle = "#98a6cf"; cSd.font = "11px sans-serif";
    cSd.fillText("Everett (mavi) vs GRW (yeşil) | Geçiş w_f* = " + cross.toFixed(3), padS.l, hS - 10);

    // 7C: 7-interpretation Bell L/S/R/I table
    const tblEl = document.getElementById("p7-bell-table");
    if (tblEl && p7.bell_matrix_7) {
      const rows = Object.values(p7.bell_matrix_7).map((r) => {
        const ax = r.axioms;
        const badge = (ok) => ok ? '<span class="ok">✓</span>' : '<span class="fail">✗</span>';
        return `<tr><td><strong>${r.interpretation}</strong></td><td>${r.S_value.toFixed(4)}</td>` +
          `<td>${badge(ax.L)}</td><td>${badge(ax.S)}</td><td>${badge(ax.R)}</td><td>${badge(ax.I)}</td>` +
          `<td>${r.violated_axioms.join(", ") || "Yok"}</td></tr>`;
      }).join("");
      tblEl.innerHTML = `<table class="data-table"><thead><tr><th>Yorum</th><th>S_CHSH</th><th>L</th><th>S</th><th>R</th><th>I</th><th>İhlal Edilen</th></tr></thead><tbody>${rows}</tbody></table>`;
    }

    if (DATA.counterfactuals && DATA.counterfactuals.phase7) {
      document.getElementById("cf-phase7-box").textContent = DATA.counterfactuals.phase7.causal_statement;
    }
  }

  renderPhase7();

  // ===== PHASE 8 =====
  const p8RunBtn = document.getElementById("btn-run-p8");
  if (p8RunBtn) {
    p8RunBtn.addEventListener("click", async () => {
      p8RunBtn.disabled = true;
      p8RunBtn.textContent = "Hesaplanıyor...";
      try {
        const res = await fetch("/api/run/phase8", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ lam: 0.05, seed: 42 }),
        });
        if (res.ok) {
          DATA.phase8 = await res.json();
          renderPhase8();
        }
      } catch (err) {
        console.warn("Phase 8 live run failed:", err);
      } finally {
        p8RunBtn.disabled = false;
        p8RunBtn.textContent = "Faz 8 Çalıştır";
      }
    });
  }

  function renderPhase8() {
    const p8 = DATA && DATA.phase8;
    if (!p8 || !p8.leggett_garg) return;
    const lg = p8.leggett_garg;
    const ex = p8.grw_exclusion;
    const bu = p8.bayesian_update;

    const sumEl = document.getElementById("p8-summary-metrics");
    if (sumEl) {
      sumEl.innerHTML =
        `<div class="metric-badge">K₃*: <strong class="ok">${lg.learned_K3.toFixed(4)}</strong> (Lüders 1.50)</div>` +
        `<div class="metric-badge">N_LG Eşiği: <strong>${lg.N_LG_critical.toFixed(2)}</strong> (N=${lg.first_discrete_crossing_N})</div>` +
        `<div class="metric-badge">GRW Hayatta Kalan Uzay: <strong>${(100 * ex.surviving_fraction).toFixed(2)}%</strong></div>` +
        `<div class="metric-badge">Geçiş Eşiği w_f*: <strong>${bu.pre_phase8_crossover.toFixed(4)} → ${bu.post_phase8_crossover.toFixed(4)}</strong></div>`;
    }

    // 8A: Leggett-Garg K3_grw(N)
    const cLg = document.getElementById("canvas-p8-lg").getContext("2d");
    const wL = 620, hL = 260, padL = { l: 46, r: 20, t: 20, b: 36 };
    cLg.clearRect(0, 0, wL, hL);
    const yFromK3 = (k3) => padL.t + (1 - Math.max(0, Math.min(1.6, k3)) / 1.6) * (hL - padL.t - padL.b);
    // Classical bound K3 = 1.0
    cLg.strokeStyle = "#fb7185"; cLg.lineWidth = 1.6; cLg.setLineDash([5, 4]);
    cLg.beginPath(); cLg.moveTo(padL.l, yFromK3(1.0)); cLg.lineTo(wL - padL.r, yFromK3(1.0)); cLg.stroke();
    // Luders bound K3 = 1.5
    cLg.strokeStyle = "#4ade80";
    cLg.beginPath(); cLg.moveTo(padL.l, yFromK3(1.5)); cLg.lineTo(wL - padL.r, yFromK3(1.5)); cLg.stroke();
    cLg.setLineDash([]);
    // GRW decay curve
    cLg.strokeStyle = "#60a5fa"; cLg.lineWidth = 2.4; cLg.beginPath();
    (lg.grw_n_sweep || []).forEach((pt, i) => {
      const x = padL.l + ((pt.N - 1) / 19) * (wL - padL.l - padL.r);
      const y = yFromK3(pt.K3_grw);
      if (i === 0) cLg.moveTo(x, y); else cLg.lineTo(x, y);
    });
    cLg.stroke();
    cLg.fillStyle = "#98a6cf"; cLg.font = "11px sans-serif";
    cLg.fillText("N=1..20 | K₃ <= 1.0 Klasik (kırmızı) | Lüders 1.5 (yeşil) | N_LG = " + lg.N_LG_critical.toFixed(2), padL.l, hL - 10);

    // 8B: GRW Exclusion Map
    const cGrw = document.getElementById("canvas-p8-grw").getContext("2d");
    const wG = 620, hG = 260, padG = { l: 46, r: 20, t: 20, b: 36 };
    cGrw.clearRect(0, 0, wG, hG);
    const xFromRc = (lrc) => padG.l + ((lrc + 8.0) / 4.0) * (wG - padG.l - padG.r);
    const yFromLam = (llam) => padG.t + (1 - (llam + 19.0) / 14.0) * (hG - padG.t - padG.b);
    const curves = ex.boundary_curves || [];
    const boundMeta = [
      ["xray_majorana", "#fb7185"],
      ["cantilever_vinante", "#f59e0b"],
      ["lisa_pathfinder", "#a78bfa"],
      ["matter_wave_fein", "#38bdf8"],
      ["theoretical_macro_lower", "#94a3b8"],
    ];
    boundMeta.forEach(([key, color]) => {
      cGrw.strokeStyle = color; cGrw.lineWidth = 2.0; cGrw.beginPath();
      curves.forEach((pt, i) => {
        const x = xFromRc(pt.log_rc);
        const y = yFromLam(Math.max(-19.0, Math.min(-5.0, pt[key])));
        if (i === 0) cGrw.moveTo(x, y); else cGrw.lineTo(x, y);
      });
      cGrw.stroke();
    });
    // Benchmark markers
    const drawMarker = (lrc, llam, color, label) => {
      const x = xFromRc(lrc), y = yFromLam(llam);
      cGrw.fillStyle = color;
      cGrw.beginPath(); cGrw.arc(x, y, 5, 0, 2 * Math.PI); cGrw.fill();
      cGrw.font = "11px sans-serif";
      cGrw.fillText(label, x + 8, y + 4);
    };
    drawMarker(-7.0, -8.0, "#fb7185", "Adler 2007 (ELENDİ)");
    drawMarker(-7.0, -16.0, "#4ade80", "GRW 1986 (YAŞIYOR)");
    cGrw.fillStyle = "#98a6cf"; cGrw.font = "11px sans-serif";
    cGrw.fillText("log₁₀(r_C) ∈ [-8, -4] | log₁₀(λ) ∈ [-19, -5]", padG.l, hG - 10);

    if (DATA.counterfactuals && DATA.counterfactuals.phase8) {
      document.getElementById("cf-phase8-box").textContent = DATA.counterfactuals.phase8.causal_statement;
    }
  }

  renderPhase8();
})();
