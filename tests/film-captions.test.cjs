const test = require("node:test");
const assert = require("node:assert/strict");

test("a restored render keeps its own subtitles when the storyboard changes", async () => {
  const {createProject, srt, validateProject, uid} = await import("../workspace-core.js");
  const p=createProject("blue","BlueFruit");
  p.shots=[{narration:"第一版",duration:2}];
  const captions=srt(p);
  p.outputs=[{name:"v1.mp4",assetId:uid(),captions}];
  p.shots[0].narration="第二版";
  const restored=validateProject(p,"blue");
  assert.equal(restored.outputs[0].captions,captions);
  assert.notEqual(restored.outputs[0].captions,srt(restored));
});
