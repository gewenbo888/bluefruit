// Shared by the static build and the player when it advances in place.
export const site = "https://bluefruit.psyverse.fun";
export const escapeText = value => String(value).replaceAll("&", "&amp;")
  .replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
export const route = (lang, path = "/") =>
  lang === "en" ? (path === "/" ? "/en.html" : "/en" + path) : path;
export const episodePath = n => `/episodes/${n}.html`;
export const series = lang => lang === "en" ? "The Undying Path" : "万劫不灭道";
export const brand = lang => lang === "en" ? "BlueFruit" : "蓝果短剧";
export const art = "/assets/abyss.jpg";

export function seasonOverview(lang, episodes) {
  const seconds = episodes.reduce((total, e) => total + e.duration, 0);
  const minutes = Math.floor(seconds / 60);
  const en = lang === "en";
  const facts = en
    ? `Season 1 runs ${minutes} min ${seconds % 60} sec across ${episodes.length} free vertical motion comics. Each has Chinese narration and a transcript in Chinese and English.`
    : `第一季共 ${episodes.length} 集，全长 ${minutes} 分 ${seconds % 60} 秒。每集都是可免费观看的竖屏动态漫，配中文旁白和中英文文稿。`;
  return `<p class="season-overview">${facts} <a href="/llms-full.txt">${en ? "Read all transcripts and storyboards" : "阅读全季文稿与故事分镜"} →</a></p>`;
}

export function episodeInfo(lang, item) {
  const en = lang === "en";
  const path = episodePath(item.n);
  const name = `${series(lang)} · ${item.title}`;
  const image = `/assets/season-1-${item.n}.jpg`;
  const intro = item.synopsis || item.transcript.split("\n")[0];
  const description = en
    ? `${intro} ${item.duration}s · Chinese audio, English transcript.`
    : `${intro}《万劫不灭道》第${item.n}集，${item.duration}秒免费动态漫，含中文旁白和文稿。`;
  const url = site + route(lang, path);
  return {
    path, title: name + " | " + brand(lang), image, description,
    schema: {
      "@type": "VideoObject", "@id": url + "#video", name, description, url,
      thumbnailUrl: site + image, contentUrl: site + "/" + item.src,
      uploadDate: "2026-12-29T07:45:00+08:00", duration: `PT${item.duration}S`,
      inLanguage: "zh-CN", isAccessibleForFree: true, transcript: item.transcript,
      encodingFormat: "video/mp4",
      mainEntityOfPage: { "@type": "WebPage", url, name, inLanguage: en ? "en" : "zh-CN" },
      isPartOf: { "@type": "CreativeWorkSeries", "@id": site + "/#season-1", name: series(lang), url: site + route(lang) },
    },
  };
}

export function metadata(lang, { path, title, description, image = art, schema }) {
  const en = lang === "en";
  const url = site + route(lang, path);
  const esc = escapeText;
  const graph = JSON.stringify({ "@context": "https://schema.org", ...schema })
    .replaceAll("<", "\\u003c");
  return `<title>${esc(title)}</title>
<meta name="description" content="${esc(description)}">
<link rel="canonical" href="${url}">
<link rel="alternate" hreflang="zh-CN" href="${site + path}">
<link rel="alternate" hreflang="en" href="${site + route("en", path)}">
<link rel="alternate" hreflang="x-default" href="${site + path}">
<meta property="og:type" content="${schema["@type"] === "VideoObject" ? "video.episode" : "website"}">
<meta property="og:site_name" content="${brand(lang)}">
<meta property="og:locale" content="${en ? "en_US" : "zh_CN"}">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(description)}">
<meta property="og:url" content="${url}">
<meta property="og:image" content="${site + image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${esc(title)}">
<meta name="twitter:description" content="${esc(description)}">
<meta name="twitter:image" content="${site + image}">
<script type="application/ld+json">${graph}</script>`;
}

export function updateEpisode(lang, item) {
  const info = episodeInfo(lang, item);
  const url = new URL(location.href);
  url.pathname = route(lang, info.path);
  url.searchParams.delete("episode");
  url.searchParams.delete("play");
  if (url.hash === "#play") url.hash = "";
  url.searchParams.delete("lang");
  history.replaceState(null, "", url);
  const template = document.createElement("template");
  template.innerHTML = metadata(lang, info);
  document.head.querySelectorAll('title,meta[name="description"],meta[property^="og:"],meta[name^="twitter:"],link[rel="canonical"],link[hreflang],script[type="application/ld+json"]').forEach(el => el.remove());
  document.head.append(template.content);
}
