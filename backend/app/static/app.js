"use strict";
/* SaNura SPA — vanilla JS, same-origin API (no config, no CDN).
   Two portals: farmer (chadkrishi) and pharmacist. Token in localStorage.
   All API/user text is escaped before insertion (esc()). */

const I18N = {
  en: {
    heroTitle: "Scan a leaf. Know your plant.",
    heroSub: "SaNura identifies plant diseases from a leaf photo — with cause, remedy and prevention for rooftop gardeners (chadkrishi), and compounds, scientific name and medicines for pharmacists.",
    featScan: "📷 Leaf scan", featGarden: "🪴 My Garden", featPharma: "💊 Compounds & medicines", featLibrary: "📚 Disease library",
    signIn: "Sign in", signUp: "Create account", logout: "Log out",
    farmer: "Chadkrishi", farmerDesc: "Rooftop gardener / farmer — disease, cause, remedy, prevention + My Garden care cards.",
    pharmacist: "Pharmacist", pharmacistDesc: "Compounds, scientific name, medicinal uses and medicines derived from the plant.",
    choosePortal: "Choose your portal", name: "Your name", email: "Email", password: "Password",
    demoTitle: "Just testing? One-tap demo login:", demoFarmer: "🌱 Demo Chadkrishi", demoPharma: "💊 Demo Pharmacist",
    scan: "Scan leaf", garden: "My Garden", library: "Disease library", profiles: "Plant profiles",
    scanTitleFarmer: "Scan your leaf", scanSubFarmer: "Photo of a single leaf, good light, plain background works best.",
    scanTitlePharma: "Identify a plant", scanSubPharma: "Scan a leaf to see its scientific name, compounds and medicines derived from it.",
    dropHere: "Drag & drop a leaf photo here, or", choosePhoto: "📁 Choose photo", camera: "📷 Camera",
    scanBtn: "🔍 Scan leaf", scanning: "Scanning…", scanAnother: "Scan another leaf",
    confidence: "Confidence", top3: "Top 3 predictions",
    healthy: "Healthy", diseased: "Diseased", severity: "Severity",
    cause: "Cause (karon)", symptoms: "Symptoms", treatment: "Remedy (protikaar)", prevention: "Prevention (protirodh)",
    organic: "🌿 Organic / cultural (try first)", chemical: "🧪 Chemical (follow label & local rules)",
    compounds: "Key compounds", compound: "Compound", part: "Plant part", note: "Note",
    medicinalUses: "Medicinal / traditional uses", medicines: "Medicines & products derived",
    safety: "Safety notes", scientificName: "Scientific name", family: "Family", origin: "Origin",
    condition: "Leaf condition", careGuide: "Care guide",
    watering: "💧 Watering", sunlight: "☀️ Sunlight", soil: "🪨 Soil", fertilizer: "🧪 Fertilizer",
    pruning: "✂️ Pruning", problems: "🐛 Common problems", harvest: "🧺 Harvest",
    gardenTitle: "My Garden", gardenSub: "Your rooftop plants. Tap a plant to open its care card.",
    addPlant: "➕ Add a plant", plantName: "Plant name (e.g. My tomato 1)", cropType: "Crop type",
    custom: "Custom / other", plantedDate: "Planted date", location: "Location (e.g. rooftop, balcony)",
    note: "Note (optional)", add: "Add to garden", delete: "Delete",
    gardenEmpty: "No plants yet. Add your first plant above 🌱",
    plantedOn: "Planted", searchPlants: "Search plants, compounds, scientific names…",
    searchDiseases: "Search diseases or crops…",
    profilesTitle: "Plant profiles", profilesSub: "Compounds, medicines and care for all 14 crops — no scan needed.",
    libraryTitle: "Disease library", librarySub: "All 38 PlantVillage classes: cause, symptoms, remedy, prevention.",
    modelReady: "Model ready", modelNot: "Model not loaded",
    modelNotMsg: "The model is not loaded on the server yet. Put cnn_best.keras (or cnn_best.keras.zip) in backend/models/ and restart the server, then scan again. You can still browse profiles, library and My Garden.",
    welcome: "Welcome", added: "Plant added to your garden 🌿", deleted: "Plant removed",
    footer: "SaNura gives AI-based suggestions, not a professional diagnosis. Compound/medicinal information is educational only, not medical advice.",
    genericCare: "General care", genericCareText: "Water when the top soil dries, give bright light, use well-draining soil, feed lightly every 2-3 weeks in the growing season, remove dead leaves, and check weekly for pests.",
    viewCare: "Care card →", daysOld: "days old",
    verifyTitle: "Verify your email",
    verifyEmailNote: "We sent a 6-digit code to your email. Enter it below to activate your account (expires in 15 minutes). Check spam/promotions if you don't see it.",
    verifyConsoleNote: "Local mode (no email server configured): your 6-digit code was printed in the server CMD/console window where run.bat is running. Enter it below (expires in 15 minutes).",
    verifyUnknownNote: "Your account is not verified yet. Enter the 6-digit code sent to your email — in local mode it is printed in the server CMD/console window. No code? Use Resend code.",
    codeLabel: "6-digit verification code", verifyBtn: "Verify & sign in",
    resendBtn: "Resend code", codeResentEmail: "A new code was sent to your email.",
    codeResentConsole: "A new code was printed in the server CMD/console window.",
  },
  bn: {
    heroTitle: "Pata scan koro. Gach-ke cheno.",
    heroSub: "SaNura pata-r chobi theke rog chine dey — chadkrishider jonno karon, protikaar o protirodh, ar pharmacist-der jonno compounds, scientific name o medicine-er tothyo.",
    featScan: "📷 Pata scan", featGarden: "🪴 My Garden", featPharma: "💊 Compounds o medicine", featLibrary: "📚 Rog-er library",
    signIn: "Sign in", signUp: "Account khulo", logout: "Log out",
    farmer: "Chadkrishi", farmerDesc: "Chad-bagan / krishi — rog, karon, protikaar, protirodh + My Garden care card.",
    pharmacist: "Pharmacist", pharmacistDesc: "Compounds, scientific name, oshudhi bebohar o ei gach theke toiri medicine.",
    choosePortal: "Tomar portal beche nao", name: "Tomar nam", email: "Email", password: "Password",
    demoTitle: "Shudhu test korte chao? Ek-tap demo login:", demoFarmer: "🌱 Demo Chadkrishi", demoPharma: "💊 Demo Pharmacist",
    scan: "Pata scan", garden: "My Garden", library: "Rog-er library", profiles: "Gach-er profile",
    scanTitleFarmer: "Tomar pata scan koro", scanSubFarmer: "Ekta pata, bhalo alo, sadamata background — etei best result ashe.",
    scanTitlePharma: "Gach chinnito koro", scanSubPharma: "Pata scan kore scientific name, compounds o medicine-er tothyo dekho.",
    dropHere: "Pata-r chobi ekhane drag & drop koro, ba", choosePhoto: "📁 Chobi beche nao", camera: "📷 Camera",
    scanBtn: "🔍 Scan koro", scanning: "Scan hocche…", scanAnother: "Arekta pata scan koro",
    confidence: "Confidence", top3: "Top 3 prediction",
    healthy: "Sustho", diseased: "Rogakranto", severity: "Severity",
    cause: "Karon", symptoms: "Lokkhon", treatment: "Protikaar", prevention: "Protirodh",
    organic: "🌿 Organic / cultural (age eta try koro)", chemical: "🧪 Chemical (label o local niyom mano)",
    compounds: "Prodhan compounds", compound: "Compound", part: "Gach-er ongsho", note: "Note",
    medicinalUses: "Oshudhi / oitijjobahi bebohar", medicines: "Ei gach theke toiri medicine o product",
    safety: "Safety note", scientificName: "Scientific name", family: "Family", origin: "Utpotti",
    condition: "Pata-r obostha", careGuide: "Jotno guide",
    watering: "💧 Pani", sunlight: "☀️ Rod", soil: "🪨 Mati", fertilizer: "🧪 Shar",
    pruning: "✂️ Chatai (pruning)", problems: "🐛 Sadharon somossa", harvest: "🧺 Foshon tola",
    gardenTitle: "My Garden", gardenSub: "Tomar chad-er gachgulo. Gach-e tap korlei care card khulbe.",
    addPlant: "➕ Gach jog koro", plantName: "Gach-er nam (jemon: Amar tomato 1)", cropType: "Foshon-er dhoron",
    custom: "Custom / onno", plantedDate: "Lagano-r tarikh", location: "Jayga (jemon: chad, balcony)",
    note: "Note (optional)", add: "Garden-e jog koro", delete: "Muche felo",
    gardenEmpty: "Ekhono kono gach nai. Upor theke prothom gach-ta jog koro 🌱",
    plantedOn: "Lagano", searchPlants: "Gach, compound, scientific name khujo…",
    searchDiseases: "Rog ba foshon khujo…",
    profilesTitle: "Gach-er profile", profilesSub: "14-ti foshon-er compounds, medicine o jotno — scan charai dekha jabe.",
    libraryTitle: "Rog-er library", librarySub: "38-ti class: karon, lokkhon, protikaar, protirodh.",
    modelReady: "Model ready", modelNot: "Model load hoyni",
    modelNotMsg: "Server-e model ekhono load hoyni. cnn_best.keras (ba cnn_best.keras.zip) backend/models/-e rekhe server restart kore abar scan koro. Profile, library o My Garden ekhono bebohar kora jabe.",
    welcome: "Shagotom", added: "Gach garden-e jog hoyeche 🌿", deleted: "Gach muche fela hoyeche",
    footer: "SaNura AI-based poramorsho dey, professional diagnosis noy. Compound/oshudhi tothyo shudhu shikkhamulok, medical advice noy.",
    genericCare: "Sadharon jotno", genericCareText: "Uporer mati shukale pani dao, ujjol alo dao, pani-nishkashon hoy emon mati bebohar koro, baronto mousume 2-3 soptahe halka shar dao, mora pata shorao, ar proti soptahe poka ache kina dekho.",
    viewCare: "Care card →", daysOld: "din boyosh",
    verifyTitle: "Email verify koro",
    verifyEmailNote: "Tomar email-e 6-digit code pathano hoyeche. Account active korte niche code-ta dao (15 minute-e expire hobe). Na pele spam/promotions folder check koro.",
    verifyConsoleNote: "Local mode (email server set kora nai): 6-digit code-ta server-er CMD/console window-te print hoyeche, jekhane run.bat cholche. Niche code-ta dao (15 minute-e expire hobe).",
    verifyUnknownNote: "Tomar account ekhono verified na. Email-e pathano 6-digit code-ta dao — local mode-e code server-er CMD/console window-te print hoy. Code na pele Resend code dao.",
    codeLabel: "6-digit verification code", verifyBtn: "Verify kore sign in koro",
    resendBtn: "Abar code pathao", codeResentEmail: "Notun code tomar email-e pathano hoyeche.",
    codeResentConsole: "Notun code server-er CMD/console window-te print hoyeche.",
  },
};

