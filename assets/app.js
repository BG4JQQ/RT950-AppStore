/* RT-950 App Store - a static page over catalog.json (built by tools/build_catalog.py from the uploaded packages). */
"use strict";
const $ = (s, e = document) => e.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const view = $("#view");

/* the GitHub repository behind this page: https://<owner>.github.io/<repo>/ */
const REPO = (() => {
  const m = location.hostname.match(/^([^.]+)\.github\.io$/);
  const repo = location.pathname.split("/").filter(Boolean)[0];
  return m && repo ? `${m[1]}/${repo}` : (document.documentElement.dataset.repo || "");
})();
const GH = REPO ? `https://github.com/${REPO}` : "#";
$("#repo").href = GH;
const UPLOAD = REPO ? `${GH}/issues/new?template=upload-app.yml` : "#";
const SHARE = REPO ? `${GH}/issues/new?template=upload-data.yml` : "#";

const CAT_LABEL = { radio: "Radio", digital: "Digital modes", aprs: "APRS", satellite: "Satellite", gps: "GPS", tools: "Tools", utility: "Utility",
  game: "Games", emulator: "Emulators", skin: "Skins", input: "Input", audio: "Audio", logging: "Logging", emergency: "Emergency",
  learning: "Learning", system: "System" };
const PERM = { tx: ["Transmits", "can key the transmitter (only when you press a key for it)"], radio: ["Radio", "tunes the receiver"],
  chwrite: ["Channels", "writes memory channels"], gps: ["GPS", "reads the position / your call sign"], uart: ["Serial", "uses a serial port"],
  xram: ["Extra RAM", "uses the large RAM"], bcast: ["Broadcast RX", "uses the Si4732 broadcast receiver"], audio: ["Audio", "plays or records sound"] };
const KIND = { app: "App", skin: "Skin (look of the radio)", resident: "Resident service", keyboard: "Keyboard", popup: "Popup" };

let CAT = null, DATA = null, state = { cat: "all", sort: "new", q: "" }, dstate = { cat: "all", region: "all" };
const DCAT = { fm: "FM broadcast list", satellite: "Satellites / TLE", shortwave: "Shortwave stations", map: "Map", other: "Other" };
const DICON = { fm: "📻", satellite: "🛰️", shortwave: "📡", map: "🗺️", other: "📄" };
const bytes = n => n < 10240 ? `${n.toLocaleString("en")} B` : kb(n);

const days = iso => (Date.now() - Date.parse(iso)) / 864e5;
const ago = iso => { const d = days(iso); return d < 1 ? "today" : d < 2 ? "yesterday" : d < 30 ? `${Math.floor(d)} days ago` : new Date(iso).toISOString().slice(0, 10); };
const kb = n => `${Math.ceil(n / 1024)} KB`;
/* the header line is cut at 64 bytes: then the first sentence of the long description reads better */
const summary = a => {
  if (a.desc.length < 60 || !a.about) return a.desc;
  const m = a.about.match(/^(.{20,170}?[.!?:])(\s|$)/);
  return m ? m[1] : a.about.slice(0, 150) + "…";
};
const badge = a => days(a.created) < 21 ? '<span class="badge">NEW</span>' : days(a.updated) < 14 ? '<span class="badge upd">UPDATED</span>' : "";

async function load() {
  try {
    const r = await fetch("catalog.json", { cache: "no-cache" });
    CAT = await r.json();
  } catch (e) { CAT = { apps: [] }; }
  try {
    const r = await fetch("data.json", { cache: "no-cache" });
    DATA = r.ok ? await r.json() : null;
  } catch (e) { DATA = null; }
  if (!DATA || !Array.isArray(DATA.data)) DATA = { data: [], categories: DCAT };
  route();
}

function match(a) {
  if (state.cat !== "all" && !a.categories.includes(state.cat)) return false;
  const q = state.q.trim().toLowerCase();
  if (!q) return true;
  return [a.name, a.desc, a.about, a.author, a.owner, ...a.categories, ...a.entries].join(" ").toLowerCase().includes(q);
}

