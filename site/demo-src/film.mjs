// node demo-src/film.mjs [weekend,recall,freeze,lien]  (needs the site served on http://127.0.0.1:5961)
// Draws every frame of film.html and encodes a silent H.264 loop + a JPG poster into site/assets/demo/.
import { chromium } from "/Users/sergiodyegogmail.com/.npm/_npx/e41f203b7505f1fb/node_modules/playwright/index.mjs";
import fs from "node:fs"; import path from "node:path"; import { execFileSync } from "node:child_process";
const here = path.dirname(new URL(import.meta.url).pathname);
const out = path.join(here, "..", "assets", "demo"); fs.mkdirSync(out, { recursive: true });
const list = (process.argv[2] || "weekend,recall,freeze,lien").split(",");
const b = await chromium.launch();
for (const v of list) {
  const tmp = path.join(here, "_tmp-" + v); fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp);
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.goto(`http://127.0.0.1:5961/demo-src/film.html?v=${v}`); await p.waitForFunction(() => window.READY === true);
  const n = await p.evaluate(() => window.LEN);
  for (let i = 0; i < n; i++) { await p.evaluate((i) => window.frame(i), i); await p.screenshot({ path: `${tmp}/f_${String(i).padStart(4, "0")}.jpg`, type: "jpeg", quality: 92 }); }
  await p.close();
  execFileSync("ffmpeg", ["-v", "error", "-y", "-framerate", "30", "-i", `${tmp}/f_%04d.jpg`, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-preset", "slow", "-movflags", "+faststart", "-an", path.join(out, `${v}.mp4`)]);
  fs.copyFileSync(`${tmp}/f_${String(170).padStart(4, "0")}.jpg`, path.join(out, `${v}.jpg`));
  fs.rmSync(tmp, { recursive: true, force: true }); console.log("video", v, n, "frames");
}
await b.close();
