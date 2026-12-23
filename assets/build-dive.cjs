// Draws the README pictures from the portfolio's own scenery, as plain vector pixels.
// Usage, with the portfolio running (npx vite --port 5180): node assets/build-dive.cjs http://localhost:5180
const { chromium } = require("playwright");
const { writeFileSync } = require("fs");
const { join } = require("path");

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(process.argv[2] || "http://localhost:5180");
  await page.waitForTimeout(500);
  const files = await page.evaluate(async () => {
    const S = await import("/src/scenes.js");
    const A = await import("/src/game/art.js");
    await document.fonts.load('18px "Jersey 10"');
    const canvas = (w, h) => Object.assign(document.createElement("canvas"), { width: w, height: h });
    const R = (g, c, x, y, w, h) => ((g.fillStyle = c), g.fillRect(x, y, w, h));

    /** A drawing as one path per colour, each run of equal pixels a single stroke-free bar */
    function layer(w, h, draw, attrs = "") {
      const g = canvas(w, h).getContext("2d");
      draw(g, w, h);
      const d = g.getImageData(0, 0, w, h).data, paths = {};
      for (let y = 0; y < h; y++)
        for (let x = 0; x < w; ) {
          const at = (x) => { const i = (y * w + x) * 4; return d[i + 3] < 128 ? "" : "#" + [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, "0")).join(""); };
          const c = at(x), from = x;
          while (x < w && at(x) === c) x++;
          if (c) paths[c] = (paths[c] || "") + `M${from} ${y}h${x - from}v1h-${x - from}z`;
        }
      return `<g${attrs && " " + attrs}>${Object.entries(paths).map(([c, p]) => `<path fill="${c}" d="${p}"/>`).join("")}</g>`;
    }
    /** Jersey 10 sits exactly on the pixel grid at 18px */
    function text(g, str, x, y, scale, color) {
      const t = canvas(400, 20).getContext("2d", { willReadFrequently: true });
      t.font = '18px "Jersey 10"';
      let at = 0;
      for (const ch of str) { t.fillText(ch, at, 14); at += Math.ceil(t.measureText(ch).width - 0.15); }
      const d = t.getImageData(0, 0, 400, 20).data;
      for (let j = 0; j < 20; j++) for (let i = 0; i < 400; i++) if (d[(j * 400 + i) * 4 + 3] > 127) R(g, color, x + i * scale, y + (j - 4) * scale, scale, scale);
    }
    const css = {
      bob: ".bob{animation:bob 4s ease-in-out infinite alternate}@keyframes bob{to{transform:translateY(5px)}}",
      swim: ".swim{animation:swim 26s linear -9s infinite}@keyframes swim{from{transform:translateX(-50px)}to{transform:translateX(290px)}}",
    };
    const svg = (w, h, label, style, body) =>
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w * 3}" height="${h * 3}" role="img" aria-label="${label}" shape-rendering="crispEdges"><style>${style}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>${body}</svg>\n`;
    const W = 280, out = {};

    // Dawn: the name, and the tower of tickets
    {
      const H = 146, tx = 219, ty = 46, open = [4, 9, 17, 18, 26, 31, 33];
      let lights = "";
      for (let i = 0; i < 35; i++) {
        const x = tx + 5 + (i % 5) * 9, y = ty + 6 + Math.floor(i / 5) * 9, on = !open.includes(i + 1);
        lights += `<path fill="#2b0b3f" d="M${x} ${y}h7v7h-7z"/>` + (on ? `<path class="on" style="animation-delay:${(0.4 + ((i * 17) % 35) * 0.05).toFixed(2)}s" fill="#ffc83d" d="M${x} ${y}h7v7h-7z"/>` : "");
      }
      out["sky.svg"] = svg(W, H, "Parthasarathy. I build AI agents and developer tools. A pixel-art city at dawn.", css.bob + ".on{animation:on 1ms backwards}@keyframes on{from{opacity:0}}",
        layer(W, H, (g) => {
          S.sky(g, W, H);
          R(g, "#4b1660", tx, ty, 53, H - ty); R(g, "#4b1660", tx + 4, ty - 4, 45, 4); R(g, "#4b1660", tx + 26, ty - 16, 1, 12); R(g, "#ff4f6d", tx + 26, ty - 17, 1, 2);
          text(g, "Parthasarathy", 12, 13, 2, "#2b0b3f");
          text(g, "Venkidusamy M", 12, 41, 2, "#2b0b3f");
          text(g, "I build AI agents", 12, 74, 1, "#2b0b3f");
          text(g, "and developer tools", 12, 88, 1, "#2b0b3f");
        }) + lights + `<g transform="translate(180 66)">${layer(24, 38, (g) => g.drawImage(S.art.faller, 0, 0), 'class="bob"')}</g>`);
    }
    // The beach: the way into the game
    {
      const H = 92, ground = 76;
      const run = [0, 1, 2, 3].map((i) => layer(12, 20, (g) => g.drawImage(A.hero.run[i], 0, 0), `class="f" style="animation-delay:-${(0.48 - i * 0.12).toFixed(2)}s"`)).join("");
      out["play.svg"] = svg(W, H, "Play my portfolio. The game character runs along a beach.", ".run{animation:run 11s linear -4s infinite}@keyframes run{from{transform:translateX(-16px)}to{transform:translateX(284px)}}.f{animation:f .48s steps(1) infinite}@keyframes f{0%{opacity:1}25%{opacity:0}}@media(prefers-reduced-motion:reduce){.run{transform:translateX(150px)}.f+.f{opacity:0}}",
        layer(W, H, (g) => {
          const sky = ["#4b1660", "#7d2a7a", "#c04a86", "#ff8a8a"];
          sky.slice(1).forEach((c, i) => { const t = canvas(W, 22); S.blend(sky[i], c)(t.getContext("2d"), W, 22); g.drawImage(t, 0, i * 22); });
          R(g, "#0b8f93", 0, 60, W, 32);
          for (let y = 62; y < ground; y += 4) for (let x = (y * 7) % 23; x < W; x += 31) R(g, "#5ff0c0", x, y, 8, 1);
          R(g, "#ffbd74", 0, ground, W, H - ground); R(g, "#ffe39a", 0, ground, W, 2);
          A.palm(g, 176, ground, 50); A.palm(g, 196, ground, 34); A.auto(g, 224, ground);
          R(g, "#2b0b3f", 12, 16, 141, 28); R(g, "#2b0b3f", 11, 17, 143, 26);
          text(g, "Play my portfolio", 22, 25, 1, "#ffc83d");
          for (let i = 0; i < 6; i++) R(g, "#ffc83d", 141 + i, 25 + i, 1, 11 - 2 * i);
        }) + `<g transform="translate(0 ${ground - 20})"><g class="run">${run}</g></g>`);
    }
    const water = (g, h, a, b) => S.blend(a, b)(g, W, h);
    // sidekick: asked, and refused
    {
      const H = 118;
      out["sidekick.svg"] = svg(W, H, "sidekick, a terminal coding agent. It asks: Allow bash, rm -rf build? The user answers no, and nothing runs.", css.bob + css.swim,
        layer(W, H, (g) => {
          water(g, H, "#077a82", "#0c5077");
          g.clearRect(62, 47, 206, 60); // hidden behind the terminal
        }) + `<g transform="translate(0 16)"><g class="swim">${layer(44, 22, (g) => g.drawImage(S.art.shoal, 0, 0))}</g></g>` + layer(W, H, (g) => {
          text(g, "sidekick", 12, 13, 2, "#5ff0c0");
          R(g, "#5ff0c0", 62, 46, 206, 62); R(g, "#5ff0c0", 61, 47, 208, 60); R(g, "#17082a", 65, 50, 200, 54);
          text(g, "Allow bash:", 72, 57, 1, "#ffc83d");
          text(g, "rm -rf build? [y/N] n", 72, 73, 1, "#ffffff");
          text(g, "the user denied this action", 72, 89, 1, "#ff8a8a");
        }) + `<g transform="translate(20 62)">${layer(22, 26, (g) => g.drawImage(S.art.diver, 0, 0), 'class="bob"')}</g>`);
    }
    // Streak: six nights kept, tonight still open
    {
      const H = 104;
      const days = [..."MTWTFSS"].map((d, i) => {
        const x = 14 + i * 38;
        const jelly = layer(12, 13, (g) => {
          g.drawImage(S.art.jelly, 0, 0);
          if (i < 6) return;
          const im = g.getImageData(0, 0, 12, 13), full = (x, y) => x >= 0 && y >= 0 && x < 12 && y < 6 && im.data[(y * 12 + x) * 4 + 3] > 0;
          g.clearRect(0, 0, 12, 13);
          for (let y = 0; y < 6; y++) for (let x = 0; x < 12; x++) if (full(x, y) && !(full(x - 1, y) && full(x + 1, y) && full(x, y - 1) && full(x, y + 1))) R(g, "#8b74e6", x, y, 1, 1);
        }, `class="bob" style="animation-delay:-${i * 0.7}s"`);
        return `<g transform="translate(${x} 46) scale(2)">${jelly}</g>` + layer(W, H, (g) => text(g, d, x + 8, 88, 1, i < 6 ? "#b9a5ff" : "#ffffff"));
      }).join("");
      out["streak.svg"] = svg(W, H, "Streak, a habit tracker. Six glowing jellyfish for Monday to Saturday, and an empty outline for today.", css.bob.replace("5px", "2px"),
        layer(W, H, (g) => { water(g, H, "#173a6e", "#1c1650"); text(g, "Streak", 12, 13, 2, "#b9a5ff"); text(g, "Don't break the chain", 112, 22, 1, "#ffffff"); }) + days);
    }
    // The reef
    {
      const H = 86;
      out["reef.svg"] = svg(W, H, "Say hello. A pixel-art coral reef.", css.swim,
        layer(W, H, (g) => { S.reef(g, W, 56); R(g, "#ff6f91", 0, 55, W, H); text(g, "Say hello", 12, 60, 2, "#2b0b3f"); }) + `<g transform="translate(0 8)"><g class="swim">${layer(11, 6, (g) => g.drawImage(S.art.fish, 0, 0))}</g></g>`);
    }
    return out;
  });
  for (const [name, body] of Object.entries(files)) {
    writeFileSync(join(__dirname, name), body);
    console.log(name, Math.round(body.length / 1024) + " KB");
  }
  await browser.close();
})();