function card(a) {
  const shot = a.shots[0] ? `<div class="shot" style="background-image:url('${esc(a.shots[0])}')"></div>` : "";
  return `<a class="card" href="#/app/${esc(a.slug)}">${badge(a)}
    <div class="head"><img src="${esc(a.icon)}" alt="">
      <div><h3>${esc(a.name)}</h3><div class="sub">${esc(a.version)} · ${esc(a.author || a.owner)} · ${kb(a.size)}</div></div></div>
    <p>${esc(summary(a))}</p>${shot}
    <div class="tags">${a.categories.map(c => `<span class="tag">${esc(CAT_LABEL[c] || c)}</span>`).join("")}<span class="tag">${esc(ago(a.updated))}</span></div></a>`;
}

function home() {
  const apps = CAT.apps;
  const counts = {}; apps.forEach(a => a.categories.forEach(c => counts[c] = (counts[c] || 0) + 1));
  const cats = CAT.categories ? CAT.categories.filter(c => counts[c]) : Object.keys(counts);
  let list = apps.filter(match);
  if (state.sort === "name") list = [...list].sort((a, b) => a.name.localeCompare(b.name));
  else if (state.sort === "size") list = [...list].sort((a, b) => a.size - b.size);
  else if (state.sort === "added") list = [...list].sort((a, b) => b.created.localeCompare(a.created));
  const latest = [...apps].sort((a, b) => b.updated.localeCompare(a.updated)).slice(0, 10);
  const searching = state.q.trim() !== "" || state.cat !== "all";
  view.innerHTML = `
    ${searching ? "" : `<section class="hero">
      <div><h1>Apps for your <em>RT-950 Pro</em></h1>
        <p>Made by hams for the CEC Dock firmware: digital modes, satellites, CW, scanners, skins, tools. Look around, see what is new,
           install with one click in the CEC RT-950 Manager - or share your own app.</p>
        <div class="stats"><div><b>${apps.length}</b>apps</div><div><b>${new Set(apps.map(a => a.owner)).size}</b>developers</div>
          <div><b>${apps.length ? ago(latest[0].updated) : "-"}</b>last update</div></div></div>
      <div class="howto"><h3>Install an app</h3><ol>
        <li>Open the <b>CEC RT-950 Manager</b>, connect the radio</li>
        <li><b>Apps</b> page: switch the catalogue to <b>App Store</b></li>
        <li>Pick an app, <b>Install on the radio</b></li></ol>
        <p class="note" style="margin:10px 0 0">Or download the .cpk here and add it to the Manager with <b>Add files…</b></p></div>
    </section>
    <h2 class="sec">New &amp; updated <small>check back often</small></h2>
    <div class="strip">${latest.map(a => `<a class="mini" href="#/app/${esc(a.slug)}"><img src="${esc(a.icon)}" alt="">
      <div><b>${esc(a.name)} ${esc(a.version)}</b><span>${esc(ago(a.updated))}</span></div></a>`).join("")}</div>`}
    ${!searching && DATA.data.length ? `<h2 class="sec">Shared data <small>FM lists, satellites, shortwave stations, maps for disk0 - <a href="#/data">all ${DATA.data.length}</a></small></h2>
    <div class="grid">${DATA.data.slice(0, 4).map(dcard).join("")}</div>` : ""}
    <h2 class="sec">${searching ? `${list.length} app${list.length === 1 ? "" : "s"}` : "All apps"}</h2>
    <div class="bar">
      <button class="chip ${state.cat === "all" ? "on" : ""}" data-cat="all">All<i>${apps.length}</i></button>
      ${cats.map(c => `<button class="chip ${state.cat === c ? "on" : ""}" data-cat="${esc(c)}">${esc(CAT_LABEL[c] || c)}<i>${counts[c]}</i></button>`).join("")}
      <select id="sort" aria-label="Sort">
        <option value="new">Recently updated</option><option value="added">Newest apps</option><option value="name">Name</option><option value="size">Size</option></select>
    </div>
    ${list.length ? `<div class="grid">${list.map(card).join("")}</div>` : `<div class="empty">No app matches. <a href="#/upload">Make one?</a></div>`}`;
  $("#sort").value = state.sort;
  $("#sort").onchange = e => { state.sort = e.target.value; home(); };
  view.querySelectorAll("[data-cat]").forEach(b => b.onclick = () => { state.cat = b.dataset.cat; home(); });
}

