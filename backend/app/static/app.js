"use strict";
/* SaNura frontend — vanilla JS, same-origin API calls (no config needed).
   All API text is inserted with textContent / DOM building only. */

const I18N = {
  en: {
    tagline: "Plant Leaf Disease Detection",
    checkingModel: "Checking model…",
    modelReady: "Model ready",
    modelNotLoaded: "Model not loaded",
    heroTitle: "Is your leaf healthy?",
    heroText: "Take or upload a clear photo of a single leaf. SaNura checks 38 conditions across 14 crops and explains the cause, symptoms, treatment and prevention.",
    scanHeading: "Scan a leaf",
    dropTitle: "Drag & drop a leaf photo here",
    dropSub: "or use one of the buttons below · JPG, PNG or WebP · max 8 MB",
    choosePhoto: "Choose photo",
    takePhoto: "Take photo",
    scanLeaf: "Scan leaf",
    scanning: "Scanning…",
    photoTips: "Tip: one leaf, good light, plain background — like the training photos — gives the most reliable result.",
    notSureTitle: "Not sure about this one.",
    resultLabel: "Result",
    confidence: "Confidence",
    top3Heading: "Top 3 predictions",
    tabCause: "Cause",
    tabSymptoms: "Symptoms",
    tabTreatment: "Treatment",
    tabPrevention: "Prevention",
    organic: "Organic / cultural (try first)",
    chemical: "Chemical",
    healthy: "Healthy",
    diseased: "Diseased",
    severity: "Severity",
    scanAnother: "Scan another leaf",
    libraryHeading: "Supported crops & disease library",
    librarySub: "14 crops · 38 classes. Tap any condition to read its guide.",
    searchPlaceholder: "Search crop or disease…",
    loadingLibrary: "Loading library…",
    noMatches: "No matches. Try another crop or disease name.",
    guideLabel: "Disease guide",
    disclaimer: "SaNura gives AI-based suggestions, not a professional diagnosis. For severe or uncertain cases, consult a local agricultural extension officer. Always follow pesticide label instructions and local regulations.",
    errNoFile: "Please choose a leaf photo first.",
    errBadType: "Please choose a JPG, PNG or WebP image.",
    errTooBig: "That image is larger than 8 MB. Please choose a smaller photo.",
    errModelMissing: "The model is not loaded on the server yet. Put cnn_best.keras in backend/models/ and restart the server, then scan again.",
    errBadImage: "That photo could not be read. Please try a clear JPG, PNG or WebP leaf photo.",
    errNetwork: "Could not reach the SaNura server. Make sure it is still running, then try again.",
    errGeneric: "Something went wrong while scanning. Please try again.",
    classesWord: "classes",
  },
  bn: {
    tagline: "গাছের পাতার রোগ শনাক্তকরণ",
    checkingModel: "মডেল যাচাই হচ্ছে…",
    modelReady: "মডেল তৈরি",
    modelNotLoaded: "মডেল লোড হয়নি",
    heroTitle: "আপনার পাতাটি কি সুস্থ?",
    heroText: "একটি পাতার পরিষ্কার ছবি তুলুন বা আপলোড করুন। SaNura ১৪টি ফসলের ৩৮টি অবস্থা যাচাই করে কারণ, লক্ষণ, চিকিৎসা ও প্রতিরোধ জানিয়ে দেবে।",
    scanHeading: "পাতা স্ক্যান করুন",
    dropTitle: "পাতার ছবি এখানে টেনে ছাড়ুন",
    dropSub: "অথবা নিচের বোতাম ব্যবহার করুন · JPG, PNG বা WebP · সর্বোচ্চ 8 MB",
    choosePhoto: "ছবি বেছে নিন",
    takePhoto: "ছবি তুলুন",
    scanLeaf: "স্ক্যান করুন",
    scanning: "স্ক্যান হচ্ছে…",
    photoTips: "পরামর্শ: একটি পাতা, ভালো আলো, সাধারণ পটভূমি — প্রশিক্ষণের ছবির মতো হলে ফলাফল সবচেয়ে নির্ভরযোগ্য হয়।",
    notSureTitle: "এই ফলাফল সম্পর্কে নিশ্চিত নই।",
    resultLabel: "ফলাফল",
    confidence: "আস্থা (Confidence)",
    top3Heading: "সেরা ৩টি পূর্বাভাস",
    tabCause: "কারণ",
    tabSymptoms: "লক্ষণ",
    tabTreatment: "চিকিৎসা",
    tabPrevention: "প্রতিরোধ",
    organic: "জৈব / সাংস্কৃতিক (আগে চেষ্টা করুন)",
    chemical: "রাসায়নিক",
    healthy: "সুস্থ",
    diseased: "রোগাক্রান্ত",
    severity: "তীব্রতা",
    scanAnother: "আরেকটি পাতা স্ক্যান করুন",
    libraryHeading: "সমর্থিত ফসল ও রোগের তালিকা",
    librarySub: "১৪টি ফসল · ৩৮টি ক্লাস। গাইড পড়তে যেকোনো অবস্থায় চাপ দিন।",
    searchPlaceholder: "ফসল বা রোগ খুঁজুন…",
    loadingLibrary: "তালিকা লোড হচ্ছে…",
    noMatches: "কিছু পাওয়া যায়নি। অন্য নাম দিয়ে খুঁজুন।",
    guideLabel: "রোগের গাইড",
    disclaimer: "SaNura AI-ভিত্তিক পরামর্শ দেয়, এটি পেশাদার রোগ নির্ণয় নয়। গুরুতর বা অনিশ্চিত ক্ষেত্রে স্থানীয় কৃষি সম্প্রসারণ কর্মকর্তার পরামর্শ নিন। কীটনাশকের লেবেলের নির্দেশনা ও স্থানীয় নিয়ম মেনে চলুন।",
    errNoFile: "আগে পাতার একটি ছবি বেছে নিন।",
    errBadType: "JPG, PNG বা WebP ছবি বেছে নিন।",
    errTooBig: "ছবিটি 8 MB-এর বড়। ছোট ছবি বেছে নিন।",
    errModelMissing: "সার্ভারে এখনো মডেল লোড হয়নি। backend/models/ ফোল্ডারে cnn_best.keras রেখে সার্ভার রিস্টার্ট করুন, তারপর আবার স্ক্যান করুন।",
    errBadImage: "ছবিটি পড়া যায়নি। পরিষ্কার JPG, PNG বা WebP পাতার ছবি দিয়ে আবার চেষ্টা করুন।",
    errNetwork: "SaNura সার্ভারে পৌঁছানো যায়নি। সার্ভার চলছে কিনা দেখে আবার চেষ্টা করুন।",
    errGeneric: "স্ক্যান করার সময় সমস্যা হয়েছে। আবার চেষ্টা করুন।",
    classesWord: "ক্লাস",
  },
};