const CROPS = ["Apple","Blueberry","Cherry (including sour)","Corn (maize)","Grape",
  "Orange","Peach","Pepper, bell","Potato","Raspberry","Soybean","Squash","Strawberry","Tomato"];
const CROP_EMOJI = {"Apple":"🍎","Blueberry":"🫐","Cherry (including sour)":"🍒",
  "Corn (maize)":"🌽","Grape":"🍇","Orange":"🍊","Peach":"🍑","Pepper, bell":"🫑",
  "Potato":"🥔","Raspberry":"🍓","Soybean":"🫘","Squash":"🎃","Strawberry":"🍓",
  "Tomato":"🍅","Custom":"🌱"};

let lang = localStorage.getItem("sanura_lang") || "en";
let user = null;
let profilesCache = null;
let diseaseCache = null;
let currentView = "scan";
const t = (k) => (I18N[lang] && I18N[lang][k]) || I18N.en[k] || k;
const $app = () => document.getElementById("app");

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
function token() { return localStorage.getItem("sanura_token"); }

async function api(path, opts = {}) {
  const headers = { ...(opts.headers || {}) };
  if (token()) headers["Authorization"] = "Bearer " + token();
  if (opts.json !== undefined) {
    headers["Content-Type"] = "application/json";
    opts.body = JSON.stringify(opts.json);
    delete opts.json;
  }
  const res = await fetch(path, { ...opts, headers });
  let data = null;
  try { data = await res.json(); } catch (e) { /* no JSON body */ }
  if (!res.ok) {
    const msg = (data && data.detail) || ("Request failed (" + res.status + ")");
    const err = new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
    err.status = res.status;
    err.code = data && data.code;
    throw err;
  }
  return data;
}

