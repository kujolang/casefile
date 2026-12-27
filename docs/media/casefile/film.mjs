import { createCanvas, loadImage } from "@napi-rs/canvas";
import { readFileSync, writeFileSync } from "node:fs";
import { once } from "node:events";
import { logo } from "./brand.mjs";
const canvas = createCanvas(1920, 1080),
  c = canvas.getContext("2d");
const proof = JSON.parse(readFileSync("proof.json")),
  hero = await loadImage("hero.webp");
const ink = "#090909",
  white = "#fff";
const clamp = (x) => Math.min(1, Math.max(0, x)),
  ease = (x) => 1 - (1 - clamp(x)) ** 4;
function box(x, y, w, h, color = ink) {
  c.fillStyle = color;
  c.fillRect(x, y, w, h);
}
function text(v, x, y, size, color = ink, align = "left") {
  c.font = size + 'px "Departure Mono"';
  c.textAlign = align;
  c.fillStyle = color;
  c.fillText(String(v), x, y);
}
function badge(v, x, y, size = 38) {
  c.font = size + 'px "Departure Mono"';
  box(x, y, c.measureText(v).width + 40, size + 30);
  text(v, x + 20, y + size + 8, size, white);
}
function dash(x, y, w) {
  for (let j = 0; j < w - 10; j += 24) box(x + j, y, 12, 3);
}
function code(x, y, w) {
  for (let i = 0; i < w - 9; i += 10) box(x + i, y, 2 + ((i * 7) % 9), 63);
}
function sheet(x, y, w, h) {
  box(x + 13, y + 13, w, h, ink);
  box(x, y, w, h, ink);
  box(x + 4, y + 4, w - 8, h - 8, white);
}
function title(t, last) {
  const p = ease(t / 0.84);
  c.save();
  c.beginPath();
  c.rect(1920 * (1 - p), 0, 1920, 1080);
  c.clip();
  c.drawImage(hero, 0, 0, 1920, 1080);
  c.restore();
  const g = c.createLinearGradient(665, 0, 1135, 0);
  g.addColorStop(0, white);
  g.addColorStop(1, "rgba(255,255,255,0)");
  box(0, 0, 1135, 1080, g);
  const y = 451 + 95 * (1 - ease(t / 0.55));
  if (last) logo(c, 112, y - 123, 130);
  else badge("KUJO  /  DEBUGGING", 110, 193, 33);
  text("CaseFile", last ? 279 : 100, y, last ? 142 : 174);
  if (t > 0.25) {
    if (last) {
      badge("github.com/kujolang/casefile", 110, 540, 44);
      text("BUILT WITH KUJO", 112, 746, 37);
    } else {
      text("One local folder.", 110, 604, 69);
      badge("Ready for review.", 110, 664, 59);
    }
  }
}
function open(t) {
  badge("INVOICE CHECK", 111, 145, 38);
  text("Show what", 100, 411, 122);
  text("broke.", 100, 554, 122);
  if (t > 1.35) {
    c.save();
    c.globalAlpha = ease((t - 1.35) / 0.5);
    text("Skip the rerun.", 111, 756, 79);
    c.restore();
  }
  c.save();
  c.translate(1422, 532);
  for (let i = 0; i < 3; i++) {
    let p = ease((t - i * 0.13) / 0.8);
    c.save();
    c.translate(720 * (1 - p), 60 * (1 - p));
    c.rotate((i - 2) * 0.16 * p);
    sheet(-296, -365, 592, 730);
    if (i == 2) {
      text("INVOICE  /  01", -248, -269, 43);
      dash(-248, -217, 500);
      text("EXIT", -245, -94, 54);
      text(proof.exit, -249, 154, 287);
      code(-242, 232, 484);
      if (t > 1.06) {
        let q = ease((t - 1.06) / 0.28);
        c.translate(84, 35);
        c.rotate(-0.23);
        c.scale(1.6 - 0.6 * q, 1.6 - 0.6 * q);
        c.globalAlpha = q;
        box(-171, -68, 342, 136);
        box(-163, -60, 326, 120, white);
        text("FAILED", 0, 29, 79, ink, "center");
      }
    }
    c.restore();
  }
  c.restore();
}
function compare(t) {
  text("INVOICE  /  DEMO", 108, 117, 38);
  text(
    "capture --name invoice --mirror-exit-code -- " + proof.command,
    1804,
    117,
    26,
    ink,
    "right",
  );
  box(110, 153, 1695, 4);
  for (let i = 0; i < 2; i++) {
    const p = ease((t - i * 1.88) / 0.68);
    if (!p) continue;
    const x = 117 + i * 884;
    c.save();
    c.translate(x, 243 + 770 * (1 - p));
    sheet(0, 0, 791, 583);
    text(i ? "actual.txt" : "expected.txt", 53, 93, 53);
    dash(53, 150, 689);
    text("TOTAL", 55, 246, 43);
    text(i ? 41 : 42, 41, 500, 275);
    if (i) badge("DIFF", 545, 403, 50);
    c.restore();
  }
}
const tabs = ["combined.log", "case.json", "handoff.md"];
function inspect(t, idx) {
  badge("CASE  /  INVOICE", 109, 115, 36);
  text("0" + (idx + 1), 79, 540, 322);
  text(["See the", "Check the", "Plan the"][idx], 104, 692, 79);
  text(["mismatch.", "command.", "next step."][idx], 104, 785, 79);
  for (let i = 0; i < 3; i++) {
    const x = 674 + i * 375;
    box(x, 139, 365, 107, i === idx ? ink : "#e9e9e9");
    text(tabs[i], x + 182, 207, 39, i === idx ? white : ink, "center");
  }
  c.save();
  c.beginPath();
  c.rect(674, 246, 1150, 686);
  c.clip();
  c.translate(674, 246 + 697 * (1 - ease(t / 0.54)));
  sheet(0, 0, 1115, 652);
  const lines = [
    proof.log.split("\n"),
    ["$ " + proof.command, "", "exit_code = " + proof.exit, "status = failed"],
    [
      "01  Read case.json",
      "02  Review combined.log",
      "03  Check the Git diff stat",
      "04  Rerun if available",
      "05  Focus on the likely cause",
    ],
  ][idx];
  const size = [80, 51, 48][idx];
  lines.forEach((line, j) => {
    const y = idx === 2 ? 122 + j * 103 : 139 + j * 126;
    const q = ease((t - 0.15 - j * (idx === 2 ? 0.32 : 0.23)) / 0.35);
    c.save();
    c.globalAlpha = q;
    if (
      (idx === 0 && j === 3) ||
      (idx === 1 && j === 2) ||
      (idx === 2 && j === 0)
    )
      badge(line, 49, y - size - 8, size);
    else text(line, 69, y, size);
    c.restore();
  });
  c.restore();
}
const cache = new Map();
// Screen the camera render at 2px per dot to match the site print.
async function screenFrame(f) {
  const tile = createCanvas(480, 480),
    ctx = tile.getContext("2d");
  ctx.drawImage(await loadImage("frames/" + f + ".png"), 0, 0);
  const pixels = ctx.getImageData(0, 0, 480, 480);
  const order = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
  for (let y = 0; y < 480; y++)
    for (let x = 0; x < 480; x++) {
      const i = 4 * (480 * y + x);
      const level = clamp((pixels.data[i] - 28) / 142);
      const dot = level * 16 > order[(y % 4) * 4 + (x % 4)] + 0.5 ? 255 : 0;
      pixels.data[i] = pixels.data[i + 1] = pixels.data[i + 2] = dot;
    }
  ctx.putImageData(pixels, 0, 0);
  return tile;
}
async function bind(t) {
  const f = Math.min(47, Math.max(0, Math.floor(t * 16)));
  if (!cache.has(f)) cache.set(f, await screenFrame(f));
  c.imageSmoothingEnabled = false;
  c.drawImage(cache.get(f), 860, 60, 960, 960);
  c.imageSmoothingEnabled = true;
  badge("LOCAL CAPTURE", 110, 133, 35);
  text("1 folder", 100, 395, 129);
  text(proof.files.length + " files", 100, 541, 129);
  if (t > 2) badge("Start with 3.", 110, 676, 67);
}
const cuts = [4.55, 8.45, 12.88, 16.86, 20.55, 24.23, 28.87];
async function draw(t) {
  box(0, 0, 1920, 1080, white);
  let i = cuts.filter((a) => a <= t).length,
    u = t - (cuts[i - 1] || 0);
  if (!i) open(u);
  else if (i === 1 || i === 7) title(u, i === 7);
  else if (i === 2) compare(u);
  else if (i === 3) await bind(u);
  else inspect(u, i - 4);
  for (const at of [4.55, 8.45, 12.88, 16.86, 28.87]) {
    let p = (t - at + 0.2) / 0.4;
    if (p > 0 && p < 1) {
      for (let j = 0; j < 12; j++) {
        const q = clamp(p * 1.22 - 0.02 * j);
        box(j * 160, 2160 * q - 1080, 161, 1080);
      }
    }
  }
}
if (process.argv.includes("preview")) {
  for (const t of [3, 7, 12, 14, 16, 19, 23, 27, 31]) {
    await draw(t);
    writeFileSync(
      "preview" + String(t).padStart(2, "0") + ".png",
      canvas.toBuffer("image/png"),
    );
  }
} else
  for (let i = 0; i < 768; i++) {
    await draw(i / 24);
    if (!process.stdout.write(canvas.data()))
      await once(process.stdout, "drain");
  }
