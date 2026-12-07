(function () {
  const params = new URLSearchParams(window.location.search);
  if (params.get("export") === "1") {
    document.body.classList.add("export-mode");
  }
  if (params.get("mobile") === "1") {
    document.body.classList.add("mobile-preview");
  }

  const screens = Array.from(document.querySelectorAll(".screen"));
  const nav = document.getElementById("screen-links");

  screens.forEach((section) => {
    const id = section.dataset.screen;
    const label = section.dataset.frame || id;
    const a = document.createElement("a");
    a.href = `#${id}`;
    a.textContent = label;
    a.addEventListener("click", (e) => {
      e.preventDefault();
      showScreen(id);
    });
    nav.appendChild(a);
  });

  function showScreen(id) {
    screens.forEach((s) => {
      const on = s.dataset.screen === id;
      s.classList.toggle("screen--active", on);
    });
    nav.querySelectorAll("a").forEach((a) => {
      a.classList.toggle("is-active", a.getAttribute("href") === `#${id}`);
    });
    const hashHasCapture = window.location.hash.includes("figmacapture");
    if (history.replaceState && !hashHasCapture) {
      history.replaceState(null, "", `#${id}`);
    }
  }

  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-goto]");
    if (btn) {
      showScreen(btn.dataset.goto);
    }
  });

  const paramsScreen = params.get("screen");
  const hash = window.location.hash.slice(1);
  const hashScreen =
    hash && !hash.includes("figmacapture") && screens.some((s) => s.dataset.screen === hash)
      ? hash
      : "";
  const initial =
    paramsScreen && screens.some((s) => s.dataset.screen === paramsScreen)
      ? paramsScreen
      : hashScreen || "login";
  showScreen(initial);

  const agree = document.getElementById("disclaimer-agree");
  const cont = document.getElementById("disclaimer-continue");
  if (agree && cont) {
    agree.addEventListener("change", () => {
      cont.disabled = !agree.checked;
    });
  }

  const browse = document.getElementById("browse-btn");
  const fileInput = document.getElementById("file-input");
  const meta = document.getElementById("upload-meta");
  if (browse && fileInput) {
    browse.addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", () => {
      const f = fileInput.files && fileInput.files[0];
      meta.textContent = f ? `${f.name} · ${(f.size / 1024 / 1024).toFixed(2)} MB` : "No file selected";
    });
  }

  const maskToggle = document.getElementById("mask-toggle");
  const maskEl = document.querySelector(".image-panel__mask");
  if (maskToggle && maskEl) {
    maskToggle.addEventListener("change", () => {
      maskEl.classList.toggle("is-hidden", !maskToggle.checked);
    });
  }
})();