function toast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.hidden = false;
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => { el.hidden = true; }, 3200);
}

function openModal(html) {
  document.getElementById("modalContent").innerHTML = html;
  document.getElementById("modalBackdrop").hidden = false;
}
function closeModal() { document.getElementById("modalBackdrop").hidden = true; }

async function loadProfiles() {
  if (!profilesCache) profilesCache = (await api("/plant-profiles")).profiles;
  return profilesCache;
}
async function loadDiseases() {
  if (!diseaseCache) diseaseCache = await api("/disease-info");
  return diseaseCache;
}
function profileFor(plant) {
  if (!profilesCache) return null;
  return profilesCache.find((p) => p.plant === plant) || null;
}

async function refreshModelPill() {
  const pill = document.getElementById("modelPill");
  try {
    const h = await api("/health");
    pill.textContent = h.model_loaded ? "● " + t("modelReady") : "● " + t("modelNot");
    pill.className = "pill " + (h.model_loaded ? "pill-ready" : "pill-not");
  } catch (e) {
    pill.textContent = "● …";
    pill.className = "pill pill-unknown";
  }
}

/* ------------------------------------------------------------ chrome/nav */
function renderChrome() {
  const nav = document.getElementById("mainNav");
  const chip = document.getElementById("userChip");
  const logoutBtn = document.getElementById("logoutBtn");
  document.getElementById("langToggle").textContent = lang === "en" ? "বাংলা" : "English";
  document.getElementById("footerDisclaimer").textContent = t("footer");
  logoutBtn.textContent = t("logout");
  if (!user) {
    nav.hidden = true; chip.hidden = true; logoutBtn.hidden = true;
    return;
  }
  const items = user.role === "pharmacist"
    ? [["scan", "🔍 " + t("scan")], ["profiles", "💊 " + t("profiles")],
       ["garden", "🪴 " + t("garden")], ["library", "📚 " + t("library")]]
    : [["scan", "🔍 " + t("scan")], ["garden", "🪴 " + t("garden")],
       ["library", "📚 " + t("library")], ["profiles", "🌿 " + t("profiles")]];
  nav.innerHTML = items.map(([v, label]) =>
    `<button type="button" data-view="${v}" class="${currentView === v ? "active" : ""}">${esc(label)}</button>`
  ).join("");
  nav.hidden = false;
  nav.querySelectorAll("button").forEach((b) =>
    b.addEventListener("click", () => showView(b.dataset.view)));
  chip.hidden = false;
  chip.textContent = (user.role === "pharmacist" ? "💊 " : "🌱 ") + user.name;
  logoutBtn.hidden = false;
}

function showView(view) {
  currentView = view;
  renderChrome();
  if (!user) return renderAuth();
  if (view === "garden") return renderGarden();
  if (view === "library") return renderLibrary();
  if (view === "profiles") return renderProfiles();
  return renderScan();
}

