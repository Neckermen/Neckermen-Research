(function () {
  "use strict";
  var pt = document.documentElement.lang.indexOf("pt") === 0;
  var L = function (en, p) { return pt ? p : en; };
  var num = function (x, d) { return x.toLocaleString(pt ? "pt-BR" : "en-US", { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); };
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  var themeButton = $("#theme");
  if (themeButton) themeButton.addEventListener("click", function () {
    var root = document.documentElement;
    var dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = dark ? "light" : "dark";
    try { localStorage.setItem("theme", root.dataset.theme); } catch (e) { /* private mode */ }
  });

  // Archive filters
  var q = $("#q"), kind = "";
  if (q) {
    var plain = function (s) { return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); };
    var studies = $$(".study"), fields = $$(".field");
    studies.forEach(function (s) { s.find = plain(s.dataset.find); });
    var apply = function () {
      var words = plain(q.value).split(/\s+/).filter(Boolean), active = words.length || kind, shown = 0;
      studies.forEach(function (s) {
        var ok = (!kind || s.dataset.evidence === kind) && words.every(function (w) { return s.find.indexOf(w) >= 0; });
        s.hidden = !ok; shown += ok;
      });
      $$(".sub").forEach(function (s) { s.hidden = !$(".study:not([hidden])", s); });
      fields.forEach(function (f) { f.hidden = !$(".study:not([hidden])", f); f.open = !!active; });
      $(".empty").hidden = shown > 0;
      $$(".chip").forEach(function (c) { c.setAttribute("aria-pressed", String(c.dataset.kind === kind)); });
    };
    q.addEventListener("input", apply);
    $$(".chip").forEach(function (c) { c.addEventListener("click", function () { kind = c.dataset.kind; apply(); }); });
    $("#clear").addEventListener("click", function () { q.value = ""; kind = ""; apply(); q.focus(); });
  }

  // Contents list follows the reader
  var toc = $$(".toc a");
  if (toc.length && "IntersectionObserver" in window) {
    var see = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) toc.forEach(function (a) { a.toggleAttribute("aria-current", a.getAttribute("href") === "#" + e.target.id); });
      });
    }, { rootMargin: "-10% 0px -75% 0px" });
    $$(".sec").forEach(function (s) { see.observe(s); });
  }
  toc.forEach(function (a) { a.addEventListener("click", function () { var d = document.getElementById(a.getAttribute("href").slice(1)); if (d) d.open = true; }); });

  var slider = function (label, id, min, max, step, value) {
    return '<label class="row"><span>' + label + '</span><input type="range" id="' + id + '" min="' + min + '" max="' + max + '" step="' + step + '" value="' + value + '"><output></output></label>';
  };
  var W = {};

  W.field = function (box) {
    var n = +box.dataset.n, seeds = {};
    (box.dataset.seeds || "6 10 15").split(" ").forEach(function (s) { seeds[s] = 1; });
    box.innerHTML = '<div class="cells"></div><p class="sum" aria-live="polite"></p>';
    var cells = $(".cells", box), b = [];
    for (var k = 1; k <= n; k++) { var c = document.createElement("button"); c.type = "button"; c.textContent = k; c.dataset.k = k; cells.appendChild(c); b.push(c); }
    var gcd = function (x, y) { return y ? gcd(y, x % y) : x; };
    var draw = function () {
      var s = Object.keys(seeds).map(Number), ok = [], g = 0;
      s.forEach(function (x) { g = gcd(x, g); });
      for (var i = 1; i <= n; i++) ok[i] = !!seeds[i] || s.some(function (x) { return i > x && ok[i - x]; });
      b.forEach(function (c, i) {
        c.className = seeds[i + 1] ? "s" : ok[i + 1] ? "r" : "";
        c.setAttribute("aria-pressed", String(!!seeds[i + 1]));
        c.setAttribute("aria-label", (i + 1) + ", " + (seeds[i + 1] ? L("starting number", "número inicial") : ok[i + 1] ? L("reachable", "alcançável") : L("not reachable", "não alcançável")));
      });
      var last = 0; for (i = 1; i <= n; i++) if (!ok[i]) last = i;
      $(".sum", box).textContent = !s.length ? L("Choose at least one starting number.", "Escolha pelo menos um número inicial.")
        : g > 1 ? L("Only multiples of " + g + " can be reached.", "Só múltiplos de " + g + " podem ser alcançados.")
        : last === 0 ? L("Everything can be reached.", "Tudo pode ser alcançado.")
        : last < n - Math.min.apply(null, s) ? L("The last gap is " + last + ". Everything after it can be reached.", "A última lacuna é " + last + ". Depois dela, tudo pode ser alcançado.")
        : L("There are gaps up to the edge of the board.", "Há lacunas até a borda do quadro.");
    };
    cells.addEventListener("click", function (e) { var k = e.target.dataset.k; if (!k) return; if (seeds[k]) delete seeds[k]; else seeds[k] = 1; draw(); });
    draw();
  };

  W.dial = function (box) {
    var start = 0, pos = 0, turn = 0, path = [];
    var dots = [0, 1, 2, 3].map(function (i) { var a = i * Math.PI / 2; return '<circle cx="' + (60 + 44 * Math.sin(a)) + '" cy="' + (60 - 44 * Math.cos(a)) + '" r="11" fill="var(--bg)" stroke="var(--ink)" stroke-width="2"/><text x="' + (60 + 44 * Math.sin(a)) + '" y="' + (65 - 44 * Math.cos(a)) + '" text-anchor="middle" font-size="13" fill="var(--ink)">' + i + "</text>"; }).join("");
    box.innerHTML = "<h3>" + L("End where you started", "Termine onde começou") + '</h3><div class="dialbox"><svg viewBox="0 0 120 120" aria-hidden="true">' + dots + '<g class="hand"><path d="M60 60V34" stroke="var(--alt)" stroke-width="5" stroke-linecap="round"/></g><circle cx="60" cy="60" r="6" fill="var(--alt)"/></svg><div><p class="big" aria-live="polite"></p><p class="log"></p><div class="act"><button data-m="1">' + L("One forward", "Um à frente") + '</button><button data-m="-1">' + L("One back", "Um atrás") + '</button><button data-m="0">' + L("New start", "Novo começo") + "</button></div></div></div>";
    var draw = function () {
      $(".hand", box).style.transform = "rotate(" + turn * 90 + "deg)";
      var home = pos === start;
      $(".big", box).textContent = !path.length ? L("You start at " + start + ".", "Você começa em " + start + ".") : home ? L("Back at " + start + ". It works.", "De volta ao " + start + ". Funciona.") : L("At " + pos + ", not " + start + ". It fails.", "Em " + pos + ", não em " + start + ". Falha.");
      $(".log", box).textContent = path.length ? L("Moves: ", "Movimentos: ") + path.join(", ") : L("Try a single move, then both.", "Tente um movimento só, depois os dois.");
    };
    box.addEventListener("click", function (e) {
      var m = e.target.dataset.m; if (m === undefined) return; m = +m;
      if (!m) { start = (start + 1) % 4; turn += ((start - pos) % 4 + 4) % 4; pos = start; path = []; } else { pos = (pos + m + 4) % 4; turn += m; path.push(m > 0 ? L("forward", "à frente") : L("back", "atrás")); }
      draw();
    });
    draw();
  };

  W.chain = function (box) {
    box.innerHTML = "<h3>" + L("Set the chances and jump ahead", "Ajuste as chances e salte à frente") + "</h3>" + slider(L("p, from 0 to 1", "p, de 0 para 1"), "p", 0, 1, .01, .1) + slider(L("q, from 1 to 0", "q, de 1 para 0"), "q", 0, 1, .01, .2) + '<div class="live"></div><p class="big" aria-live="polite"></p>';
    var draw = function () {
      var p = +$("#p", box).value, q = +$("#q", box).value, l = 1 - p - q, pi = p + q ? p / (p + q) : 0, pts = [];
      $$("output", box).forEach(function (o, i) { o.textContent = num(i ? q : p, 2); });
      for (var n = 0; n <= 40; n++) pts.push([10 + n * 14.5, 130 - 120 * (p + q ? pi - Math.pow(l, n) * pi : 0)]);
      var y = 130 - 120 * pi;
      $(".live", box).innerHTML = '<svg viewBox="0 0 600 142" role="img" aria-label="' + L("Chance of state 1 over 40 steps", "Chance do estado 1 em 40 passos") + '"><line x1="0" x2="600" y1="130" y2="130" stroke="var(--line)"/><line x1="0" x2="600" y1="10" y2="10" stroke="var(--line)"/><line x1="0" x2="600" y1="' + y + '" y2="' + y + '" stroke="var(--alt)" stroke-dasharray="5 4" stroke-width="2"/><polyline points="' + pts.map(function (a) { return a[0].toFixed(1) + "," + a[1].toFixed(1); }).join(" ") + '" fill="none" stroke="var(--main)" stroke-width="2"/>' + pts.map(function (a) { return '<circle cx="' + a[0].toFixed(1) + '" cy="' + a[1].toFixed(1) + '" r="3" fill="var(--main)"/>'; }).join("") + "</svg>";
      $(".big", box).textContent = p + q === 0 ? L("Nothing ever changes.", "Nada muda.") : p + q === 2 ? L("It alternates forever around 0.5.", "Alterna para sempre em torno de 0,5.") : L("It settles at ", "Estabiliza em ") + num(pi, 3) + L(". After 1,000 steps: ", ". Depois de 1.000 passos: ") + num(pi - Math.pow(l, 1000) * pi, 3) + ".";
    };
    box.addEventListener("input", draw); draw();
  };

  W.euclid = function (box) {
    box.innerHTML = "<h3>" + L("Count the steps yourself", "Conte os passos") + '</h3><label class="row"><span>a</span><input type="number" id="a" min="1" max="999999999" value="1071"></label><label class="row"><span>b</span><input type="number" id="b" min="1" max="999999999" value="462"></label><p class="big" aria-live="polite"></p><p class="log"></p>';
    var draw = function () {
      var a = Math.floor(+$("#a", box).value), b = Math.floor(+$("#b", box).value), rows = [], sum = 0;
      if (!(a > 0 && b > 0 && a < 1e9 && b < 1e9)) { $(".big", box).textContent = L("Use whole numbers from 1 to 999,999,999.", "Use números inteiros de 1 a 999.999.999."); $(".log", box).textContent = ""; return; }
      while (b) { var k = Math.floor(a / b), r = a % b; rows.push(num(a) + " = " + num(k) + " × " + num(b) + " + " + num(r)); sum += k; a = b; b = r; }
      $(".big", box).textContent = L("Subtractions: ", "Subtrações: ") + num(sum) + L(". Divisions: ", ". Divisões: ") + num(rows.length) + ".";
      $(".log", box).innerHTML = rows.join("<br>") + "<br>" + L("Largest common divisor: ", "Maior divisor comum: ") + num(a);
    };
    box.addEventListener("input", draw); draw();
  };

  W.machines = function (box) {
    box.innerHTML = "<h3>" + L("The system stops when two of four fail", "O sistema para quando duas de quatro falham") + "</h3>" + slider(L("Each one fails", "Cada uma falha"), "f", -3, -1, .05, -2) + slider(L("Shared cause", "Causa comum"), "s", 0, 100, 1, 10) + '<p class="big" aria-live="polite"></p><p class="log"></p>';
    var draw = function () {
      var p = Math.pow(10, +$("#f", box).value), s = +$("#s", box).value / 100, r = 1 - p;
      var ind = 6 * p * p * r * r + 4 * p * p * p * r + p * p * p * p, all = s * p + (1 - s) * ind, o = $$("output", box);
      o[0].textContent = num(100 * p, 2) + "%"; o[1].textContent = num(100 * s) + "%";
      $(".big", box).textContent = L("Two or more down: ", "Duas ou mais fora: ") + num(100 * all, 4) + "%";
      $(".log", box).textContent = L("If they were independent: ", "Se fossem independentes: ") + num(100 * ind, 4) + "%. " + L("That is ", "São ") + num(all / ind, 1) + L(" times as likely.", " vezes a chance.");
    };
    box.addEventListener("input", draw); draw();
  };

  W.bound = function (box) {
    box.innerHTML = "<h3>" + L("What does a clean record tell you?", "O que um histórico limpo diz?") + "</h3>" + slider(L("Tests, none failed", "Testes, nenhum falhou"), "n", 0, 4, .02, 2) + '<p class="big" aria-live="polite"></p>';
    var draw = function () {
      var n = Math.round(Math.pow(10, +$("#n", box).value)), u = 100 * (1 - Math.pow(.05, 1 / n));
      $("output", box).textContent = num(n);
      $(".big", box).textContent = L("The failure rate could still be as high as ", "A taxa de falha ainda pode chegar a ") + num(u, u < 1 ? 3 : 2) + "%.";
    };
    box.addEventListener("input", draw); draw();
  };

  W.spring = function (box) {
    var TURNS = 4;
    box.innerHTML = "<h3>" + L("One spring, two recipes", "Uma mola, duas receitas") + "</h3>" + slider(L("Steps per turn", "Passos por volta"), "s", 12, 200, 1, 40) + '<div class="pair"><div><p>' + L("Old speed", "Velocidade antiga") + '</p><div class="live"></div><p class="big"></p></div><div><p>' + L("New speed", "Velocidade nova") + '</p><div class="live"></div><p class="big"></p></div></div><p class="log">' + L("Energy after " + TURNS + " turns, starting from 1. Each picture shows position and speed. The dashed circle is the true motion.", "Energia depois de " + TURNS + " voltas, começando em 1. Cada desenho mostra posição e velocidade. O círculo tracejado é o movimento real.") + "</p>";
    var draw = function () {
      var n = +$("#s", box).value, h = 2 * Math.PI / n, live = $$(".live", box), big = $$(".big", box);
      $("output", box).textContent = num(n);
      [0, 1].forEach(function (kind) {
        var q = 1, p = 0, d = "M100 60";
        for (var i = 0; i < n * TURNS; i++) {
          var a = p - h * q; q += h * (kind ? a : p); p = a;
          if (Math.abs(q) < 9 && Math.abs(p) < 9) d += "L" + (60 + 40 * q).toFixed(1) + " " + (60 - 40 * p).toFixed(1);
        }
        live[kind].innerHTML = '<svg viewBox="0 0 120 120" aria-hidden="true"><path d="' + d + '" fill="none" stroke="var(--' + (kind ? "main" : "alt") + ')" stroke-width="1"/><circle cx="60" cy="60" r="40" fill="none" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/></svg>';
        var e = q * q + p * p; big[kind].textContent = num(e, e < 100 ? 2 : 0);
      });
    };
    box.addEventListener("input", draw); draw();
  };

  W.coin = function (box) {
    box.innerHTML = "<h3>" + L("Bet on the next event", "Aposte no próximo evento") + "</h3>" + slider(L("Real chance", "Chance real"), "p", .01, .99, .01, .9) + slider(L("Chance you believe", "Chance em que você acredita"), "q", .01, .99, .01, .5) + '<div class="live"></div><p class="big" aria-live="polite"></p><p class="log"></p>';
    var lg = function (x) { return Math.log(x) / Math.LN2; };
    var draw = function () {
      var p = +$("#p", box).value, q = +$("#q", box).value, h = -p * lg(p) - (1 - p) * lg(1 - p), c = -p * lg(q) - (1 - p) * lg(1 - q), k = 600 / Math.max(3, c), o = $$("output", box);
      o[0].textContent = num(100 * p) + "%"; o[1].textContent = num(100 * q) + "%";
      $(".live", box).innerHTML = '<svg viewBox="0 0 600 34" aria-hidden="true"><rect width="' + (h * k).toFixed(1) + '" height="24" fill="var(--main)"/><rect x="' + (h * k).toFixed(1) + '" width="' + ((c - h) * k).toFixed(1) + '" height="24" fill="var(--alt)"/><path d="M' + k.toFixed(1) + ' 0V34" stroke="var(--ink)" stroke-width="2"/></svg>';
      $(".big", box).textContent = num(c, 3) + L(" bits per event", " bits por evento");
      $(".log", box).textContent = L("Unavoidable: ", "Inevitável: ") + num(h, 3) + L(". Paid for the wrong belief: ", ". Pago pela crença errada: ") + num(Math.max(0, c - h), 3) + L(". The vertical line marks 1 bit, the cost without compression.", ". A linha vertical marca 1 bit, o custo sem comprimir.");
    };
    box.addEventListener("input", draw); draw();
  };

  W.guess = function (box) {
    box.innerHTML = "<h3>" + L("Can the program guess your next key?", "O programa adivinha sua próxima tecla?") + '</h3><div class="act"><button data-k="0">A</button><button data-k="1">B</button><button data-k="r">' + L("Repeat AAB ten times", "Repetir AAB dez vezes") + '</button><button data-k="x">' + L("Start over", "Recomeçar") + '</button></div><p class="big" aria-live="polite"></p><p class="log"></p>';
    var seen, bits, cnt;
    // Each length of recent past keeps its own counts. The guesses are added with weights that follow the mistakes.
    var reset = function () { seen = []; bits = 0; cnt = [{}, {}, {}, {}]; w = [.3, .3, .3, .3]; }, w;
    var votes = function () { return cnt.map(function (c, i) { var k = seen.slice(seen.length - i).join(""); if (i > seen.length) return 0; var n = c[i ? k : ""] || [.4, .4]; return Math.log(n[1] / n[0]); }); };
    var chance = function (x) { var s = 0; x.forEach(function (v, i) { s += v * w[i]; }); return Math.min(.99, Math.max(.01, 1 / (1 + Math.exp(-s)))); };
    var add = function (y) {
      var x = votes(), p = chance(x);
      bits -= Math.log(y ? p : 1 - p) / Math.LN2;
      x.forEach(function (v, i) { w[i] += .15 * (y - p) * v; });
      cnt.forEach(function (c, i) { if (i > seen.length) return; var k = i ? seen.slice(seen.length - i).join("") : ""; (c[k] = c[k] || [.4, .4])[y]++; });
      seen.push(y);
    };
    var draw = function () {
      var p = seen.length ? chance(votes()) : .5;
      $(".big", box).textContent = L("Chance of B next: ", "Chance de vir B: ") + num(100 * p) + "%";
      $(".log", box).textContent = seen.length ? seen.slice(-40).map(function (y) { return y ? "B" : "A"; }).join("") + ". " + num(seen.length) + L(" keys stored in ", " teclas guardadas em ") + num(bits, 1) + L(" bits.", " bits.") : L("Press A and B. Try a pattern, then try to be random.", "Toque em A e B. Tente um padrão e depois tente ser aleatório.");
    };
    box.addEventListener("click", function (e) {
      var k = e.target.dataset.k; if (k === undefined) return;
      if (k === "x") reset(); else if (k === "r") for (var i = 0; i < 30; i++) add(i % 3 === 2 ? 1 : 0); else add(+k);
      draw();
    });
    reset(); draw();
  };

  // Interactive notation: one explanation at a time, at the level the reader chose
  var levelNow = "basic";
  try { if (localStorage.getItem("level") === "exact") levelNow = "exact"; } catch (e) { /* private mode */ }
  var boxes = $$(".fx");
  var setLevel = function (v, keep) {
    boxes.forEach(function (b) { b.dataset.level = v; $$("[data-level]", b).forEach(function (x) { x.setAttribute("aria-pressed", String(x.dataset.level === v)); }); });
    if (keep) try { localStorage.setItem("level", v); } catch (e) { /* private mode */ }
  };
  boxes.forEach(function (box) {
    var names = {}, items = $$(".fx-parts > div", box);
    items.forEach(function (d) { names[d.dataset.k] = $("dt", d).textContent.slice($(".sym", d).textContent.length).trim(); });
    var parts = $$(".fx-line [data-k]", box).map(function (s) {
      var b = document.createElement("button");
      b.type = "button"; b.dataset.k = s.dataset.k; while (s.firstChild) b.appendChild(s.firstChild);
      b.setAttribute("aria-label", b.textContent + ", " + names[s.dataset.k]);
      s.parentNode.replaceChild(b, s); return b;
    });
    var pick = function (k) {
      parts.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.k === k)); });
      items.forEach(function (d) { d.hidden = d.dataset.k !== k; });
    };
    $(".fx-line", box).addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) pick(b.dataset.k); });
    $(".fx-line", box).addEventListener("keydown", function (e) {
      var to = parts.indexOf(e.target) + (e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0);
      if (e.key.indexOf("Arrow") !== 0 || !parts[to] || parts[to] === e.target) return;
      parts[to].focus(); pick(parts[to].dataset.k); e.preventDefault();
    });
    $(".fx-levels", box).hidden = false;
    $(".fx-levels", box).addEventListener("click", function (e) { if (e.target.dataset.level) setLevel(e.target.dataset.level, true); });
    box.classList.add("live"); pick(parts[0].dataset.k);
  });
  setLevel(levelNow);

  $$("[data-widget]").forEach(function (b) { W[b.dataset.widget](b); });
})();