let lang = "en";
const t = (key) => (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;

const $ = (id) => document.getElementById(id);
const els = {
  status: $("model-status"),
  statusText: $("model-status-text"),
  langToggle: $("lang-toggle"),
  dropZone: $("drop-zone"),
  dropEmpty: $("drop-empty"),
  preview: $("preview"),
  fileInput: $("file-input"),
  cameraInput: $("camera-input"),
  scanBtn: $("scan-btn"),
  scanBtnText: $("scan-btn-text"),
  errorBox: $("error-box"),
  result: $("result"),
  lowConfidence: $("low-confidence"),
  lowConfidenceText: $("low-confidence-text"),
  resultTitle: $("result-title"),
  healthBadge: $("health-badge"),
  confidenceValue: $("confidence-value"),
  confidenceBar: $("confidence-bar"),
  top3List: $("top3-list"),
  tabPanels: $("tab-panels"),
  scanAnother: $("scan-another"),
  library: $("library"),
  libraryLoading: $("library-loading"),
  libraryEmpty: $("library-empty"),
  librarySearch: $("library-search"),
  modal: $("guide-modal"),
  guideTitle: $("guide-title"),
  guideBadge: $("guide-badge"),
  guideBody: $("guide-body"),
  guideClose: $("guide-close"),
};

let selectedFile = null;
let previewUrl = null;
let lastResult = null;
let diseaseInfo = {};
let allClasses = [];

/* ---------- small safe-DOM helpers ---------- */
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text;
  return node;
}
function listOf(items) {
  const ul = el("ul");
  (items || []).forEach((item) => ul.appendChild(el("li", null, String(item))));
  return ul;
}
function pct(confidence) {
  return (Number(confidence) * 100).toFixed(1) + "%";
}
function showError(message) {
  els.errorBox.textContent = message;
  els.errorBox.hidden = !message;
}