/* ------------------------------------------------------------------ auth */
function renderAuth() {
  renderChrome();
  let mode = "login";           // login | signup
  let role = "farmer";          // farmer | pharmacist
  $app().innerHTML = `
    <section class="hero">
      <h1>🌿 ${esc(t("heroTitle"))}</h1>
      <p>${esc(t("heroSub"))}</p>
      <div class="hero-features">
        <span>${esc(t("featScan"))}</span><span>${esc(t("featGarden"))}</span>
        <span>${esc(t("featPharma"))}</span><span>${esc(t("featLibrary"))}</span>
      </div>
    </section>
    <div class="auth-grid">
      <section class="card">
        <h2>${esc(t("choosePortal"))}</h2>
        <div class="role-cards">
          <button type="button" class="role-card selected" data-role="farmer">
            <div class="role-emoji">🌱</div><h3>${esc(t("farmer"))}</h3><p>${esc(t("farmerDesc"))}</p>
          </button>
          <button type="button" class="role-card" data-role="pharmacist">
            <div class="role-emoji">💊</div><h3>${esc(t("pharmacist"))}</h3><p>${esc(t("pharmacistDesc"))}</p>
          </button>
        </div>
        <div class="auth-tabs">
          <button type="button" id="tabLogin" class="active">${esc(t("signIn"))}</button>
          <button type="button" id="tabSignup">${esc(t("signUp"))}</button>
        </div>
        <div id="authError"></div>
        <div id="verifyBox"></div>
        <form id="authForm">
          <div class="field" id="nameField" hidden>
            <label for="authName">${esc(t("name"))}</label>
            <input id="authName" autocomplete="name">
          </div>
          <div class="field">
            <label for="authEmail">${esc(t("email"))}</label>
            <input id="authEmail" type="email" required autocomplete="email" placeholder="you@example.com">
          </div>
          <div class="field">
            <label for="authPassword">${esc(t("password"))}</label>
            <input id="authPassword" type="password" required autocomplete="current-password" minlength="6">
          </div>
          <button class="btn btn-block" id="authSubmit" type="submit">${esc(t("signIn"))}</button>
        </form>
        <div class="demo-box">
          <p>${esc(t("demoTitle"))}</p>
          <div class="demo-btns">
            <button type="button" class="btn btn-light" id="demoFarmer">${esc(t("demoFarmer"))}</button>
            <button type="button" class="btn btn-light" id="demoPharma">${esc(t("demoPharma"))}</button>
          </div>
        </div>
      </section>
      <section class="card">
        <h2>🌿 SaNura</h2>
        <ul class="portal-points">
          <li><span class="pp-emoji">🌱</span><div><b>${esc(t("farmer"))}</b><span>${esc(t("farmerDesc"))}</span></div></li>
          <li><span class="pp-emoji">💊</span><div><b>${esc(t("pharmacist"))}</b><span>${esc(t("pharmacistDesc"))}</span></div></li>
          <li><span class="pp-emoji">🪴</span><div><b>${esc(t("garden"))}</b><span>${esc(t("gardenSub"))}</span></div></li>
          <li><span class="pp-emoji">📚</span><div><b>${esc(t("library"))}</b><span>${esc(t("librarySub"))}</span></div></li>
        </ul>
      </section>
    </div>`;

  const setMode = (m) => {
    mode = m;
    document.getElementById("tabLogin").classList.toggle("active", m === "login");
    document.getElementById("tabSignup").classList.toggle("active", m === "signup");
    document.getElementById("nameField").hidden = m !== "signup";
    document.getElementById("authSubmit").textContent =
      m === "signup" ? t("signUp") : t("signIn");
  };
  document.getElementById("tabLogin").addEventListener("click", () => setMode("login"));
  document.getElementById("tabSignup").addEventListener("click", () => setMode("signup"));
  document.querySelectorAll(".role-card").forEach((card) =>
    card.addEventListener("click", () => {
      role = card.dataset.role;
      document.querySelectorAll(".role-card").forEach((c) =>
        c.classList.toggle("selected", c === card));
    }));

  const finishLogin = (data) => {
    localStorage.setItem("sanura_token", data.token);
    user = data.user;
    toast(t("welcome") + ", " + user.name + " 🌿");
    showView("scan");
  };

  // Email verification step: shown after signup, and when login is
  // blocked because the account is not verified yet.
  const showVerify = (email, delivery) => {
    const note = delivery === "email" ? t("verifyEmailNote")
      : delivery === "console" ? t("verifyConsoleNote")
      : t("verifyUnknownNote");
    document.getElementById("authForm").hidden = true;
    document.getElementById("verifyBox").innerHTML = `
      <div class="verify-box">
        <h3>✉️ ${esc(t("verifyTitle"))}</h3>
        <p>${esc(note)}</p>
        <p><b>${esc(email)}</b></p>
        <div id="verifyError"></div>
        <form id="verifyForm">
          <div class="field">
            <label for="verifyCode">${esc(t("codeLabel"))}</label>
            <input id="verifyCode" inputmode="numeric" autocomplete="one-time-code"
                   maxlength="6" pattern="[0-9]{6}" required placeholder="123456">
          </div>
          <button class="btn btn-block" type="submit">${esc(t("verifyBtn"))}</button>
        </form>
        <button type="button" class="btn btn-light btn-block" id="resendBtn"
                style="margin-top:8px">${esc(t("resendBtn"))}</button>
      </div>`;
    document.getElementById("verifyForm").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const code = document.getElementById("verifyCode").value.trim();
      try {
        finishLogin(await api("/auth/verify",
          { method: "POST", json: { email, code } }));
      } catch (e) {
        document.getElementById("verifyError").innerHTML =
          `<div class="form-error">${esc(e.message)}</div>`;
      }
    });
    document.getElementById("resendBtn").addEventListener("click", async () => {
      try {
        const data = await api("/auth/resend",
          { method: "POST", json: { email } });
        toast(data.delivery === "email" ? t("codeResentEmail")
                                        : t("codeResentConsole"));
        showVerify(email, data.delivery);
      } catch (e) {
        document.getElementById("verifyError").innerHTML =
          `<div class="form-error">${esc(e.message)}</div>`;
      }
    });
  };

  const doAuth = async (payload, path) => {
    const errBox = document.getElementById("authError");
    errBox.innerHTML = "";
    try {
      const data = await api(path, { method: "POST", json: payload });
      if (data.verification_required) {   // signup: verify email first
        showVerify(data.email || payload.email, data.delivery);
        return;
      }
      finishLogin(data);
    } catch (e) {
      errBox.innerHTML = `<div class="form-error">${esc(e.message)}</div>`;
      if (e.code === "email_not_verified" && payload.email) {
        showVerify(payload.email, null);
      }
    }
  };

  document.getElementById("authForm").addEventListener("submit", (ev) => {
    ev.preventDefault();
    const email = document.getElementById("authEmail").value.trim();
    const password = document.getElementById("authPassword").value;
    if (mode === "signup") {
      doAuth({ name: document.getElementById("authName").value.trim(),
               email, password, role }, "/auth/signup");
    } else {
      doAuth({ email, password }, "/auth/login");
    }
  });
  document.getElementById("demoFarmer").addEventListener("click", () =>
    doAuth({ email: "farmer@sanura.demo", password: "farmer123" }, "/auth/login"));
  document.getElementById("demoPharma").addEventListener("click", () =>
    doAuth({ email: "pharmacist@sanura.demo", password: "pharma123" }, "/auth/login"));
}

