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
    /** Words in Jersey 10, traced into one clean outline so they stay sharp at any size. k is the size of one font pixel. */
    function words(str, x, y, k, color) {
      const W = 460, t = canvas(W, 20).getContext("2d", { willReadFrequently: true });
      t.font = '18px "Jersey 10"';
      let at = 1;
      for (const ch of str) { t.fillText(ch, at, 14); at += Math.ceil(t.measureText(ch).width - 0.15); }
      if (at > W || x + at * k > 276) throw new Error("Too wide: " + str);
      const d = t.getImageData(0, 0, W, 20).data, on = (i, j) => i >= 0 && j >= 0 && i < W && j < 20 && d[(j * W + i) * 4 + 3] > 127;
      const next = new Map(), add = (a, b, c, e) => next.set(a + "," + b, [...(next.get(a + "," + b) || []), [c, e]]);
      for (let j = 0; j < 20; j++) for (let i = 0; i < W; i++) if (on(i, j)) {
        if (!on(i, j - 1)) add(i, j, i + 1, j);
        if (!on(i + 1, j)) add(i + 1, j, i + 1, j + 1);
        if (!on(i, j + 1)) add(i + 1, j + 1, i, j + 1);
        if (!on(i - 1, j)) add(i, j + 1, i, j);
      }
      let path = "";
      for (const start of next.keys()) while (next.get(start).length) {
        let [px, py] = start.split(",").map(Number), dir = "";
        path += `M${px} ${py}`;
        do {
          const [nx, ny] = next.get(px + "," + py).pop(), d2 = nx === px ? "V" : "H";
          path = d2 === dir ? path.replace(/[HV]\d+$/, d2 + (d2 === "V" ? ny : nx)) : path + d2 + (d2 === "V" ? ny : nx);
          [px, py, dir] = [nx, ny, d2];
        } while (px + "," + py !== start);
        path += "z";
      }
      return `<path shape-rendering="auto" fill="${color}" transform="translate(${x - k} ${y - 4 * k}) scale(${k})" d="${path}"/>`;
    }
    const width = (str) => {
      const t = canvas(1, 1).getContext("2d");
      t.font = '18px "Jersey 10"';
      return [...str].reduce((n, ch) => n + Math.ceil(t.measureText(ch).width - 0.15), -1);
    };
    const small = 2 / 3;
    /** A short paragraph, one string per line */
    const lines = (list, x, y, color = "#ffffff") => list.map((l, i) => words(l, x, y + i * 11, small, color)).join("");

    const still = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}";
    const css = {
      bob: ".bob{animation:bob 4s ease-in-out infinite alternate}@keyframes bob{to{transform:translateY(5px)}}",
      swim: ".swim{animation:swim 26s linear -9s infinite}@keyframes swim{from{transform:translateX(-50px)}to{transform:translateX(290px)}}",
    };
    const svg = (w, h, label, style, body) =>
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w * 3}" height="${h * 3}" role="img" aria-label="${label}" shape-rendering="crispEdges"><style>${style}${still}</style>${body}</svg>\n`;
    const at = (x, y, body, more = "") => `<g transform="translate(${x} ${y})${more}">${body}</g>`;
    const sprite = (name, attrs) => layer(S.art[name].width, S.art[name].height, (g) => g.drawImage(S.art[name], 0, 0), attrs);
    const W = 280, out = {};
    const night = "#2b0b3f", white = "#ffffff", mango = "#ffc83d", mint = "#5ff0c0", lilac = "#b9a5ff", pink = "#ff7fb0", rose = "#ff6f91";
    // Each picture starts in the colour the one above ended in, so they join into one
    const sea = ["#077a82", "#0c5077", "#173a6e", "#1c1650"];
    /** Flat water that fades to the next depth over its last rows */
    const water = (g, h, from, to) => {
      R(g, from, 0, 0, W, h);
      if (from === to) return;
      const t = canvas(W, 28); S.blend(from, to)(t.getContext("2d"), W, 28); g.drawImage(t, 0, h - 28);
    };

    // 1. Dawn: the name, and the tower of tickets
    {
      const H = 148, tx = 219, ty = 48, open = [4, 9, 17, 18, 26, 31, 33];
      let lights = "";
      for (let i = 0; i < 35; i++) {
        const x = tx + 5 + (i % 5) * 9, y = ty + 6 + Math.floor(i / 5) * 9, on = !open.includes(i + 1);
        lights += `<path fill="${night}" d="M${x} ${y}h7v7h-7z"/>` + (on ? `<path class="on" style="animation-delay:${(0.4 + ((i * 17) % 35) * 0.05).toFixed(2)}s" fill="${mango}" d="M${x} ${y}h7v7h-7z"/>` : "");
      }
      out["1-sky.svg"] = svg(W, H, "Parthasarathy Venkidusamy M. I build AI agents and developer tools.", css.bob + ".on{animation:on 1ms backwards}@keyframes on{from{opacity:0}}",
        layer(W, H, (g) => {
          S.sky(g, W, H);
          R(g, "#4b1660", tx, ty, 53, H - ty); R(g, "#4b1660", tx + 4, ty - 4, 45, 4); R(g, "#4b1660", tx + 26, ty - 16, 1, 12); R(g, "#ff4f6d", tx + 26, ty - 17, 1, 2);
        }) + lights + at(182, 72, sprite("faller", 'class="bob"')) +
        words("Parthasarathy", 12, 13, 2, night) + words("Venkidusamy M", 12, 41, 2, night) + words("I build AI agents", 12, 74, 1, night) + words("and developer tools", 12, 88, 1, night));
    }
    // 2. The beach: the way into the game
    {
      const H = 128, ground = 88;
      const run = [0, 1, 2, 3].map((i) => layer(12, 20, (g) => g.drawImage(A.hero.run[i], 0, 0), `class="f" style="animation-delay:-${(0.48 - i * 0.12).toFixed(2)}s"`)).join("");
      out["2-beach.svg"] = svg(W, H, "Play my portfolio as a platform game.", ".run{animation:run 11s linear -4s infinite}@keyframes run{from{transform:translateX(-16px)}to{transform:translateX(284px)}}.f{animation:f .48s steps(1) infinite}@keyframes f{0%{opacity:1}25%{opacity:0}}@media(prefers-reduced-motion:reduce){.run{transform:translateX(150px)}.f+.f{opacity:0}}",
        layer(W, H, (g) => {
          const sky = ["#4b1660", "#7d2a7a", "#c04a86", "#ff8a8a"];
          sky.slice(1).forEach((c, i) => { const t = canvas(W, 24); S.blend(sky[i], c)(t.getContext("2d"), W, 24); g.drawImage(t, 0, i * 24); });
          R(g, "#0b8f93", 0, 72, W, 16);
          for (let y = 74; y < ground; y += 4) for (let x = (y * 7) % 23; x < W; x += 31) R(g, mint, x, y, 8, 1);
          R(g, "#ffbd74", 0, ground, W, 12); R(g, "#ffe39a", 0, ground, W, 2);
          const t = canvas(W, 28); S.blend("#ffbd74", sea[0])(t.getContext("2d"), W, 28); g.drawImage(t, 0, ground + 12);
          A.palm(g, 176, ground, 54); A.palm(g, 196, ground, 36); A.auto(g, 226, ground);
          R(g, night, 12, 20, 143, 28); R(g, night, 11, 21, 145, 26);
          for (let i = 0; i < 6; i++) R(g, mango, 141 + i, 29 + i, 1, 11 - 2 * i);
        }) + words("Play my portfolio", 22, 29, 1, mango) + at(0, ground - 20, `<g class="run">${run}</g>`));
    }
    // 3. sidekick: asked, and refused
    {
      const H = 184, y = 82;
      out["3-sidekick.svg"] = svg(W, H, "sidekick, a terminal coding agent that asks before every edit and command.", css.bob + css.swim,
        layer(W, H, (g) => {
          water(g, H, sea[0], sea[1]);
          R(g, mint, 62, y, 206, 62); R(g, mint, 61, y + 1, 208, 60); R(g, "#17082a", 65, y + 4, 200, 54);
        }) + at(0, 154, `<g class="swim">${sprite("shoal")}</g>`) + at(20, y + 16, sprite("diver", 'class="bob"')) +
        words("sidekick", 12, 12, 2, mint) +
        lines(["A terminal coding agent that keeps you in control.", "It asks before every edit and command."], 12, 42) +
        lines(["In progress, 1 of 4 milestones done"], 12, 65, mint) +
        words("Allow bash:", 72, y + 11, 1, mango) + words("rm -rf build? [y/N] n", 72, y + 27, 1, white) + words("the user denied this action", 72, y + 43, 1, "#ff8a8a"));
    }
    // 4. Streak: six days kept, today still open
    {
      const H = 164;
      const days = [..."MTWTFSS"].map((d, i) => {
        const x = 14 + i * 38;
        const jelly = i < 6 ? sprite("jelly", `class="bob" style="animation-delay:-${i * 0.7}s"`) : layer(12, 13, (g) => {
          g.drawImage(S.art.jelly, 0, 0);
          const im = g.getImageData(0, 0, 12, 13), full = (x, y) => x >= 0 && y >= 0 && x < 12 && y < 6 && im.data[(y * 12 + x) * 4 + 3] > 0;
          g.clearRect(0, 0, 12, 13);
          for (let y = 0; y < 6; y++) for (let x = 0; x < 12; x++) if (full(x, y) && !(full(x - 1, y) && full(x + 1, y) && full(x, y - 1) && full(x, y + 1))) R(g, lilac, x, y, 1, 1);
        });
        return at(x, 80, jelly, " scale(2)") + words(d, x + 8, 116, 1, i < 6 ? lilac : white);
      }).join("");
      out["4-streak.svg"] = svg(W, H, "Streak, an Android habit tracker. Don't break the chain.", css.bob.replace("5px", "2px"),
        layer(W, H, (g) => water(g, H, sea[1], sea[2])) + words("Streak", 12, 12, 2, lilac) +
        lines(["An Android habit tracker: don't break the chain.", "Everything stays on the phone, with no account."], 12, 42) +
        lines(["Released on GitHub"], 12, 65, lilac) + days);
    }
    // 5. The pull request to Continue
    {
      const H = 136;
      out["5-continue.svg"] = svg(W, H, "OpenRouter in Continue, merged and released in v1.42.0.", css.bob,
        layer(W, H, (g) => water(g, H, sea[2], sea[3])) + at(212, 14, sprite("angler", 'class="bob"'), " scale(3)") +
        words("OpenRouter", 12, 12, 2, pink) + words("in Continue", 12, 38, 2, pink) +
        lines(["I added OpenRouter as a model provider to the open-", "source coding assistant, with a fuzzy-search picker."], 12, 69) +
        lines(["Merged, released in v1.42.0"], 12, 92, pink));
    }
    // 6. Skills, on the sea bed
    {
      const H = 166;
      out["6-reef.svg"] = svg(W, H, "Skills: TypeScript, JavaScript, C, C++, React, React Native, Tauri, Node.js, AI agents, tool calling, MCP, Git and Linux.", css.swim,
        layer(W, H, (g) => { R(g, sea[3], 0, 0, W, H); const t = canvas(W, 60); S.reef(t.getContext("2d"), W, 60); g.drawImage(t, 0, H - 60); }) +
        words("Skills", 12, 6, 2, mango) +
        lines(["TypeScript, JavaScript, C and C++", "React, React Native, Tauri and Node.js", "AI agents, tool calling and MCP", "Git and Linux"], 12, 37) +
        at(0, 90, `<g class="swim">${sprite("fish")}</g>`));
    }
    // 7. Three doors in the coral
    for (const [file, label, w, x] of [["7-portfolio.svg", "Portfolio", 104, 12], ["7-linkedin.svg", "LinkedIn", 88, 4], ["7-email.svg", "Email", 88, 4]]) {
      const bw = w - x - (file === "7-email.svg" ? 12 : 4), len = width(label);
      out[file] = svg(w, 48, label, "", `<path fill="${rose}" d="M0 0h${w}v48h-${w}z"/><path fill="${night}" d="M${x + 1} 6h${bw - 2}v1h1v26h-1v1h-${bw - 2}v-1h-1v-26h1z"/>` + words(label, x + Math.round((bw - len) / 2), 15, 1, mango));
    }
    return out;
  });
  for (const [name, body] of Object.entries(files)) {
    writeFileSync(join(__dirname, name), body);
    console.log(name, Math.round(body.length / 1024) + " KB");
  }
  await browser.close();
})();
