(() => {
  "use strict";

  const TITLES = { overview: "数据总览", videos: "视频分析", live: "实时追踪", sources: "数据源" };
  let state = null;
  let view = "overview";
  let trendRange = 12;
  let filterPlatform = "all";
  let searchText = "";
  let sortKey = "score";
  let selectedVideoId = null;
  let sseOk = false;
  let toastTimer = null;

  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));

  function fmt(n) {
    n = Number(n) || 0;
    if (n >= 1e8) return (n / 1e8).toFixed(2) + "亿";
    if (n >= 1e4) return (n / 1e4).toFixed(n >= 1e6 ? 0 : 1) + "万";
    return n.toLocaleString("zh-CN");
  }
  function fmtNum(n) { return (Number(n) || 0).toLocaleString("zh-CN"); }
  function ago(ts) {
    const d = Math.max(0, Math.floor(Date.now() / 1000) - (ts || 0));
    if (d < 60) return "刚刚";
    if (d < 3600) return `${Math.floor(d / 60)} 分钟前`;
    if (d < 86400) return `${Math.floor(d / 3600)} 小时前`;
    return `${Math.floor(d / 86400)} 天前`;
  }
  function dateStr(ts) {
    if (!ts) return "—";
    const d = new Date(ts * 1000);
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }
  function clockStr(ts) {
    const d = new Date(ts * 1000);
    return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}:${String(d.getSeconds()).padStart(2, "0")}`;
  }
  function meta(pid) {
    return (state?.platforms || []).find((p) => p.id === pid) || { name: pid, color: "#38bdf8" };
  }
  function pill(pid) {
    const m = meta(pid);
    return `<span class="plat-pill" style="background:${m.color}1f;color:${m.color}">${esc(m.name)}</span>`;
  }
  function toast(msg, kind = "ok") {
    const el = $("#toast");
    el.textContent = msg;
    el.className = `toast ${kind}`;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.add("hidden"), 3200);
  }
  async function api(path, method = "GET", body) {
    const opt = { method, headers: { "Content-Type": "application/json" } };
    if (body !== undefined) opt.body = JSON.stringify(body);
    const r = await fetch(path, opt);
    const data = await r.json();
    if (!r.ok || data.ok === false) throw new Error(data.error || `请求失败 (${r.status})`);
    return data;
  }

  /* ---------- SVG charts ---------- */
  function sparkline(values, color = "#38bdf8") {
    const vals = values && values.length ? values : [0, 0];
    const w = 72, h = 24, min = Math.min(...vals), max = Math.max(...vals, min + 1);
    const pts = vals.map((v, i) => `${(i / Math.max(vals.length - 1, 1) * w).toFixed(1)},${(h - 2 - (v - min) / (max - min) * (h - 4)).toFixed(1)}`);
    return `<svg class="mini-spark" viewBox="0 0 ${w} ${h}"><polyline fill="none" stroke="${color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" points="${pts.join(" ")}"/></svg>`;
  }

  function areaChart(data, key = "views", unit = "播放") {
    const W = 720, H = 220, pad = { l: 54, r: 14, t: 14, b: 26 };
    const vals = data.map((d) => Number(d[key]) || 0);
    const max = Math.max(...vals, 10) * 1.12;
    const x = (i) => pad.l + (i / Math.max(data.length - 1, 1)) * (W - pad.l - pad.r);
    const y = (v) => H - pad.b - (v / max) * (H - pad.t - pad.b);
    const pts = data.map((d, i) => [x(i), y(Number(d[key]) || 0)]);
    const line = pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
    const area = `${line} L${x(data.length - 1).toFixed(1)},${H - pad.b} L${x(0).toFixed(1)},${H - pad.b} Z`;
    let grid = "";
    for (let i = 0; i <= 4; i++) {
      const v = max * i / 4, yy = y(v);
      grid += `<line x1="${pad.l}" y1="${yy.toFixed(1)}" x2="${W - pad.r}" y2="${yy.toFixed(1)}" stroke="rgba(255,255,255,0.055)" stroke-dasharray="3 4"/>`;
      grid += `<text x="${pad.l - 8}" y="${(yy + 4).toFixed(1)}" text-anchor="end" fill="#68758c" font-size="10">${fmt(v)}</text>`;
    }
    const step = Math.max(1, Math.floor(data.length / 6));
    let labels = "";
    for (let i = 0; i < data.length; i += step) {
      labels += `<text x="${x(i).toFixed(1)}" y="${H - 6}" text-anchor="middle" fill="#68758c" font-size="10">${clockStr(data[i].ts)}</text>`;
    }
    const last = pts[pts.length - 1];
    const html = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
      <defs>
        <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.34"/>
          <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
        </linearGradient>
        <linearGradient id="lineGrad" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stop-color="#a78bfa"/><stop offset="100%" stop-color="#38bdf8"/>
        </linearGradient>
      </defs>
      ${grid}${labels}
      <path d="${area}" fill="url(#areaGrad)"/>
      <path d="${line}" fill="none" stroke="url(#lineGrad)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="${last[0].toFixed(1)}" cy="${last[1].toFixed(1)}" r="4.5" fill="#38bdf8" stroke="#0b111c" stroke-width="2"/>
      <line id="hoverLine" x1="0" y1="${pad.t}" x2="0" y2="${H - pad.b}" stroke="rgba(255,255,255,0.35)" stroke-dasharray="3 3" visibility="hidden"/>
      <circle id="hoverDot" r="4" fill="#fff" stroke="#38bdf8" stroke-width="2" visibility="hidden"/>
      <rect id="hoverHit" x="${pad.l}" y="${pad.t}" width="${W - pad.l - pad.r}" height="${H - pad.t - pad.b}" fill="transparent"/>
    </svg>`;
    const wrap = $("#trendChart");
    wrap.innerHTML = html;
    const svg = wrap.querySelector("svg");
    const hit = wrap.querySelector("#hoverHit");
    const hLine = wrap.querySelector("#hoverLine");
    const hDot = wrap.querySelector("#hoverDot");
    const tip = $("#chartTooltip");
    hit.addEventListener("mousemove", (e) => {
      const rect = svg.getBoundingClientRect();
      const vx = (e.clientX - rect.left) / rect.width * W;
      const ratio = Math.max(0, Math.min(1, (vx - pad.l) / (W - pad.l - pad.r)));
      const idx = Math.round(ratio * (data.length - 1));
      const p = pts[idx];
      hLine.setAttribute("x1", p[0]); hLine.setAttribute("x2", p[0]);
      hLine.setAttribute("visibility", "visible");
      hDot.setAttribute("cx", p[0]); hDot.setAttribute("cy", p[1]);
      hDot.setAttribute("visibility", "visible");
      tip.textContent = `${dateStr(data[idx].ts)} ${clockStr(data[idx].ts)} · ${fmtNum(data[idx][key])} ${unit}`;
      tip.classList.remove("hidden");
      tip.style.left = `${Math.min(e.clientX + 14, window.innerWidth - 220)}px`;
      tip.style.top = `${Math.max(10, e.clientY - 44)}px`;
    });
    hit.addEventListener("mouseleave", () => {
      hLine.setAttribute("visibility", "hidden");
      hDot.setAttribute("visibility", "hidden");
      tip.classList.add("hidden");
    });
  }

  function donutChart(platforms) {
    const total = platforms.reduce((a, p) => a + p.views, 0);
    const r = 58, c = 2 * Math.PI * r;
    let offset = 0;
    let arcs = `<circle cx="76" cy="76" r="${r}" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="16"/>`;
    for (const p of platforms) {
      if (p.views <= 0 || total <= 0) continue;
      const len = p.views / total * c;
      arcs += `<circle cx="76" cy="76" r="${r}" fill="none" stroke="${p.color}" stroke-width="16" stroke-dasharray="${len.toFixed(2)} ${(c - len).toFixed(2)}" stroke-dashoffset="${(-offset).toFixed(2)}"/>`;
      offset += len;
    }
    const legend = platforms.map((p) => `<div class="legend-item"><span class="legend-dot" style="background:${p.color}"></span><span>${esc(p.name)}</span><span class="legend-val">${total ? (p.views / total * 100).toFixed(0) : 0}%</span></div>`).join("");
    $("#donutChart").innerHTML = `<div class="donut-center"><svg viewBox="0 0 152 152">${arcs}</svg><div class="donut-total"><strong>${fmt(total)}</strong><span>累计播放</span></div></div><div class="donut-legend">${legend}</div>`;
  }

  /* ---------- Renderers ---------- */
  function renderSidebar() {
    $("#sidePlatforms").innerHTML = state.platforms.map((p) => {
      const tag = p.status === "live" ? "实时" : p.status === "demo" ? "演示" : p.status === "ready" ? "待接入" : "待接入";
      return `<div class="side-plat"><span class="side-plat-dot" style="background:${p.color};box-shadow:0 0 8px ${p.color}88"></span><span class="side-plat-name">${esc(p.name)}</span><span class="side-plat-tag ${p.status}">${tag}</span></div>`;
    }).join("");
    const c = state.collector || {};
    $("#syncDot").className = "sync-dot" + (c.last_error ? " warn" : "");
    $("#syncStatus").textContent = c.last_error ? "采集异常" : (c.running ? "正在采集…" : (c.last_run ? `已同步 ${ago(c.last_run)}` : "等待首次同步"));
    $("#syncCountdown").textContent = c.next_run ? `下次采集 ${Math.max(0, c.next_run - Math.floor(Date.now() / 1000))}s · 间隔 ${state.interval_sec}s` : "添加 B站视频后启用自动采集";
  }

  function renderTopbar() {
    const demo = $("#demoBanner");
    demo.classList.toggle("hidden", !state.demo);
    $("#demoBadge").classList.toggle("hidden", !state.demo);
    $("#liveBadge").classList.toggle("hidden", state.demo);
    $("#liveBadge").textContent = sseOk ? "实时连接" : "重连中";
    $("#clock").textContent = clockStr(state.now);
  }

  function accountHeroHtml() {
    const real = state.demo ? [] : state.accounts.filter((a) => a.platform === "bilibili");
    if (!real.length) return "";
    const a = real[0];
    return `<div class="account-hero">
      <img class="account-avatar" src="${esc(a.face)}" alt="" onerror="this.style.display='none'" />
      <div class="account-info">
        <div class="account-name">${esc(a.name)} ${pill("bilibili")} <span class="account-level">LV${esc(a.level || 0)}</span></div>
        <div class="account-sign">${esc(a.sign || "—")}</div>
        <div class="account-uid">UID ${esc(a.uid)} · B站公开接口实时采集已连通</div>
      </div>
      <div class="account-stats">
        <div><strong>${fmtNum(a.followers)}</strong><span>粉丝</span></div>
        <div><strong>${fmtNum(a.following)}</strong><span>关注</span></div>
      </div>
    </div>`;
  }

  function renderKpis() {
    const k = state.kpis;
    const accountOnly = !state.demo && k.videos === 0 && k.accounts > 0;
    const cards = accountOnly ? [
      { label: "当前粉丝", ico: "♥", val: fmt(k.followers), foot: `区间变化 ${k.followers_delta >= 0 ? "+" : ""}${fmt(k.followers_delta)}`, up: k.followers_delta > 0, accent: "#fb7299" },
      { label: "追踪账号", ico: "◈", val: String(k.accounts), foot: "B站公开接口实时采集", up: true, accent: "#a78bfa" },
      { label: "已连通平台", ico: "✦", val: String(state.platforms.filter((p) => p.connected).length), foot: "抖音支持 CSV 导入", up: false, accent: "#25f4ee" },
      { label: "视频指标", ico: "▶", val: "待接入", foot: "BV 号 / 抖音 CSV 导入后开启", up: false, accent: "#fbbf24" },
    ] : [
      { label: "累计播放量", ico: "▶", val: fmt(k.total_views), foot: `本轮 +${fmt(k.views_delta)}`, up: k.views_delta > 0, accent: "#38bdf8" },
      { label: "综合互动率", ico: "✦", val: k.engagement_rate + "%", foot: `点赞/投币/收藏/分享 ${fmt(k.engagement)}`, up: true, accent: "#a78bfa" },
      { label: "播放增速", ico: "⚡", val: fmt(k.views_per_min), foot: "每分钟新增播放", up: k.views_per_min > 0, accent: "#34d399" },
      { label: "追踪规模", ico: "◈", val: String(k.videos), foot: `视频 · 粉丝 ${fmt(k.followers)}`, up: false, accent: "#fbbf24" },
    ];
    $("#kpiGrid").innerHTML = cards.map((c) => `<div class="kpi" style="--accent:${c.accent}">
      <div class="kpi-label"><span class="kpi-ico">${c.ico}</span>${c.label}</div>
      <div class="kpi-val">${c.val}</div>
      <div class="kpi-foot"><span class="delta ${c.up ? "up" : "flat"}">${c.foot}</span><span>${state.demo ? "DEMO" : "LIVE"}</span></div>
    </div>`).join("");
  }

  function renderOverview() {
    const accountOnly = !state.demo && state.videos.length === 0 && state.accounts.length > 0;
    $("#overviewAccount").innerHTML = accountHeroHtml();
    renderKpis();
    if (accountOnly) {
      $("#trendSub").textContent = "B站账号粉丝趋势 · 10 分钟粒度 · 实时采集";
      const data = (state.account_series || []).slice(-trendRange);
      areaChart(data.length ? data : [{ ts: state.now, followers: state.kpis.followers }], "followers", "粉丝");
      $("#donutChart").innerHTML = `<div class="empty" style="margin:auto"><strong>暂无视频播放数据</strong>导入 BV 号或抖音 CSV 后显示平台分布</div>`;
      $("#rankList").innerHTML = `<div class="empty"><strong>内容表现榜待开启</strong>粘贴 B站 BV 号，或在「数据源」导入抖音 CSV 即可分析</div>`;
      $("#topicBars").innerHTML = `<div class="empty">导入视频数据后显示题材归因</div>`;
      $("#overviewFeed").innerHTML = feedHtml(state.events.slice(0, 6));
      return;
    }
    const data = state.series.slice(-trendRange);
    $("#trendSub").textContent = state.demo ? "演示趋势 · 累计播放随时间变化" : "累计播放随时间变化 · 10 分钟粒度";
    areaChart(data.length ? data : [{ ts: state.now, views: 0 }]);
    donutChart(state.platforms);
    $("#rankList").innerHTML = state.videos.slice(0, 5).map((v, i) => `<div class="rank-row" data-video-id="${v.id}">
      <div class="rank-no">${i + 1}</div>
      <div class="rank-main"><div class="rank-title">${esc(v.title)}</div><div class="rank-meta">${pill(v.platform)}<span>${esc(v.topic)}</span><span>互动 ${v.engagement_rate}%</span></div></div>
      ${sparkline(v.spark, meta(v.platform).color)}
      <div class="rank-views">${fmt(v.metrics.view)}</div>
    </div>`).join("") || `<div class="empty">暂无视频</div>`;
    const maxTopic = Math.max(...state.topics.map((t) => t.views), 1);
    $("#topicBars").innerHTML = state.topics.map((t) => `<div class="topic-row">
      <div class="topic-top"><span>${esc(t.topic)} <small style="color:var(--text-mute)">· ${t.videos} 条</small></span><span>${fmt(t.views)} · 互动 ${t.engagement_rate}%</span></div>
      <div class="topic-track"><div class="topic-fill" style="width:${(t.views / maxTopic * 100).toFixed(1)}%"></div></div>
    </div>`).join("") || `<div class="empty">暂无题材数据</div>`;
    $("#overviewFeed").innerHTML = feedHtml(state.events.slice(0, 6));
  }

  function feedHtml(events) {
    const ico = { surge: "⚡", milestone: "★", follower: "↑", track: "＋", account: "◈" };
    return events.map((e) => `<div class="feed-item">
      <div class="feed-ico ${esc(e.kind)}">${ico[e.kind] || "•"}</div>
      <div class="feed-body"><div class="feed-title">${esc(e.title)}</div><div class="feed-detail">${esc(e.detail || "")}</div></div>
      <div class="feed-time">${ago(e.ts)}</div>
    </div>`).join("") || `<div class="empty">暂无事件，添加视频后开始实时采集</div>`;
  }

  function renderVideos() {
    const chips = [{ id: "all", name: "全部", color: "#38bdf8" }, ...state.platforms];
    $("#platformChips").innerHTML = chips.map((p) => `<button class="chip ${filterPlatform === p.id ? "active" : ""}" data-platform="${p.id}">${esc(p.name)}</button>`).join("");
    const list = state.videos.filter((v) => (filterPlatform === "all" || v.platform === filterPlatform) &&
      (!searchText || (v.title + v.author).toLowerCase().includes(searchText.toLowerCase())))
      .sort((a, b) => (b[sortKey] || 0) - (a[sortKey] || 0));
    const avgRate = list.length ? (list.reduce((s, v) => s + v.engagement_rate, 0) / list.length).toFixed(2) : "0";
    const avgFav = list.length ? (list.reduce((s, v) => s + v.favorite_rate, 0) / list.length).toFixed(2) : "0";
    const totalVpm = list.reduce((s, v) => s + v.views_per_min, 0).toFixed(1);
    $("#analysisStrip").innerHTML = [
      ["筛选结果", `${list.length} 条视频`], ["平均互动率", avgRate + "%"], ["平均收藏率", avgFav + "%"], ["合计播放/分", totalVpm],
    ].map(([l, v]) => `<div class="strip-item"><div class="strip-label">${l}</div><div class="strip-val">${v}</div></div>`).join("");
    $("#videoTbody").innerHTML = list.map((v, i) => `<tr data-video-id="${v.id}">
      <td style="color:var(--text-mute)">${i + 1}</td>
      <td><div class="cell-title">${esc(v.title)}</div><div class="cell-sub">${esc(v.author || "—")} · ${esc(v.topic)} · ${dateStr(v.published_at)}</div></td>
      <td>${pill(v.platform)}</td>
      <td class="num" style="font-weight:650">${fmtNum(v.metrics.view)}</td>
      <td class="num" style="color:var(--green)">+${fmt(v.delta_view)}</td>
      <td class="num">${v.engagement_rate}%</td>
      <td class="num">${v.favorite_rate}%</td>
      <td class="num">${v.views_per_min}</td>
      <td>${sparkline(v.spark, meta(v.platform).color)}</td>
      <td class="num" style="color:var(--cyan);font-weight:650">${v.score}</td>
    </tr>`).join("") || `<tr><td colspan="10"><div class="empty"><strong>还没有视频数据</strong>点击右上角「追踪视频」粘贴 B站 BV 号即可开始实时分析</div></td></tr>`;
  }

  function renderLive() {
    const c = state.collector || {};
    const next = c.next_run ? Math.max(0, c.next_run - Math.floor(Date.now() / 1000)) : null;
    $("#liveVpm").textContent = fmt(state.kpis.views_per_min);
    $("#liveLastSync").textContent = c.last_run ? ago(c.last_run) : "—";
    $("#liveNextSync").textContent = next !== null ? `${next}s` : "—";
    $("#liveHeroSub").textContent = state.demo
      ? "演示模式 · 添加真实 B站 BV 号后自动切换为公开接口实时采集"
      : `B站公开接口 · ${state.interval_sec}s 轮询 · SSE 即时推送`;
    $("#eventCount").textContent = `${state.events.length} 条`;
    $("#liveFeed").innerHTML = feedHtml(state.events);
    $("#collectorInfo").innerHTML = [
      ["运行状态", c.running ? "采集中" : (c.last_error ? "异常" : "正常")],
      ["数据源", state.demo ? "合成演示数据" : "B站公开接口"],
      ["推送方式", sseOk ? "SSE 长连接" : "轮询降级"],
      ["上次采集", c.last_run ? clockStr(c.last_run) : "未开始"],
      ["追踪视频", `${state.kpis.videos} 条`],
      ["采集错误", c.last_error || "无"],
    ].map(([k, v]) => `<div class="kv"><span>${k}</span><span>${esc(v)}</span></div>`).join("");
    $("#intervalSelect").value = String(state.interval_sec);
  }

  function renderSources() {
    $("#accountProfile").innerHTML = accountHeroHtml();
    $("#platformCards").innerHTML = state.platforms.map((p) => `<div class="source-card" style="--pc:${p.color}">
      <div class="source-card-head"><div class="source-card-icon">${esc(p.short)}</div><div><div class="source-card-name">${esc(p.name)}</div><div class="source-status ${p.status}">${p.status === "live" ? "● 实时采集" : p.status === "demo" ? "◌ 演示数据" : p.status === "ready" ? "○ 待接入" : "○ 待接入"}</div></div></div>
      <div class="source-detail">${esc(p.detail)}</div>
      <div class="source-views">${fmt(p.views)}<span>累计播放</span></div>
    </div>`).join("");
    $("#sourceVideos").innerHTML = state.videos.map((v) => `<div class="source-row">
      ${pill(v.platform)}<div class="source-row-title">${esc(v.title)}<div class="source-row-sub">${esc(v.external_id)} · ${fmt(v.metrics.view)} 播放</div></div>
      ${state.demo ? "" : `<button class="icon-btn" data-del-video="${v.id}" title="移除">✕</button>`}
    </div>`).join("") || `<div class="empty">尚未添加追踪视频</div>`;
    $("#sourceAccounts").innerHTML = state.accounts.map((a) => `<div class="source-row">
      ${a.face ? `<img class="row-avatar" src="${esc(a.face)}" alt="" onerror="this.style.display='none'" />` : pill(a.platform)}
      <div class="source-row-title">${esc(a.name || a.uid)}<div class="source-row-sub">UID ${esc(a.uid)} · ${fmt(a.followers)} 粉丝${state.demo ? "" : ` · 关注 ${fmt(a.following || 0)}`}</div></div>
      ${state.demo ? "" : `<button class="icon-btn" data-del-account="${a.id}" title="移除">✕</button>`}
    </div>`).join("") || `<div class="empty">尚未添加追踪账号</div>`;
  }

  function renderDrawer() {
    if (selectedVideoId === null) return;
    const v = state.videos.find((x) => x.id === selectedVideoId);
    if (!v) { closeDrawer(); return; }
    const m = v.metrics;
    const items = [["播放", m.view], ["点赞", m.like], ["投币", m.coin], ["收藏", m.favorite], ["分享", m.share], ["评论", m.reply], ["弹幕", m.danmaku]];
    const panel = $("#drawerPanel");
    const scrollTop = panel.scrollTop;
    panel.innerHTML = `
      <div class="drawer-head"><div><div class="drawer-title">${esc(v.title)}</div>
        <div class="drawer-meta">${pill(v.platform)}<span style="font-size:11px;color:var(--text-mute)">${esc(v.author || "—")} · ${esc(v.topic)} · ${dateStr(v.published_at)}</span></div></div>
        <button class="icon-btn" data-close-drawer>✕</button></div>
      <div class="analysis-strip" style="grid-template-columns:repeat(3,1fr);margin-bottom:14px">
        <div class="strip-item"><div class="strip-label">互动率</div><div class="strip-val">${v.engagement_rate}%</div></div>
        <div class="strip-item"><div class="strip-label">收藏率</div><div class="strip-val">${v.favorite_rate}%</div></div>
        <div class="strip-item"><div class="strip-label">播放/分</div><div class="strip-val">${v.views_per_min}</div></div>
      </div>
      <div class="card-title" style="margin-bottom:8px">指标明细</div>
      <div class="metric-grid">${items.map(([k, val]) => `<div class="metric-cell"><div class="metric-cell-label">${k}</div><div class="metric-cell-val">${fmt(val)}</div></div>`).join("")}</div>
      <div class="card-title" style="margin:16px 0 8px">播放趋势</div>
      <div class="card" style="padding:12px">${sparkline(v.spark, meta(v.platform).color).replace('class="mini-spark"', 'style="width:100%;height:70px"')}</div>
      <div class="kv-list" style="margin-top:14px">
        <div class="kv"><span>热度分</span><span>${v.score}</span></div>
        <div class="kv"><span>本轮增量</span><span style="color:var(--green)">+${fmt(v.delta_view)}</span></div>
        <div class="kv"><span>时长</span><span>${v.duration_sec ? v.duration_sec + " 秒" : "—"}</span></div>
        <div class="kv"><span>最近更新</span><span>${ago(v.updated_at)}</span></div>
        <div class="kv"><span>外部 ID</span><span>${esc(v.external_id)}</span></div>
      </div>
      ${v.url ? `<div style="margin-top:16px"><a class="btn btn-ghost" style="text-decoration:none" href="${esc(v.url)}" target="_blank" rel="noopener">打开原视频 ↗</a></div>` : ""}
    `;
    panel.scrollTop = scrollTop;
    $("#drawer").classList.remove("hidden");
  }
  function closeDrawer() { selectedVideoId = null; $("#drawer").classList.add("hidden"); }

  /* ---------- Modal ---------- */
  function openModal(tab = "bvid") {
    $("#modalTitle").textContent = "接入真实数据";
    $("#modalBody").innerHTML = `
      <div class="modal-tabs">
        <button class="chip ${tab === "bvid" ? "active" : ""}" data-tab="bvid">追踪 B站视频</button>
        <button class="chip ${tab === "uid" ? "active" : ""}" data-tab="uid">追踪 B站账号</button>
        <button class="chip ${tab === "cookie" ? "active" : ""}" data-tab="cookie">登录 Cookie</button>
      </div>
      <div id="modalForm"></div>`;
    renderModalForm(tab);
    $("#modal").classList.remove("hidden");
  }
  function renderModalForm(tab) {
    const box = $("#modalForm");
    if (tab === "bvid") {
      box.innerHTML = `<label class="form-label">B站视频链接或 BV 号（支持一次粘贴多条，换行分隔）</label>
        <textarea id="inputRef" class="input textarea" rows="5" placeholder="https://www.bilibili.com/video/BV1xx411c7mD&#10;BV1xx411c7mD"></textarea>
        <div class="form-hint">导入后立即采集真实播放、点赞、投币、收藏、分享、评论与弹幕，此后按采集间隔自动追踪。</div>
        <div class="form-actions"><button class="btn btn-ghost" data-close-modal>取消</button><button class="btn btn-primary" id="submitRef">接入 B站数据</button></div>`;
      $("#submitRef").onclick = async () => {
        const text = $("#inputRef").value.trim();
        if (!text) return toast("请输入链接或 BV 号", "error");
        try {
          const r = await api("/api/videos", "POST", { refs: text.split(/[\n,;\s]+/) });
          closeModal();
          toast(`已接入 ${r.added.length} 条真实视频${r.errors.length ? `，${r.errors.length} 条失败` : ""}`);
        } catch (e) { toast(e.message, "error"); }
      };
    } else if (tab === "uid") {
      box.innerHTML = `<label class="form-label">B站 UID（纯数字）</label>
        <input id="inputUid" class="input" style="width:100%" placeholder="例如 12345678" />
        <label class="form-label" style="margin-top:14px">同时导入你的视频 BV 号（可选，每行一条）</label>
        <textarea id="inputUidRefs" class="input textarea" rows="4" placeholder="BV1xxxxxxxxxx&#10;https://www.bilibili.com/video/BV1xxxxxxxxxx"></textarea>
        <div class="form-hint">UID 用于定时采集粉丝数与增长事件；B站空间投稿列表接口有风控限制，因此视频通过 BV 号批量导入。需要自动拉取全部投稿可配置 BILI_COOKIE 环境变量。</div>
        <div class="form-actions"><button class="btn btn-ghost" data-close-modal>取消</button><button class="btn btn-primary" id="submitUid">接入账号</button></div>`;
      $("#submitUid").onclick = async () => {
        const uid = $("#inputUid").value.trim();
        if (!uid) return toast("请输入 UID", "error");
        try {
          const refs = $("#inputUidRefs").value.split(/[\n,;\s]+/).filter(Boolean);
          const r = await api("/api/accounts", "POST", { uid, platform: "bilibili", refs });
          closeModal();
          toast(`账号已监控，同时接入 ${r.added.length} 条视频`);
        } catch (e) { toast(e.message, "error"); }
      };
    } else {
      box.innerHTML = `<label class="form-label">B站登录 Cookie（仅保存在本机服务内存，不入库、不回传页面）</label>
        <textarea id="inputCookie" class="input textarea" rows="4" placeholder="从浏览器开发者工具复制 Cookie 请求头，至少包含 SESSDATA 与 buvid3"></textarea>
        <div class="form-hint">设置后可点「导入投稿」自动拉取账号下全部 BV 号；Cookie 过期后需重新设置。</div>
        <div class="form-actions"><button class="btn btn-ghost" data-close-modal>取消</button><button class="btn btn-primary" id="submitCookie">保存 Cookie</button></div>`;
      $("#submitCookie").onclick = async () => {
        const cookie = $("#inputCookie").value.trim();
        try {
          await api("/api/settings", "POST", { bili_cookie: cookie });
          closeModal(); toast("Cookie 已在内存生效");
        } catch (e) { toast(e.message, "error"); }
      };
    }
    $$("[data-tab]").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
  }
  function closeModal() { $("#modal").classList.add("hidden"); }

  /* ---------- Render dispatch ---------- */
  function render() {
    if (!state) return;
    renderSidebar();
    renderTopbar();
    if (view === "overview") renderOverview();
    else if (view === "videos") renderVideos();
    else if (view === "live") renderLive();
    else if (view === "sources") renderSources();
    renderDrawer();
  }
  function setView(v) {
    view = v;
    $("#pageTitle").textContent = TITLES[v] || v;
    $$(".nav-item").forEach((b) => b.classList.toggle("active", b.dataset.view === v));
    $$(".panel").forEach((p) => p.classList.toggle("active", p.dataset.panel === v));
    render();
  }

  /* ---------- Events ---------- */
  $("#nav").addEventListener("click", (e) => {
    const b = e.target.closest(".nav-item");
    if (b) setView(b.dataset.view);
  });
  document.addEventListener("click", async (e) => {
    const goto = e.target.closest("[data-goto]");
    if (goto) return setView(goto.dataset.goto);
    const row = e.target.closest("[data-video-id]");
    if (row) { selectedVideoId = Number(row.dataset.videoId); return renderDrawer(); }
    if (e.target.closest("[data-close-drawer]")) return closeDrawer();
    if (e.target.closest("[data-close-modal]")) return closeModal();
    const tab = e.target.closest("[data-tab]");
    if (tab) return renderModalForm(tab.dataset.tab);
    const chip = e.target.closest("[data-platform]");
    if (chip) { filterPlatform = chip.dataset.platform; return renderVideos(); }
    const seg = e.target.closest("[data-range]");
    if (seg) {
      trendRange = Number(seg.dataset.range);
      $$("#trendRange .seg-btn").forEach((b) => b.classList.toggle("active", b === seg));
      return renderOverview();
    }
    const delV = e.target.closest("[data-del-video]");
    if (delV) {
      try { await api(`/api/videos?id=${delV.dataset.delVideo}`, "DELETE"); toast("已移除视频"); }
      catch (err) { toast(err.message, "error"); }
    }
    const delA = e.target.closest("[data-del-account]");
    if (delA) {
      try { await api(`/api/accounts?id=${delA.dataset.delAccount}`, "DELETE"); toast("已移除账号"); }
      catch (err) { toast(err.message, "error"); }
    }
  });
  $("#btnAdd").onclick = () => openModal("bvid");
  $("#btnAddFromBanner").onclick = () => openModal("bvid");
  $("#btnAddVideo2").onclick = () => openModal("bvid");
  $("#btnAddUid").onclick = () => openModal("uid");
  $("#btnCookie").onclick = () => openModal("cookie");
  $("#btnImportSpace").onclick = async () => {
    try {
      const r = await api("/api/import-space", "POST", {});
      toast(`共发现 ${r.found} 条投稿，已接入 ${r.added.length} 条${r.errors.length ? `，失败 ${r.errors.length} 条` : ""}`);
    } catch (e) { toast(e.message, "error"); }
  };
  $("#btnImportCsv").onclick = async () => {
    const csv = $("#importCsv").value.trim();
    if (!csv) return toast("请粘贴 CSV 内容", "error");
    try {
      const r = await api("/api/import", "POST", { platform: $("#importPlatform").value, csv });
      $("#importCsv").value = "";
      toast(`已导入 ${r.added.length} 条${r.errors.length ? `，${r.errors.length} 条失败` : ""}`);
    } catch (e) { toast(e.message, "error"); }
  };
  $("#btnSync").onclick = async () => {
    try {
      const r = await api("/api/collect", "POST", {});
      toast(`同步完成：${r.result.videos} 条视频 / ${r.result.accounts} 个账号${r.result.errors ? ` · ${r.result.errors} 个错误` : ""}`);
    } catch (e) { toast(e.message, "error"); }
  };
  $("#videoSearch").addEventListener("input", (e) => { searchText = e.target.value; renderVideos(); });
  $("#videoSort").addEventListener("change", (e) => { sortKey = e.target.value; renderVideos(); });
  $("#intervalSelect").addEventListener("change", async (e) => {
    try { await api("/api/settings", "POST", { interval_sec: Number(e.target.value) }); toast("采集间隔已更新"); }
    catch (err) { toast(err.message, "error"); }
  });

  function connectStream() {
    const es = new EventSource("/api/stream");
    es.addEventListener("update", (e) => {
      sseOk = true;
      try { state = JSON.parse(e.data); render(); } catch (_) {}
    });
    es.onerror = () => { sseOk = false; renderTopbar(); };
  }

  async function boot() {
    try {
      state = await api("/api/state");
      render();
    } catch (e) {
      toast("无法连接本地服务：" + e.message, "error");
    }
    connectStream();
    setInterval(() => {
      if (state) { renderSidebar(); if (view === "live") renderLive(); }
    }, 1000);
  }
  boot();
})();