/* ------------------------------------------------------------------ scan */
function renderScan() {
  const pharma = user.role === "pharmacist";
  $app().innerHTML = `
    <div class="page-head">
      <h1>${pharma ? "💊" : "🌱"} ${esc(pharma ? t("scanTitlePharma") : t("scanTitleFarmer"))}</h1>
      <p>${esc(pharma ? t("scanSubPharma") : t("scanSubFarmer"))}</p>
    </div>
    <section class="card">
      <div id="dropZone" class="drop-zone">
        <div class="dz-emoji">🍃</div>
        <p>${esc(t("dropHere"))}</p>
        <div class="scan-actions">
          <button type="button" class="btn" id="chooseBtn">${esc(t("choosePhoto"))}</button>
          <button type="button" class="btn btn-light" id="cameraBtn">${esc(t("camera"))}</button>
        </div>
        <input type="file" id="fileInput" accept="image/jpeg,image/png,image/webp" hidden>
        <input type="file" id="cameraInput" accept="image/*" capture="environment" hidden>
      </div>
      <div id="previewBox" style="margin-top:16px"></div>
      <div id="scanError"></div>
      <button type="button" class="btn btn-block" id="scanBtn" disabled>${esc(t("scanBtn"))}</button>
    </section>
    <div id="resultBox"></div>`;

  let selectedFile = null;
  const fileInput = document.getElementById("fileInput");
  const cameraInput = document.getElementById("cameraInput");
  const scanBtn = document.getElementById("scanBtn");

  const setFile = (file) => {
    if (!file) return;
    selectedFile = file;
    const url = URL.createObjectURL(file);
    document.getElementById("previewBox").innerHTML =
      `<img class="preview-img" src="${url}" alt="leaf preview">`;
    scanBtn.disabled = false;
    document.getElementById("scanError").innerHTML = "";
  };
  document.getElementById("chooseBtn").addEventListener("click", () => fileInput.click());
  document.getElementById("cameraBtn").addEventListener("click", () => cameraInput.click());
  fileInput.addEventListener("change", () => setFile(fileInput.files[0]));
  cameraInput.addEventListener("change", () => setFile(cameraInput.files[0]));

  const dz = document.getElementById("dropZone");
  ["dragenter", "dragover"].forEach((ev) => dz.addEventListener(ev, (e) => {
    e.preventDefault(); dz.classList.add("dragging");
  }));
  ["dragleave", "drop"].forEach((ev) => dz.addEventListener(ev, (e) => {
    e.preventDefault(); dz.classList.remove("dragging");
  }));
  dz.addEventListener("drop", (e) => setFile(e.dataTransfer.files[0]));

  scanBtn.addEventListener("click", async () => {
    if (!selectedFile) return;
    scanBtn.disabled = true;
    scanBtn.innerHTML = `<span class="spinner"></span> ${esc(t("scanning"))}`;
    document.getElementById("scanError").innerHTML = "";
    try {
      const form = new FormData();
      form.append("file", selectedFile);
      const result = await api("/predict", { method: "POST", body: form });
      await loadProfiles();
      renderResult(result);
    } catch (e) {
      const msg = e.status === 503 ? t("modelNotMsg") : e.message;
      document.getElementById("scanError").innerHTML =
        `<div class="error-box">${esc(msg)}</div>`;
    } finally {
      scanBtn.disabled = false;
      scanBtn.textContent = t("scanBtn");
      refreshModelPill();
    }
  });
}

function confBar(pct) {
  return `<div class="conf-bar"><div class="conf-fill" style="width:${Math.max(0, Math.min(100, pct))}%"></div></div>`;
}
function listHtml(items) {
  return "<ul>" + (items || []).map((i) => `<li>${esc(i)}</li>`).join("") + "</ul>";
}

