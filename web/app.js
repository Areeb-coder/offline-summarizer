const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

const views = $$(".view-section");
const navLinks = $$(".nav-link, [data-view]");

function showView(id) {
  views.forEach((v) => v.classList.remove("active"));
  const target = $("#" + id);
  if (target) target.classList.add("active");
  navLinks.forEach((b) => b.classList.toggle("active", b.dataset.view === id));
}

navLinks.forEach((btn) => {
  btn.addEventListener("click", () => showView(btn.dataset.view));
});

const themeToggle = $("#themeToggle");
const themeButtons = $$('[data-theme]');

function setTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem("tw-theme", theme);
}

const savedTheme = localStorage.getItem("tw-theme") || "dark";
setTheme(savedTheme);

themeToggle.addEventListener("click", () => {
  const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
  setTheme(next);
});

themeButtons.forEach((btn) => btn.addEventListener("click", () => setTheme(btn.dataset.theme)));

const inputText = $("#inputText");
const charCount = $("#charCount");
const tokenCount = $("#tokenCount");
const runButton = $("#runButton");
const outputArea = $("#outputArea");
const status = $("#status");
const modeButtons = $$(".mode");
const pathBadge = $("#pathBadge");
const latencyBadge = $("#latencyBadge");
const confidenceBadge = $("#confidenceBadge");
const toast = $("#toast");
const sectionLinks = $("#sectionLinks");
const detailSidebar = $("#detailSidebar");

const copyBtn = $("#copyBtn");
const downloadTxt = $("#downloadTxt");
const downloadPdf = $("#downloadPdf");

const ctaText = $("#ctaText");
const ctaGo = $("#ctaGo");
const cacheMode = $("#cacheMode");

let currentMode = "precise";
const CACHE_KEY = "tw-cache";
let fullSummaryText = "";
let fullSummaryPlain = "";

function estimateTokens(text) {
  return Math.ceil(text.length / 4);
}

function updateCounts() {
  const text = inputText.value || "";
  charCount.textContent = `${text.length} chars`;
  tokenCount.textContent = `${estimateTokens(text)} tokens`;
}

inputText.addEventListener("input", updateCounts);

modeButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    modeButtons.forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    currentMode = btn.dataset.mode;
  });
});

function showToast(message) {
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 1500);
}

function escapeHtml(str) {
  return str
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll("\"", "&quot;")
    .replaceAll("'", "&#39;");
}

function highlightKeywords(text) {
  const safe = escapeHtml(text);
  return safe.replace(/\b([A-Za-z]{7,})\b/g, '<span class=\"keyword\">$1</span>');
}

function renderSummary(payload) {
  outputArea.innerHTML = "";
  outputArea.classList.remove("compact", "standard", "detailed");
  detailSidebar.style.display = "none";
  sectionLinks.innerHTML = "";

  const { output, segments, mode } = payload;
  fullSummaryText = output || "";
  fullSummaryPlain = outputArea.textContent || "";
  let previewLimit = 0;
  if (mode === "normal") previewLimit = 850;
  if (mode === "detailed") previewLimit = 1150;
  if (mode === "precise") {
    outputArea.classList.add("compact");
    const ul = document.createElement("ul");
    ul.className = "compact";
    (segments && segments.length ? segments : [output]).forEach((s) => {
      const li = document.createElement("li");
      if ($("#prefHighlights")?.checked) {
        li.innerHTML = highlightKeywords(s);
      } else {
        li.textContent = s;
      }
      ul.appendChild(li);
    });
    outputArea.appendChild(ul);
  } else if (mode === "detailed") {
    outputArea.classList.add("detailed");
    const sections = payload.sections || [];
    detailSidebar.style.display = "block";
    if (sections.length) {
      sectionLinks.innerHTML = "";
      let remaining = previewLimit || 999999;
      sections.forEach((sec, idx) => {
        const h = document.createElement("h4");
        h.id = `sec-${idx}`;
        h.textContent = sec.title;
        outputArea.appendChild(h);
        const p = document.createElement("p");
        let text = sec.text || "";
        if (previewLimit && text.length > remaining) {
          text = text.slice(0, Math.max(0, remaining));
        }
        remaining -= text.length;
        if ($("#prefHighlights")?.checked) {
          p.innerHTML = highlightKeywords(text);
        } else {
          p.textContent = text;
        }
        outputArea.appendChild(p);

        const link = document.createElement("button");
        link.textContent = sec.title;
        link.addEventListener("click", () => document.getElementById(h.id).scrollIntoView({ behavior: "smooth" }));
        sectionLinks.appendChild(link);
      });
      if (previewLimit && output.length > previewLimit) {
        const note = document.createElement("div");
        note.className = "preview-note";
        note.title = "Full content available in download";
        note.textContent = "... Click Download to view full summary";
        outputArea.appendChild(note);
      }
    } else {
      outputArea.textContent = previewLimit ? output.slice(0, previewLimit) : output;
    }
  } else {
    outputArea.classList.add("standard");
    if ($("#prefHighlights")?.checked) {
      const preview = previewLimit ? output.slice(0, previewLimit) : output;
      outputArea.innerHTML = highlightKeywords(preview);
    } else {
      outputArea.textContent = previewLimit ? output.slice(0, previewLimit) : output;
    }
    if (previewLimit && output.length > previewLimit) {
      const note = document.createElement("div");
      note.className = "preview-note";
      note.title = "Full content available in download";
      note.textContent = "... Click Download to view full summary";
      outputArea.appendChild(note);
    }
  }
  fullSummaryPlain = fullSummaryText;
}

