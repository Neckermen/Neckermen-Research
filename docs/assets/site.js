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
    return '<label class="row"><span>' + label + '</span><input type="range" data-i="' + id + '" min="' + min + '" max="' + max + '" step="' + step + '" value="' + value + '"><output></output></label>';
  };
  var W = {};
  var calm = matchMedia("(prefers-reduced-motion: reduce)");
  var K = ["var(--main)", "var(--alt)"];
  // A scene on one side, what to do and what it means on the other
  var lab = function (box, title, task, scene, panel) {
    box.classList.add("lab");
    box.innerHTML = '<div class="stage">' + scene + '</div><div class="desk"><h3>' + title + '</h3><p class="task">' + task + "</p>" + panel + '<p class="big" aria-live="polite"></p><p class="log"></p></div>';
    var used = function () { box.dispatchEvent(new CustomEvent("used", { bubbles: true })); };
    box.addEventListener("click", function (e) { if (e.target.closest("button")) used(); });
    box.addEventListener("input", used);
  };
  // Counts from 0 to 1 in the given time. Readers who asked for less motion see the end at once. Returns a way to stop.
  var play = function (ms, frame, end) {
    if (calm.matches) { frame(1); if (end) end(); return function () {}; }
    var id, from;
    var tick = function (now) { from = from || now; var k = Math.min(1, (now - from) / ms); frame(k); if (k < 1) id = requestAnimationFrame(tick); else if (end) end(); };
    id = requestAnimationFrame(tick);
    return function () { cancelAnimationFrame(id); };
  };
  var btn = function (k, text, main) { return '<button type="button" data-k="' + k + '"' + (main ? ' class="main"' : "") + ">" + text + "</button>"; };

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
      // How many starting numbers it takes to reach each square. The wave follows that order.
      var far = [0];
      for (i = 1; i <= n; i++) far[i] = ok[i] ? 1 + s.reduce(function (m, x) { return i >= x && (i === x || ok[i - x]) ? Math.min(m, far[i - x]) : m; }, 99) : 0;
      b.forEach(function (c, i) {
        c.style.setProperty("--far", far[i + 1]);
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
    cells.addEventListener("click", function (e) { var k = e.target.dataset.k; if (!k) return; if (seeds[k]) delete seeds[k]; else seeds[k] = 1; draw(); wave(); });
    var wave = function () { cells.classList.remove("wave"); void cells.offsetWidth; cells.classList.add("wave"); };
    draw(); wave();
  };

  W.dial = function (box) {
    var C = 110, R = 74, start = 0, busy = false, done = {};
    var at = function (i, r) { var a = i * Math.PI / 2; return [C + r * Math.sin(a), C - r * Math.cos(a)]; };
    var tests = { f: [1], b: [-1], fb: [1, -1] };
    var name = { f: L("One forward", "Um à frente"), b: L("One back", "Um atrás"), fb: L("Forward, then back", "À frente e depois atrás") };
    var spots = [0, 1, 2, 3].map(function (i) { var p = at(i, R); return '<g class="spot"><rect x="' + (p[0] - 19) + '" y="' + (p[1] - 19) + '" width="38" height="38"/><text x="' + p[0] + '" y="' + (p[1] + 6) + '" text-anchor="middle">' + i + "</text></g>"; }).join("");
    lab(box, L("End where you started", "Termine onde começou"), L("The filled square is the start. A test passes only if the hand ends there.", "O quadrado cheio é o início. O teste só passa se o ponteiro terminar nele."),
      '<svg viewBox="0 0 220 220" role="img" aria-label="' + L("Dial with four positions", "Seletor de quatro posições") + '"><g class="trail"></g>' + spots + '<g class="hand"><path d="M110 110V66"/></g><circle class="hub" cx="110" cy="110" r="8"/></svg>',
      '<div class="act tests">' + Object.keys(tests).map(function (k) { return btn(k, "<span>" + name[k] + '</span><i class="seal"></i>'); }).join("") + "</div>" + '<div class="act quiet">' + btn("n", L("Change the start", "Mudar o início")) + "</div>");
    var hand = $(".hand", box), trail = $(".trail", box), big = $(".big", box), log = $(".log", box);
    var put = function (x) { hand.style.transform = "rotate(" + x * 90 + "deg)"; };
    var paint = function (end) {
      $$(".spot", box).forEach(function (s, i) { s.setAttribute("class", "spot" + (i === start ? " home" : "") + (i === end ? (end === start ? " ok" : " no") : "")); });
      $$(".tests button", box).forEach(function (b) { var v = done[b.dataset.k], s = $(".seal", b); s.className = "seal" + (v === undefined ? "" : v ? " ok" : " no"); s.textContent = v === undefined ? "" : v ? L("works", "funciona") : L("fails", "falha"); });
    };
    var arc = function (from, step, k, r) {
      var n = 14, d = "";
      for (var i = 0; i <= n; i++) { var p = at(from + step * k * i / n, r); d += (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1); }
      return '<path d="' + d + '" stroke="' + K[step > 0 ? 0 : 1] + '"/>';
    };
    var test = function (key) {
      var x = start, i = 0, old = "", steps = tests[key];
      busy = true; put(start); paint(); trail.innerHTML = ""; big.textContent = name[key] + "…"; log.textContent = "";
      var next = function () {
        if (i === steps.length) {
          var end = ((x % 4) + 4) % 4, ok = end === start; done[key] = ok; busy = false; paint(end);
          big.textContent = ok ? L("Ended at " + end + ", the start. It works.", "Terminou em " + end + ", no início. Funciona.") : L("Ended at " + end + ", not at " + start + ". It fails.", "Terminou em " + end + ", e não em " + start + ". Falha.");
          log.textContent = done.f === false && done.b === false && done.fb ? L("Two moves that fail alone work together. Change the start and test again: it is always so.", "Dois movimentos que falham sozinhos funcionam juntos. Mude o início e teste de novo: é sempre assim.") : L("Run the other tests to compare.", "Faça os outros testes para comparar.");
          return;
        }
        var s = steps[i], r = 34 + 10 * i;
        play(650, function (k) { put(x + s * k); trail.innerHTML = old + arc(x, s, k, r); }, function () { old += arc(x, s, 1, r); x += s; i++; next(); });
      };
      next();
    };
    box.addEventListener("click", function (e) {
      var b = e.target.closest("[data-k]"); if (!b || busy) return;
      if (b.dataset.k !== "n") return test(b.dataset.k);
      start = (start + 1) % 4; done = {}; trail.innerHTML = ""; put(start); paint(); big.textContent = L("The start is now " + start + ".", "O início agora é " + start + "."); log.textContent = L("Run the three tests again.", "Faça os três testes de novo.");
    });
    paint(); big.textContent = L("Run the three tests.", "Faça os três testes."); log.textContent = L("Start with the first one.", "Comece pelo primeiro.");
  };

  W.chain = function (box) {
    box.innerHTML = "<h3>" + L("Set the chances and jump ahead", "Ajuste as chances e salte à frente") + "</h3>" + slider(L("p, from 0 to 1", "p, de 0 para 1"), "p", 0, 1, .01, .1) + slider(L("q, from 1 to 0", "q, de 1 para 0"), "q", 0, 1, .01, .2) + '<div class="live"></div><p class="big" aria-live="polite"></p>';
    var draw = function () {
      var p = +$("[data-i=p]", box).value, q = +$("[data-i=q]", box).value, l = 1 - p - q, pi = p + q ? p / (p + q) : 0, pts = [];
      $$("output", box).forEach(function (o, i) { o.textContent = num(i ? q : p, 2); });
      for (var n = 0; n <= 40; n++) pts.push([10 + n * 14.5, 130 - 120 * (p + q ? pi - Math.pow(l, n) * pi : 0)]);
      var y = 130 - 120 * pi;
      $(".live", box).innerHTML = '<svg viewBox="0 0 600 142" role="img" aria-label="' + L("Chance of state 1 over 40 steps", "Chance do estado 1 em 40 passos") + '"><line x1="0" x2="600" y1="130" y2="130" stroke="var(--line)"/><line x1="0" x2="600" y1="10" y2="10" stroke="var(--line)"/><line x1="0" x2="600" y1="' + y + '" y2="' + y + '" stroke="var(--alt)" stroke-dasharray="5 4" stroke-width="2"/><polyline points="' + pts.map(function (a) { return a[0].toFixed(1) + "," + a[1].toFixed(1); }).join(" ") + '" fill="none" stroke="var(--main)" stroke-width="2"/>' + pts.map(function (a) { return '<circle cx="' + a[0].toFixed(1) + '" cy="' + a[1].toFixed(1) + '" r="3" fill="var(--main)"/>'; }).join("") + "</svg>";
      $(".big", box).textContent = p + q === 0 ? L("Nothing ever changes.", "Nada muda.") : p + q === 2 ? L("It alternates forever around 0.5.", "Alterna para sempre em torno de 0,5.") : L("It settles at ", "Estabiliza em ") + num(pi, 3) + L(". After 1,000 steps: ", ". Depois de 1.000 passos: ") + num(pi - Math.pow(l, 1000) * pi, 3) + ".";
    };
    box.addEventListener("input", draw); draw();
  };

  W.euclid = function (box) {
    box.innerHTML = "<h3>" + L("Count the steps yourself", "Conte os passos") + '</h3><label class="row"><span>a</span><input type="number" data-i="a" min="1" max="999999999" value="1071"></label><label class="row"><span>b</span><input type="number" data-i="b" min="1" max="999999999" value="462"></label><p class="big" aria-live="polite"></p><p class="log"></p>';
    var draw = function () {
      var a = Math.floor(+$("[data-i=a]", box).value), b = Math.floor(+$("[data-i=b]", box).value), rows = [], sum = 0;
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
      var p = Math.pow(10, +$("[data-i=f]", box).value), s = +$("[data-i=s]", box).value / 100, r = 1 - p;
      var ind = 6 * p * p * r * r + 4 * p * p * p * r + p * p * p * p, all = s * p + (1 - s) * ind, o = $$("output", box);
      o[0].textContent = num(100 * p, 2) + "%"; o[1].textContent = num(100 * s) + "%";
      $(".big", box).textContent = L("Two or more down: ", "Duas ou mais fora: ") + num(100 * all, 4) + "%";
      $(".log", box).textContent = L("If they were independent: ", "Se fossem independentes: ") + num(100 * ind, 4) + "%. " + L("That is ", "São ") + num(all / ind, 1) + L(" times as likely.", " vezes a chance.");
    };
    box.addEventListener("input", draw); draw();
  };

  W.bound = function (box) {
    var N = 100, rate = .02, tests = 0, stop = function () {}, order = [];
    for (var i = 0; i < N; i++) order.push(i * 37 % N);  // spreads the machines over the board, always the same way
    var many = function (r) { return num(1 / r); };
    lab(box, L("Can the tests find the defect?", "Os testes encontram o defeito?"), L("Each square is a machine. All 100 have the same hidden defect. Run the tests and count how many still look perfect.", "Cada quadrado é uma máquina. As 100 têm o mesmo defeito escondido. Rode os testes e conte quantas ainda parecem perfeitas."),
      '<div class="crowd" role="img"></div><p class="key"><span><i class="r"></i>' + L("still looks perfect", "ainda parece perfeita") + '</span><span><i class="s"></i>' + L("defect showed up", "o defeito apareceu") + "</span></p>",
      '<div class="act pick" role="group" aria-label="' + L("Hidden defect", "Defeito escondido") + '"><span>' + L("Fails 1 time in", "Falha 1 vez em") + "</span>" + [.1, .02, .01].map(function (r) { return btn(r, many(r)); }).join("") + '</div><div class="act">' + btn("go", L("Run 100 tests", "Rodar 100 testes"), 1) + "</div>" + slider(L("Tests on each machine", "Testes em cada máquina"), "n", 0, 300, 1, 0));
    var crowd = $(".crowd", box), cells = order.map(function () { return crowd.appendChild(document.createElement("i")); }), range = $("[data-i=n]", box);
    var draw = function () {
      var clean = 0;
      order.forEach(function (o, i) { var first = Math.log(1 - (o + .5) / N) / Math.log(1 - rate), ok = first > tests; clean += ok; cells[i].className = ok ? "r" : "s"; });
      range.value = tests; $("output", box).textContent = num(tests);
      $$(".pick button", box).forEach(function (b) { b.setAttribute("aria-pressed", String(+b.dataset.k === rate)); });
      crowd.setAttribute("aria-label", clean + L(" of 100 machines still look perfect", " de 100 máquinas ainda parecem perfeitas"));
      $(".big", box).textContent = !tests ? L("No test yet. All 100 look perfect.", "Nenhum teste ainda. As 100 parecem perfeitas.") : L("After " + tests + " tests, " + clean + " of the 100 defective machines still look perfect.", "Depois de " + tests + (tests > 1 ? " testes" : " teste") + ", " + clean + " das 100 máquinas com defeito ainda parecem perfeitas.");
      var u = tests ? 100 * (1 - Math.pow(.05, 1 / tests)) : 100;
      $(".log", box).textContent = !tests ? L("And every one of them has the defect.", "E todas elas têm o defeito.") : L("So a clean record of " + tests + " tests does not prove perfection. With 95% confidence, it only says that the failure rate is at most ", "Por isso, " + tests + " testes sem falha não provam perfeição. Com 95% de confiança, só dizem que a taxa de falha é de no máximo ") + num(u, u < 1 ? 3 : 2) + "%.";
    };
    range.addEventListener("input", function () { stop(); tests = +range.value; draw(); });
    box.addEventListener("click", function (e) {
      var b = e.target.closest("[data-k]"); if (!b) return; stop();
      if (b.dataset.k === "go") stop = play(2600, function (k) { tests = Math.round(100 * k); draw(); }); else { rate = +b.dataset.k; draw(); }
    });
    draw();
  };

  W.spring = function (box) {
    var TURNS = 6, FAR = 3, X = 190, U = 48, n = 40, stop = function () {}, run;
    var rail = function (k, name, how) {
      return '<div class="rail"><p><b>' + name + "</b> " + how + '</p><svg viewBox="0 0 350 74" aria-hidden="true"><path class="wall" d="M4 8V66"/><path class="floor" d="M4 66H346"/><path class="edge" d="M' + (X - U) + " 8V66M" + (X + U) + ' 8V66"/><path class="coil"/><rect class="mass" width="26" height="26" y="40" fill="' + K[k] + '"/></svg><div class="meter"><i></i></div><p class="en"></p></div>';
    };
    lab(box, L("One spring, two recipes", "Uma mola, duas receitas"), L("Both blocks swing without friction, so they should stay between the dashed lines forever.", "Os dois blocos balançam sem atrito, então deveriam ficar entre as linhas tracejadas para sempre."),
      rail(1, L("Recipe 1.", "Receita 1."), L("Moves with the old speed.", "Anda com a velocidade antiga.")) + rail(0, L("Recipe 2.", "Receita 2."), L("Moves with the speed just updated.", "Anda com a velocidade recém-atualizada.")),
      '<div class="act">' + btn("go", L("Let them swing", "Soltar as molas"), 1) + "</div>" + slider(L("Calculations per swing", "Contas por balanço"), "s", 12, 200, 1, 40));
    var svg = $$(".rail svg", box), bar = $$(".meter i", box), en = $$(".en", box), range = $("[data-i=s]", box);
    var solve = function () {
      n = +range.value; var h = 2 * Math.PI / n;
      run = [0, 1].map(function (kind) { var q = 1, p = 0, out = [[1, 1]]; for (var i = 0; i < n * TURNS; i++) { var a = p - h * q; q += h * (kind ? a : p); p = a; out.push([q, q * q + p * p]); } return out; });
    };
    var show = function (t) {
      run.forEach(function (r, k) {
        var f = t * (r.length - 1), i = Math.min(r.length - 2, Math.floor(f)), w = f - i, q = r[i][0] + (r[i + 1][0] - r[i][0]) * w, e = r[i][1] + (r[i + 1][1] - r[i][1]) * w;
        var out = Math.abs(q) > FAR, x = X + U * Math.max(-FAR, Math.min(FAR, q)), d = "M4 53";
        for (var z = 1; z < 14; z++) d += "L" + (4 + (x - 17) * z / 14).toFixed(1) + " " + (z % 2 ? 44 : 62);
        $(".coil", svg[k]).setAttribute("d", d + "L" + (x - 13).toFixed(1) + " 53"); $(".mass", svg[k]).setAttribute("x", (x - 13).toFixed(1));
        svg[k].classList.toggle("out", out);
        bar[k].style.width = Math.min(100, 10 * e) + "%"; bar[k].className = k ? "" : "s";
        en[k].textContent = L("Energy: ", "Energia: ") + num(e, e < 100 ? 1 : 0) + L(e < 1.12 && e > .9 ? ", about the same as at the start" : " times the start", e < 1.12 && e > .9 ? ", quase igual à do início" : " vezes a do início") + (out ? L(". Off the rail!", ". Saiu do trilho!") : "");
      });
    };
    var rest = function () { solve(); show(0); $(".big", box).textContent = L("At rest, with energy 1.", "Paradas, com energia 1."); $(".log", box).textContent = L("Release them and watch the magenta bar.", "Solte e observe a barra magenta."); };
    var go = function () {
      stop(); solve(); $(".big", box).textContent = L("Swinging…", "Balançando…"); $(".log", box).textContent = "";
      stop = play(TURNS * 1700, show, function () {
        var e = run[0][run[0].length - 1][1];
        $(".big", box).textContent = L("After " + TURNS + " swings, recipe 1 has " + num(e, e < 100 ? 1 : 0) + " times the energy.", "Depois de " + TURNS + " balanços, a receita 1 tem " + num(e, e < 100 ? 1 : 0) + " vezes a energia.");
        $(".log", box).textContent = L("Nobody pushed it. The energy came from the calculation itself. With more calculations per swing it grows more slowly, but it never stops growing.", "Ninguém empurrou. A energia veio da própria conta. Com mais contas por balanço ela cresce mais devagar, mas nunca para de crescer.");
      });
    };
    range.addEventListener("input", function () { stop(); $("output", box).textContent = range.value; rest(); });
    box.addEventListener("click", function (e) { if (e.target.closest("[data-k=go]")) go(); });
    $("output", box).textContent = "40"; rest();
  };

  W.coin = function (box) {
    var DAYS = 20, lg = function (x) { return Math.log(x) / Math.LN2; }, rainy = {};
    var tape = function (cls, name) { return '<div class="tape"><p>' + name + ' <b></b></p><div class="' + cls + '">' + Array(DAYS + 1).join("<i></i>") + "</div></div>"; };
    lab(box, L("A diary of 20 days", "Um diário de 20 dias"), L("You write down whether each day was sunny or rainy. Days you expected take little space. Surprises take a lot.", "Você anota se cada dia foi de sol ou de chuva. O dia que você esperava ocupa pouco espaço. A surpresa ocupa muito."),
      tape("t0", L("Without guessing: 1 space per day.", "Sem palpite: 1 espaço por dia.")) + tape("t1", L("With your guess.", "Com o seu palpite.")) + tape("t2", L("With the perfect guess.", "Com o palpite perfeito.")) + '<p class="key"><span><i class="sun"></i>' + L("sun", "sol") + '</span><span><i class="rain"></i>' + L("rain", "chuva") + "</span></p>",
      slider(L("Sunny days in this city", "Dias de sol nesta cidade"), "p", .05, .95, .05, .9) + slider(L("How many you think there are", "Quantos você acha que são"), "q", .05, .95, .05, .5));
    var draw = function () {
      var p = +$("[data-i=p]", box).value, q = +$("[data-i=q]", box).value, sun = Math.round(p * DAYS), rain = DAYS - sun, o = $$("output", box);
      o[0].textContent = sun + L(" of 20", " de 20"); o[1].textContent = Math.round(q * DAYS) + L(" of 20", " de 20");
      var cost = function (b) { return -sun * lg(b) - rain * lg(1 - b); }, mine = cost(q), best = cost(p), wide = Math.max(DAYS, mine);
      [null, q, p].forEach(function (b, k) {
        var row = $(".t" + k, box);
        $$("i", row).forEach(function (d, i) { var wet = Math.floor((i + 1) * rain / DAYS) > Math.floor(i * rain / DAYS); d.className = wet ? "rain" : "sun"; d.style.width = 100 * (b === null ? 1 : -lg(wet ? 1 - b : b)) / wide + "%"; });
        $("b", row.parentNode).textContent = num(b === null ? DAYS : k === 1 ? mine : best, b === null ? 0 : 1) + L(" spaces", " espaços");
      });
      var gain = DAYS - mine;
      $(".big", box).textContent = Math.abs(p - q) < .01 ? (Math.abs(gain) < .05 ? L("Half sun, half rain: no guess saves space.", "Metade sol, metade chuva: nenhum palpite economiza espaço.") : L("Perfect guess. You saved ", "Palpite perfeito. Você economizou ") + num(gain, 1) + L(" spaces.", " espaços.")) : gain > .05 ? L("You saved ", "Você economizou ") + num(gain, 1) + L(" spaces.", " espaços.") : gain < -.05 ? L("Your guess was so wrong that the diary grew by ", "Seu palpite errou tanto que o diário cresceu ") + num(-gain, 1) + L(" spaces.", " espaços.") : L("You saved nothing yet. Move the second control.", "Você ainda não economizou nada. Mova o segundo controle.");
      $(".log", box).textContent = L("One space is one bit: the answer to one yes or no question. On average, your diary uses ", "Um espaço é um bit: a resposta a uma pergunta de sim ou não. Em média, seu diário gasta ") + num(mine / DAYS, 3) + L(" bits per day.", " bit por dia.");
    };
    box.addEventListener("input", draw); draw();
  };

  W.guess = function (box) {
    lab(box, L("Try to fool the program", "Tente enganar o programa"), L("Before each key, the program bets on which one you will press. Blue means it got it right.", "Antes de cada tecla, o programa aposta em qual você vai apertar. Azul quer dizer que ele acertou."),
      '<div class="keys" role="img"></div><p class="look"></p><div class="sure"><span>A</span><div><i></i></div><span>B</span></div><p class="en"></p>',
      '<div class="act pads">' + btn("0", "A") + btn("1", "B") + '</div><div class="act quiet">' + btn("r", L("Type the pattern AAB for me", "Digitar o padrão AAB para mim")) + btn("z", L("Type at random for me", "Digitar ao acaso para mim")) + btn("x", L("Start over", "Recomeçar")) + "</div>");
    var hits = [], timer;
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
      var p = seen.length ? chance(votes()) : .5, good = hits.filter(Boolean).length, tape = $(".keys", box), from = Math.max(0, seen.length - 40), left = seen.length >= 3;
      tape.innerHTML = seen.slice(from).map(function (y, i) { i += from; return '<i class="' + (hits[i] ? "r" : "s") + (left && i >= seen.length - 3 ? " clue" : "") + (i === seen.length - 1 ? " new" : "") + '">' + (y ? "B" : "A") + "</i>"; }).join("") + '<i class="next">?</i>';
      tape.setAttribute("aria-label", seen.length ? L("Keys: ", "Teclas: ") + seen.slice(from).map(function (y) { return y ? "B" : "A"; }).join(" ") : L("No key yet", "Nenhuma tecla ainda"));
      $(".look", box).textContent = left ? L("The outlined keys are the clue it uses now.", "As teclas contornadas são a pista que ele usa agora.") : L("Press a few keys to give it a clue.", "Aperte algumas teclas para dar uma pista a ele.");
      $(".sure i", box).style.left = 100 * p + "%";
      $(".sure + .en", box).textContent = Math.abs(p - .5) < .04 ? L("Next key: it has no idea.", "Próxima tecla: ele não faz ideia.") : L("Next key: it bets on ", "Próxima tecla: ele aposta em ") + (p > .5 ? "B" : "A") + L(", ", ", com ") + num(100 * Math.max(p, 1 - p)) + L("% sure.", "% de certeza.");
      $(".big", box).textContent = seen.length ? L("It guessed ", "Ele acertou ") + good + L(" of ", " de ") + seen.length + L(" keys.", seen.length > 1 ? " teclas." : " tecla.") : L("Press A or B.", "Aperte A ou B.");
      $(".log", box).textContent = seen.length < 12 ? L("Try a pattern. Then try to be unpredictable.", "Tente um padrão. Depois tente ser imprevisível.") : bits < .8 * seen.length ? L("What is easy to guess is cheap to store: " + seen.length + " keys fit in ", "O que é fácil de adivinhar é barato de guardar: " + seen.length + " teclas couberam em ") + num(bits, 0) + L(" bits.", " bits.") : L("It cannot find a pattern, so it saves almost nothing: " + seen.length + " keys took ", "Ele não acha padrão, então quase não economiza: " + seen.length + " teclas gastaram ") + num(bits, 0) + L(" bits.", " bits.");
    };
    var key = function (y) { var p = seen.length ? chance(votes()) : .5; hits.push(p > .5 ? y === 1 : p < .5 ? y === 0 : false); add(y); draw(); };
    box.addEventListener("click", function (e) {
      var b = e.target.closest("[data-k]"); if (!b) return; var k = b.dataset.k; clearInterval(timer);
      if (k === "x") { reset(); hits = []; return draw(); }
      if (k === "0" || k === "1") return key(+k);
      var left = 30, next = function () { key(k === "r" ? (left % 3 === 1 ? 1 : 0) : Math.random() < .5 ? 0 : 1); if (!--left) clearInterval(timer); };
      if (calm.matches) while (left) next(); else timer = setInterval(next, 140);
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

  // Learning page: guess first, then try. The list of experiments fills as they are used.
  $$(".predict").forEach(function (box) {
    var right = +box.dataset.right, list = $("ul", box), say = document.createElement("p");
    say.className = "verdict"; say.setAttribute("aria-live", "polite"); box.appendChild(say);
    $$("li", list).forEach(function (li, i) {
      var b = document.createElement("button"); b.type = "button"; b.textContent = li.textContent; li.textContent = ""; li.appendChild(b);
      b.addEventListener("click", function () {
        $$("button", list).forEach(function (x, j) { x.className = j === i ? (j + 1 === right ? "ok" : "no") : ""; x.setAttribute("aria-pressed", String(j === i)); });
        say.textContent = i + 1 === right ? L("That is it. See it happen below.", "É isso. Veja acontecer logo abaixo.") : L("Not quite. Try it below and find out why.", "Não é bem assim. Experimente logo abaixo e descubra por quê.");
      });
    });
  });
  var course = $(".course .toc");
  if (course) {
    var seenNow = {}; try { seenNow = JSON.parse(localStorage.getItem("course")) || {}; } catch (e) { /* private mode */ }
    var labs = $$(".sec").filter(function (s) { return $("[data-widget]", s); }), count = document.createElement("p"); count.className = "count"; course.appendChild(count);
    var tally = function () {
      var k = 0;
      labs.forEach(function (s, i) { var a = $$("a", course)[i], w = $("[data-widget]", s).dataset.widget; a.classList.add("lesson"); a.classList.toggle("did", !!seenNow[w]); k += !!seenNow[w]; });
      count.textContent = k + L(" of " + labs.length + " tried", " de " + labs.length + " experimentados");
    };
    document.addEventListener("used", function (e) { seenNow[e.target.dataset.widget] = 1; try { localStorage.setItem("course", JSON.stringify(seenNow)); } catch (x) { /* private mode */ } tally(); });
    tally();
  }

  // Figures are drawn from left to right the first time they are seen
  if ("IntersectionObserver" in window && !calm.matches) {
    var eye = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("seen"); eye.unobserve(e.target); } }); }, { threshold: .25 });
    $$(".chart").forEach(function (c) { c.classList.add("wait"); eye.observe(c); });
  }
})();
