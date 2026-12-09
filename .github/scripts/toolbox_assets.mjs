// Turns Roblox Creator Store models (and Roblox avatars/outfits) into optimized GLB files for the AstraBlox site.
// Uses Roblox's public 3D thumbnail service (the same 3D preview the Toolbox shows), one item at a time, with backoff.
// Input: ITEMS="slug=assetId slug=user:ID slug=outfit:ID". Output: out/<slug>.glb and out/credits.json.
import fs from "node:fs/promises";
import path from "node:path";
import obj2gltf from "obj2gltf";
const items = String(process.env.ITEMS || "").trim().split(/\s+/).filter(Boolean).map((s) => { const m = /^([a-z0-9-]{2,40})=((?:user:|outfit:)?\d{1,20})$/.exec(s); if (!m) throw new Error("bad item " + s); return { slug: m[1], ref: m[2] }; });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const cdn = (h) => `https://astrablox.one/api/v1/toolbox/cdn/${h}`;
const okHash = (h) => /^(?:\d{1,4}DAY-)?[a-f0-9]{32}$/.test(String(h || ""));
async function get(url, kind = "json") {
  for (let t = 0; t < 8; t++) {
    const r = await fetch(url, { headers: { accept: kind === "json" ? "application/json" : "*/*", "user-agent": "AstraBlox-Assets/1.0 (+https://astrablox.one)" } });
    if (r.status === 429 || r.status >= 500) { await sleep(5000 * (t + 1)); continue; }
    if (!r.ok) throw new Error(`HTTP ${r.status} ${url.split("?")[0]}`);
    return kind === "json" ? r.json() : Buffer.from(await r.arrayBuffer());
  }
  throw new Error("gave up " + url.split("?")[0]);
}
const credits = [];
await fs.mkdir("out", { recursive: true });
for (const it of items) {
  const [kind, id] = it.ref.includes(":") ? it.ref.split(":") : ["asset", it.ref];
  const meta3d = kind === "user" ? `https://thumbnails.roblox.com/v1/users/avatar-3d?userId=${id}` : kind === "outfit" ? `https://thumbnails.roblox.com/v1/users/outfit-3d?outfitId=${id}` : `https://thumbnails.roblox.com/v1/assets-thumbnail-3d?assetId=${id}`;
  // Creator Store models: through AstraBlox's own Toolbox route (it holds the Roblox key server-side; the key never
  // leaves the server). Avatars/outfits: Roblox's public 3D thumbnail endpoint.
  let meta = null;
  if (kind === "asset") {
    let m = null;
    for (let k = 0; k < 10; k++) { try { m = await get(`https://astrablox.one/api/v1/toolbox/model3d?assetId=${id}`); } catch (e) { m = { status: "error", e: String(e.message) }; await sleep(15000); continue; } if (m && m.status === "ready") break; await sleep(5000); }
    if (!m || m.status !== "ready") { console.log(`skip ${it.slug}: 3D not available (${m && (m.status + " " + (m.e || m.state || ""))})`); continue; }
    const h = (u) => String(u || "").split("/").pop();
    meta = { obj: h(m.obj), mtl: h(m.mtl), textures: (m.textures || []).map(h), aabb: m.aabb };
  } else {
    let t = null;
    try { for (let k = 0; k < 10; k++) { t = await get(meta3d); if (t && t.state === "Completed" && t.imageUrl) break; await sleep(4000); } } catch (e) { console.log(`skip ${it.slug}: ${e.message}`); continue; }
    if (!t || t.state !== "Completed") { console.log(`skip ${it.slug}: 3D not available (${t && t.state})`); continue; }
    meta = await get(t.imageUrl);
  }
  if (!okHash(meta.obj) || !okHash(meta.mtl)) { console.log(`skip ${it.slug}: no mesh`); continue; }
  const dir = path.join("work", it.slug); await fs.mkdir(dir, { recursive: true });
  let mtl = (await get(cdn(meta.mtl), "bin")).toString("utf8");
  for (const h of (meta.textures || []).filter(okHash)) { await fs.writeFile(path.join(dir, h + ".png"), await get(cdn(h), "bin")); mtl = mtl.split(h).join(h + ".png"); await sleep(300); }
  await fs.writeFile(path.join(dir, "model.mtl"), mtl);
  let obj = (await get(cdn(meta.obj), "bin")).toString("utf8").replace(/^mtllib .*$/m, "mtllib model.mtl");
  await fs.writeFile(path.join(dir, "model.obj"), obj);
  const glb = await obj2gltf(path.join(dir, "model.obj"), { binary: true, secure: true });
  await fs.writeFile(path.join("work", it.slug + ".raw.glb"), glb);
  let name = "", creator = "";
  if (kind === "asset") { try { const d = await get(`https://economy.roblox.com/v2/assets/${id}/details`); name = String(d.Name || ""); creator = String((d.Creator && d.Creator.Name) || ""); } catch {} }
  credits.push({ slug: it.slug, kind, id, name, creator, aabb: meta.aabb || null });
  console.log(`made ${it.slug}: obj ${(obj.length / 1e6).toFixed(2)} MB, ${(meta.textures || []).length} textures`);
  await sleep(2500);
}
await fs.writeFile("out/credits.json", JSON.stringify(credits, null, 1));
