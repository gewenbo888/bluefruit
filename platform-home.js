import { route, episodePath, seasonOverview } from "./discovery.mjs";
import {
  esc,
  tr,
  lang,
  link,
  icon,
  header,
  notify,
  readLibrary,
  writeLibrary,
} from "./platform-common.js";
let catalog,
  genre = "all",
  expanded = false;
const genres = {
  xh: ["玄幻", "Fantasy"],
  sf: ["科幻", "Sci-fi"],
  gz: ["怪谈", "Strange tales"],
  wx: ["无限流", "Time loops"],
};
const artwork = {
  xh: "story-xh.jpg",
  sf: "story-sf.jpg",
  gz: "story-gz.jpg",
  wx: "hero-concept.jpg",
};
async function load() {
  try {
    const r = await fetch(lang === "en" ? "/catalog-en.json" : "/catalog.json");
    if (!r.ok) throw Error();
    catalog = await r.json();
    render();
  } catch {
    if (document.querySelector("#screenings")) return;
    document.querySelector("#page").innerHTML =
      header() +
      `<main id="main" class="platform-section"><h1>${tr("作品资料暂时无法加载", "Could not load the catalogue")}</h1><p>${tr("请刷新重试，或打开原有播放器。", "Reload to try again, or open the original player.")}</p><a class="button" href="${link("/production.html#cinema")}">${tr("打开播放器", "Open player")}</a></main>`;
  }
}
function episodeLink(n = 1) {
  return route(lang, episodePath(n)) + "#play";
}
function render() {
  const saved = readLibrary(),
    last = saved.last,
    current = catalog.episodes.find(e => e.n === last?.episode),
    finished = current && last.completed && current.n === catalog.episodes.length,
    target = !current || finished ? 1 : current.n + (last.completed ? 1 : 0),
    seconds = current && !last.completed ? Math.floor(last.time || 0) : 0,
    timestamp = seconds ? ` · ${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}` : "",
    playLabel = !current ? tr("免费看第 1 集", "Watch episode 1")
      : finished ? tr("从头重看", "Watch again")
      : last.completed ? tr(`看第 ${target} 集`, `Watch episode ${target}`)
      : tr(`继续看第 ${target} 集`, `Resume episode ${target}`) + timestamp;
  const list = catalog.stories.filter((s) => genre === "all" || s.g === genre),
    featured = [
      catalog.stories.find((s) => s.id === "story-1"),
      catalog.stories.find((s) => s.id === "story-5"),
      catalog.stories.find((s) => s.id === "story-8"),
    ].filter(Boolean);
  document.querySelector("#page").innerHTML =
    header() +
    `<main id="main"><section class="screening-hero">
      <img src="/assets/abyss.jpg" alt="" width="1984" height="794" fetchpriority="high">
      <div>
        <small>${tr("玄幻　 /　全 6 集　 /　免费动态漫", "Fantasy　 /　6 episodes　 /　Motion comic")}</small>
        <h1>${tr("万劫不灭道", "The Undying Path")}</h1>
        <p>${tr("他们夺了他的至尊骨，<br>却没料到他在剑渊睁开了重瞳。", "Stripped of his sacred bone, a boy opens his twin pupils in the Sword Abyss.")}</p>
        <div class="actions">
          <a class="button primary" href="${episodeLink(target)}">${icon("play")}${playLabel}</a>
          <a class="button" href="${link("/create.html")}">${tr("开始创作", "Start creating")}</a>
        </div>
      </div>

    </section>
    <section class="platform-section" id="screenings"><div class="section-heading"><div><h2>${tr("选集", "Episodes")}</h2><p>${finished ? tr("全季已看完", "Season complete") : tr("中文旁白 · 每集约 1 分钟", "Chinese narration · About 1 min each")}</p></div><div class="actions"><button class="button" id="save-series" aria-pressed="${!!saved.following}">${icon(saved.following ? "check" : "bookmark")}${tr(saved.following ? "已加入追剧" : "加入追剧", saved.following ? "Following" : "Follow series")}</button><a class="button" href="#watchlist">${tr("我的看单", "My watchlist")}</a></div></div><div class="episode-rail">${catalog.episodes.map((e) => `<a class="episode-tile" href="${episodeLink(e.n)}"><div class="episode-frame"><img src="/assets/season-1-${e.n}.jpg" width="720" height="1280" alt="" loading="lazy"><span class="play-hint">${icon("play")}</span></div><div class="episode-title"><b>${String(e.n).padStart(2, "0")}</b><span>${esc(e.title.replace(lang === "en" ? /^Episode\s*\d+\s*·\s*/ : /^第\s*\d+\s*集\s*·\s*/, ""))}</span></div><p class="episode-duration">${e.duration}${tr(" 秒", " seconds")} · ${tr("动态漫","Motion comic")}</p></a>`).join("")}</div>${seasonOverview(lang, catalog.episodes)}</section><section class="platform-section" id="pro-kit"><div class="kit-panel"><div><small>${tr("12 节点 GPU 流水线 · ¥29 / $9.99 秒发 · $9 AI 工具入门包", "12-Node GPU Pipeline · $9.99 / ¥29 · $9 AI Starter Pack")}</small><h2>${tr("蓝果短剧 12 节点工程模板包 + $9 核心 5 件套", "BlueFruit 12-Node Kit + $9 Top-5 AI Starter Pack")}</h2><p>${tr("传统真人短剧单季动辄消耗 $50,000+ 与 6 周档期，但是蓝果 12 节点 GPU 集群把第 1 季 6 集制作成本压至 8%，7 天实测跑通 27 项工程校验——所以你可以直接拿走同款调度脚本（¥29/$9.99），或选配 $9 Sovereign AI 核心 5 件套（全栈 108 工具 · 106 源码包 $59 对比 $2,214 省 $2,155）。", "Traditional short-drama shoots burn $50,000+ and 6 weeks per season; however, BlueFruit's 12-node GPU pipeline cuts Season 1 production cost to 8% across 6 episodes and 27 verified pipeline checks—unlock the 12-Node Kit ($9.99) or grab the $9 Top-5 AI Starter Pack (108 Tools · All-106-Kit $59 vs $2,214).")}</p></div><div class="kit-actions"><a class="button primary" href="https://psyverse.fun/pay?src=bluefruit&sku=bluefruit#arsenal" target="_blank" rel="noopener noreferrer">${tr("获取 12 节点工程包 · ¥29 / $9.99 →", "Unlock 12-Node Kit · $9.99 →")}</a><a class="button" href="https://sovereign-ai.psyverse.fun/?src=bluefruit&tier=starter#bundle-checkout" target="_blank" rel="noopener noreferrer">${tr("⚡ $9 核心 5 件套 Starter (省 $86)", "⚡ $9 Top-5 Starter Pack (Save $86)")}</a><a class="button" href="${link("/production.html#commercial")}">${tr("制作咨询与商单报价", "Commercial Production Brief")}</a><a class="text-button" href="https://psyverse.fun/payment?src=bluefruit" target="_blank" rel="noopener noreferrer">${tr("赞赏催更第 2 季（微信·支付宝·USDC）↗", "Sponsor Season 2 (USDC·PayPal·QR) ↗")}</a></div></div></section><section class="platform-section" id="stories"><div class="section-heading"><div><h2>${tr("从一个故事开始", "Every world starts with a story")}</h2><p>${tr("选择一个故事，直接改写分镜。", "Choose a concept to edit its storyboard.")} <a href="${route(lang, "/stories.html")}">${tr("浏览故事库与分镜模板", "Browse stories and templates")} →</a></p></div><a class="text-button" href="${link("/create.html")}">${tr("打开创作台", "Open studio")} ${icon("arrow")}</a></div><div class="concept-rail">${featured.map((s) => `<a class="concept-tile" href="${link("/create.html?story=" + s.id)}"><img src="/assets/${artwork[s.g]}" alt="" width="1000" height="560" loading="lazy"><h3>${esc(s.t)}</h3><p>${esc(s.h)}</p><p>${tr("编辑 3 个镜头 →", "Edit 3 shots →")}</p></a>`).join("")}</div><div class="concept-filters" role="group" aria-label="${tr("故事类型", "Story genre")}">${Object.entries(
      { all: [tr("全部设定", "All concepts")], ...genres },
    )
      .map(
        ([g, n]) =>
          `<button data-genre="${g}" aria-pressed="${g === genre}">${g === "all" ? n[0] : tr(...n)}</button>`,
      )
      .join("")}</div><div class="concept-list">${list
      .slice(0, expanded ? 12 : 6)
      .map(
        (s) =>
          `<a href="${link("/create.html?story=" + s.id)}"><span>${esc(s.t)}</span><small>${tr(...genres[s.g])}</small></a>`,
      )
      .join(
        "",
      )}</div>${list.length > 6 ? `<button class="text-button" id="expand-concepts" aria-expanded="${expanded}">${tr(expanded ? "收起" : "查看全部十二个设定", expanded ? "Show fewer" : "See all twelve concepts")}</button>` : ""}</section><section class="platform-section" id="watchlist" ${saved.following || saved.demoSaved ? "" : "hidden"}><div class="section-heading"><div><h2>${tr("我的看单", "My watchlist")}</h2><p>${tr("追剧和进度保存在当前浏览器。", "Following and progress are saved in this browser.")}</p></div></div>${saved.demoSaved ? `<a class="continue-row" href="${link("/watch.html?film=demo")}"><div><strong>${tr("星际启程", "Beyond the horizon")}</strong><p>${tr("6 秒创作示例", "Six-second creation example")}</p></div>${icon("play")}</a>` : ""}${saved.following ? `<a class="continue-row" href="${episodeLink(target)}"><div><strong>${tr("万劫不灭道", "The Undying Path")}</strong><p>${playLabel}</p></div>${icon("play")}</a>` : ""}</section><section class="platform-section" id="community-work" hidden></section></main><footer class="platform-footer"><span>${tr("蓝果短剧 · 观看、创作，让故事继续。", "BlueFruit · Watch, create, keep the story going.")}</span><div><a href="${link("/production.html#commercial")}">${tr("制作咨询", "Production enquiries")}</a><a href="${link("/production.html#pipeline")}">${tr("制作资料", "Production resources")}</a><a href="https://ai-for-money.psyverse.fun/?src=bluefruit" target="_blank" rel="noopener noreferrer">AI for Money</a><a href="https://sovereign-ai.psyverse.fun/?src=bluefruit" target="_blank" rel="noopener noreferrer">Sovereign AI Kits</a><a href="https://psyverse.fun/">Psyverse</a><a href="https://psyverse.fun/atlas" target="_blank" rel="noopener noreferrer">${tr("生态图谱", "Atlas")}</a><a href="https://psyverse.fun/pay?src=bluefruit&sku=bluefruit#arsenal" target="_blank" rel="noopener noreferrer">${tr("《现实主权》& 工程包", "Reality Sovereignty & Kits")}</a><a href="https://psyverse.fun/payment?src=bluefruit" target="_blank" rel="noopener noreferrer">${tr("官方收款", "Settlement")}</a><a href="https://aha.psyverse.fun/" target="_blank" rel="noopener noreferrer">Aha</a><a href="https://architect.psyverse.fun/" target="_blank" rel="noopener noreferrer">Architect</a><a href="https://chainmind.psyverse.fun/" target="_blank" rel="noopener noreferrer">ChainMind</a><a href="https://convergence.psyverse.fun/" target="_blank" rel="noopener noreferrer">Convergence</a><a href="https://ideaspace.psyverse.fun/" target="_blank" rel="noopener noreferrer">IdeaSpace</a><a href="https://ledger.psyverse.fun/" target="_blank" rel="noopener noreferrer">Ledger</a></div></footer>`;
  document.querySelector("#save-series").onclick = () => {
    writeLibrary({ following: !readLibrary().following });
    render();
    notify(
      tr(
        readLibrary().following ? "已加入追剧" : "已取消追剧",
        readLibrary().following
          ? "Added to your watchlist"
          : "Removed from your watchlist",
      ),
    );
  };
  document.querySelector('[href="#watchlist"]').onclick = (e) => {
    if (!readLibrary().following && !readLibrary().demoSaved) {
      e.preventDefault();
      notify(
        tr(
          "看单还是空的，点击“加入追剧”收藏这部作品。",
          "Your watchlist is empty. Follow this series to save it.",
        ),
      );
    }
  };
  document.querySelector("#expand-concepts")?.addEventListener("click", () => {
    expanded = !expanded;
    render();
    document.querySelector("#stories").scrollIntoView({ block: "start" });
  });
  document.querySelectorAll("[data-genre]").forEach(
    (b) =>
      (b.onclick = () => {
        genre = b.dataset.genre;
        render();
        document.querySelector("#stories").scrollIntoView({ block: "start" });
      }),
  );
  loadCommunity();
}
async function loadCommunity() {
  try {
    const r = await fetch("/api/platform?action=publications"),
      d = await r.json();
    const el = document.querySelector("#community-work");
    if (!r.ok || !Array.isArray(d.items) || !d.items.length || !el) return;
    const safe = d.items.filter((x) => /^https:\/\//.test(x.video_url));
    el.hidden = false;
    el.innerHTML = `<div class="section-heading"><div><h2>${tr("创作者作品", "From the community")}</h2></div></div><div class="publication-grid">${safe.map((x) => `<article><video controls playsinline preload="none" src="${esc(x.video_url)}" aria-label="${esc(x.title)}"></video><h3>${esc(x.title)}</h3><p>${esc(x.creator_name)}</p></article>`).join("")}</div>`;
  } catch {}
}
window.addEventListener("pageshow", e => {
  if (e.persisted && catalog) render();
});
function openHome() {
  const page = route(lang);
  if (document.documentElement.dataset.publicLang && location.pathname !== page) {
    const url = new URL(location.href);
    url.pathname = page;
    url.searchParams.delete("lang");
    location.replace(url);
    return;
  }
  load();
}
window.addEventListener("platform-language", openHome);
openHome();
