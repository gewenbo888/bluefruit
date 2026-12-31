const fs = require("node:fs");
const path = require("node:path");
const { site, series, brand, art, escapeText: esc, route, episodePath, episodeInfo, metadata, seasonOverview } = require("../discovery.mjs");

function buildDiscovery(dir) {
  const pages = [];
  const guide = ["# 蓝果短剧 BlueFruit", "",
    "> 《万劫不灭道》第一季提供六集免费中文动态漫。故事库中的其他作品是创作设定，并非可播放剧集。追剧和草稿默认保存在当前浏览器。", ""];
  const reader = ["# 蓝果短剧 · BlueFruit", "",
    "《万劫不灭道》第一季中英文文稿、故事设定及分镜模板。剧集含剧情结局，故事库中的设定尚未成片。",
    "The Undying Path · Season 1 transcripts, story concepts and shot lists. Contains spoilers. Library concepts are not playable episodes.", ""];
  guide.push(`[全季中英文文稿与分镜 / Full transcripts and storyboards](${site}/llms-full.txt)`, "");
  function write(file, body) {
    const dest = path.join(dir, file);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.writeFileSync(dest, body);
  }
  for (const lang of ["zh", "en"]) {
    const en = lang === "en";
    const t = (zh, english) => en ? english : zh;
    const { episodes, stories } = require(en ? "../catalog-en.json" : "../catalog.json");
    const href = p => route(lang, p);
    const home = href("/");
    const library = href("/stories.html");
    const templatePath = s => `/stories/${s.id}.html`;
    const templates = stories.filter(s => s.shots?.length);
    const create = s => `/create.html?lang=${lang}&amp;story=${s.id}`;
    const libraryName = t("短剧故事库", "Story library");
    const name = series(lang);
    const summary = t("他们夺了他的至尊骨，却没料到他在剑渊睁开了重瞳。玄幻动态漫《万劫不灭道》全六集，中文旁白与字幕，免费连播。",
      "Cast into the Sword Abyss, a betrayed swordsman awakens a second sight. Watch all six episodes of The Undying Path with Mandarin narration and English transcripts.");
    const watchFirst = `<section class="watch-season"><h2>${t("蓝果在播 · 万劫不灭道","Now playing · The Undying Path")}</h2>
      <a href="${href(episodePath(1))}"><img loading="lazy" src="/assets/season-1-1.jpg" alt="">
      <span>${esc(episodes[0].title)}<br>${t("观看第一集 · 50 秒","Watch episode 1 · 50s")} →</span></a></section>`;
    guide.push(`## ${brand(lang)} · ${name}`, "", `- [${brand(lang)}](${site + home}): ${summary}`);
    reader.push(`## [${name}](${site + home})`, "", summary, "");
    const locale = en ? "en" : "zh-CN";
    const website = { "@id": site + "/#website" };
    function page(info, body, script = "") {
      const url = href(info.path);
      pages.push({ url, info });
      const alternate = route(en ? "zh" : "en", info.path);
      const header = `<header class="platform-header"><a class="platform-brand" href="${home}">BLUEFRUIT <span>蓝果短剧</span></a>
        <nav><a href="${home}">${t("看短剧", "Watch")}</a><a href="${library}">${libraryName}</a></nav>
        <div class="header-actions"><a class="button" href="${alternate}" hreflang="${en ? "zh-CN" : "en"}">${t("EN","中文")}</a></div></header>`;
      write(url === "/" ? "index.html" : url, `<!doctype html>
<html lang="${en ? "en" : "zh-CN"}" data-public-lang="${lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#101722">
${url === "/" ? '<meta name="google-site-verification" content="SSxpPurb9jhfIqW2qDmO52xnBhs123nulRIQwJ20tCY">\n<meta name="msvalidate.01" content="7D265CF795432811432AF643BE2D4EF5">' : ""}
<meta name="robots" content="index,follow,max-image-preview:large,max-video-preview:-1,max-snippet:-1">
${metadata(lang, info)}
<link rel="stylesheet" href="/platform.css">
${script ? `<link rel="preload" as="fetch" href="/${en ? "catalog-en" : "catalog"}.json" crossorigin="anonymous">` : ""}
${script ? `<script type="module" src="/${script}"></script>` : ""}
<script defer src="https://dashboard.psyverse.fun/tracker.js"></script></head>
<body class="blue"><div id="page">${header}<main id="main">${body}</main></div></body></html>\n`);
    }
    const episodeLinks = episodes.map(e =>
      `<a class="continue-row" href="${href(episodePath(e.n))}">${esc(e.title)} <small>${e.duration}${t(" 秒", "s")}</small></a>`).join("\n");
    const items = entries => entries.map(([text, url], i) =>
      ({ "@type": "ListItem", position: i+1, name: text, url: site + url }));
    page({ path: "/", title: t("蓝果短剧｜万劫不灭道全集免费观看与短剧分镜创作", "BlueFruit | The Undying Path and editable storyboards"),
      description: summary, schema: { "@graph": [
        { "@type": "WebSite", "@id": site + "/#website", name: "蓝果短剧", alternateName: "BlueFruit", url: site + "/", inLanguage: ["zh-CN", "en"] },
        { "@type": "CreativeWorkSeries", "@id": site + "/#season-1", name, alternateName: series(en ? "zh" : "en"),
          url: site + home, inLanguage: "zh-CN", isAccessibleForFree: true,
          hasPart: episodes.map(e => ({ "@id": episodeInfo(lang, e).schema["@id"] })) },
        { "@type": "CollectionPage", name, url: site + home, description: summary, inLanguage: locale,
          isPartOf: website, about: { "@id": site + "/#season-1" }, mainEntity: { "@type": "ItemList",
            itemListElement: items(episodes.map(e => [e.title, href(episodePath(e.n))])) } },
      ] } },
      `<section class="screening-hero"><img src="${art}" alt="" fetchpriority="high"><div><h1>${name}</h1><p>${summary}</p>
      <a class="button primary" href="${href(episodePath(1))}">${t("免费看第 1 集","Watch episode 1")}</a></div></section>
      <section class="platform-section" id="screenings"><h2>${t("选集","Episodes")}</h2>${episodeLinks}
      ${seasonOverview(lang, episodes)}</section>
      <section class="platform-section" id="pro-kit"><div class="kit-panel"><div><small>${t("12 节点 GPU 流水线 · ¥29 / $9.99 秒发 · $9 AI 工具入门包", "12-Node GPU Pipeline · $9.99 / ¥29 · $9 AI Starter Pack")}</small><h2>${t("蓝果短剧 12 节点工程模板包 + $9 核心 5 件套", "BlueFruit 12-Node Kit + $9 Top-5 AI Starter Pack")}</h2><p>${t("传统真人短剧单季动辄消耗 $50,000+ 与 6 周档期，但是蓝果 12 节点 GPU 集群把第 1 季 6 集制作成本压至 8%，7 天实测跑通 27 项工程校验——所以你可以直接拿走同款调度脚本（¥29/$9.99），或选配 $9 Sovereign AI 核心 5 件套（全栈 123 工具 · 121 源码包 $59 对比 $2,499 省 $2,440）。", "Traditional short-drama shoots burn $50,000+ and 6 weeks per season; however, BlueFruit's 12-node GPU pipeline cuts Season 1 production cost to 8% across 6 episodes and 27 verified pipeline checks—unlock the 12-Node Kit ($9.99) or grab the $9 Top-5 AI Starter Pack (123 Tools · All-121-Kit $59 vs $2,499).")}</p></div><div class="kit-actions"><a class="button primary" href="https://psyverse.fun/pay?src=bluefruit&amp;sku=bluefruit#arsenal" target="_blank" rel="noopener noreferrer">${t("获取 12 节点工程包 · ¥29 / $9.99 →", "Unlock 12-Node Kit · $9.99 →")}</a><a class="button" href="https://sovereign-ai.psyverse.fun/?src=bluefruit&amp;tier=starter#bundle-checkout" target="_blank" rel="noopener noreferrer">${t("⚡ $9 核心 5 件套 Starter (省 $86)", "⚡ $9 Top-5 Starter Pack (Save $86)")}</a><a class="button" href="/production.html?lang=${lang}#commercial">${t("制作咨询与商单报价", "Commercial Production Brief")}</a><a class="text-button" href="https://psyverse.fun/payment?src=bluefruit" target="_blank" rel="noopener noreferrer">${t("赞赏催更第 2 季（微信·支付宝·USDC）↗", "Sponsor Season 2 (USDC·PayPal·QR) ↗")}</a></div></div></section>
      <section class="platform-section" id="stories"><h2><a href="${library}">${libraryName}</a></h2>
      ${templates.map(s => `<a class="continue-row" href="${href(templatePath(s))}">${esc(s.t)} · ${esc(s.h)}</a>`).join("")}</section>
      <footer class="platform-footer"><span>${t("蓝果短剧 · 观看、创作，让故事继续。", "BlueFruit · Watch, create, keep the story going.")}</span><div><a href="/production.html?lang=${lang}#commercial">${t("制作咨询", "Production enquiries")}</a><a href="https://ai-for-money.psyverse.fun/?src=bluefruit" target="_blank" rel="noopener noreferrer">AI for Money</a><a href="https://sovereign-ai.psyverse.fun/?src=bluefruit" target="_blank" rel="noopener noreferrer">Sovereign AI Kits</a><a href="https://psyverse.fun/pay?src=bluefruit&amp;sku=bluefruit#arsenal" target="_blank" rel="noopener noreferrer">${t("《现实主权》& 工程包", "Pro Kits & Vending")}</a><a href="https://psyverse.fun/payment?src=bluefruit" target="_blank" rel="noopener noreferrer">${t("官方收款", "Settlement")}</a></div></footer>`, "platform-home.js");

    for (const e of episodes) {
      const info = episodeInfo(lang, e);
      guide.push(`- [${e.title}](${site + href(info.path)}): ${info.description}`);
      reader.push(`### [${e.title}](${site + href(info.path)})`, "",
        `${e.duration}${t(" 秒 · 中文旁白", "s · Chinese audio")} · ${e.resolution}`, "",
        e.synopsis, "", t("文稿", "Transcript"), "", e.transcript, "");
      const episodeUnlockPanel = e.n === 6
        ? `\n        <section class="kit-panel episode-unlock-panel"><div><small>${t("第 6 集大结局 · 扫码秒发 12 节点工程包", "Season 1 Finale · Instant 12-Node Kit")}</small><h2>${t("解锁 BlueFruit 12 节点模板包 + 催更五大题材第 2 季", "Unlock the 12-Node Kit & Sponsor Season 2")}</h2><p>${t("单集成本仅真人剧 8%：立即扫码或链上支付 ¥29 / $9.99，秒发《万劫不灭道》《深空长城》《禁忌法典》《天穹发条龙》《线粒体》全套调度与质检脚本 ZIP。", "8% cost of live-action shoots: scan QR or pay USDC ($9.99 / ¥29) to instantly unlock the full orchestration, FFmpeg & forensics kit ZIP across all 5 genres.")}</p></div><div class="kit-actions"><a class="button primary" href="https://psyverse.fun/pay?src=bluefruit&amp;sku=bluefruit&amp;pay=qr#arsenal" target="_blank" rel="noopener noreferrer">${t("微信 / 支付宝扫码 · ¥29 →", "Scan WeChat / Alipay · ¥29 →")}</a><a class="button" href="https://psyverse.fun/pay?src=bluefruit&amp;sku=bluefruit&amp;pay=usdc#arsenal" target="_blank" rel="noopener noreferrer">${t("USDC 链上秒结 · $9.99 →", "Pay with USDC · $9.99 →")}</a><a class="text-button" href="https://psyverse.fun/payment?src=bluefruit" target="_blank" rel="noopener noreferrer">${t("官方纯收款（PayPal · ETH · 赞赏）↗", "Direct Settlement (PayPal · ETH) ↗")}</a></div></section>`
        : "";
      page(info, `<article class="watch-main"><div class="watch-layout"><section>
        <div class="watch-stage"><video controls playsinline preload="metadata" poster="${info.image}" src="/${esc(e.src)}" aria-label="${esc(e.title)}"></video></div>
        <h1>${esc(info.schema.name)}</h1><p>${e.duration}${t(" 秒 · 免费中文动态漫", "s · Motion comic · Chinese audio")}</p>
        <p class="episode-synopsis">${esc(e.synopsis)}</p>
        <h2>${t("本集文稿", "Episode transcript")}</h2><div class="watch-notes"><p>${esc(e.transcript)}</p></div>${episodeUnlockPanel}</section>
        <aside><h2>${t("选集","Episodes")}</h2>${episodeLinks}
        <p class="small muted"><a class="text-button" href="https://psyverse.fun/payment?src=bluefruit" target="_blank" rel="noopener noreferrer">${t("赞赏 / 商务直结（微信·支付宝·Web3）", "Support / Direct Settlement")}</a> · <a class="text-button" href="https://psyverse.fun/pay?src=bluefruit&amp;sku=bluefruit#arsenal" target="_blank" rel="noopener noreferrer">${t("获取 BlueFruit 工程包 · ¥29 / $9.99", "Pro Kit ($9.99) · Digital Vending")}</a></p>
        ${e.n === 6 ? `<p class="small muted">${t("已到第 6 集大结局：支持扫码赞赏催更科幻《深空长城》、魔幻《禁忌法典》、奇幻《天穹发条龙》与科普系列。", "Season finale reached: scan to support upcoming Sci-Fi, Dark Magic, High Fantasy & Science episodes.")}</p>` : ""}</aside></div></article>`, "platform-watch.js");
    }
    const intro = t("十二个原创故事设定，涵盖玄幻、科幻、怪谈与无限流。《镇魂碑》《记忆出租屋》《晚自习十条》附可编辑的三镜头分镜。这里的故事尚未成片。",
      "Explore 12 original story concepts, from fantasy to science fiction. Three include editable shot lists. These concepts are not finished films.");
    guide.push("", `- [${libraryName}](${site + library}): ${intro}`);
    reader.push(`## [${libraryName}](${site + library})`, "", intro, "");
    for (const story of stories) {
      const source = story.shots ? href(templatePath(story)) : library + "#" + story.id;
      reader.push(`### [${story.t}](${site + source})`, "", story.syn, "");
      for (const shot of story.shots || []) {
        reader.push(`- ${shot.title} (${shot.duration}${t(" 秒", "s")}) · ${shot.description} · ${shot.narration}`);
      }
      if (story.shots) reader.push("");
    }
    page({ path: "/stories.html", title: libraryName + " | " + brand(lang), description: intro,
      schema: { "@type": "CollectionPage", name: libraryName, url: site + library, description: intro, inLanguage: locale, isPartOf: website,
        mainEntity: { "@type": "ItemList", itemListElement: items(stories.map(s => [s.t, s.shots ? href(templatePath(s)) : library + "#" + s.id])) } } },
      `<section class="reading"><h1>${libraryName}</h1><p>${intro}</p>${watchFirst}
      ${stories.map(s => `<article id="${s.id}"><h2>${esc(s.t)}</h2><p>${esc(s.syn)}</p>
        <a class="text-button" href="${s.shots ? href(templatePath(s)) : create(s)}">${s.shots ? t("查看分镜", "View storyboard") : t("从这个设定开始创作", "Use this concept")} →</a></article>`).join("")}</section>`);
    for (const s of templates) {
      const title = s.t + t(" · 竖屏短剧分镜模板", " · Vertical storyboard");
      const description = s.h + t(" 查看三个镜头的画面描述、字幕和时长，直接改写为自己的 10 秒竖屏短片。", " Edit the visuals, captions and timing of a ten-second, three-shot vertical storyboard.");
      const url = site + href(templatePath(s));
      guide.push(`- [${title}](${url}): ${description}`);
      page({ path: templatePath(s), title: title + " | " + brand(lang), description,
        image: `/assets/story-${s.g}.jpg`, schema: { "@type": "CreativeWork", name: title,
          description, url, inLanguage: locale, isAccessibleForFree: true,
          isPartOf: { "@type": "CollectionPage", name: libraryName, url: site + library },
          text: s.shots.map(x => x.description + " " + x.narration).join("\n") } },
        `<article class="reading"><a class="watch-back" href="${library}">← ${libraryName}</a>
        <h1>${esc(title)}</h1><p>${esc(s.syn)}</p>
        <a class="button primary" href="${create(s)}">${t("编辑这套分镜","Edit storyboard")}</a>
        ${s.shots.map((x,i) => `<section><small>0${i+1}　/　${x.duration}${t(" 秒","s")}</small>
        <h2>${esc(x.title)}</h2><p>${esc(x.description)}</p><blockquote>${esc(x.narration)}</blockquote></section>`).join("")}
        <p>${t("竖屏 9:16，共 10 秒。模板包含文字分镜，制作成片时需自行添加画面。","Vertical 9:16, 10 seconds. Add your own visuals to turn this shot list into a film.")}</p>${watchFirst}</article>`);
    }
    guide.push("");
  }
  guide.push(
    "## Support & Pro Kits",
    "",
    "- [Direct Settlement (WeChat · Alipay · Web3 · PayPal)](https://psyverse.fun/payment?src=bluefruit): Official settlement & creator support channel.",
    "- [BlueFruit Pro Kits & Digital Vending](https://psyverse.fun/pay?src=bluefruit&sku=bluefruit#arsenal): Support full-season updates and download 1080x1920 AI short drama templates.",
    ""
  );
  write("llms.txt", guide.join("\n"));
  write("llms-full.txt", reader.join("\n"));
  write("sitemap.txt", pages.map(({ url }) => site + url).join("\n") + "\n");
  // Keep the crawler entry point independent of video extension parsing.
  const episodeUrls = pages.filter(({ info }) => info.schema["@type"] === "VideoObject");
  write("episodes.xml", `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${episodeUrls.map(({ url, info }) => `  <url><loc>${site + url}</loc><lastmod>${info.schema.uploadDate.slice(0,10)}</lastmod></url>`).join("\n")}
</urlset>\n`);
  const entries = pages.map(({ url, info }) => {
    const v = info.schema;
    const video = v["@type"] === "VideoObject" ? `
    <video:video><video:thumbnail_loc>${v.thumbnailUrl}</video:thumbnail_loc>
    <video:title>${esc(v.name)}</video:title><video:description>${esc(v.description)}</video:description>
    <video:content_loc>${v.contentUrl}</video:content_loc><video:duration>${Number(v.duration.slice(2,-1))}</video:duration>
    <video:publication_date>${v.uploadDate}</video:publication_date></video:video>` : "";
    return `  <url><loc>${site + url}</loc>${video}</url>`;
  });
  write("sitemap.xml", `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">
${entries.join("\n")}
</urlset>\n`);
}
// Keep the tracked entry files useful to readers of the source tree.
if (require.main === module) {
  buildDiscovery("public");
  for (const file of ["index.html", "sitemap.xml"])
    fs.copyFileSync(path.join("public", file), file);
}
module.exports = buildDiscovery;