async function runSummarize(text) {
  status.textContent = "Processing";
  status.classList.add("pulse");
  outputArea.textContent = "Working...";

  const payload = {
    text,
    mode: currentMode,
    prefer_headings: $("#prefHeadings")?.checked ?? true,
    prefer_highlights: $("#prefHighlights")?.checked ?? true,
    accurate_mode: $("#perfMode")?.checked ?? false,
    cache: cacheMode?.checked ?? true
  };

  const res = await fetch("/api/summarize", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  const data = await res.json();
  status.textContent = "Done";
  status.classList.remove("pulse");

  renderSummary(data);
  pathBadge.textContent = `path: ${data.path}`;
  latencyBadge.textContent = `latency: ${data.latency_ms}ms`;
  confidenceBadge.textContent = `confidence: ${data.confidence}`;

  if (payload.cache) {
    localStorage.setItem(CACHE_KEY, JSON.stringify({ input: text, output: data, mode: currentMode }));
  }
}

runButton.addEventListener("click", () => {
  if (!inputText.value.trim()) {
    showToast("Paste some text first");
    return;
  }
  runSummarize(inputText.value.trim());
});

ctaGo.addEventListener("click", () => {
  if (!ctaText.value.trim()) return;
  inputText.value = ctaText.value.trim();
  updateCounts();
  showView("workspace");
  runSummarize(inputText.value.trim());
});

copyBtn.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(fullSummaryPlain || outputArea.textContent || "");
    showToast("Copied");
  } catch {
    showToast("Copy failed");
  }
});

downloadTxt.addEventListener("click", () => {
  const blob = new Blob([fullSummaryPlain || outputArea.textContent || ""], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "summary.txt";
  a.click();
  URL.revokeObjectURL(url);
});

downloadPdf.addEventListener("click", () => {
  const w = window.open("", "_blank");
  if (!w) return;
  const safe = (fullSummaryPlain || "").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  w.document.write(`<!doctype html><html><head><title>Summary</title><style>
  body{font-family:Arial, sans-serif; padding:32px; white-space:pre-wrap; line-height:1.6;}
  </style></head><body>${safe}</body></html>`);
  w.document.close();
  w.focus();
  w.print();
  w.close();
});

function loadCache() {
  const raw = localStorage.getItem(CACHE_KEY);
  if (!raw) return;
  try {
    const cached = JSON.parse(raw);
    if (cached?.input) {
      inputText.value = cached.input;
      currentMode = cached.mode || "normal";
      modeButtons.forEach((b) => b.classList.toggle("active", b.dataset.mode === currentMode));
      updateCounts();
    }
    if (cached?.output) {
      renderSummary(cached.output);
      pathBadge.textContent = `path: ${cached.output.path}`;
      latencyBadge.textContent = `latency: ${cached.output.latency_ms}ms`;
      confidenceBadge.textContent = `confidence: ${cached.output.confidence}`;
    }
  } catch {
    return;
  }
}

updateCounts();
showView("landing");
loadCache();