/* ---------- language ---------- */
function applyLanguage() {
  document.documentElement.lang = lang === "bn" ? "bn" : "en";
  document.querySelectorAll("[data-i18n]").forEach((node) => {
    node.textContent = t(node.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
    node.placeholder = t(node.dataset.i18nPlaceholder);
  });
  els.langToggle.textContent = lang === "bn" ? "English" : "বাংলা";
  if (lastResult) renderResult(lastResult);
  renderLibrary();
  refreshHealth();
}
els.langToggle.addEventListener("click", () => {
  lang = lang === "bn" ? "en" : "bn";
  applyLanguage();
});

/* ---------- model status ---------- */
async function refreshHealth() {
  try {
    const res = await fetch("/health");
    const data = await res.json();
    if (data.model_loaded) {
      els.status.className = "status-pill status-ready";
      els.statusText.textContent = t("modelReady");
    } else {
      els.status.className = "status-pill status-missing";
      els.statusText.textContent = t("modelNotLoaded");
    }
  } catch (e) {
    els.status.className = "status-pill status-missing";
    els.statusText.textContent = t("modelNotLoaded");
  }
}

/* ---------- file selection ---------- */
function setFile(file) {
  showError("");
  if (!file) return;
  if (!/^image\/(jpeg|png|webp)$/.test(file.type) && file.type !== "") {
    showError(t("errBadType"));
    return;
  }
  if (file.size > 8 * 1024 * 1024) {
    showError(t("errTooBig"));
    return;
  }
  selectedFile = file;
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = URL.createObjectURL(file);
  els.preview.src = previewUrl;
  els.preview.hidden = false;
  els.dropEmpty.hidden = true;
  els.scanBtn.disabled = false;
}
els.fileInput.addEventListener("change", () => setFile(els.fileInput.files[0]));
els.cameraInput.addEventListener("change", () => setFile(els.cameraInput.files[0]));
els.dropZone.addEventListener("click", () => els.fileInput.click());
els.dropZone.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    els.fileInput.click();
  }
});
["dragenter", "dragover"].forEach((evt) =>
  els.dropZone.addEventListener(evt, (e) => {
    e.preventDefault();
    els.dropZone.classList.add("drag-over");
  })
);
["dragleave", "drop"].forEach((evt) =>
  els.dropZone.addEventListener(evt, (e) => {
    e.preventDefault();
    els.dropZone.classList.remove("drag-over");
  })
);
els.dropZone.addEventListener("drop", (e) => {
  const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
  setFile(file);
});

/* ---------- info rendering (tabs + guide share this) ---------- */
function infoSections(info) {
  const sections = [];
  if (!info) return sections;
  sections.push({ key: "cause", heading: t("tabCause"), body: el("p", null, info.cause || "") });
  sections.push({ key: "symptoms", heading: t("tabSymptoms"), body: listOf(info.symptoms) });

  const treatment = el("div");
  const organic = (info.treatment && info.treatment.organic) || [];
  const chemical = (info.treatment && info.treatment.chemical) || [];
  if (organic.length) {
    treatment.appendChild(el("h5", null, "🌱 " + t("organic")));
    treatment.appendChild(listOf(organic));
  }
  if (chemical.length) {
    treatment.appendChild(el("h5", null, "🧪 " + t("chemical")));
    treatment.appendChild(listOf(chemical));
  }
  sections.push({ key: "treatment", heading: t("tabTreatment"), body: treatment });
  sections.push({ key: "prevention", heading: t("tabPrevention"), body: listOf(info.prevention) });
  return sections;
}
function setBadge(badge, isHealthy, severity) {
  badge.className = "health-badge " + (isHealthy ? "badge-healthy" : "badge-diseased");
  let text = isHealthy ? "✓ " + t("healthy") : "⚠ " + t("diseased");
  if (!isHealthy && severity) text += " · " + t("severity") + ": " + severity;
  badge.textContent = text;
}

/* ---------- tabs ---------- */
let activeTab = "cause";
function renderTabs(info) {
  els.tabPanels.replaceChildren();
  const sections = infoSections(info);
  sections.forEach((section) => {
    const panel = el("div", "tab-panel");
    panel.dataset.panel = section.key;
    panel.hidden = section.key !== activeTab;
    panel.appendChild(section.body);
    els.tabPanels.appendChild(panel);
  });
  document.querySelectorAll(".tab").forEach((tab) => {
    const active = tab.dataset.tab === activeTab;
    tab.classList.toggle("is-active", active);
    tab.setAttribute("aria-selected", active ? "true" : "false");
  });
}
document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    activeTab = tab.dataset.tab;
    if (lastResult) renderTabs(lastResult.info);
  });
});

/* ---------- result ---------- */
function renderResult(data) {
  lastResult = data;
  els.result.hidden = false;
  els.resultTitle.textContent = data.plant + " — " + data.condition;
  const info = data.info || {};
  setBadge(els.healthBadge, Boolean(info.is_healthy), info.severity);

  els.confidenceValue.textContent = pct(data.confidence);
  els.confidenceBar.style.width = Math.min(100, Number(data.confidence) * 100) + "%";
  els.confidenceBar.classList.toggle("low", Boolean(data.low_confidence));

  if (data.low_confidence) {
    els.lowConfidence.hidden = false;
    els.lowConfidenceText.textContent =
      " " + (data.warning || "");
  } else {
    els.lowConfidence.hidden = true;
  }

  els.top3List.replaceChildren();
  (data.top3 || []).forEach((item, i) => {
    const li = el("li", "top3-item");
    const name = el("span", "top3-name");
    name.appendChild(el("span", "rank", String(i + 1) + "."));
    name.appendChild(document.createTextNode(item.plant + " — " + item.condition));
    li.appendChild(name);
    li.appendChild(el("span", "top3-pct", pct(item.confidence)));
    const bar = el("div", "bar");
    const fill = el("div", "bar-fill" + (i === 0 && data.low_confidence ? " low" : ""));
    fill.style.width = Math.min(100, Number(item.confidence) * 100) + "%";
    bar.appendChild(fill);
    li.appendChild(bar);
    els.top3List.appendChild(li);
  });

  renderTabs(data.info);
}

