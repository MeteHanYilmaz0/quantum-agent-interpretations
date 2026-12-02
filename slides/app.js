/* ==========================================================================
   Kuantum Yorumlarını Ajanlarla Test Etmek — Deck Controller
   Zero-dependency vanilla JS | Works via file:// and HTTP
   ========================================================================== */

(function () {
  "use strict";

  const stage = document.getElementById("stage");
  const slides = Array.from(document.querySelectorAll(".slide"));
  const progressFill = document.getElementById("progressFill");
  const counterEl = document.getElementById("slideCounter");

  const prevBtn = document.getElementById("prevBtn");
  const nextBtn = document.getElementById("nextBtn");
  const gridBtn = document.getElementById("gridBtn");
  const notesBtn = document.getElementById("notesBtn");
  const fullBtn = document.getElementById("fullBtn");

  const notesDrawer = document.getElementById("notesDrawer");
  const notesBody = document.getElementById("notesBody");
  const notesTitle = document.getElementById("notesTitle");
  const closeNotesBtn = document.getElementById("closeNotesBtn");

  const gridModal = document.getElementById("gridModal");
  const gridItems = document.getElementById("gridItems");
  const closeGridBtn = document.getElementById("closeGridBtn");

  const total = slides.length;
  let current = 0;

  function fitStage() {
    if (!stage) return;
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const scale = Math.min(vw / 1280, vh / 720);
    stage.style.transform = "scale(" + scale.toFixed(4) + ")";
  }

  function updateNotes() {
    const activeSlide = slides[current];
    if (!activeSlide) return;
    const titleEl = activeSlide.querySelector(".slide-title") || activeSlide.querySelector(".cover-title");
    const titleText = titleEl ? titleEl.textContent.trim() : "Slayt " + (current + 1);
    const noteText = activeSlide.getAttribute("data-notes") || "Bu slayt için sunucu notu bulunmuyor.";
    if (notesTitle) {
      notesTitle.textContent = "SUNUCU NOTU (" + (current + 1) + " / " + total + ") — " + titleText;
    }
    if (notesBody) {
      notesBody.textContent = noteText;
    }
  }

  function buildGrid() {
    if (!gridItems) return;
    gridItems.innerHTML = "";
    slides.forEach((slide, idx) => {
      const thumb = document.createElement("button");
      thumb.type = "button";
      thumb.className = "grid-thumb" + (idx === current ? " current" : "");
      const kickerEl = slide.querySelector(".slide-kicker");
      const titleEl = slide.querySelector(".slide-title") || slide.querySelector(".cover-title");

      const num = document.createElement("div");
      num.className = "grid-thumb-num";
      num.textContent = (idx + 1) + " / " + total + (kickerEl ? " · " + kickerEl.textContent.trim() : "");

      const title = document.createElement("div");
      title.className = "grid-thumb-title";
      title.textContent = titleEl ? titleEl.textContent.trim() : "Slayt " + (idx + 1);

      thumb.appendChild(num);
      thumb.appendChild(title);
      thumb.addEventListener("click", () => {
        goTo(idx);
        toggleGrid(false);
      });
      gridItems.appendChild(thumb);
    });
  }

  function goTo(index) {
    const clamped = Math.max(0, Math.min(total - 1, index));
    slides.forEach((s, i) => {
      s.classList.toggle("active", i === clamped);
    });
    current = clamped;

    const pct = ((current + 1) / total) * 100;
    if (progressFill) progressFill.style.width = pct.toFixed(2) + "%";
    if (counterEl) counterEl.textContent = (current + 1) + " / " + total;

    if (window.location.hash !== "#" + (current + 1)) {
      history.replaceState(null, "", "#" + (current + 1));
    }

    updateNotes();
    if (gridModal && gridModal.classList.contains("open")) {
      buildGrid();
    }
  }

  function next() {
    if (current < total - 1) goTo(current + 1);
  }

  function prev() {
    if (current > 0) goTo(current - 1);
  }

  function toggleNotes(force) {
    if (!notesDrawer) return;
    const nextState = typeof force === "boolean" ? force : !notesDrawer.classList.contains("open");
    notesDrawer.classList.toggle("open", nextState);
    if (nextState) updateNotes();
  }

  function toggleGrid(force) {
    if (!gridModal) return;
    const nextState = typeof force === "boolean" ? force : !gridModal.classList.contains("open");
    gridModal.classList.toggle("open", nextState);
    if (nextState) buildGrid();
  }

  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(() => {});
    } else {
      document.exitFullscreen().catch(() => {});
    }
  }

  // Event listeners
  window.addEventListener("resize", fitStage);
  if (prevBtn) prevBtn.addEventListener("click", prev);
  if (nextBtn) nextBtn.addEventListener("click", next);
  if (gridBtn) gridBtn.addEventListener("click", () => toggleGrid());
  if (notesBtn) notesBtn.addEventListener("click", () => toggleNotes());
  if (fullBtn) fullBtn.addEventListener("click", toggleFullscreen);
  if (closeNotesBtn) closeNotesBtn.addEventListener("click", () => toggleNotes(false));
  if (closeGridBtn) closeGridBtn.addEventListener("click", () => toggleGrid(false));

  document.addEventListener("keydown", (e) => {
    if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;

    if (e.key === "Escape") {
      if (gridModal && gridModal.classList.contains("open")) toggleGrid(false);
      if (notesDrawer && notesDrawer.classList.contains("open")) toggleNotes(false);
      return;
    }

    if (gridModal && gridModal.classList.contains("open")) {
      if (e.key.toLowerCase() === "g") toggleGrid(false);
      return;
    }

    switch (e.key) {
      case "ArrowRight":
      case "PageDown":
      case " ":
        e.preventDefault();
        next();
        break;
      case "ArrowLeft":
      case "PageUp":
        e.preventDefault();
        prev();
        break;
      case "Home":
        e.preventDefault();
        goTo(0);
        break;
      case "End":
        e.preventDefault();
        goTo(total - 1);
        break;
      case "g":
      case "G":
        e.preventDefault();
        toggleGrid();
        break;
      case "n":
      case "N":
        e.preventDefault();
        toggleNotes();
        break;
      case "f":
      case "F":
        e.preventDefault();
        toggleFullscreen();
        break;
    }
  });

  // Init
  fitStage();
  const hashNum = parseInt(window.location.hash.replace("#", ""), 10);
  if (!Number.isNaN(hashNum) && hashNum >= 1 && hashNum <= total) {
    goTo(hashNum - 1);
  } else {
    goTo(0);
  }
})();