function renderResult(r) {
  const pharma = user.role === "pharmacist";
  const info = r.info || {};
  const profile = r.plant_profile || profileFor(r.plant);
  const pct = Math.round(r.confidence * 1000) / 10;
  const healthy = info.is_healthy;

  let html = `<section class="card result-card">
    <h2 style="margin:0 0 4px">${esc(CROP_EMOJI[r.plant] || "🌿")} ${esc(r.plant)} — ${esc(r.condition)}
      <span class="badge ${healthy ? "badge-healthy" : "badge-diseased"}">${esc(healthy ? t("healthy") : t("diseased"))}</span>
      ${info.severity ? `<span class="badge badge-sev">${esc(t("severity"))}: ${esc(info.severity)}</span>` : ""}
    </h2>
    ${profile ? `<p class="sci-name">${esc(profile.scientific_name)}</p>` : ""}
    <p style="margin:8px 0 0"><b>${esc(t("confidence"))}: ${pct}%</b></p>
    ${confBar(pct)}
    ${r.low_confidence ? `<div class="warning-box">⚠️ ${esc(r.warning || "")}</div>` : ""}
    <h4>${esc(t("top3"))}</h4>
    <ul class="top3">${r.top3.map((x) => `
      <li><span>${esc(x.plant)} — ${esc(x.condition)}</span><b>${(x.confidence * 100).toFixed(1)}%</b>
      ${confBar(x.confidence * 100)}</li>`).join("")}
    </ul>`;

  if (pharma && profile) {
    html += profileDetailHtml(profile, r);
  } else {
    html += `
    <div class="tabs" id="resultTabs">
      <button type="button" data-tab="cause" class="active">${esc(t("cause"))}</button>
      <button type="button" data-tab="symptoms">${esc(t("symptoms"))}</button>
      <button type="button" data-tab="treatment">${esc(t("treatment"))}</button>
      <button type="button" data-tab="prevention">${esc(t("prevention"))}</button>
      ${profile ? `<button type="button" data-tab="care">${esc(t("careGuide"))}</button>` : ""}
    </div>
    <div class="tab-panel" id="tab-cause"><p>${esc(info.cause || "—")}</p></div>
    <div class="tab-panel" id="tab-symptoms" hidden>${listHtml(info.symptoms)}</div>
    <div class="tab-panel" id="tab-treatment" hidden>
      <h4>${esc(t("organic"))}</h4>${listHtml(info.treatment && info.treatment.organic)}
      <h4>${esc(t("chemical"))}</h4>${listHtml(info.treatment && info.treatment.chemical)}
    </div>
    <div class="tab-panel" id="tab-prevention" hidden>${listHtml(info.prevention)}</div>
    ${profile ? `<div class="tab-panel" id="tab-care" hidden>${careHtml(profile)}</div>` : ""}`;
  }

  html += `
    <p class="disclaimer">${esc(r.disclaimer || "")}
    ${pharma ? "<br>" + esc(r.pharma_disclaimer || "") : ""}</p>
    <button type="button" class="btn btn-light" id="againBtn">${esc(t("scanAnother"))}</button>
  </section>`;

  const box = document.getElementById("resultBox");
  box.innerHTML = html;
  box.scrollIntoView({ behavior: "smooth", block: "start" });
  document.getElementById("againBtn").addEventListener("click", () => renderScan());
  const tabs = document.getElementById("resultTabs");
  if (tabs) {
    tabs.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
      tabs.querySelectorAll("button").forEach((x) => x.classList.toggle("active", x === b));
      ["cause", "symptoms", "treatment", "prevention", "care"].forEach((name) => {
        const panel = document.getElementById("tab-" + name);
        if (panel) panel.hidden = name !== b.dataset.tab;
      });
    }));
  }
}

function careHtml(profile) {
  const c = profile.care || {};
  const item = (label, val) =>
    `<div class="care-item"><b>${esc(label)}</b><p>${esc(val || "—")}</p></div>`;
  return `<div class="care-grid">
    ${item(t("watering"), c.watering)}${item(t("sunlight"), c.sunlight)}
    ${item(t("soil"), c.soil)}${item(t("fertilizer"), c.fertilizer)}
    ${item(t("pruning"), c.pruning)}${item(t("problems"), c.common_problems)}
    ${item(t("harvest"), c.harvest)}
  </div>`;
}

function profileDetailHtml(p, scanResult) {
  const rows = (p.compounds || []).map((c) =>
    `<tr><td><b>${esc(c.name)}</b></td><td>${esc(c.part)}</td><td>${esc(c.note)}</td></tr>`).join("");
  return `
    <div class="meta-grid">
      <div><b>${esc(t("scientificName"))}</b><span class="sci-name">${esc(p.scientific_name)}</span></div>
      <div><b>${esc(t("family"))}</b>${esc(p.family)}</div>
      <div><b>${esc(t("origin"))}</b>${esc(p.origin)}</div>
      ${scanResult ? `<div><b>${esc(t("condition"))}</b>${esc(scanResult.condition)}</div>` : ""}
    </div>
    <p>${esc(p.description || "")}</p>
    <h3>🧪 ${esc(t("compounds"))}</h3>
    <table class="compounds"><thead><tr>
      <th>${esc(t("compound"))}</th><th>${esc(t("part"))}</th><th>${esc(t("note"))}</th>
    </tr></thead><tbody>${rows}</tbody></table>
    <h3>💊 ${esc(t("medicines"))}</h3>${listHtml(p.medicines_products)}
    <h3>🌿 ${esc(t("medicinalUses"))}</h3>${listHtml(p.medicinal_uses)}
    <h3>⚠️ ${esc(t("safety"))}</h3>${listHtml(p.safety_notes)}
    <h3>🪴 ${esc(t("careGuide"))}</h3>${careHtml(p)}`;
}

