/* Experiments for study pages. Loaded only where a study uses one. No dependencies. */
(function () {
  "use strict";
  const pt = document.documentElement.lang.startsWith("pt");
  const L = (en, p) => (pt ? p : en);
  const num = (x, d = 0) => x.toLocaleString(pt ? "pt-BR" : "en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
  const $ = (s, r) => r.querySelector(s);
  const slider = (label, id, min, max, value) => `<label class="row"><span>${label}</span><input type="range" id="${id}" min="${min}" max="${max}" value="${value}"><output></output></label>`;
  const choices = (name, list) => `<div class="act" role="group" aria-label="${name}">${list.map(([v, s], i) => `<button type="button" data-v="${v}" aria-pressed="${!i}">${s}</button>`).join("")}</div>`;
  const press = (box, b) => b.parentElement.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
  // The browser has Deflate, the format zlib writes. Sizes differ a little from the study.
  const canPack = typeof CompressionStream !== "undefined";
  const pack = async (d) => (await new Response(new Blob([d]).stream().pipeThrough(new CompressionStream("deflate"))).arrayBuffer()).byteLength;
  const random = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const N = 65536;
  const walk = (channels) => { const r = random(channels), v = Array.from({ length: channels }, () => (r() * 256) | 0), x = new Uint8Array(N); for (let i = 0; i < N; i++) { const c = i % channels; v[c] += ((r() * 3) | 0) - 1; x[i] = v[c]; } return x; };
  const back = (x, d) => { const r = x.slice(); for (let i = d; i < x.length; i++) r[i] = x[i] - x[i - d]; return r; };
  const undo = (r, d) => { const x = r.slice(); for (let i = d; i < x.length; i++) x[i] = r[i] + x[i - d]; return x; };
  const same = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);
  const compare = (rows) => { const top = Math.max(...rows.map((r) => r[1])); return rows.map(([s, v, hot]) => `<div class="size"><span>${s}</span><i class="${hot ? "hot" : ""}" style="width:${(v / top) * 100}%"></i><b>${num(v)}</b></div>`).join(""); };
  const note = `<p class="fine">${L("Compressed here, in your browser, with Deflate. Sizes in bytes differ a little from the study.", "Comprimido aqui, no seu navegador, com Deflate. Os tamanhos em bytes diferem um pouco dos do estudo.")}</p>`;
  const W = {};

  W.lag = (box) => {
    box.innerHTML = `<h3>${L("Choose how far back to look", "Escolha quantas posições olhar para trás")}</h3>${choices(L("Data", "Dados"), [[8, L("Eight sensors", "Oito sensores")], [1, L("One sensor", "Um sensor")], [5, L("Five sensors", "Cinco sensores")]])}${slider(L("Positions back", "Posições atrás"), "back", 1, 24, 1)}<div class="sizes"></div><p class="big" aria-live="polite"></p>${note}`;
    let channels = 8, x = walk(8), plain = 0, turn = 0;
    const draw = async () => {
      const d = +$("#back", box).value, mine = ++turn, r = back(x, d);
      $("output", box).textContent = d;
      const a = await pack(x), b = await pack(r);
      if (mine !== turn) return;
      plain = a;
      $(".sizes", box).innerHTML = compare([[L("Untouched", "Sem mexer"), a], [L("Difference", "Diferença"), b, 1]]);
      const p = Math.abs(1 - b / plain) * 100;
      $(".big", box).textContent = (b < plain ? num(p, 1) + L("% smaller.", "% menor.") : num(p, 1) + L("% larger.", "% maior.")) + (same(undo(r, d), x) ? L(" The original comes back exactly.", " O original volta exato.") : "");
    };
    box.addEventListener("input", draw);
    box.addEventListener("click", (e) => { const b = e.target.closest("[data-v]"); if (!b) return; press(box, b); channels = +b.dataset.v; x = walk(channels); draw(); });
    draw();
  };

  // The reversible transforms of compression/bsl_v2.py and bsl3.py that work on whole words
  const WORD = { 1: Uint8Array, 2: Uint16Array, 4: Uint32Array, 8: BigUint64Array };
  const split = (x, w) => { const n = x.length / w, y = new Uint8Array(x.length); for (let c = 0; c < w; c++) for (let i = 0; i < n; i++) y[c * n + i] = x[i * w + c]; return y; };
  const join = (x, w) => { const n = x.length / w, y = new Uint8Array(x.length); for (let c = 0; c < w; c++) for (let i = 0; i < n; i++) y[i * w + c] = x[c * n + i]; return y; };
  const diff = (x, w, k) => { const b = x.slice(), q = new WORD[w](b.buffer); while (k--) for (let i = q.length - 1; i > 0; i--) q[i] -= q[i - 1]; return b; };
  const sum = (x, w, k) => { const b = x.slice(), q = new WORD[w](b.buffer); while (k--) for (let i = 1; i < q.length; i++) q[i] += q[i - 1]; return b; };

  W.bytes = (box) => {
    const third = +box.dataset.order > 1;
    const data = {
      sound: () => { const q = new Int16Array(N / 2), r = random(3); for (let i = 0; i < q.length; i++) q[i] = 9000 * Math.sin(i / 31) + 5200 * Math.sin(i / 11.3 + 1) + 6 * r(); return new Uint8Array(q.buffer); },
      square: () => { const q = new BigUint64Array(N / 8); for (let i = 0n; i < N / 8; i++) q[i] = i * i + 3n * i + 1n; return new Uint8Array(q.buffer); },
      noise: () => { const r = random(9); return Uint8Array.from({ length: N }, () => r() * 256); },
    };
    const width = { sound: 2, square: 8, noise: 2 };
    const kinds = [["0", L("None", "Nenhuma")], ["s", L("Split bytes", "Separar bytes")], ["1", L("Difference, then split", "Diferença, depois separar")]].concat(third ? [["2", L("Difference of differences", "Diferença das diferenças")]] : []);
    box.innerHTML = `<h3>${L("Rearrange the bytes, then compress", "Reorganize os bytes e depois comprima")}</h3>${choices(L("Data", "Dados"), [["sound", L("Sound, 16 bits", "Som, 16 bits")], ["square", "i² + 3i + 1"], ["noise", L("Noise", "Ruído")]])}${choices(L("Transform", "Transformação"), kinds)}<div class="maps"><figure><canvas width="128" height="32"></canvas><figcaption>${L("Before", "Antes")}</figcaption></figure><figure><canvas width="128" height="32"></canvas><figcaption>${L("After", "Depois")}</figcaption></figure></div><div class="sizes"></div><p class="big" aria-live="polite"></p>${note}`;
    let kind = "sound", how = "0", x = data.sound(), turn = 0;
    const paint = (canvas, d) => {
      const c = canvas.getContext("2d"), m = c.createImageData(128, 32), css = getComputedStyle(box);
      const rgb = (name) => { const h = css.getPropertyValue(name).trim().slice(1); return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)); };
      const up = rgb("--main"), down = rgb("--alt"), bg = rgb("--bg");
      for (let y = 0; y < 32; y++) { const p = Math.floor((y * (d.length - 128)) / 31); for (let i = 0; i < 128; i++) { const v = d[p + i], k = Math.sqrt(Math.min(v, 256 - v) / 128), to = v > 128 ? down : up; for (let j = 0; j < 3; j++) m.data[(y * 128 + i) * 4 + j] = bg[j] + (to[j] - bg[j]) * k; m.data[(y * 128 + i) * 4 + 3] = 255; } }
      c.putImageData(m, 0, 0);
    };
    const draw = async () => {
      const mine = ++turn, w = width[kind], k = +how || 0;
      const y = how === "0" ? x : split(k ? diff(x, w, k) : x, w);
      const z = how === "0" ? y : k ? sum(join(y, w), w, k) : join(y, w);
      const [a, b] = box.querySelectorAll("canvas"); paint(a, x); paint(b, y);
      const p = await pack(x), q = await pack(y);
      if (mine !== turn) return;
      $(".sizes", box).innerHTML = compare([[L("Untouched", "Sem mexer"), p], [L("Rearranged", "Reorganizado"), q, 1]]);
      const g = (1 - q / p) * 100;
      $(".big", box).textContent = (how === "0" ? L("Choose a transform.", "Escolha uma transformação.") : Math.abs(g) < 0.05 ? L("No difference.", "Não fez diferença.") : num(Math.abs(g), 1) + (g > 0 ? L("% smaller.", "% menor.") : L("% larger.", "% maior."))) + (how !== "0" && same(z, x) ? L(" The original comes back exactly.", " O original volta exato.") : "");
    };
    box.addEventListener("click", (e) => { const b = e.target.closest("[data-v]"); if (!b) return; press(box, b); if (data[b.dataset.v]) { kind = b.dataset.v; x = data[kind](); } else how = b.dataset.v; draw(); });
    new MutationObserver(draw).observe(document.documentElement, { attributeFilter: ["data-theme"] });
    draw();
  };

  // Every size below was measured by verify.py; the page only looks it up
  W.noise = (box) => {
    const s = JSON.parse(box.dataset.sweep), size = 1048576, long = 8192;
    box.innerHTML = `<h3>${L("Move the noise", "Mova o ruído")}</h3><div class="block"><u></u><i></i></div>${slider(L("Measured position", "Posição medida"), "at", 0, s.length - 1, 4)}<p class="big" aria-live="polite"></p><p class="log"></p>`;
    const centre = (size - long) / 2;
    const draw = () => {
      const i = +$("#at", box).value, [at, got, best] = s[i], d = at - centre, gap = Math.abs(d);
      // positions near the centre are 4 KiB apart in 1 MiB, so the drawing widens the middle
      const x = gap <= 12288 ? (d / 4096) * 5 : Math.sign(d) * (15 + ((gap - 12288) / (centre - 12288)) * 31);
      $("i", box).style.left = 50 + x + "%";
      $("output", box).textContent = `${i + 1}/${s.length}`;
      $(".big", box).textContent = num(got) + L(" bytes. ", " bytes. ") + (got > best ? L("The sample saw only noise and chose wrong.", "A amostra só viu ruído e escolheu errado.") : L("The right transform was chosen.", "A transformação certa foi escolhida."));
      $(".log", box).textContent = L("Best of the 30 transforms: ", "Melhor das 30 transformações: ") + num(best) + L(" bytes. The outline marks the sample. The middle is drawn wider than it is.", " bytes. A moldura marca a amostra. O meio está desenhado mais largo do que é.");
    };
    box.addEventListener("input", draw); draw();
  };

  W.prefix = (box) => {
    const ops = { sum: [L("Sum", "Soma"), (a, b) => a + b], min: [L("Minimum", "Mínimo"), Math.min], max: [L("Maximum", "Máximo"), Math.max] };
    box.innerHTML = `<h3>${L("Keep only the running results", "Guarde só os acumulados")}</h3>${choices(L("Operation", "Operação"), Object.entries(ops).map(([k, v]) => [k, v[0]]))}<div class="pair"></div><p class="big" aria-live="polite"></p><p class="log">${L("Press a number in list B to change it.", "Toque em um número da lista B para mudar.")}</p>`;
    const a = [4, 8, 6, 2, 7]; let b = [4, 8, 6, 2, 7], op = "sum";
    const run = (x) => x.reduce((r, v) => r.concat(r.length ? ops[op][1](r[r.length - 1], v) : v), []);
    const line = (name, x, press) => `<div class="cellrow"><span>${name}</span>${x.map((v, i) => (press ? `<button type="button" data-i="${i}" class="${v !== a[i] ? "alt" : ""}" aria-label="B${i + 1}: ${v}">${v}</button>` : `<b>${v}</b>`)).join("")}</div>`;
    const draw = (focus) => {
      const p = run(a), q = run(b), eq = same(p, q), diffs = !same(a, b);
      $(".pair", box).innerHTML = line(L("List A", "Lista A"), a) + line(L("A, running", "A, acumulado"), p) + line(L("List B", "Lista B"), b, 1) + line(L("B, running", "B, acumulado"), q);
      if (focus !== undefined) $(`[data-i="${focus}"]`, box).focus();
      $(".big", box).textContent = !diffs ? L("The lists are equal.", "As listas são iguais.") : eq ? L("Different lists, same running results. The original is lost.", "Listas diferentes, mesmos acumulados. O original se perdeu.") : L("The running results tell the lists apart.", "Os acumulados distinguem as listas.");
    };
    box.addEventListener("click", (e) => { const c = e.target.closest("[data-v]"), d = e.target.closest("[data-i]"); if (c) { press(box, c); op = c.dataset.v; draw(); } else if (d) { const i = +d.dataset.i; b[i] = (b[i] % 9) + 1; draw(i); } });
    draw();
  };

  W.parity = (box) => {
    box.innerHTML = `<h3>${L("Cover one bit and guess", "Cubra um bit e tente adivinhar")}</h3><div class="bits"></div><p class="big" aria-live="polite"></p><p class="log">${L("The target asks whether the number of ones is odd. Press a bit to cover or uncover it.", "O alvo pergunta se a quantidade de uns é ímpar. Toque em um bit para cobrir ou descobrir.")}</p><div class="act"><button type="button" data-new>${L("New bits", "Novos bits")}</button></div>`;
    let v, hid = [false, false, true, false, false];
    const draw = (focus) => {
      const n = hid.filter(Boolean).length, odd = v.reduce((a, b) => a + b) % 2;
      $(".bits", box).innerHTML = v.map((x, i) => `<button type="button" data-i="${i}" aria-pressed="${hid[i]}" aria-label="bit ${i + 1}, ${hid[i] ? L("covered", "coberto") : x}">${hid[i] ? "?" : x}</button>`).join("");
      if (focus !== undefined) $(`[data-i="${focus}"]`, box).focus();
      $(".big", box).textContent = n ? L(`${n} covered: odd and even are still equally likely.`, `${n} ${n === 1 ? "coberto" : "cobertos"}: ímpar e par continuam com a mesma chance.`) : odd ? L("All visible: it is odd.", "Tudo visível: é ímpar.") : L("All visible: it is even.", "Tudo visível: é par.");
    };
    const roll = () => { v = hid.map(() => (Math.random() < 0.5 ? 0 : 1)); draw(); };
    box.addEventListener("click", (e) => { const b = e.target.closest("[data-i]"); if (b) { hid[+b.dataset.i] = !hid[+b.dataset.i]; draw(+b.dataset.i); } else if (e.target.closest("[data-new]")) roll(); });
    roll();
  };

  W.power = (box) => {
    const best = JSON.parse(box.dataset.best);
    box.innerHTML = `<h3>${L("Count the multiplications", "Conte as multiplicações")}</h3>${slider(L("Exponent n", "Expoente n"), "n", 2, 256, 15)}<div class="sizes"></div><p class="big" aria-live="polite"></p><p class="log"></p>`;
    const draw = () => {
      const n = +$("#n", box).value, chain = [1];
      for (const d of n.toString(2).slice(1)) { chain.push(chain[chain.length - 1] * 2); if (d === "1") chain.push(chain[chain.length - 1] + 1); }
      const used = chain.length - 1, least = best[n - 1], extra = used - least;
      $("output", box).textContent = n;
      $(".sizes", box).innerHTML = compare([[L("Fewest", "Mínimo"), least, 1], [L("Usual method", "Método usual"), used]]);
      $(".big", box).textContent = extra ? L(`${extra} more than needed.`, `${extra} a mais que o necessário.`) : L("The usual method is already the shortest.", "O método usual já é o mais curto.");
      $(".log", box).textContent = L("Exponents built by the usual method: ", "Expoentes montados pelo método usual: ") + chain.join(", ");
    };
    box.addEventListener("input", draw); draw();
  };

  document.querySelectorAll("[data-lab]").forEach((b) => {
    if (!canPack && (b.dataset.lab === "lag" || b.dataset.lab === "bytes")) { b.hidden = true; return; }
    W[b.dataset.lab](b);
  });
})();