els.scanBtn.addEventListener("click", async () => {
  if (!selectedFile) {
    showError(t("errNoFile"));
    return;
  }
  showError("");
  els.scanBtn.disabled = true;
  els.scanBtnText.textContent = t("scanning");
  try {
    const form = new FormData();
    form.append("file", selectedFile);
    const res = await fetch("/predict", { method: "POST", body: form });
    let data = null;
    try { data = await res.json(); } catch (e) { /* non-JSON error */ }
    if (!res.ok) {
      if (res.status === 503) showError(t("errModelMissing"));
      else if (res.status === 413) showError(t("errTooBig"));
      else if (res.status === 400) showError(t("errBadImage"));
      else showError((data && data.detail) || t("errGeneric"));
      refreshHealth();
      return;
    }
    activeTab = "cause";
    renderResult(data);
    els.result.scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (e) {
    showError(t("errNetwork"));
  } finally {
    els.scanBtn.disabled = false;
    els.scanBtnText.textContent = t("scanLeaf");
  }
});

els.scanAnother.addEventListener("click", () => {
  selectedFile = null;
  lastResult = null;
  els.fileInput.value = "";
  els.cameraInput.value = "";
  els.preview.hidden = true;
  els.preview.removeAttribute("src");
  els.dropEmpty.hidden = false;
  els.result.hidden = true;
  els.scanBtn.disabled = true;
  showError("");
  window.scrollTo({ top: 0, behavior: "smooth" });
});

/* ---------- disease library ---------- */
function renderLibrary() {
  const query = (els.librarySearch.value || "").trim().toLowerCase();
  els.library.replaceChildren();
  const byPlant = new Map();
  allClasses.forEach((c) => {
    const haystack = (c.plant + " " + c.condition + " " + c.label).toLowerCase();
    if (query && !haystack.includes(query)) return;
    if (!byPlant.has(c.plant)) byPlant.set(c.plant, []);
    byPlant.get(c.plant).push(c);
  });
  let shown = 0;
  byPlant.forEach((classes, plant) => {
    const group = el("div", "crop-group");
    const heading = el("h3", null, plant + " ");
    heading.appendChild(el("span", "crop-count", "(" + classes.length + " " + t("classesWord") + ")"));
    group.appendChild(heading);
    const grid = el("div", "class-grid");
    classes.forEach((c) => {
      shown += 1;
      const card = el("button", "class-card");
      card.type = "button";
      card.appendChild(el("span", "class-name", c.condition));
      card.appendChild(el("span", "dot " + (c.is_healthy ? "dot-healthy" : "dot-diseased")));
      card.addEventListener("click", () => openGuide(c));
      grid.appendChild(card);
    });
    group.appendChild(grid);
    els.library.appendChild(group);
  });
  els.libraryEmpty.hidden = shown !== 0;
}
els.librarySearch.addEventListener("input", renderLibrary);

async function loadLibrary() {
  try {
    const [classesRes, infoRes] = await Promise.all([
      fetch("/classes"),
      fetch("/disease-info"),
    ]);
    allClasses = await classesRes.json();
    diseaseInfo = await infoRes.json();
  } catch (e) {
    allClasses = [];
    diseaseInfo = {};
  }
  els.libraryLoading.hidden = true;
  renderLibrary();
}

/* ---------- guide modal ---------- */
function openGuide(cls) {
  const info = diseaseInfo[cls.label] || {};
  els.guideTitle.textContent = cls.plant + " — " + cls.condition;
  setBadge(els.guideBadge, Boolean(cls.is_healthy), info.severity);
  els.guideBody.replaceChildren();
  infoSections(info).forEach((section) => {
    els.guideBody.appendChild(el("h5", null, section.heading));
    els.guideBody.appendChild(section.body);
  });
  els.modal.hidden = false;
  els.guideClose.focus();
}
function closeGuide() {
  els.modal.hidden = true;
}
els.guideClose.addEventListener("click", closeGuide);
els.modal.querySelector("[data-close-modal]").addEventListener("click", closeGuide);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !els.modal.hidden) closeGuide();
});

/* ---------- init ---------- */
refreshHealth();
loadLibrary();