/* -------------------------------------------------------------- My Garden */
async function renderGarden() {
  $app().innerHTML = `
    <div class="page-head"><h1>🪴 ${esc(t("gardenTitle"))}</h1><p>${esc(t("gardenSub"))}</p></div>
    <section class="card">
      <h2>${esc(t("addPlant"))}</h2>
      <div id="gardenError"></div>
      <form id="gardenForm">
        <div class="garden-form-grid">
          <div class="field"><label>${esc(t("plantName"))}</label>
            <input id="gName" required maxlength="80"></div>
          <div class="field"><label>${esc(t("cropType"))}</label>
            <select id="gCrop">
              ${CROPS.map((c) => `<option value="${esc(c)}">${esc(CROP_EMOJI[c] || "🌿")} ${esc(c)}</option>`).join("")}
              <option value="Custom">🌱 ${esc(t("custom"))}</option>
            </select></div>
          <div class="field"><label>${esc(t("plantedDate"))}</label>
            <input id="gDate" type="date"></div>
          <div class="field"><label>${esc(t("location"))}</label>
            <input id="gLocation" maxlength="80"></div>
        </div>
        <div class="field"><label>${esc(t("note"))}</label>
          <textarea id="gNote" rows="2" maxlength="300"></textarea></div>
        <button class="btn" type="submit">${esc(t("add"))}</button>
      </form>
    </section>
    <div id="gardenGrid" style="margin-top:18px"></div>`;

  await loadProfiles();
  const load = async () => {
    const plants = await api("/garden");
    const grid = document.getElementById("gardenGrid");
    if (!plants.length) {
      grid.innerHTML = `<div class="card empty-state"><div class="es-emoji">🪴</div><p>${esc(t("gardenEmpty"))}</p></div>`;
      return;
    }
    grid.innerHTML = `<div class="grid">${plants.map((p) => {
      let age = "";
      if (p.planted_date) {
        const days = Math.floor((Date.now() - new Date(p.planted_date)) / 86400000);
        if (days >= 0) age = ` · ${days} ${t("daysOld")}`;
      }
      return `<div class="plant-card" data-id="${p.id}" role="button" tabindex="0">
        <div class="pc-emoji">${esc(CROP_EMOJI[p.crop_type] || "🌱")}</div>
        <h3>${esc(p.plant_name)}</h3>
        <p>${esc(p.crop_type)}${p.location ? " · 📍 " + esc(p.location) : ""}</p>
        ${p.planted_date ? `<p>${esc(t("plantedOn"))}: ${esc(p.planted_date)}${esc(age)}</p>` : ""}
        ${p.note ? `<p>${esc(p.note)}</p>` : ""}
        <div class="pc-actions">
          <button type="button" class="btn btn-light btn-small" data-care="${p.id}">${esc(t("viewCare"))}</button>
          <button type="button" class="btn btn-danger btn-small" data-del="${p.id}">${esc(t("delete"))}</button>
        </div>
      </div>`;
    }).join("")}</div>`;

    const openCare = (p) => {
      const profile = profileFor(p.crop_type);
      openModal(`
        <h2 style="margin-top:0">${esc(CROP_EMOJI[p.crop_type] || "🌱")} ${esc(p.plant_name)}</h2>
        <p style="color:var(--muted)">${esc(p.crop_type)}
          ${profile ? ` · <span class="sci-name">${esc(profile.scientific_name)}</span>` : ""}
          ${p.location ? " · 📍 " + esc(p.location) : ""}
          ${p.planted_date ? `<br>${esc(t("plantedOn"))}: ${esc(p.planted_date)}` : ""}
          ${p.note ? `<br>${esc(p.note)}` : ""}</p>
        <h3>🪴 ${esc(t("careGuide"))}</h3>
        ${profile ? careHtml(profile)
                  : `<div class="care-item"><b>${esc(t("genericCare"))}</b><p>${esc(t("genericCareText"))}</p></div>`}
        ${profile ? `<h3>⚠️ ${esc(t("safety"))}</h3>${listHtml(profile.safety_notes)}` : ""}`);
    };
    grid.querySelectorAll(".plant-card").forEach((card) => {
      const p = plants.find((x) => x.id === Number(card.dataset.id));
      card.addEventListener("click", (e) => {
        if (e.target.closest("[data-del]")) return;
        openCare(p);
      });
    });
    grid.querySelectorAll("[data-del]").forEach((b) =>
      b.addEventListener("click", async (e) => {
        e.stopPropagation();
        await api("/garden/" + b.dataset.del, { method: "DELETE" });
        toast(t("deleted"));
        load();
      }));
  };

  document.getElementById("gardenForm").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    try {
      await api("/garden", { method: "POST", json: {
        plant_name: document.getElementById("gName").value.trim(),
        crop_type: document.getElementById("gCrop").value,
        planted_date: document.getElementById("gDate").value || null,
        location: document.getElementById("gLocation").value.trim() || null,
        note: document.getElementById("gNote").value.trim() || null,
      }});
      ev.target.reset();
      toast(t("added"));
      load();
    } catch (e) {
      document.getElementById("gardenError").innerHTML =
        `<div class="form-error">${esc(e.message)}</div>`;
    }
  });
  await load();
}

