const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const zh = require("../catalog.json");
const en = require("../catalog-en.json");

test("both languages serve the same six free captioned episodes", () => {
  assert.equal(zh.episodes.length, 6);
  assert.equal(en.episodes.length, 6);
  for (const [i, episode] of zh.episodes.entries()) {
    const src = `assets/season-1-${i + 1}.mp4`;
    assert.equal(episode.src, src);
    assert.equal(en.episodes[i].src, src);
    assert.ok(fs.statSync(path.join(__dirname, "..", src)).size > 0);
    assert.equal(episode.transcript.split("\n\n").length, 4);
    assert.doesNotMatch(episode.transcript, /一元|扫码|解锁|即将上线|重磅上线/);
  }
});

test("the featured concepts have editable ten-second storyboards in both languages", () => {
  for (const catalog of [zh, en]) {
    for (const id of ["story-1", "story-5", "story-8"]) {
      const { shots } = catalog.stories.find(s => s.id === id);
      assert.deepEqual(shots.map(s => s.duration), [3, 3, 4]);
      for (const s of shots)
        assert.ok(s.title.trim() && s.description.trim() && s.narration.trim());
    }
  }
});
