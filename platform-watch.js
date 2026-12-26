import { updateEpisode, route, episodePath } from "./discovery.mjs";
import {
  esc,
  tr,
  lang,
  link,
  icon,
  header,
  readLibrary,
  writeLibrary,
} from "./platform-common.js";
const publicEpisode = location.pathname.match(/\/episodes\/(\d+)\.html$/)?.[1];
const filmDemo = !publicEpisode && new URLSearchParams(location.search).get("film") === "demo";
let catalog,
  episode = Math.max(
    1,
    Math.min(
      6,
      Math.trunc(Number(publicEpisode || new URLSearchParams(location.search).get("episode"))) || 1,
    ),
  ),
  player,
  lastSave = 0,
  autoNext = true;
function persist() {
  if (!player || !Number.isFinite(player.currentTime) || player.currentTime <= 0 || !player.played.length) return;
  writeLibrary({
    [filmDemo ? "demoLast" : "last"]: {
      episode,
      time: player.currentTime,
      at: Date.now(),
      completed: player.ended,
    },
  });
}
async function load() {
  persist();
  try {
    const r = await fetch(lang === "en" ? "/catalog-en.json" : "/catalog.json");
    if (!r.ok) throw Error();
    catalog = await r.json();
    if (filmDemo) episode = 1;
    if (filmDemo)
      catalog = {
        episodes: [
          {
            n: 1,
            title: tr(
              "6 秒创作示例 · 星际启程",
              "Six-second creation example · Beyond the horizon",
            ),
            src: "assets/creator-demo.mp4",
            duration: 6,
            resolution: "1280 × 720",
            transcript: tr(
              "让想象进入画面。\n把故事，做成看得见的世界。\n蓝果短剧 · 开始创作",
              "Bring imagination into the frame.\nTurn a story into a world we can see.\nBlueFruit · Start creating",
            ),
          },
        ],
      };
    render(new URLSearchParams(location.search).get("play") === "1");
  } catch {
    if (document.querySelector(".watch-stage video")) return;
    document.querySelector("#page").innerHTML =
      header() +
      `<main id="main" class="platform-section"><h1>${tr("播放器资料无法加载", "Could not load player details")}</h1><a class="button" href="${link("/production.html#cinema")}">${tr("打开原有播放器", "Open original player")}</a></main>`;
  }
}
function render(play = false) {
  const item = catalog.episodes.find((e) => e.n === episode);
  if (publicEpisode) updateEpisode(lang, item);
  else document.title =
    (filmDemo
      ? tr("星际启程", "Beyond the horizon")
      : tr("万劫不灭道", "The Undying Path")) +
    " · " +
    item.title;
  document.querySelector("#page").innerHTML =
    header() +
    `<main id="main" class="watch-main"><a class="watch-back" href="${link("/")}">${icon("back")}${tr("返回看短剧", "Back to watch")}</a><div class="watch-layout"><section><div class="watch-stage"><video id="watch-player" controls playsinline preload="metadata" poster="/assets/${filmDemo ? "hero-concept.jpg" : "season-1-" + episode + ".jpg"}" src="/${esc(item.src)}" aria-label="${esc(item.title)}"></video></div><div class="watch-meta"><div><h1>${filmDemo ? tr("星际启程", "Beyond the horizon") : tr("万劫不灭道", "The Undying Path")}</h1><p>${esc(item.title)}</p><p id="video-detail">${esc(item.resolution)} · ${item.duration}${tr(" 秒", " seconds")} · ${tr(filmDemo ? "创作示例" : "工程样片", filmDemo ? "Creation example" : "Engineering sample")}</p></div><button class="button" id="follow" aria-pressed="${!!readLibrary()[filmDemo ? "demoSaved" : "following"]}">${icon(readLibrary()[filmDemo ? "demoSaved" : "following"] ? "check" : "bookmark")}${tr(readLibrary()[filmDemo ? "demoSaved" : "following"] ? "已收藏" : filmDemo ? "收藏示例" : "加入追剧", readLibrary()[filmDemo ? "demoSaved" : "following"] ? "Saved" : filmDemo ? "Save example" : "Follow")}</button></div>${!filmDemo && item.synopsis ? `<p class="episode-synopsis">${esc(item.synopsis)}</p>` : ""}<p id="playback-status" class="small muted" role="status"></p><details class="watch-notes"><summary>${tr("文稿与样片说明", "Transcript and sample notes")}</summary><p>${filmDemo ? tr("这是一条由三张概念画面、字幕和原创氛围音轨制作的创作示例，不是完整短剧。你可以在创作台替换画面和文字，制作自己的版本。", "A creation example made from three concept images, captions and an original ambient soundtrack. It is not a complete drama. Replace the visuals and captions in the studio to make your own version.") : tr("这些工程样片展示分镜、文字和旁白流程。六集均可免费预览。音轨为中文，英文界面提供英文文稿。", "These engineering samples demonstrate storyboards, text and narration. All six samples are free. Audio is Chinese; English transcripts are available.")}</p><p>${esc(item.transcript)}</p></details></section><aside class="watch-side"><h2>${tr(filmDemo ? "做一个自己的版本" : "选集", filmDemo ? "Make your own version" : "Episodes")}</h2><p>${tr(filmDemo ? "6 秒创作示例 · 画面、字幕与音轨" : "共六集 · 点击即可观看", filmDemo ? "Six-second example · Visuals, captions & narration" : "Six episodes · Select to watch")}</p><div class="episode-list">${catalog.episodes.map((e) => `<a href="${filmDemo ? link("/watch.html?film=demo") : route(lang, episodePath(e.n))}" data-episode="${e.n}" aria-current="${episode === e.n}"><span>${String(e.n).padStart(2, "0")}</span>${esc(e.title.replace(lang === "en" ? /^Episode\s*\d+\s*·\s*/ : /^第\s*\d+\s*集\s*·\s*/, ""))}</a>`).join("")}</div><div class="playback-options" ${filmDemo ? "hidden" : ""}><label><input id="auto-next" type="checkbox" ${autoNext ? "checked" : ""}>${tr("自动播放下一集", "Play next automatically")}</label>${!filmDemo && episode < 6 ? `<button class="text-button" id="next">${tr("下一集", "Next")}${icon("arrow")}</button>` : ""}</div><p class="small muted" style="margin-top:25px">${tr("观看进度自动保存在当前浏览器。", "Your progress is saved in this browser.")}</p><a class="button" style="margin-top:18px" href="${link(filmDemo ? "/create.html?demo=1" : "/create.html")}">${tr(filmDemo ? "使用这个示例" : "我也想创作", filmDemo ? "Use this example" : "Create your own story")}${icon("arrow")}</a><a class="text-button" style="margin-top:12px;display:inline-flex" href="https://psyverse.fun/payment?src=bluefruit" target="_blank" rel="noopener noreferrer">${tr("赞赏 / 商务直结（微信·支付宝·Web3）", "Support / Direct Settlement")}${icon("arrow")}</a><a class="text-button" style="margin-top:8px;display:inline-flex" href="https://psyverse.fun/pay?src=bluefruit&sku=bluefruit#arsenal" target="_blank" rel="noopener noreferrer">${tr("获取 BlueFruit 工程包 · ¥29 / $9.99", "Pro Kit ($9.99) · Digital Vending")}${icon("arrow")}</a>${!filmDemo && episode === 6 ? `<p class="small muted" style="margin-top:14px">${tr("已到第 6 集大结局：支持扫码赞赏催更科幻《深空长城》、魔幻《禁忌法典》、奇幻《天穹发条龙》与科普系列。", "Season finale reached: scan to support upcoming Sci-Fi, Dark Magic, High Fantasy & Science episodes.")}</p>` : ""}</aside></div></main>`;
  player = document.querySelector("#watch-player");
  const saved = readLibrary()[filmDemo ? "demoLast" : "last"];
  const video = player;
  video.addEventListener("loadedmetadata", () => {
    if (video !== player) return;
    if (
      saved?.episode === episode &&
      !saved.completed &&
      saved.time > 0 &&
      saved.time < player.duration
    )
      player.currentTime = saved.time;
    document.querySelector("#video-detail").textContent =
      `${player.videoWidth} × ${player.videoHeight} · ${Math.round(player.duration)}${tr(" 秒", " seconds")} · ${tr(filmDemo ? "创作示例" : "工程样片", filmDemo ? "Creation example" : "Engineering sample")}`;
  });
  if (play) {
    video.play().catch(() => {
      if (video !== player || video.error || !video.paused) return;
      const start = document.createElement("button");
      start.className = "button primary start-playback";
      start.textContent = tr("点击播放", "Tap to play");
      start.onclick = () => video.play().catch(() => video.focus());
      video.after(start);
      video.addEventListener("playing", () => start.remove(), { once: true });
    });
  }
  player.addEventListener("timeupdate", () => {
    if (video !== player) return;
    if (Date.now() - lastSave > 5000) {
      persist();
      lastSave = Date.now();
    }
  });
  player.addEventListener("pause", () => { if (video === player) persist(); });
  player.addEventListener("ended", () => {
    if (video !== player) return;
    persist();
    if (autoNext && !filmDemo && episode < 6) select(episode + 1, true);
    else if (!filmDemo && episode === 6)
      document.querySelector("#playback-status").innerHTML =
        `${tr("全季播放完毕 · ", "Season finished · ")}<a class="text-button" href="${publicEpisode ? route(lang, episodePath(1)) + "?play=1" : link("/watch.html?episode=1&play=1")}">${tr("从头重看", "Watch again")}</a> · <a class="text-button" href="https://psyverse.fun/payment?src=bluefruit" target="_blank" rel="noopener noreferrer">${tr("扫码赞赏催更下一季", "Support next season")}</a> · <a class="text-button" href="https://psyverse.fun/pay?src=bluefruit&sku=bluefruit#arsenal" target="_blank" rel="noopener noreferrer">${tr("自贩机获取工程包 (¥29/$9.99)", "Pro Kit ($9.99)")}</a>`;
    else
      document.querySelector("#playback-status").textContent = tr(
        "本集播放完毕。",
        "Episode finished.",
      );
  });
  player.addEventListener("error", () => {
    if (video !== player) return;
    document.querySelector("#playback-status").innerHTML =
      `${tr("视频未能加载，请重试。", "Video could not load. Try again.")} <button class="text-button" id="retry-video">${tr("重试", "Retry")}</button>`;
    document.querySelector("#retry-video").onclick = () => player.load();
  });
  document
    .querySelectorAll("[data-episode]")
    .forEach((link) => link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      select(Number(link.dataset.episode), true);
    }));
  document
    .querySelector("#next")
    ?.addEventListener("click", () => select(episode + 1, true));
  document.querySelector("#auto-next").onchange = (e) =>
    (autoNext = e.target.checked);
  document.querySelector("#follow").onclick = () => {
    writeLibrary({
      [filmDemo ? "demoSaved" : "following"]:
        !readLibrary()[filmDemo ? "demoSaved" : "following"],
    });
    const b = document.querySelector("#follow");
    b.setAttribute(
      "aria-pressed",
      !!readLibrary()[filmDemo ? "demoSaved" : "following"],
    );
    b.innerHTML =
      icon(
        readLibrary()[filmDemo ? "demoSaved" : "following"]
          ? "check"
          : "bookmark",
      ) +
      tr(
        readLibrary()[filmDemo ? "demoSaved" : "following"]
          ? "已收藏"
          : filmDemo
            ? "收藏示例"
            : "加入追剧",
        readLibrary()[filmDemo ? "demoSaved" : "following"]
          ? "Saved"
          : filmDemo
            ? "Save example"
            : "Follow",
      );
  };
}
function select(n, play = false) {
  persist();
  player.pause();
  episode = n;
  const u = new URL(location.href);
  if (!publicEpisode) u.searchParams.set("episode", n);
  history.replaceState(null, "", u);
  render(play);
}
window.addEventListener("pagehide", persist);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) persist();
});
window.addEventListener("platform-language", load);
load();
