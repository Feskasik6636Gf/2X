// Render the character PNG sequences for the given shot prefixes into public/seq/<track>/element-0000.png
// usage: node tools/render_chars.mjs k01 k07      (SEQ_SCALE multiplies each track's own scale; CONC = threads)
import { bundle } from "@remotion/bundler";
import { renderFrames, selectComposition, ensureBrowser } from "@remotion/renderer";
import { buildSync } from "esbuild";
import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const prefixes = process.argv.slice(2);
const tmp = path.join(root, ".tmp"); fs.mkdirSync(tmp, { recursive: true });
buildSync({ entryPoints: [path.join(root, "src/film/tracks_k.ts")], bundle: true, platform: "node", format: "cjs", outfile: path.join(tmp, "tracks_k.cjs"), logLevel: "error" });
const { K_TRACKS } = createRequire(import.meta.url)(path.join(tmp, "tracks_k.cjs"));
const want = Object.keys(K_TRACKS).filter((n) => !prefixes.length || prefixes.some((p) => n.startsWith(p)));
console.log("tracks:", want.join(" "));
if (!want.length) process.exit(0);
await ensureBrowser();
const serveUrl = await bundle({ entryPoint: path.join(root, "src/index.ts") });
const mul = Number(process.env.SEQ_SCALE || 1.0), conc = Number(process.env.CONC || 4);
for (const tr of want) {
  const sc = Math.round((K_TRACKS[tr].scale ?? 1.2) * mul * 100) / 100;
  const inputProps = { track: tr, scale: sc };
  const comp = await selectComposition({ serveUrl, id: "CharSeq", inputProps });
  const out = path.join(root, "public/seq", tr); fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
  await renderFrames({ composition: comp, serveUrl, inputProps, outputDir: out, imageFormat: "png", concurrency: conc, onStart: () => {}, onFrameUpdate: () => {} });
  const files = fs.readdirSync(out).filter((f) => /^element-\d+\.png$/.test(f)).sort((a, b) => parseInt(a.slice(8)) - parseInt(b.slice(8)));
  files.forEach((f, i) => fs.renameSync(path.join(out, f), path.join(out, `t-${String(i).padStart(4, "0")}.png`)));
  for (const f of fs.readdirSync(out)) fs.renameSync(path.join(out, f), path.join(out, f.replace(/^t-/, "element-")));
  console.log(tr, files.length, "frames @", sc);
}
