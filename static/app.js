/* BookNest 栖书 · 交互逻辑
 * 作者：王家浩　学号：2024214372
 * 原生 ES2020，无第三方前端依赖。所有动态文本经 escapeHtml 后输出。
 */
(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  /* ------------------------------------------------------------ 图标 */
  const ICONS = {
    logo: '<path d="M11.1 5.2C8.7 3.5 5.4 3.3 2.6 3.6v14.2c2.8-.3 6.1-.1 8.5 1.6V5.2Z" fill="currentColor" stroke="none"/><path d="M12.9 5.2c2.4-1.7 5.7-1.9 8.5-1.6v14.2c-2.8-.3-6.1-.1-8.5 1.6V5.2Z" fill="currentColor" stroke="none" opacity=".7"/><path d="M12 5.6v14" stroke="#c96d45" stroke-width="1.5" stroke-linecap="round"/>',
    library: '<path d="m16 6 4 14"/><path d="M12 6v14"/><path d="M8 8v12"/><path d="M4 4v16"/>',
    bookOpen: '<path d="M2 4.5A2.5 2.5 0 0 1 4.5 2H11v18H4.5A2.5 2.5 0 0 0 2 22V4.5Z"/><path d="M22 4.5A2.5 2.5 0 0 0 19.5 2H13v18h6.5A2.5 2.5 0 0 1 22 22V4.5Z"/>',
    heart: '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78Z"/>',
    sliders: '<path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3"/><path d="M1 14h6M9 8h6M17 16h6"/>',
    clock: '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/>',
    idcard: '<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="8" cy="11" r="2"/><path d="M6 16c.5-1 1.3-1.5 2-1.5s1.5.5 2 1.5M14 10h4M14 14h5"/>',
    lock: '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
    eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    user: '<path d="M20 21a8 8 0 0 0-16 0"/><circle cx="12" cy="7" r="4"/>',
    shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/>',
    sparkle: '<path d="m12 3-1.9 5.1L5 10l5.1 1.9L12 17l1.9-5.1L19 10l-5.1-1.9L12 3Z"/><path d="m19 16-.8 2.2L16 19l2.2.8L19 22l.8-2.2L22 19l-2.2-.8L19 16Z"/>',
    arrowRight: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" x2="9" y1="12" y2="12"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.3-3.3"/>',
    x: '<path d="M18 6 6 18M6 6l12 12"/>',
    checkCircle: '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    refresh: '<path d="M3 12a9 9 0 0 1 15.4-6.4L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-15.4 6.4L3 16"/><path d="M3 21v-5h5"/>',
    alertCircle: '<circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/>',
    info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L8 18l-4 1 1-4Z"/>',
    archive: '<rect x="3" y="3" width="18" height="5" rx="1"/><path d="M5 8v11a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8M10 12h4"/>',
    restore: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>',
    users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    layers: '<path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
    chevronDown: '<path d="m6 9 6 6 6-6"/>',
    trendUp: '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    activity: '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    bookmark: '<path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16Z"/>',
    leaf: '<path d="M11 20A7 7 0 0 1 4 13c0-6 8-9 16-9 0 8-3 16-9 16Z"/><path d="M4 20c2-4 6-7 11-9"/>'
  };

  function icon(name, size = 18) {
    return `<svg class="icon" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ""}</svg>`;
  }

  function hydrateIcons(root = document) {
    $$("[data-icon]", root).forEach((el) => {
      el.innerHTML = icon(el.dataset.icon, Number(el.dataset.size) || 18);
    });
  }

  /* ------------------------------------------------------------ 状态与工具 */
  const state = {
    user: null,
    overview: null,
    policy: { loan_days: 30, renew_days: 15, max_renewals: 1, max_active_loans: 5 },
    categories: [],
    books: [],
    myLoans: [],
    favorites: [],
    adminBooks: [],
    adminStats: null,
    adminLoans: [],
    view: "catalog",
    catalog: { q: "", category: null, availability: "", sort: "curated" },
    adminSearch: "",
    adminIncludeArchived: false,
    loanFilter: "all",
    loanSearch: ""
  };

  const TONES = [
    ["jade", "青玉"], ["amber", "琥珀"], ["plum", "梅紫"], ["coral", "珊瑚"],
    ["sand", "沙金"], ["moss", "苔绿"], ["clay", "陶土"], ["indigo", "靛蓝"],
    ["slate", "岩灰"], ["rust", "锈红"], ["sky", "晴空"], ["lavender", "薰衣草"],
    ["rose", "玫瑰"], ["umber", "棕褐"], ["dusk", "暮蓝"], ["navy", "墨蓝"]
  ];
  const VIEW_TITLES = {
    catalog: ["馆藏发现", "发现好书 · BookNest 栖书"],
    loans: ["我的借阅", "我的借阅 · BookNest 栖书"],
    favorites: ["我的收藏", "我的收藏 · BookNest 栖书"],
    admin: ["图书管理", "馆藏运营中心 · BookNest 栖书"]
  };
  const ESCAPE_MAP = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
  const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ESCAPE_MAP[ch]);
  const DATE_FMT = new Intl.DateTimeFormat("zh-CN", { year: "numeric", month: "long", day: "numeric", timeZone: "Asia/Shanghai" });
  const NOW_FMT = new Intl.DateTimeFormat("zh-CN", { year: "numeric", month: "long", day: "numeric", weekday: "long", timeZone: "Asia/Shanghai" });
  function formatDate(value) {
    if (!value) return "—";
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? "—" : DATE_FMT.format(date);
  }
  function roleLabel(role) { return role === "admin" ? "管理员" : "读者"; }
  function greeting() {
    const hour = Number(new Intl.DateTimeFormat("en-GB", { hour: "2-digit", hour12: false, timeZone: "Asia/Shanghai" }).format(new Date())) % 24;
    if (hour < 6) return "夜深了";
    if (hour < 12) return "上午好";
    if (hour < 14) return "中午好";
    if (hour < 18) return "下午好";
    return "晚上好";
  }
  function displayError(message) {
    const box = $("#modal-root .form-error");
    if (box) {
      box.textContent = message;
      box.classList.remove("hidden");
    }
  }

  /* ------------------------------------------------------------ API */
  async function api(path, { method = "GET", body } = {}) {
    const options = { method, credentials: "same-origin", headers: {} };
    if (body !== undefined) {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(body);
    }
    let response;
    try {
      response = await fetch(path, options);
    } catch (cause) {
      const error = new Error("无法连接服务器，请检查网络或稍后重试");
      error.status = 0;
      throw error;
    }
    let data = null;
    try { data = await response.json(); } catch (cause) { data = null; }
    if (!response.ok) {
      const error = new Error(data?.error?.message || `请求失败（HTTP ${response.status}）`);
      error.status = response.status;
      error.code = data?.error?.code || "REQUEST_FAILED";
      throw error;
    }
    return data;
  }

  async function loadCatalog() {
    const params = new URLSearchParams();
    if (state.catalog.q.trim()) params.set("q", state.catalog.q.trim());
    if (state.catalog.category) params.set("category", String(state.catalog.category));
    if (state.catalog.availability) params.set("availability", state.catalog.availability);
    if (state.catalog.sort !== "curated") params.set("sort", state.catalog.sort);
    const suffix = params.toString() ? `?${params.toString()}` : "";
    const data = await api(`/api/books${suffix}`);
    state.books = data.books;
  }

  async function loadAdminData() {
    if (!state.user || state.user.role !== "admin") return;
    const [stats, loans, books] = await Promise.all([
      api("/api/admin/stats"),
      api("/api/admin/loans"),
      api("/api/books?include_archived=1&sort=curated")
    ]);
    state.adminStats = stats.stats;
    state.adminLoans = loans.loans;
    state.adminBooks = books.books;
  }

  async function loadWorkspace() {
    const jobs = [
      api("/api/overview"),
      api("/api/categories"),
      loadCatalog(),
      api("/api/loans/my"),
      api("/api/favorites")
    ];
    const [overview, categories, , loans, favorites] = await Promise.all(jobs);
    state.overview = overview.overview;
    state.policy = overview.policy;
    state.categories = categories.categories;
    state.myLoans = loans.loans;
    state.favorites = favorites.books;
    if (state.user.role === "admin") await loadAdminData();
    updateBadges();
    updateRuleHint();
  }

  async function refreshAfterChange() {
    await loadWorkspace();
    renderCurrentView();
  }

  /* ------------------------------------------------------------ 启动、界面切换 */
  async function init() {
    hydrateIcons();
    $("#today-label").textContent = NOW_FMT.format(new Date());
    try {
      const me = await api("/api/auth/me");
      if (me.user) {
        state.user = me.user;
        showShell();
        await enterWorkspace();
      } else {
        showAuth();
      }
    } catch (error) {
      showAuth();
      showToast(error.message || "初始化失败", "error");
    } finally {
      const splash = $("#boot-splash");
      if (splash) {
        splash.classList.add("is-done");
        window.setTimeout(() => splash.remove(), 420);
      }
    }
  }

  function showAuth() {
    $("#shell").classList.add("hidden");
    $("#auth-screen").classList.remove("hidden");
    $("#modal-root").innerHTML = "";
    document.body.style.overflow = "";
    document.title = "登录 · BookNest 栖书";
  }

  function showShell() {
    $("#auth-screen").classList.add("hidden");
    $("#shell").classList.remove("hidden");
    $$("[data-admin-only]").forEach((node) => { node.hidden = state.user.role !== "admin"; });
    renderUserChrome();
  }

  function renderUserChrome() {
    if (!state.user) return;
    const user = state.user;
    const initial = Array.from(user.name || "读")[0];
    $("#sidebar-avatar").textContent = initial;
    $("#topbar-avatar").textContent = initial;
    $("#sidebar-name").textContent = user.name;
    $("#sidebar-meta").textContent = `${user.student_id} · ${roleLabel(user.role)}`;
    $("#topbar-name").textContent = user.name;
    $("#topbar-role").textContent = `${roleLabel(user.role)} · ${user.student_id}`;
  }

  function updateRuleHint() {
    const detail = $("#sidebar-rule-detail");
    if (detail) detail.textContent = `每次续借延长 ${state.policy.renew_days} 天 · 最多 ${state.policy.max_renewals} 次`;
  }

  function updateBadges() {
    const active = state.myLoans.filter((loan) => loan.state !== "returned").length;
    const fav = state.favorites.length;
    const loanEl = $("#nav-loan-count");
    const favEl = $("#nav-fav-count");
    if (loanEl) {
      loanEl.textContent = String(active);
      loanEl.hidden = active === 0;
      loanEl.setAttribute("aria-label", `${active} 本在借`);
    }
    if (favEl) {
      favEl.textContent = String(fav);
      favEl.hidden = fav === 0;
      favEl.setAttribute("aria-label", `${fav} 本收藏`);
    }
  }

  function allowedView(view) {
    if (view === "admin") return state.user && state.user.role === "admin";
    return ["catalog", "loans", "favorites"].includes(view);
  }

  function switchView(view, { updateHash = true } = {}) {
    if (!allowedView(view)) view = "catalog";
    state.view = view;
    const [section, title] = VIEW_TITLES[view];
    $("#topbar-section").textContent = section;
    document.title = title;
    if (updateHash) history.replaceState(null, "", `#${view}`);
    renderCurrentView();
    $$(".nav-item").forEach((item) => {
      const active = item.dataset.view === view;
      item.classList.toggle("is-active", active);
      if (active) item.setAttribute("aria-current", "page"); else item.removeAttribute("aria-current");
    });
    window.scrollTo({ top: 0, behavior: "auto" });
  }

  async function enterWorkspace() {
    showShell();
    await loadWorkspace();
    const hash = location.hash.replace(/^#/, "");
    const initial = allowedView(hash) ? hash : "catalog";
    switchView(initial, { updateHash: false });
  }

  function renderCurrentView() {
    const main = $("#main-content");
    if (!state.user || !state.overview) return;
    const views = { catalog: renderCatalog, loans: renderLoans, favorites: renderFavorites, admin: renderAdmin };
    main.innerHTML = (views[state.view] || renderCatalog)();
    updateBadges();
  }

  /* ------------------------------------------------------------ 通用片段 */
  function coverHTML(book, { small = false } = {}) {
    const long = Array.from(book.title || "").length > 9 ? "cover-long" : "";
    const size = small ? "cover-sm" : "";
    return `<div class="book-cover ${size} ${long} tone-${esc(book.cover_tone)}" aria-hidden="true">
      <span class="cover-kicker">BOOKNEST · ${small ? "EDITION" : "LIBRARY"}</span>
      <span class="cover-title">${esc(book.title)}</span>
      <span class="cover-author">${esc(book.book_author || book.author || "")}</span>
    </div>`;
  }

  function miniCoverHTML(book) {
    const shortTitle = Array.from(book.title || "").slice(0, 4).join("");
    return `<div class="mini-cover tone-${esc(book.cover_tone)}" aria-hidden="true">${esc(shortTitle)}</div>`;
  }

  function statCard({ iconName, tone = "", label, value, unit = "", note = "" }) {
    return `<div class="stat-card">
      <div class="stat-icon ${tone}">${icon(iconName, 20)}</div>
      <div class="stat-copy"><span class="stat-label">${esc(label)}</span><div class="stat-value"><strong>${esc(value)}</strong><small>${esc(unit)}</small></div>${note ? `<span class="stat-note">${esc(note)}</span>` : ""}</div>
    </div>`;
  }

  function emptyState({ iconName, title, text, action = "" }) {
    return `<div class="empty-state"><div class="empty-icon">${icon(iconName, 29)}</div><h3>${esc(title)}</h3><p>${esc(text)}</p>${action}</div>`;
  }

  /* ------------------------------------------------------------ 馆藏发现 */
  function bookCardHTML(book) {
    const out = Number(book.available_copies) <= 0;
    let label = "立即借阅";
    let disabled = "";
    if (book.is_borrowed) { label = "已在借"; disabled = " disabled"; }
    else if (book.is_archived) { label = "已下架"; disabled = " disabled"; }
    else if (out) { label = "暂不可借"; disabled = " disabled"; }
    const favoriteLabel = book.is_favorite ? "取消收藏" : "收藏这本书";
    return `<article class="book-card ${out ? "is-out" : ""}" data-book-id="${book.id}">
      ${coverHTML(book)}
      <div class="book-info">
        <div class="book-top"><span class="book-category">${esc(book.category_name)}</span><button type="button" class="fav-btn ${book.is_favorite ? "is-active" : ""}" data-action="toggle-favorite" data-id="${book.id}" data-favorite="${book.is_favorite ? "true" : "false"}" aria-label="${esc(favoriteLabel)}：《${esc(book.title)}》" aria-pressed="${book.is_favorite ? "true" : "false"}" title="${esc(favoriteLabel)}">${icon("heart", 17)}</button></div>
        <h3>${esc(book.title)}</h3>
        <p class="book-author">${esc(book.author)} 著${book.publisher ? ` · ${esc(book.publisher)}` : ""}</p>
        <p class="book-desc">${esc(book.description || "这本书暂时还没有简介，等你来翻开。")}</p>
        <div class="book-foot">
          <span class="availability ${out ? "is-out" : ""}"><i class="avail-dot"></i>${out ? "暂无可借复本" : `可借 ${book.available_copies} / ${book.total_copies} 册`}</span>
          <button type="button" class="btn btn-primary btn-sm" data-action="borrow" data-id="${book.id}"${disabled}>${icon("bookOpen", 14)}${label}</button>
        </div>
      </div>
    </article>`;
  }

  function catalogEmptyHTML() {
    return emptyState({
      iconName: "search",
      title: "没有找到匹配的图书",
      text: "换一个关键词，或者清除筛选条件，再逛逛这座小图书馆。",
      action: '<button type="button" class="btn btn-ghost btn-sm" data-action="reset-filters">清除全部筛选</button>'
    });
  }

  function renderCatalog() {
    const o = state.overview;
    const activeMine = state.myLoans.filter((loan) => loan.state !== "returned").length;
    const totalCategories = state.categories.reduce((sum, item) => sum + Number(item.title_count || 0), 0);
    const chips = [`<button type="button" class="chip ${state.catalog.category === null ? "is-active" : ""}" data-action="set-category" data-category="">全部馆藏 <span class="chip-count">${totalCategories}</span></button>`]
      .concat(state.categories.map((category) => `<button type="button" class="chip ${state.catalog.category === category.id ? "is-active" : ""}" data-action="set-category" data-category="${category.id}">${esc(category.name)} <span class="chip-count">${category.title_count}</span></button>`))
      .join("");
    return `
      <section class="hero">
        <div class="hero-copy">
          <span class="eyebrow">LIBRARY DISCOVERY · 馆藏发现</span>
          <h1>${greeting()}，${esc(state.user.name)}</h1>
          <p>今天想读点什么？在书架上发现下一本好书，让阅读从这里开始。</p>
          <div class="hero-tags"><span class="hero-tag">${icon("sparkle", 12)} 馆藏持续更新</span><span class="hero-tag">${icon("clock", 12)} 借阅 ${state.policy.loan_days} 天</span><span class="hero-tag">${icon("heart", 12)} 收藏好书</span></div>
        </div>
        <aside class="hero-quote">
          <span class="quote-stamp">${icon("leaf", 16)}</span>
          <p>书籍是造就灵魂的工具。</p>
          <cite>— 维克多·雨果</cite>
        </aside>
      </section>
      <section class="stats-grid" aria-label="馆藏数据">
        ${statCard({ iconName: "library", label: "馆藏图书", value: o.title_count, unit: "种", note: `${o.category_count} 个分类的精选好书` })}
        ${statCard({ iconName: "bookOpen", tone: "orange", label: "可借复本", value: o.available_copies, unit: "册", note: `全部馆藏共 ${o.total_copies} 册` })}
        ${statCard({ iconName: "bookmark", tone: "blue", label: "我的在借", value: activeMine, unit: "本", note: `最多可同时借阅 ${state.policy.max_active_loans} 本` })}
        ${statCard({ iconName: "clock", tone: "purple", label: "借阅期限", value: state.policy.loan_days, unit: "天", note: `可续借 ${state.policy.max_renewals} 次 · 每次 +${state.policy.renew_days} 天` })}
      </section>
      <div class="section-head">
        <div><h2>发现馆藏</h2><p>从文学经典到计算机科学，找到此刻想读的那一本。</p></div>
        <span class="count-pill" id="catalog-count">当前展示 <strong>${state.books.length}</strong> 种图书</span>
      </div>
      <div class="catalog-toolbar">
        <div class="search-box">
          ${icon("search", 18)}
          <input id="catalog-search" type="search" value="${esc(state.catalog.q)}" placeholder="搜索书名、作者、ISBN 或出版社…" autocomplete="off" aria-label="搜索馆藏">
          <button type="button" class="search-clear ${state.catalog.q ? "" : "hidden"}" id="search-clear" data-action="clear-search" aria-label="清空搜索">${icon("x", 15)}</button>
        </div>
        <button type="button" class="filter-toggle ${state.catalog.availability === "available" ? "is-active" : ""}" data-action="toggle-availability" aria-pressed="${state.catalog.availability === "available" ? "true" : "false"}">${icon("checkCircle", 15)} 仅看可借</button>
        <div class="select-wrap"><select id="catalog-sort" aria-label="排序方式"><option value="curated"${state.catalog.sort === "curated" ? " selected" : ""}>推荐排序</option><option value="title"${state.catalog.sort === "title" ? " selected" : ""}>按书名排序</option><option value="year"${state.catalog.sort === "year" ? " selected" : ""}>最新出版</option></select>${icon("chevronDown", 14)}</div>
      </div>
      <div class="category-chips" aria-label="按分类筛选">${chips}</div>
      <div class="book-grid" id="book-grid">${state.books.length ? state.books.map(bookCardHTML).join("") : catalogEmptyHTML()}</div>`;
  }

  function renderCatalogResults() {
    const grid = $("#book-grid");
    const count = $("#catalog-count");
    if (!grid) return;
    grid.innerHTML = state.books.length ? state.books.map(bookCardHTML).join("") : catalogEmptyHTML();
    if (count) count.innerHTML = `当前展示 <strong>${state.books.length}</strong> 种图书`;
    const clear = $("#search-clear");
    if (clear) clear.classList.toggle("hidden", !state.catalog.q);
  }

  /* ------------------------------------------------------------ 我的借阅 */
  function loanCardHTML(loan) {
    const isReturned = loan.state === "returned";
    const isOverdue = loan.state === "overdue";
    const dueClass = isOverdue ? "warn" : (loan.state === "renewed" || loan.days_left <= 7 ? "amber" : "");
    let timing = "";
    if (isReturned) timing = "借阅已完成，感谢你的守约归还。";
    else if (isOverdue) timing = `已逾期约 ${Math.max(1, Math.abs(Math.min(0, loan.days_left)))} 天，请尽快归还图书。`;
    else timing = `距到期还有 ${Math.max(loan.days_left, 0)} 天，${loan.renewable ? "可申请续借一次。" : "请留意新的到期日。"}`;
    let hint = "";
    if (!isReturned) {
      if (isOverdue) hint = `<p class="loan-hint">${icon("alertCircle", 12)} 逾期期间暂不支持续借，请先归还。</p>`;
      else if (loan.renewable) hint = `<p class="loan-hint">${icon("info", 12)} 续借将在原到期日基础上延长 ${state.policy.renew_days} 天。</p>`;
      else hint = `<p class="loan-hint">${icon("info", 12)} ${esc(loan.renewal_hint)}</p>`;
    }
    let actions = "";
    if (isReturned) {
      actions = `<span class="returned-note">${icon("checkCircle", 14)} ${formatDate(loan.returned_at)} 已归还</span>`;
    } else {
      const renewLabel = loan.renewable ? `续借 +${state.policy.renew_days} 天` : (isOverdue ? "逾期不可续借" : `已续借 ${loan.renewed_count}/${state.policy.max_renewals}`);
      actions = `<button type="button" class="btn btn-ghost btn-sm" data-action="renew-loan" data-id="${loan.id}"${loan.renewable ? "" : " disabled"} title="${esc(loan.renewal_hint)}">${icon("refresh", 14)}${renewLabel}</button><button type="button" class="btn btn-primary btn-sm" data-action="ask-return" data-id="${loan.id}">${icon("archive", 14)} 归还图书</button>`;
    }
    return `<article class="loan-card state-${loan.state}" data-loan-id="${loan.id}">
      ${coverHTML(loan, { small: true })}
      <div class="loan-main">
        <div class="loan-head"><div><h3>${esc(loan.book_title)}</h3><p class="loan-author">${esc(loan.book_author)} 著 · ${esc(loan.category_name)} · ISBN ${esc(loan.book_isbn)}</p></div><span class="status-badge status-${loan.state}">${esc(loan.state_label)}</span></div>
        <div class="loan-details">
          <div class="loan-detail"><span>借阅日期</span><strong>${formatDate(loan.borrowed_at)}</strong></div>
          <div class="loan-detail"><span>应还日期</span><strong class="${dueClass}">${formatDate(loan.due_at)}</strong></div>
          ${isReturned ? `<div class="loan-detail"><span>归还日期</span><strong>${formatDate(loan.returned_at)}</strong></div>` : `<div class="loan-detail"><span>续借次数</span><strong>${loan.renewed_count} / ${state.policy.max_renewals}</strong></div>`}
        </div>
        <p class="loan-hint" style="margin-top:9px;max-width:none">${icon(isOverdue ? "alertCircle" : "clock", 12)} ${esc(timing)}</p>
      </div>
      <div class="loan-side">${hint}<div class="loan-side-actions">${actions}</div></div>
    </article>`;
  }

  const LOAN_FILTERS = [
    { key: "all", label: "全部" },
    { key: "active", label: "在借中" },
    { key: "returned", label: "已归还" },
    { key: "overdue", label: "已逾期" }
  ];

  function filteredLoans() {
    const keyword = state.loanSearch.trim().toLowerCase();
    return state.myLoans.filter((loan) => {
      if (state.loanFilter === "active" && loan.state === "returned") return false;
      if (state.loanFilter === "returned" && loan.state !== "returned") return false;
      if (state.loanFilter === "overdue" && loan.state !== "overdue") return false;
      if (!keyword) return true;
      return [loan.book_title, loan.book_author, loan.book_isbn, loan.category_name]
        .some((value) => String(value || "").toLowerCase().includes(keyword));
    });
  }

  function loanResultsHTML(loans) {
    if (!loans.length) {
      return emptyState({
        iconName: "search",
        title: "没有符合条件的借阅记录",
        text: "换一个关键词或筛选条件，再看看你的其他阅读记录。",
        action: '<button type="button" class="btn btn-ghost btn-sm" data-action="reset-loan-filters">重置筛选</button>'
      });
    }
    return `<div class="loan-list">${loans.map(loanCardHTML).join("")}</div>`;
  }

  function renderLoanResults() {
    const container = $("#loan-results");
    if (!container) return;
    const filtered = filteredLoans();
    container.innerHTML = loanResultsHTML(filtered);
    const count = $("#loan-result-count");
    if (count) count.innerHTML = `显示 <strong>${filtered.length}</strong> / ${state.myLoans.length} 条`;
    const clear = $("#loan-search-clear");
    if (clear) clear.classList.toggle("hidden", !state.loanSearch);
    $$("[data-action='filter-loans']").forEach((chip) => {
      const active = chip.dataset.filter === state.loanFilter;
      chip.classList.toggle("is-active", active);
      chip.setAttribute("aria-pressed", String(active));
    });
  }

  function renderLoans() {
    const mine = state.myLoans;
    const active = mine.filter((loan) => loan.state !== "returned");
    const overdue = mine.filter((loan) => loan.state === "overdue");
    const returned = mine.filter((loan) => loan.state === "returned");
    const counts = { all: mine.length, active: active.length, returned: returned.length, overdue: overdue.length };
    const filtered = filteredLoans();
    const filterChips = LOAN_FILTERS.map(({ key, label }) => `<button type="button" class="chip ${state.loanFilter === key ? "is-active" : ""}" data-action="filter-loans" data-filter="${key}" aria-pressed="${state.loanFilter === key ? "true" : "false"}">${label} <span class="chip-count">${counts[key]}</span></button>`).join("");
    const body = mine.length
      ? `<div class="loan-toolbar">
          <div class="search-box loan-search">${icon("search", 18)}<input id="loan-search" type="search" value="${esc(state.loanSearch)}" placeholder="搜索我的借阅：书名、作者或 ISBN…" autocomplete="off" aria-label="搜索我的借阅"><button type="button" class="search-clear ${state.loanSearch ? "" : "hidden"}" id="loan-search-clear" data-action="clear-loan-search" aria-label="清空借阅搜索">${icon("x", 15)}</button></div>
          <div class="loan-filter-chips" role="group" aria-label="按借阅状态筛选">${filterChips}</div>
          <span class="count-pill" id="loan-result-count">显示 <strong>${filtered.length}</strong> / ${mine.length} 条</span>
        </div>
        <div id="loan-results">${loanResultsHTML(filtered)}</div>`
      : emptyState({ iconName: "bookOpen", title: "书架还在等你的第一本书", text: "去馆藏里逛逛吧，把想读的书借回来，开启一段新的阅读旅程。", action: '<button type="button" class="btn btn-primary btn-lg" data-view="catalog">去发现好书</button>' });
    return `<section class="page-head">
        <div><span class="eyebrow">MY READING · 阅读足迹</span><h1>我的借阅</h1><p>在这里查看每一本在借图书的到期日，按需续借，并在读完后及时归还。</p></div>
        <div class="page-actions"><button type="button" class="btn btn-primary btn-lg" data-view="catalog">${icon("plus", 17)} 继续发现好书</button></div>
      </section>
      <div class="summary-strip"><span class="summary-item"><i class="summary-dot"></i>在借中 <strong>${active.length}</strong> 本</span><span class="summary-item"><i class="summary-dot orange"></i>需留意到期 <strong>${overdue.length}</strong> 本</span><span class="summary-item"><i class="summary-dot muted"></i>已归还 <strong>${returned.length}</strong> 本</span><span class="summary-item"><i class="summary-dot muted"></i>在借上限 <strong>${state.policy.max_active_loans}</strong> 本</span></div>
      ${body}`;
  }

  /* ------------------------------------------------------------ 我的收藏 */
  function renderFavorites() {
    const body = state.favorites.length
      ? `<div class="book-grid">${state.favorites.map(bookCardHTML).join("")}</div>`
      : emptyState({ iconName: "heart", title: "还没有收藏的书", text: "在馆藏卡片右上角点亮爱心，把想读的书留在这里，下次更快找到。", action: '<button type="button" class="btn btn-primary btn-lg" data-view="catalog">去收藏第一本书</button>' });
    return `<section class="page-head">
      <div><span class="eyebrow">MY SHELF · 心愿书架</span><h1>我的收藏</h1><p>把想读的书放在触手可及的地方。收藏是一种私人阅读清单，随时可以取消。</p></div>
      <div class="page-actions"><span class="summary-item"><i class="summary-dot rose"></i>已收藏 <strong>${state.favorites.length}</strong> 本</span></div>
    </section>${body}`;
  }

  /* ------------------------------------------------------------ 馆藏运营中心 */
  function adminRowHTML(book) {
    return `<tr class="${book.is_archived ? "is-archived" : ""}" data-admin-book-id="${book.id}">
      <td><div class="table-book">${miniCoverHTML(book)}<div class="table-book-copy"><strong>${esc(book.title)}</strong><small>${esc(book.author)} · ${esc(book.publisher || "出版社未录入")}</small></div></div></td>
      <td class="isbn-cell">${esc(book.isbn)}</td>
      <td><span class="category-tag">${esc(book.category_name)}</span></td>
      <td class="copies-cell"><strong>${book.available_copies}</strong><span> / ${book.total_copies}</span><small>可借 / 馆藏</small></td>
      <td>${book.is_archived ? '<span class="status-pill pill-muted">已下架</span>' : '<span class="status-pill pill-ok">在架</span>'}</td>
      <td><div class="row-actions"><button type="button" class="table-action" data-action="edit-book" data-id="${book.id}">编辑</button>${book.is_archived ? `<button type="button" class="table-action" data-action="restore-book" data-id="${book.id}">恢复上架</button>` : `<button type="button" class="table-action danger" data-action="ask-archive" data-id="${book.id}">下架</button>`}</div></td>
    </tr>`;
  }

  function filteredAdminBooks() {
    const keyword = state.adminSearch.trim().toLowerCase();
    return state.adminBooks.filter((book) => {
      if (book.is_archived && !state.adminIncludeArchived) return false;
      if (!keyword) return true;
      return [book.title, book.author, book.isbn, book.category_name, book.publisher].some((value) => String(value || "").toLowerCase().includes(keyword));
    });
  }

  function renderAdmin() {
    const s = state.adminStats || {};
    const o = state.overview || {};
    const total = Number(s.total_copies || 0);
    const available = Number(s.available_copies || 0);
    const rate = total > 0 ? Math.round((available / total) * 100) : 0;
    const recent = state.adminLoans.slice(0, 5);
    const activities = recent.length ? recent.map((loan) => `<div class="activity-row"><div class="activity-avatar">${esc(Array.from(loan.user_name || "读")[0])}</div><div class="activity-copy"><strong>${esc(loan.user_name)} <span style="font-weight:400;color:#989a8e">(${esc(loan.user_student_id)})</span> 借阅《${esc(loan.book_title)}》</strong><span>借于 ${formatDate(loan.borrowed_at)} · 应还 ${formatDate(loan.due_at)}${loan.renewed_count ? ` · 已续借 ${loan.renewed_count} 次` : ""}</span></div><div class="activity-meta"><span class="activity-date">#${loan.id}</span><span class="status-badge status-${loan.state}">${esc(loan.state_label)}</span></div></div>`).join("") : '<div class="empty-inline">暂时还没有借阅动态。读者借书后，这里会出现最新记录。</div>';
    return `<section class="page-head admin-head">
        <div><span class="eyebrow">LIBRARY OPERATIONS · 馆藏运营</span><h1>馆藏运营中心</h1><p>维护馆藏图书、掌握流通数据，让每一本好书都处在合适的位置。</p></div>
        <div class="page-actions"><button type="button" class="btn btn-accent btn-lg" data-action="new-book">${icon("plus", 17)} 新增图书</button></div>
      </section>
      <section class="stats-grid admin-stats" aria-label="运营数据">
        ${statCard({ iconName: "library", label: "馆藏品种", value: s.title_count ?? 0, unit: "种", note: `${s.archived_titles ?? 0} 种已下架` })}
        ${statCard({ iconName: "bookOpen", tone: "orange", label: "当前在借", value: s.active_loans ?? 0, unit: "册", note: `累计完成 ${s.returned_loans ?? 0} 次归还` })}
        ${statCard({ iconName: "users", tone: "purple", label: "注册读者", value: s.reader_count ?? 0, unit: "人", note: `${s.active_borrowers ?? 0} 位读者正在借阅` })}
        ${statCard({ iconName: "alertCircle", tone: "rose", label: "逾期提醒", value: s.overdue_loans ?? 0, unit: "笔", note: `${s.total_loans ?? 0} 笔借阅累计流水` })}
      </section>
      <section class="admin-insights">
        <div class="insight-card shelf-insight"><div class="insight-label">${icon("trendUp", 14)} 馆藏可借率</div><div class="shelf-line-info"><strong>${rate}%</strong><span>${available} 册可借 / 共 ${total} 册</span></div><div class="progress"><i style="width:${rate}%"></i></div><p>${total - available} 册正在读者手中流转，图书归还后会立即回到可借书架。</p></div>
        <div class="insight-card health-insight"><div class="health-icon">${icon((s.overdue_loans ?? 0) > 0 ? "alertCircle" : "shield", 21)}</div><div class="health-copy"><strong>${(s.overdue_loans ?? 0) > 0 ? `有 ${s.overdue_loans} 笔借阅需要关注` : "流通状态良好"}</strong><span>${(s.overdue_loans ?? 0) > 0 ? "建议提醒读者尽快归还。逾期借阅不可续借，归还后即可恢复借阅。" : `当前没有逾期借阅，${s.favorite_count ?? 0} 次收藏见证了读者的阅读兴趣。`}</span></div></div>
      </section>
      <section class="panel">
        <div class="panel-head">
          <div class="panel-title"><h2>馆藏维护</h2><p>数据实时写入 SQLite · 当前显示 <span id="admin-book-count">${filteredAdminBooks().length}</span> 种</p></div>
          <div class="panel-tools">
            <div class="panel-search">${icon("search", 15)}<input type="search" id="admin-search" value="${esc(state.adminSearch)}" placeholder="搜索书名 / 作者 / ISBN" autocomplete="off" aria-label="搜索馆藏表格"></div>
            <label class="check-control"><input type="checkbox" id="admin-show-archived"${state.adminIncludeArchived ? " checked" : ""}>显示已下架</label>
            <button type="button" class="btn btn-accent btn-sm" data-action="new-book">${icon("plus", 14)} 新增图书</button>
          </div>
        </div>
        <div class="table-wrap"><table class="admin-table" aria-label="馆藏图书列表"><thead><tr><th>图书</th><th>ISBN</th><th>分类</th><th>可借 / 馆藏</th><th>状态</th><th>操作</th></tr></thead><tbody id="admin-table-body">${adminRowsHTML()}</tbody></table></div>
      </section>
      <section class="panel">
        <div class="panel-head"><div class="panel-title"><h2>最近借阅动态</h2><p>最新 ${recent.length} 条 / 共 ${state.adminLoans.length} 条借阅记录</p></div><span class="count-pill">${icon("activity", 13)} 实时同步</span></div>
        <div class="activity-list">${activities}</div>
      </section>`;
  }

  function adminRowsHTML() {
    const rows = filteredAdminBooks();
    return rows.length ? rows.map(adminRowHTML).join("") : '<tr><td colspan="6"><div class="table-empty">没有找到匹配的图书，试试更换关键词或显示已下架图书。</div></td></tr>';
  }

  function renderAdminRows() {
    const tbody = $("#admin-table-body");
    if (!tbody) return;
    tbody.innerHTML = adminRowsHTML();
    const count = $("#admin-book-count");
    if (count) count.textContent = String(filteredAdminBooks().length);
  }

  /* ------------------------------------------------------------ 弹窗 */
  function openModal(html) {
    $("#modal-root").innerHTML = `<div class="modal-backdrop" data-action="backdrop-close"><div class="modal" role="dialog" aria-modal="true">${html}</div></div>`;
    document.body.style.overflow = "hidden";
    const focusTarget = $("#modal-root input:not([type=hidden]), #modal-root select, #modal-root textarea") || $("#modal-root button");
    // 同步聚焦，避免延时定时器在用户/自动化快速输入时把焦点抢回第一个字段。
    if (focusTarget) focusTarget.focus({ preventScroll: true });
  }

  function closeModal() {
    $("#modal-root").innerHTML = "";
    document.body.style.overflow = "";
  }

  function bookModalHTML(book) {
    const editing = Boolean(book);
    const value = book || { title: "", author: "", isbn: "", category_id: state.categories[0]?.id || 1, publisher: "", publish_year: new Date().getFullYear(), total_copies: 1, cover_tone: "jade", description: "" };
    const categoryOptions = state.categories.map((category) => `<option value="${category.id}"${category.id === value.category_id ? " selected" : ""}>${esc(category.name)}</option>`).join("");
    const toneOptions = TONES.map(([tone, label]) => `<option value="${tone}"${tone === value.cover_tone ? " selected" : ""}>${label}</option>`).join("");
    return `<div class="modal-head"><div><span class="eyebrow">${editing ? "EDIT BOOK" : "NEW ARRIVAL"}</span><h2>${editing ? "编辑图书信息" : "新增馆藏图书"}</h2><p>${editing ? "修改图书元数据与馆藏册数，保存后将立即同步到读者端。" : "录入一本新书，它会立即出现在馆藏中等待读者发现。"}</p></div><button type="button" class="modal-close" data-action="close-modal" aria-label="关闭">${icon("x", 18)}</button></div>
      <form id="book-form" data-book-id="${book ? book.id : ""}" novalidate>
        <div class="form-grid">
          <label class="field"><span class="field-label">书名 <b>*</b></span><input class="form-control" id="book-title" name="title" type="text" maxlength="80" value="${esc(value.title)}" placeholder="请输入完整书名" required></label>
          <label class="field"><span class="field-label">作者 <b>*</b></span><input class="form-control" id="book-author" name="author" type="text" maxlength="60" value="${esc(value.author)}" placeholder="请输入作者" required></label>
          <label class="field"><span class="field-label">ISBN <b>*</b></span><input class="form-control" id="book-isbn" name="isbn" type="text" maxlength="17" value="${esc(value.isbn)}" placeholder="13 位或 10 位 ISBN" required></label>
          <label class="field"><span class="field-label">分类 <b>*</b></span><select class="form-control" id="book-category" name="category_id">${categoryOptions}</select></label>
          <label class="field"><span class="field-label">出版社</span><input class="form-control" id="book-publisher" name="publisher" type="text" maxlength="80" value="${esc(value.publisher)}" placeholder="出版社名称"></label>
          <label class="field"><span class="field-label">出版年 <b>*</b></span><input class="form-control" id="book-year" name="publish_year" type="number" min="1000" max="2099" value="${esc(value.publish_year)}" required></label>
          <label class="field"><span class="field-label">馆藏册数 <b>*</b></span><input class="form-control" id="book-copies" name="total_copies" type="number" min="1" max="999" value="${esc(value.total_copies)}" required></label>
          <label class="field"><span class="field-label">封面配色</span><select class="form-control" id="book-tone" name="cover_tone">${toneOptions}</select></label>
          <label class="field form-span"><span class="field-label">内容简介</span><textarea class="form-control" id="book-description" name="description" maxlength="600" placeholder="用一两句话介绍这本书，最多 600 字符">${esc(value.description || "")}</textarea></label>
        </div>
        <p id="book-error" class="form-error hidden" role="alert"></p>
        <div class="modal-actions"><button type="button" class="btn btn-ghost btn-lg" data-action="close-modal">取消</button><button type="submit" id="book-save-btn" class="btn btn-primary btn-lg">${icon(editing ? "check" : "plus", 16)} ${editing ? "保存修改" : "确认入库"}</button></div>
      </form>`;
  }

  function returnConfirmHTML(loan) {
    return `<div class="confirm-top"><div class="confirm-icon danger">${icon("archive", 22)}</div><div><span class="eyebrow">RETURN BOOK</span><h2>确认归还图书？</h2></div></div>
      <p class="modal-message">你正在归还 <strong>《${esc(loan.book_title)}》</strong>。确认后，借阅记录将标记为“已归还”，馆藏可借册数会立即恢复 1 册。</p>
      <div class="receipt"><div class="receipt-item"><span>借阅日期</span><strong>${formatDate(loan.borrowed_at)}</strong></div><div class="receipt-item"><span>应还日期</span><strong>${formatDate(loan.due_at)}</strong></div></div>
      <div class="modal-actions"><button type="button" class="btn btn-ghost btn-lg" data-action="close-modal">再想想</button><button type="button" class="btn btn-primary btn-lg" data-action="confirm-return" data-id="${loan.id}">${icon("check", 16)} 确认归还</button></div>`;
  }

  function archiveConfirmHTML(book) {
    return `<div class="confirm-top"><div class="confirm-icon danger">${icon("archive", 22)}</div><div><span class="eyebrow">ARCHIVE BOOK</span><h2>下架《${esc(book.title)}》？</h2></div></div>
      <p class="modal-message">下架后，这本书将从馆藏发现、收藏与借阅入口中隐藏，读者不能继续借阅；<strong>已有借阅记录不受影响</strong>，仍可正常归还。你随时可以在“显示已下架”中恢复上架。</p>
      <div class="modal-actions"><button type="button" class="btn btn-ghost btn-lg" data-action="close-modal">取消</button><button type="button" class="btn btn-accent btn-lg" data-action="confirm-archive" data-id="${book.id}">${icon("archive", 16)} 确认下架</button></div>`;
  }

  function borrowSuccessHTML(loan) {
    return `<div class="success-hero"><div class="success-seal">${icon("check", 31)}</div><h2>借阅成功</h2><p>《${esc(loan.book_title)}》已经加入你的书架。读完记得按时归还，让它继续遇见下一位读者。</p>
      <div class="receipt"><div class="receipt-item"><span>借阅日期</span><strong>${formatDate(loan.borrowed_at)}</strong></div><div class="receipt-item"><span>应还日期</span><strong>${formatDate(loan.due_at)}</strong></div><div class="receipt-item"><span>借阅期限</span><strong>${state.policy.loan_days} 天</strong></div><div class="receipt-item"><span>借阅流水号</span><strong>#${loan.id} · ${esc(loan.state_label)}</strong></div></div>
      <div class="success-actions"><button type="button" class="btn btn-ghost btn-lg" data-action="close-modal">继续浏览</button><button type="button" class="btn btn-primary btn-lg" data-view="loans" data-close-on-view="true">${icon("bookOpen", 16)} 查看我的借阅</button></div></div>`;
  }

  /* ------------------------------------------------------------ 提示与忙碌态 */
  function showToast(message, type = "success") {
    const root = $("#toast-root");
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    const ico = document.createElement("span");
    ico.innerHTML = icon(type === "error" ? "alertCircle" : "checkCircle", 16);
    const text = document.createElement("span");
    text.textContent = message;
    toast.append(ico, text);
    root.appendChild(toast);
    while (root.children.length > 3) root.firstElementChild.remove();
    window.setTimeout(() => {
      toast.classList.add("is-leaving");
      window.setTimeout(() => toast.remove(), 230);
    }, 3600);
  }

  function handleError(error) {
    if (error && error.status === 401) {
      expireSession();
    }
    showToast((error && error.message) || "操作失败，请稍后重试", "error");
  }

  function expireSession() {
    closeModal();
    state.user = null;
    $("#shell").classList.add("hidden");
    showAuth();
    switchAuthMode("login");
    history.replaceState(null, "", location.pathname);
    document.title = "登录 · BookNest 栖书";
  }

  async function runButtonAction(button, busyLabel, task) {
    if (!button || button.dataset.busy === "1") return;
    const original = button.innerHTML;
    button.dataset.busy = "1";
    button.disabled = true;
    button.textContent = busyLabel;
    try {
      await task();
    } catch (error) {
      if (button.isConnected) {
        button.disabled = false;
        button.innerHTML = original;
        delete button.dataset.busy;
      }
      handleError(error);
    }
  }

  function showFormError(target, message) {
    const el = typeof target === "string" ? $(target) : target;
    if (!el) return;
    el.textContent = message;
    el.classList.remove("hidden");
  }

  function clearFormError(target) {
    const el = typeof target === "string" ? $(target) : target;
    if (el) el.classList.add("hidden");
  }

  /* ------------------------------------------------------------ 认证交互 */
  function switchAuthMode(mode) {
    const register = mode === "register";
    $("#login-form").classList.toggle("hidden", register);
    $("#register-form").classList.toggle("hidden", !register);
    $("#tab-login").classList.toggle("is-active", !register);
    $("#tab-register").classList.toggle("is-active", register);
    $("#tab-login").setAttribute("aria-selected", String(!register));
    $("#tab-register").setAttribute("aria-selected", String(register));
    $("#demo-box").classList.toggle("hidden", register);
    $("#auth-title").textContent = register ? "加入 BookNest" : "欢迎回来";
    $("#auth-subtitle").textContent = register ? "创建你的读者账户，开启一段新的阅读旅程。" : "登录你的读者账户，继续未读完的故事。";
    clearFormError("#login-error");
    clearFormError("#register-error");
  }

  async function handleLoginSubmit(form) {
    const student = $("#login-student").value.trim();
    const password = $("#login-password").value;
    clearFormError("#login-error");
    if (!student) return showFormError("#login-error", "请输入学号");
    if (!password) return showFormError("#login-error", "请输入密码");
    const button = $("#login-submit");
    const original = button.innerHTML;
    button.disabled = true;
    button.textContent = "正在登录…";
    try {
      const result = await api("/api/auth/login", { method: "POST", body: { student_id: student, password } });
      state.user = result.user;
      form.reset();
      button.disabled = false;
      button.innerHTML = original;
      await enterWorkspace();
      showToast(`欢迎回来，${result.user.name}`);
    } catch (error) {
      button.disabled = false;
      button.innerHTML = original;
      showFormError("#login-error", error.message);
    }
  }

  async function handleRegisterSubmit(form) {
    const name = $("#register-name").value.trim();
    const studentId = $("#register-student").value.trim();
    const password = $("#register-password").value;
    const confirm = $("#register-confirm").value;
    clearFormError("#register-error");
    if (name.length < 2) return showFormError("#register-error", "姓名至少需要 2 个字符");
    if (!/^\d{6,20}$/.test(studentId)) return showFormError("#register-error", "学号应为 6–20 位数字");
    if (password.length < 8 || !/[A-Za-z]/.test(password) || !/\d/.test(password)) return showFormError("#register-error", "密码至少 8 位，并同时包含字母和数字");
    if (password !== confirm) return showFormError("#register-error", "两次输入的密码不一致，请检查后重试");
    const button = $("#register-submit");
    const original = button.innerHTML;
    button.disabled = true;
    button.textContent = "正在创建账户…";
    try {
      const result = await api("/api/auth/register", { method: "POST", body: { student_id: studentId, name, password } });
      state.user = result.user;
      form.reset();
      button.disabled = false;
      button.innerHTML = original;
      await enterWorkspace();
      showToast(`欢迎加入 BookNest，${result.user.name}`);
    } catch (error) {
      button.disabled = false;
      button.innerHTML = original;
      showFormError("#register-error", error.message);
    }
  }

  /* ------------------------------------------------------------ 业务操作 */
  async function toggleFavorite(button) {
    const id = Number(button.dataset.id);
    const wasFavorite = button.dataset.favorite === "true";
    const candidates = [...state.books, ...state.favorites, ...state.adminBooks];
    const book = candidates.find((item) => item.id === id);
    await runButtonAction(button, "…", async () => {
      if (wasFavorite) await api(`/api/favorites/${id}`, { method: "DELETE", body: {} });
      else await api(`/api/favorites/${id}`, { method: "POST", body: {} });
      await refreshAfterChange();
      showToast(wasFavorite ? `已取消收藏《${book?.title || "这本书"}》` : `已收藏《${book?.title || "这本书"}》，可在“我的收藏”查看`);
    });
  }

  async function borrowBook(button) {
    const id = Number(button.dataset.id);
    await runButtonAction(button, "借阅中…", async () => {
      const result = await api("/api/loans", { method: "POST", body: { book_id: id } });
      await refreshAfterChange();
      openModal(borrowSuccessHTML(result.loan));
    });
  }

  async function renewLoan(button) {
    const id = Number(button.dataset.id);
    await runButtonAction(button, "续借中…", async () => {
      const result = await api(`/api/loans/${id}/renew`, { method: "POST", body: {} });
      await refreshAfterChange();
      showToast(`续借成功，新的应还日期为 ${formatDate(result.loan.due_at)}`);
    });
  }

  async function submitBookForm(form) {
    const id = form.dataset.bookId ? Number(form.dataset.bookId) : null;
    const payload = {
      title: $("#book-title").value.trim(),
      author: $("#book-author").value.trim(),
      isbn: $("#book-isbn").value.trim(),
      category_id: Number($("#book-category").value),
      publisher: $("#book-publisher").value.trim(),
      publish_year: Number($("#book-year").value),
      total_copies: Number($("#book-copies").value),
      cover_tone: $("#book-tone").value,
      description: $("#book-description").value.trim()
    };
    clearFormError("#book-error");
    if (!payload.title) return showFormError("#book-error", "请填写书名");
    if (!payload.author) return showFormError("#book-error", "请填写作者");
    if (!payload.isbn) return showFormError("#book-error", "请填写 ISBN");
    if (!payload.category_id) return showFormError("#book-error", "请选择分类");
    if (!Number.isFinite(payload.publish_year) || !Number.isFinite(payload.total_copies)) return showFormError("#book-error", "出版年与馆藏册数应为数字");
    const button = $("#book-save-btn");
    const original = button.innerHTML;
    button.disabled = true;
    button.textContent = id ? "保存中…" : "正在入库…";
    try {
      const result = id
        ? await api(`/api/books/${id}`, { method: "PUT", body: payload })
        : await api("/api/books", { method: "POST", body: payload });
      closeModal();
      await refreshAfterChange();
      showToast(id ? `《${result.book.title}》的信息已更新` : `《${result.book.title}》已入库，可借 ${result.book.available_copies} 册`);
    } catch (error) {
      button.disabled = false;
      button.innerHTML = original;
      if (error.status === 401) { handleError(error); return; }
      showFormError("#book-error", error.message);
    }
  }

  async function logout() {
    const button = $(".sidebar-logout");
    if (button.dataset.busy === "1") return;
    button.dataset.busy = "1";
    try {
      await api("/api/auth/logout", { method: "POST", body: {} });
      state.user = null;
      state.myLoans = [];
      state.favorites = [];
      state.books = [];
      state.adminStats = null;
      closeModal();
      showAuth();
      switchAuthMode("login");
      history.replaceState(null, "", location.pathname);
      document.title = "登录 · BookNest 栖书";
      showToast("已安全退出，期待下次阅读见");
      window.scrollTo({ top: 0, behavior: "auto" });
    } catch (error) {
      handleError(error);
    } finally {
      delete button.dataset.busy;
    }
  }

  async function handleAction(button, event) {
    const action = button.dataset.action;
    if (action === "auth-mode") return switchAuthMode(button.dataset.mode);
    if (action === "toggle-password") {
      const input = document.getElementById(button.dataset.target);
      if (input) input.type = input.type === "password" ? "text" : "password";
      return;
    }
    if (action === "fill-demo") {
      switchAuthMode("login");
      const admin = button.dataset.role === "admin";
      $("#login-student").value = admin ? "2024214372" : "2024000001";
      $("#login-password").value = admin ? "BookNest@2026" : "Reader@2026";
      clearFormError("#login-error");
      $("#login-submit").focus();
      return;
    }
    if (action === "logout") return logout();
    if (action === "backdrop-close") {
      if (event.target === button) closeModal();
      return;
    }
    if (action === "close-modal") return closeModal();
    if (action === "toggle-favorite") return toggleFavorite(button);
    if (action === "borrow") return borrowBook(button);
    if (action === "renew-loan") return renewLoan(button);
    if (action === "ask-return") {
      const loan = state.myLoans.find((item) => item.id === Number(button.dataset.id));
      if (loan) openModal(returnConfirmHTML(loan));
      return;
    }
    if (action === "confirm-return") return confirmReturn(button);
    if (action === "new-book") {
      openModal(bookModalHTML(null));
      return;
    }
    if (action === "edit-book") {
      const book = state.adminBooks.find((item) => item.id === Number(button.dataset.id));
      if (book) openModal(bookModalHTML(book));
      return;
    }
    if (action === "ask-archive") {
      const book = state.adminBooks.find((item) => item.id === Number(button.dataset.id));
      if (book) openModal(archiveConfirmHTML(book));
      return;
    }
    if (action === "confirm-archive") return confirmArchive(button);
    if (action === "restore-book") return restoreBook(button);
    if (action === "reset-filters") {
      state.catalog = { q: "", category: null, availability: "", sort: "curated" };
      await loadCatalog();
      renderCurrentView();
      return;
    }
    if (action === "set-category") {
      const raw = button.dataset.category;
      state.catalog.category = raw ? Number(raw) : null;
      await loadCatalog();
      renderCurrentView();
      return;
    }
    if (action === "toggle-availability") {
      state.catalog.availability = state.catalog.availability === "available" ? "" : "available";
      await loadCatalog();
      renderCurrentView();
      return;
    }
    if (action === "clear-search") {
      state.catalog.q = "";
      await loadCatalog();
      renderCurrentView();
      const search = $("#catalog-search");
      if (search) search.focus();
      return;
    }
    if (action === "filter-loans") {
      state.loanFilter = button.dataset.filter || "all";
      renderCurrentView();
      return;
    }
    if (action === "reset-loan-filters") {
      state.loanFilter = "all";
      state.loanSearch = "";
      renderCurrentView();
      return;
    }
    if (action === "clear-loan-search") {
      state.loanSearch = "";
      renderCurrentView();
      const search = $("#loan-search");
      if (search) search.focus();
      return;
    }
  }

  async function confirmReturn(button) {
    await runButtonAction(button, "正在归还…", async () => {
      const result = await api(`/api/loans/${button.dataset.id}/return`, { method: "POST", body: {} });
      closeModal();
      await refreshAfterChange();
      showToast(`《${result.loan.book_title}》已归还，感谢你的守约`);
    });
  }

  async function confirmArchive(button) {
    await runButtonAction(button, "正在下架…", async () => {
      const result = await api(`/api/books/${button.dataset.id}`, { method: "DELETE", body: {} });
      closeModal();
      await refreshAfterChange();
      showToast(`《${result.book.title}》已下架，可在“显示已下架”中恢复`);
    });
  }

  async function restoreBook(button) {
    await runButtonAction(button, "恢复中…", async () => {
      const result = await api(`/api/books/${button.dataset.id}/restore`, { method: "POST", body: {} });
      await refreshAfterChange();
      showToast(`《${result.book.title}》已重新上架`);
    });
  }

  /* ------------------------------------------------------------ 事件绑定 */
  document.addEventListener("DOMContentLoaded", () => {
    document.addEventListener("click", async (event) => {
      const viewButton = event.target.closest("[data-view]");
      if (viewButton) {
        const targetView = viewButton.dataset.view;
        if (targetView === "catalog" || targetView === "loans" || targetView === "favorites" || targetView === "admin") {
          closeModal();
          try {
            if (state.user && targetView === "admin") await loadAdminData();
            switchView(targetView);
          } catch (error) { handleError(error); }
          return;
        }
      }
      const actionButton = event.target.closest("[data-action]");
      if (actionButton && !actionButton.disabled) {
        try { await handleAction(actionButton, event); } catch (error) { handleError(error); }
      }
    });

    document.addEventListener("submit", async (event) => {
      const form = event.target;
      if (!(form instanceof HTMLFormElement)) return;
      event.preventDefault();
      if (form.id === "login-form") await handleLoginSubmit(form);
      else if (form.id === "register-form") await handleRegisterSubmit(form);
      else if (form.id === "book-form") await submitBookForm(form);
    });

    document.addEventListener("input", (event) => {
      const target = event.target;
      if (target.id === "catalog-search") {
        state.catalog.q = target.value;
        clearTimeout(searchTimer);
        searchTimer = window.setTimeout(async () => {
          try { await loadCatalog(); renderCatalogResults(); } catch (error) { handleError(error); }
        }, 220);
      }
      if (target.id === "admin-search") {
        state.adminSearch = target.value;
        renderAdminRows();
      }
      if (target.id === "loan-search") {
        state.loanSearch = target.value;
        renderLoanResults();
      }
      if (target.closest(".auth-form")) {
        const form = target.closest(".auth-form");
        clearFormError(form.id === "login-form" ? "#login-error" : "#register-error");
      }
    });

    document.addEventListener("change", async (event) => {
      const target = event.target;
      if (target.id === "catalog-sort") {
        state.catalog.sort = target.value;
        try { await loadCatalog(); renderCurrentView(); } catch (error) { handleError(error); }
      }
      if (target.id === "admin-show-archived") {
        state.adminIncludeArchived = target.checked;
        renderAdminRows();
      }
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && $("#modal-root").children.length) closeModal();
      if (event.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName) && state.user && state.view === "catalog") {
        event.preventDefault();
        $("#catalog-search")?.focus();
      }
    });

    window.addEventListener("hashchange", () => {
      if (!state.user) return;
      const view = location.hash.replace(/^#/, "");
      if (allowedView(view) && view !== state.view) switchView(view, { updateHash: false });
    });

    init();
  });

  let searchTimer = null;
})();