/* --------------------------------------------------------- plant profiles */
async function renderProfiles() {
  const profiles = await loadProfiles();
  $app().innerHTML = `
    <div class="page-head"><h1>💊 ${esc(t("profilesTitle"))}</h1><p>${esc(t("profilesSub"))}</p></div>
    <div class="search-row"><input id="profileSearch" type="search" placeholder="${esc(t("searchPlants"))}"></div>
    <div id="profileGrid"></div>`;
  const draw = (q) => {
    const needle = q.trim().toLowerCase();
    const hits = profiles.filter((p) => !needle ||
      JSON.stringify(p).toLowerCase().includes(needle));
    document.getElementById("profileGrid").innerHTML =
      `<div class="grid">${hits.map((p) => `
        <button type="button" class="plant-card" data-plant="${esc(p.plant)}">
          <div class="pc-emoji">${esc(CROP_EMOJI[p.plant] || "🌿")}</div>
          <h3>${esc(p.plant)}</h3>
          <p class="sci-name">${esc(p.scientific_name)}</p>
          <p>${esc(p.family)} · ${esc(p.origin)}</p>
          <p>🧪 ${esc((p.compounds || []).slice(0, 3).map((c) => c.name).join(", "))}…</p>
        </button>`).join("")}</div>`;
    document.querySelectorAll("[data-plant]").forEach((card) =>
      card.addEventListener("click", () => {
        const p = profileFor(card.dataset.plant);
        openModal(`<h2 style="margin-top:0">${esc(CROP_EMOJI[p.plant] || "🌿")} ${esc(p.plant)}</h2>
          ${profileDetailHtml(p, null)}
          <p class="disclaimer">${esc(t("footer"))}</p>`);
      }));
  };
  draw("");
  document.getElementById("profileSearch").addEventListener("input", (e) => draw(e.target.value));
}

/* --------------------------------------------------------- disease library */
async function renderLibrary() {
  const diseases = await loadDiseases();
  $app().innerHTML = `
    <div class="page-head"><h1>📚 ${esc(t("libraryTitle"))}</h1><p>${esc(t("librarySub"))}</p></div>
    <div class="search-row"><input id="diseaseSearch" type="search" placeholder="${esc(t("searchDiseases"))}"></div>
    <div id="libraryBox"></div>`;
  const draw = (q) => {
    const needle = q.trim().toLowerCase();
    const groups = {};
    Object.entries(diseases).forEach(([label, info]) => {
      const hay = (label + " " + info.plant + " " + info.condition).toLowerCase();
      if (needle && !hay.includes(needle)) return;
      (groups[info.plant] = groups[info.plant] || []).push([label, info]);
    });
    document.getElementById("libraryBox").innerHTML =
      Object.entries(groups).map(([plant, items]) => `
        <section class="library-group">
          <h3>${esc(CROP_EMOJI[plant] || "🌿")} ${esc(plant)}</h3>
          <div class="grid">${items.map(([label, info]) => `
            <button type="button" class="plant-card" data-label="${esc(label)}">
              <h3>${esc(info.condition)}</h3>
              <p><span class="badge ${info.is_healthy ? "badge-healthy" : "badge-diseased"}">
                ${esc(info.is_healthy ? t("healthy") : t("diseased"))}</span>
                ${info.severity ? `<span class="badge badge-sev">${esc(info.severity)}</span>` : ""}</p>
            </button>`).join("")}
          </div>
        </section>`).join("") ||
      `<div class="card empty-state"><div class="es-emoji">🔍</div></div>`;
    document.querySelectorAll("[data-label]").forEach((card) =>
      card.addEventListener("click", () => {
        const info = diseases[card.dataset.label];
        openModal(`
          <h2 style="margin-top:0">${esc(CROP_EMOJI[info.plant] || "🌿")} ${esc(info.plant)} — ${esc(info.condition)}</h2>
          <h3>${esc(t("cause"))}</h3><p>${esc(info.cause || "—")}</p>
          <h3>${esc(t("symptoms"))}</h3>${listHtml(info.symptoms)}
          <h3>${esc(t("treatment"))}</h3>
          <h4>${esc(t("organic"))}</h4>${listHtml(info.treatment && info.treatment.organic)}
          <h4>${esc(t("chemical"))}</h4>${listHtml(info.treatment && info.treatment.chemical)}
          <h3>${esc(t("prevention"))}</h3>${listHtml(info.prevention)}`);
      }));
  };
  draw("");
  document.getElementById("diseaseSearch").addEventListener("input", (e) => draw(e.target.value));
}

/* ------------------------------------------------------------------- boot */
document.getElementById("modalClose").addEventListener("click", closeModal);
document.getElementById("modalBackdrop").addEventListener("click", (e) => {
  if (e.target.id === "modalBackdrop") closeModal();
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeModal(); });
document.getElementById("langToggle").addEventListener("click", () => {
  lang = lang === "en" ? "bn" : "en";
  localStorage.setItem("sanura_lang", lang);
  refreshModelPill();
  showView(user ? currentView : "scan");
});
document.getElementById("brandLink").addEventListener("click", (e) => {
  e.preventDefault();
  showView(user ? "scan" : "auth");
});
document.getElementById("logoutBtn").addEventListener("click", async () => {
  try { await api("/auth/logout", { method: "POST" }); } catch (e) { /* already out */ }
  localStorage.removeItem("sanura_token");
  user = null;
  renderAuth();
});

(async function boot() {
  refreshModelPill();
  if (token()) {
    try { user = await api("/auth/me"); } catch (e) {
      localStorage.removeItem("sanura_token");
      user = null;
    }
  }
  if (user) showView("scan"); else renderAuth();
})();
