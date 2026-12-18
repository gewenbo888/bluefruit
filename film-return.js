import { Store } from "./workspace-core.js";

const money = location.hostname === "127.0.0.1"
  ? "http://127.0.0.1:4192" : "https://ai-for-money.psyverse.fun";
const store = new Store("blue");
let request, running = false, again = false;
const post = (type, data = {}) => parent.postMessage({
  type, session:request.session, source:request.source, ...data
}, money);

// Read one version at a time. A receipt is sent only after durable storage.
async function next() {
  if (running) { again = true; return; }
  running = true;
  try {
    const {source,key,known} = request;
    await store.ready;
    if (!store.healthy) throw Error("storage");
    store.memory.projects.clear();
    const candidates = [];
    for (const p of await store.all("projects")) {
      if (p.kind!=="blue" || p.sourceProjectId!==source || p.archived ||
          localStorage.getItem("blue:pair:"+p.id)!==key) continue;
      for (const o of p.outputs) {
        if (o.returnPair && !o.archived && o.assetId && o.captions && !known.includes(o.id))
          candidates.push(o);
      }
    }
    const o = candidates.sort((a,b)=>a.created.localeCompare(b.created))[0];
    if (!o) return;
    store.memory.assets.clear();
    const a = await store.get("assets",o.assetId);
    if (!a?.blob) throw Error("missing");
    post("FILM_PAIR",{output:{id:o.id,name:o.name,blob:a.blob,srt:o.captions}});
  } catch { post("FILM_UNAVAILABLE"); }
  finally {
    running = false;
    if (again) { again=false; next(); }
  }
}

window.addEventListener("message", e=>{
  if (parent===window || e.source!==parent || e.origin!==money) return;
  const m=e.data;
  if (!m?.session || !m.source) return;
  if (request && (m.session!==request.session || m.source!==request.source)) return;
  if (m.type==="FILM_RECEIPT" && request && m.id) {
    localStorage.setItem("blue:receipt:"+m.source,m.id);
    return;
  }
  if (m.type!=="FILM_PULL" || typeof m.key!=="string" || m.key.length!==36 ||
      !Array.isArray(m.known) || (request && request.key!==m.key)) return;
  request=m;
  next();
});
window.addEventListener("storage", e=>{
  if (request && e.key==="blue:render:"+request.source) post("FILM_CHANGED");
});
