const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const build = require("../scripts/discovery.cjs");
const { site } = require("../discovery.mjs");

const root = fs.mkdtempSync(path.join(os.tmpdir(), "bluefruit-seo-"));
test.after(() => fs.rmSync(root, { recursive: true, force: true }));
build(root);
const read = file => fs.readFileSync(path.join(root, file === "/" ? "index.html" : file), "utf8");
const sitemap = read("sitemap.xml");
const urls = [...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map(match => match[1]);

test("sitemap contains only public canonical pages, with bilingual alternates", () => {
  assert.equal(new Set(urls).size, 22);
  assert.equal(read("sitemap.txt"), urls.join("\n") + "\n");
  const titles = new Set();
  for (const url of urls) {
    assert.ok(url.startsWith(site + "/"));
    const html = read(new URL(url).pathname);
    assert.ok(html.includes(`rel="canonical" href="${url}"`));
    assert.doesNotMatch(html, /noindex|正在加载/);
    assert.equal(html.match(/<h1>/g)?.length, 1);
    const title = html.match(/<title>(.*?)<\/title>/)[1];
    assert.ok(!titles.has(title));
    titles.add(title);
    for (const lang of ["zh-CN", "en", "x-default"]) {
      const target = html.match(new RegExp(`hreflang="${lang}" href="([^"]+)"`))[1];
      assert.ok(urls.includes(target));
      assert.ok(read(new URL(target).pathname).includes(`rel="alternate" hreflang="${url.includes("/en") ? "en" : "zh-CN"}" href="${url}"`));
    }
    assert.ok(read("llms.txt").includes(`(${url})`));
    JSON.parse(html.match(/<script type="application\/ld\+json">(.*?)<\/script>/)[1]);
  }
});

test("every public video has a readable transcript, playable source and matching structured data", () => {
  assert.equal(sitemap.match(/<video:video>/g).length, 12);
  for (const prefix of ["", "/en"]) {
    const catalog = require(prefix ? "../catalog-en.json" : "../catalog.json");
    for (const ep of catalog.episodes) {
      const html = read(`${prefix}/episodes/${ep.n}.html`);
      const v = JSON.parse(html.match(/<script type="application\/ld\+json">(.*?)<\/script>/)[1]);
      assert.equal(v["@type"], "VideoObject");
      assert.equal(v.contentUrl, site + "/" + ep.src);
      assert.equal(v.transcript, ep.transcript);
      assert.equal(v.duration, `PT${ep.duration}S`);
      assert.ok(html.includes(`src="/${ep.src}"`));
      assert.ok(html.includes(`<p>${ep.transcript}</p>`));
      assert.ok(fs.existsSync(path.join(__dirname, "..", new URL(v.thumbnailUrl).pathname)));
    }
    for (const story of catalog.stories.filter(s => s.shots)) {
      const html = read(`${prefix}/stories/${story.id}.html`);
      assert.ok(html.includes(`story=${story.id}`));
      for (const shot of story.shots) assert.ok(html.includes(shot.narration));
    }
  }
});

test("tracked public entry files match the build", () => {
  for (const file of ["index.html", "sitemap.xml"])
    assert.equal(read(file), fs.readFileSync(path.join(__dirname, "..", file), "utf8"));
});

test("readers and crawlers see the same episodes, plots, transcripts and story concepts", () => {
  const fullText = read("llms-full.txt");
  for (const url of urls) assert.ok(fullText.includes(`(${url})`), url);
  for (const prefix of ["", "/en"]) {
    const catalog = require(prefix ? "../catalog-en.json" : "../catalog.json");
    const home = read(prefix ? "/en.html" : "/");
    assert.match(home, /id="screenings"/);
    assert.match(home, /href="\/llms-full\.txt"/);
    assert.ok(home.includes(`href="/production.html?lang=${prefix ? "en" : "zh"}#commercial"`));
    const graph = JSON.parse(home.match(/<script type="application\/ld\+json">(.*?)<\/script>/)[1])["@graph"];
    const season = graph.find(entity => entity["@type"] === "CreativeWorkSeries");
    assert.equal(season.hasPart.length, catalog.episodes.length);
    const descriptions = new Set();
    for (const ep of catalog.episodes) {
      const html = read(`${prefix}/episodes/${ep.n}.html`);
      const v = JSON.parse(html.match(/<script type="application\/ld\+json">(.*?)<\/script>/)[1]);
      assert.equal(v["@id"], season.hasPart[ep.n - 1]["@id"]);
      assert.equal(v.isPartOf["@id"], season["@id"]);
      assert.equal(v.inLanguage, "zh-CN");
      assert.equal(v.mainEntityOfPage.inLanguage, prefix ? "en" : "zh-CN");
      assert.ok(v.description.startsWith(ep.synopsis));
      assert.ok(html.includes(`<p class="episode-synopsis">${ep.synopsis}</p>`));
      assert.ok(html.includes(`<meta name="twitter:image" content="${v.thumbnailUrl}">`));
      assert.ok(read("llms.txt").includes(ep.synopsis));
      assert.ok(fullText.includes(ep.transcript));
      assert.ok(fullText.includes(ep.synopsis));
      assert.ok(sitemap.includes(`<video:description>${v.description}</video:description>`));
      descriptions.add(v.description);
    }
    assert.equal(descriptions.size, catalog.episodes.length);
    for (const story of catalog.stories) {
      assert.ok(fullText.includes(story.syn));
      for (const shot of story.shots || []) assert.ok(fullText.includes(shot.narration));
    }
  }
});

test("episode sitemap and story links lead to canonical bilingual watch pages", () => {
  const episodes = read("episodes.xml");
  const paths = [...episodes.matchAll(/<loc>(.*?)<\/loc>/g)].map(m => m[1]);
  assert.deepEqual(paths, urls.filter(url => url.includes("/episodes/")));
  assert.equal(new Set(paths).size, 12);
  assert.ok(fs.readFileSync(path.join(__dirname, "..", "robots.txt"), "utf8")
    .includes("Sitemap: " + site + "/episodes.xml"));
  for (const url of urls.filter(url => url.includes("/stories"))) {
    const pathname = new URL(url).pathname;
    const prefix = pathname.startsWith("/en/") ? "/en" : "";
    assert.ok(read(pathname).includes('href="' + prefix + '/episodes/1.html"'));
  }
  for (const url of paths) {
    const html = read(new URL(url).pathname);
    assert.ok(html.includes('rel="canonical" href="' + url + '"'));
    assert.ok(html.includes('<video controls playsinline preload="metadata"'));
  }
});