/* apps that cannot show anything in the web radio (emulator/): they need a digital voice signal / the programming cable */
const NO_TRY = ["dv-detect", "pc-monitor"];

function detail(slug) {
  const a = CAT.apps.find(x => x.slug === slug);
  if (!a) { view.innerHTML = `<a class="back" href="#/">← All apps</a><div class="empty">This app is not in the store (any more).</div>`; return; }
  document.title = `${a.name} - RT-950 App Store`;
  const perms = a.perms.length ? a.perms.map(p => `<span class="perm ${p === "tx" ? "tx" : ""}" title="${esc((PERM[p] || [p, ""])[1])}">${esc((PERM[p] || [p])[0])}</span>`).join("") : '<span class="note">nothing special</span>';
  view.innerHTML = `<a class="back" href="#/">← All apps</a>
    <div class="detail"><div>
      <div class="dhead"><img src="${esc(a.icon)}" alt=""><div>
        <h1>${esc(a.name)}</h1><div class="sub">${esc(a.version)} · by ${esc(a.author || a.owner)} · ${esc(KIND[a.kind] || a.kind)}</div>
        <div class="tags" style="margin-top:8px">${a.categories.map(c => `<a class="tag" href="#/" data-goto="${esc(c)}">${esc(CAT_LABEL[c] || c)}</a>`).join("")}</div>
        <p class="lead">${esc(summary(a))}</p></div></div>
      ${a.shots.length ? `<div class="panel"><h3>Screenshots</h3><div class="shots">${a.shots.map(s => `<img src="${esc(s)}" alt="screenshot" loading="lazy">`).join("")}</div></div>` : ""}
      <div class="panel"><h3>About</h3><p class="about">${esc(a.about)}</p></div>
      ${a.notes ? `<div class="panel"><h3>What's new in ${esc(a.version)}</h3><p class="about">${esc(a.notes)}</p></div>` : ""}
      <div class="panel"><h3>Versions</h3><ul class="vers">${a.versions.map(v => `<li><b>${esc(v.version)}</b> · ${esc(v.published.slice(0, 10))} ·
        <a href="${esc(v.cpk)}" download>download</a>${v.notes ? `<div class="n">${esc(v.notes)}</div>` : ""}</li>`).join("")}</ul></div>
    </div><aside>
      <div class="panel dl"><a class="btn big" href="${esc(a.cpk)}" download>Download ${esc(a.name)} ${esc(a.version)}</a>
        ${NO_TRY.includes(a.slug) ? "" : `<a class="ghost try" href="emulator/?app=${encodeURIComponent(a.slug)}">▶ Try it in the browser</a>`}
        <p class="note">Easiest: in the <b>CEC RT-950 Manager</b>, Apps → catalogue <b>App Store</b> → ${esc(a.name)} → Install on the radio.
          Or download the .cpk and use <b>Add files…</b> in the Manager.</p>
        <div class="hash">SHA-256 ${esc(a.sha256)}</div></div>
      <div class="panel"><h3>Details</h3><dl class="facts">
        <dt>Menu</dt><dd>${esc(a.entries.join(", ") || "-")}</dd>
        <dt>Size</dt><dd>${kb(a.size)}${a.data_kb ? ` + ${a.data_kb} KB data` : ""}</dd>
        <dt>Built</dt><dd>${esc(a.date || "-")}</dd>
        <dt>Updated</dt><dd>${esc(ago(a.updated))}</dd>
        <dt>Developer</dt><dd><a href="https://github.com/${esc(a.owner)}">@${esc(a.owner)}</a></dd>
        ${a.source ? `<dt>Source</dt><dd><a href="${esc(a.source)}">${esc(a.source.replace(/^https?:\/\//, ""))}</a></dd>` : ""}
        <dt>Needs</dt><dd>CEC Dock firmware (API ${esc(a.api)})</dd></dl></div>
      <div class="panel"><h3>Uses</h3>${perms}</div>
      <div class="panel"><p class="note" style="margin:0">A problem with this app? <a href="${GH}/issues/new?title=${encodeURIComponent(`[Report] ${a.name} ${a.version}`)}">Tell us</a></p></div>
    </aside></div>`;
  view.querySelectorAll(".shots img").forEach(i => i.onclick = () => { const lb = $("#lightbox"); $("img", lb).src = i.src; lb.hidden = false; });
  view.querySelectorAll("[data-goto]").forEach(t => t.onclick = () => { state.cat = t.dataset.goto; state.q = ""; $("#q").value = ""; });
  window.scrollTo(0, 0);
}

function upload() {
  document.title = "Upload an app - RT-950 App Store";
  view.innerHTML = `<a class="back" href="#/">← All apps</a>
    <div class="panel" style="display:flex;gap:14px;align-items:center;flex-wrap:wrap"><b style="flex:1">Sharing a data file (FM list, satellites, shortwave stations, a map)?</b>
      <a class="btn" href="#/share">Share data instead</a></div>
    <h1 style="margin:0 0 6px">Upload your app</h1>
    <p class="note" style="font-size:15px;margin:0 0 20px">Anyone with a free GitHub account can publish. The name, version, category, icon, permissions and
      description are read from your package - you only attach the file and some screenshots. It is online a minute later.</p>
    <div class="steps">
      <div class="step"><h3>Build your package</h3><p>With the CEC Dock SDK: <code>make</code> gives <code>build/yourapp.cpk</code>.
        In <code>package.json</code> set <code>"categories"</code> (they decide where your app is listed), a <code>"desc"</code> line and a long
        <code>"description"</code> (40-1000 bytes: what it does, for whom, how to use it). Raise <code>"version"</code> for every update.</p></div>
      <div class="step"><h3>Zip it</h3><p>GitHub takes no .cpk attachments: put the .cpk into a .zip (right-click → Send to → Compressed folder).</p></div>
      <div class="step"><h3>Take screenshots</h3><p>PNG pictures of your app on the radio or the emulator (the SDK's <code>emu_screenshot</code>,
        docktest's <code>screenshot</code> step). Up to 6, the first one is shown on the app's card.</p></div>
      <div class="step"><h3>Open the upload form</h3><p>Drop the .zip and the screenshots into the form and submit. A robot checks the package (format, size,
        CRC, the radio's slot limits) and publishes it, or tells you what to fix in a comment.</p>
        <p style="margin-top:12px"><a class="btn big amb" href="${UPLOAD}">Open the upload form on GitHub</a></p></div>
    </div>
    <div class="panel" style="margin-top:20px"><h3>Rules</h3><ul class="note" style="margin:0;padding-left:18px">
      <li>An app belongs to the account that uploaded it first: only that account can publish new versions (same package name).</li>
      <li>Up to 128 KB a package (the radio's limit), 3 MB a screenshot.</li>
      <li>Main-screen / radio / recorder system packages come with the Manager and are not taken.</li>
      <li>Apps that transmit must do so only when the user presses a key for it. Harmful or broken apps are removed.</li></ul></div>`;
}

function about() {
  view.innerHTML = `<a class="back" href="#/">← All apps</a><div class="panel"><h3>About this store</h3><p class="about">The RT-950 App Store lists apps for the RT-950 Pro radio with the CEC Dock firmware. It is a GitHub repository: every upload is an issue, a GitHub Action checks the package and adds it, and this page reads the resulting catalog.json - so is the CEC RT-950 Manager, which installs the apps on the radio.

Nothing here is sold. Apps are checked automatically for their format, but not reviewed: install what you trust.

New apps as a feed: feed.xml (RSS / Atom readers).</p></div>`;
}

/* ---------------- shared data (data.json, tools/publish_data.py) ---------------- */
function dmatch(d) {
  if (dstate.cat !== "all" && d.category !== dstate.cat) return false;
  if (dstate.region !== "all" && (d.region || "-") !== dstate.region) return false;
  const q = state.q.trim().toLowerCase();
  return !q || [d.title, d.desc, d.region, d.summary, d.label, d.target, d.owner, d.by, DCAT[d.category]].join(" ").toLowerCase().includes(q);
}

function dcard(d) {
  return `<a class="card" href="#/data/${esc(d.slug)}">${days(d.created) < 21 ? '<span class="badge">NEW</span>' : days(d.updated) < 14 ? '<span class="badge upd">UPDATED</span>' : ""}
    <div class="head"><div class="dicon">${DICON[d.category] || "📄"}</div>
      <div><h3>${esc(d.title)}</h3><div class="sub">${esc(d.version)} · ${esc(d.by || d.owner)} · ${bytes(d.size)}</div></div></div>
    <p>${esc(d.summary)}</p>
    <div class="tags"><span class="tag">${esc(DCAT[d.category] || d.category)}</span>${d.region ? `<span class="tag">${esc(d.region)}</span>` : ""}
      <span class="tag mono">disk0 ${esc(d.target)}</span><span class="tag">${esc(ago(d.updated))}</span></div></a>`;
}

function dataHome() {
  document.title = "Shared data - RT-950 App Store";
  const all = DATA.data, counts = {}, regions = {};
  all.forEach(d => { counts[d.category] = (counts[d.category] || 0) + 1; const r = d.region || "-"; regions[r] = (regions[r] || 0) + 1; });
  const list = all.filter(dmatch);
  view.innerHTML = `<section class="hero"><div><h1>Shared <em>data</em> for disk0</h1>
      <p>FM station lists, satellite TLE sets, shortwave schedules by region, maps made with the Manager - shared by RT-950 users.
         Write one into your radio's disk0 with the CEC RT-950 Manager, as a new file or over the one you have.</p>
      <div class="stats"><div><b>${all.length}</b>files</div><div><b>${new Set(all.map(d => d.owner)).size}</b>contributors</div>
        <div><b>${all.length ? ago(all[0].updated) : "-"}</b>last update</div></div></div>
    <div class="howto"><h3>Put a file on the radio</h3><ol>
      <li>Open the <b>CEC RT-950 Manager</b>, connect the radio</li>
      <li><b>Shared data</b> page: pick a file</li>
      <li><b>Write to disk0</b> - the Manager backs up a file it replaces</li></ol>
      <p class="note" style="margin:10px 0 0"><a href="#/share">Share your own file →</a></p></div></section>
    <h2 class="sec">${list.length} file${list.length === 1 ? "" : "s"}</h2>
    <div class="bar">
      <button class="chip ${dstate.cat === "all" ? "on" : ""}" data-dcat="all">All<i>${all.length}</i></button>
      ${Object.keys(DCAT).filter(c => counts[c]).map(c => `<button class="chip ${dstate.cat === c ? "on" : ""}" data-dcat="${c}">${DICON[c]} ${esc(DCAT[c])}<i>${counts[c]}</i></button>`).join("")}
      <select id="region" aria-label="Region"><option value="all">All regions</option>
        ${Object.keys(regions).sort().map(r => `<option value="${esc(r)}">${esc(r === "-" ? "(no region)" : r)} (${regions[r]})</option>`).join("")}</select>
    </div>
    ${list.length ? `<div class="grid">${list.map(dcard).join("")}</div>` : `<div class="empty">${all.length ? "No file matches." : "Nothing shared yet."} <a href="#/share">Share one?</a></div>`}`;
  $("#region").value = dstate.region;
  $("#region").onchange = e => { dstate.region = e.target.value; dataHome(); };
  view.querySelectorAll("[data-dcat]").forEach(b => b.onclick = () => { dstate.cat = b.dataset.dcat; dataHome(); });
}

function dataDetail(slug) {
  const d = DATA.data.find(x => x.slug === slug);
  if (!d) { view.innerHTML = `<a class="back" href="#/data">← All data</a><div class="empty">This file is not in the store (any more).</div>`; return; }
  document.title = `${d.title} - RT-950 App Store`;
  view.innerHTML = `<a class="back" href="#/data">← All data</a>
    <div class="detail"><div>
      <div class="dhead"><div class="dicon big">${DICON[d.category] || "📄"}</div><div>
        <h1>${esc(d.title)}</h1><div class="sub">${esc(d.version)} · shared by ${esc(d.by || d.owner)} · ${esc(d.label)}</div>
        <div class="tags" style="margin-top:8px"><a class="tag" href="#/data" data-dgoto="${esc(d.category)}">${esc(DCAT[d.category] || d.category)}</a>${d.region ? `<span class="tag">${esc(d.region)}</span>` : ""}</div>
        <p class="lead">${esc(d.summary)}${(d.extra || []).map(x => `<br>+ ${esc(x.label)}: ${esc(x.summary)}`).join("")}</p></div></div>
      <div class="panel"><h3>Description</h3><p class="about">${esc(d.desc)}</p></div>
      ${d.notes ? `<div class="panel"><h3>What's new in ${esc(d.version)}</h3><p class="about">${esc(d.notes)}</p></div>` : ""}
      <div class="panel"><h3>Versions</h3><ul class="vers">${d.versions.map(v => `<li><b>${esc(v.version)}</b> · ${esc(v.published.slice(0, 10))} · ${esc(v.by)} · ${bytes(v.size)} ·
        <a href="${esc(v.file)}" download>download</a>${v.notes ? `<div class="n">${esc(v.notes)}</div>` : ""}</li>`).join("")}</ul></div>
    </div><aside>
      <div class="panel dl"><a class="btn big" href="${esc(d.file)}" download="${esc(d.name || d.target.split("/").pop())}">Download ${esc(d.name || d.target)}</a>
        ${(d.extra || []).map(x => `<a class="btn" style="margin-top:8px" href="${esc(x.file)}" download="${esc(x.name || x.target)}">Download ${esc(x.name || x.target)} (${esc(x.label)})</a>`).join("")}
        <p class="note">Easiest: in the <b>CEC RT-950 Manager</b>, <b>Shared data</b> → ${esc(d.title)} → <b>Write to disk0</b>. It goes to
          <b>${esc(d.target)}</b>${d.compress ? " (stored LZ4 compressed, as the Manager's own page does)" : ""}; a file with that name is backed up first, then replaced.${(d.extra || []).map(x => ` <b>${esc(x.target)}</b> (${esc(x.label)}) is written with it.`).join("")}</p>
        <div class="hash">SHA-256 ${esc(d.sha256)}</div></div>
      <div class="panel"><h3>Details</h3><dl class="facts">
        <dt>Category</dt><dd>${esc(DCAT[d.category] || d.category)}</dd>
        <dt>Region</dt><dd>${esc(d.region || "-")}</dd>
        <dt>Format</dt><dd>${esc(d.label)}</dd>
        <dt>File</dt><dd>${esc(d.name)}</dd>
        <dt>Size</dt><dd>${bytes(d.size)}</dd>
        <dt>disk0</dt><dd class="mono">${esc(d.target)}${d.compress ? " · LZ4" : ""}${(d.extra || []).map(x => `<br>${esc(x.target)}`).join("")}</dd>
        <dt>Version</dt><dd>${esc(d.version)}</dd>
        <dt>Updated</dt><dd>${esc(d.updated.slice(0, 10))} (${esc(ago(d.updated))})</dd>
        <dt>Uploader</dt><dd><a href="https://github.com/${esc(d.by || d.owner)}">@${esc(d.by || d.owner)}</a></dd>
        ${d.by && d.by !== d.owner ? `<dt>Owner</dt><dd><a href="https://github.com/${esc(d.owner)}">@${esc(d.owner)}</a></dd>` : ""}</dl></div>
      <div class="panel"><p class="note" style="margin:0">Wrong or outdated data? <a href="${GH}/issues/new?title=${encodeURIComponent(`[Report] data ${d.title} ${d.version}`)}">Tell us</a></p></div>
    </aside></div>`;
  view.querySelectorAll("[data-dgoto]").forEach(t => t.onclick = () => { dstate.cat = t.dataset.dgoto; dstate.region = "all"; });
  window.scrollTo(0, 0);
}

function share() {
  document.title = "Share data - RT-950 App Store";
  view.innerHTML = `<a class="back" href="#/data">← All data</a>
    <h1 style="margin:0 0 6px">Share a data file</h1>
    <p class="note" style="font-size:15px;margin:0 0 20px">An FM list for your city, a satellite set, a shortwave schedule for your region, a map you made:
      anyone with a free GitHub account can share it. It is checked and online a minute later.</p>
    <div class="steps">
      <div class="step"><h3>Easiest: from the Manager</h3><p>CEC RT-950 Manager → <b>Shared data</b> → <b>Share a file…</b>: pick a disk0 file of your radio
        (or a file on the PC), give it a title, category, region and description. The Manager zips the file, shows it in a folder and opens this
        form already filled in - you only drag the zip in and submit. No password or token is stored anywhere.</p></div>
      <div class="step"><h3>Or by hand</h3><p>Files the Manager makes are recognised: <code>fmlist.db</code> (with <code>fmprog.db</code>, the programme guide, in the same .zip), <code>sats.tle</code>, <code>satinfo.db</code>,
        <code>swlist.db</code>, <code>maps/*.db</code>, <code>airmap.db</code>, <code>airports.db</code>, <code>repeaters.db</code>, <code>places.db</code>,
        <code>freq.fdb</code>, <code>*.cw</code>. Get one with the Manager's Disk0 page → <b>Save file…</b>. Put it in a .zip (GitHub takes no .db files);
        text files (.txt, .csv, a TLE as <code>.tle.txt</code>) may go as they are.</p>
        <p style="margin-top:12px"><a class="btn big amb" href="${SHARE}">Open the share form on GitHub</a></p></div>
    </div>
    <div class="panel" style="margin-top:20px"><h3>Rules</h3><ul class="note" style="margin:0;padding-left:18px">
      <li>One file per entry (an FM list may bring its programme guide), up to 512 KB (disk0 holds 400-548 KB). Known formats are parsed and must be valid; programs and app packages are refused.</li>
      <li>An entry belongs to the account that shared it first: only that account can publish new versions (same title).</li>
      <li>Share only data you made or may share (open data, your own lists). Wrong or harmful files are removed.</li></ul></div>`;
}

function route() {
  if (!CAT) return;
  document.title = "RT-950 App Store";
  const h = location.hash.replace(/^#\/?/, "");
  document.querySelectorAll(".tab").forEach(t => t.classList.toggle("on", (t.dataset.tab === "data") === h.startsWith("data") && !["upload", "share", "about"].includes(h)));
  if (h.startsWith("app/")) detail(decodeURIComponent(h.slice(4)));
  else if (h.startsWith("data/")) dataDetail(decodeURIComponent(h.slice(5)));
  else if (h === "data") dataHome();
  else if (h === "share") share();
  else if (h === "upload") upload();
  else if (h === "about") about();
  else home();
}

window.addEventListener("hashchange", route);
$("#q").addEventListener("input", e => {
  state.q = e.target.value;
  if (location.hash.startsWith("#/data")) { if (location.hash !== "#/data") location.hash = "#/data"; else dataHome(); }
  else if (location.hash && location.hash !== "#/") location.hash = "#/"; else home();
});
$("#lightbox").onclick = () => { $("#lightbox").hidden = true; };
document.addEventListener("keydown", e => { if (e.key === "Escape") $("#lightbox").hidden = true; });
load();
