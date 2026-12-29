/* The playable test on /spatial-reasoning-test/. No tracking: results stay in the browser tab. */
(function (root) {
  "use strict";
  var DIRS = { R: [1, 0], L: [-1, 0], D: [0, 1], U: [0, -1] };

  /* ---------- Rules (pure functions, also used by _src/check_test.js) ---------- */
  function parse(p) {
    var grid = p.g.map(function (r) { return r.split(" "); });
    var s, e;
    grid.forEach(function (row, y) { row.forEach(function (v, x) { if (v === "S") s = [x, y]; if (v === "E") e = [x, y]; }); });
    return { p: p, grid: grid, start: s, end: e, cols: p.w * 2 + 1, rows: p.h * 2 + 1 };
  }
  function key(x, y) { return x + "," + y; }
  function walkable(b, x, y) {
    return x >= 0 && y >= 0 && x < b.cols && y < b.rows && !(x % 2 && y % 2) && b.grid[y][x] !== "G";
  }
  function encode(path) {
    var out = "";
    for (var i = 1; i < path.length; i++) {
      var dx = path[i][0] - path[i - 1][0], dy = path[i][1] - path[i - 1][1];
      out += dx > 0 ? "R" : dx < 0 ? "L" : dy > 0 ? "D" : "U";
    }
    return out;
  }
  function decode(b, str) {
    var x = b.start[0], y = b.start[1], path = [[x, y]];
    str.split("").forEach(function (c) { x += DIRS[c][0]; y += DIRS[c][1]; path.push([x, y]); });
    return path;
  }
  function isSolution(b, path) { return b.p.sol.indexOf(encode(path)) !== -1; }
  function regions(b, on) {
    var seen = {}, out = [];
    for (var j = 0; j < b.p.h; j++) for (var i = 0; i < b.p.w; i++) {
      if (seen[key(i, j)]) continue;
      var stack = [[i, j]], region = [];
      seen[key(i, j)] = true;
      while (stack.length) {
        var c = stack.pop();
        region.push(c);
        Object.keys(DIRS).forEach(function (d) {
          var nx = c[0] + DIRS[d][0], ny = c[1] + DIRS[d][1];
          if (nx < 0 || ny < 0 || nx >= b.p.w || ny >= b.p.h || seen[key(nx, ny)]) return;
          if (on[key(2 * c[0] + 1 + DIRS[d][0], 2 * c[1] + 1 + DIRS[d][1])]) return;
          seen[key(nx, ny)] = true;
          stack.push([nx, ny]);
        });
      }
      out.push(region);
    }
    return out;
  }
  /* Names the first broken rule in plain words. The verdict itself comes from the stored solutions. */
  function brokenRule(b, path) {
    var on = {};
    path.forEach(function (c) { on[key(c[0], c[1])] = true; });
    var missed = 0, badTri = 0;
    b.grid.forEach(function (row, y) {
      row.forEach(function (v, x) {
        if (v === "." && !on[key(x, y)]) missed++;
        if (/^[ABCD]-/.test(v)) {
          var touched = 0;
          Object.keys(DIRS).forEach(function (d) { if (on[key(x + DIRS[d][0], y + DIRS[d][1])]) touched++; });
          if (touched !== v.charCodeAt(0) - 64) badTri++;
        }
      });
    });
    if (missed) return missed === 1 ? "The line misses a dot." : "The line misses " + missed + " dots.";
    if (badTri) return "A triangle cell has the wrong number of sides touched by the line.";
    var text = null;
    regions(b, on).forEach(function (region) {
      var cells = region.map(function (c) { return b.grid[2 * c[1] + 1][2 * c[0] + 1]; });
      var stones = {}, colours = {};
      cells.forEach(function (v) {
        if (v === "N") return;
        var c = v.split("-")[1];
        colours[c] = (colours[c] || 0) + 1;
        if (v[0] === "o") stones[c] = true;
      });
      if (Object.keys(stones).length > 1) text = text || "Stones of different colours share a region.";
      cells.forEach(function (v) {
        if (v[0] === "*" && colours[v.split("-")[1]] !== 2) text = text || "A star is not paired with exactly one symbol of its colour.";
      });
    });
    return text || "A shape does not fit the region around it.";
  }
  var logic = { parse: parse, decode: decode, encode: encode, isSolution: isSolution, brokenRule: brokenRule, walkable: walkable };
  if (typeof module !== "undefined" && module.exports) { module.exports = logic; return; }

  /* ---------- Drawing ---------- */
  var NS = "http://www.w3.org/2000/svg", U = 50, PAD = 46;
  var COLOURS = { R: "#e5534b", G: "#2f9e44", B: "#1c4fd6", Y: "#ecc94b", W: "#ffffff", K: "#1f2523", P: "#9b51e0", O: "#f2994a" };
  function el(name, attrs, parent) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function px(v) { return PAD + v * U; }
  function starPoints(cx, cy) {
    var pts = [];
    for (var i = 0; i < 16; i++) {
      var r = i % 2 ? 10 : 19, a = Math.PI * i / 8;
      pts.push((cx + r * Math.sin(a)).toFixed(1) + "," + (cy - r * Math.cos(a)).toFixed(1));
    }
    return pts.join(" ");
  }
  function symbol(g, b, v, x, y) {
    var cx = px(x), cy = px(y), parts = v.split("-"), fill = COLOURS[parts[1]] || "#1f2523";
    var edge = { fill: fill, stroke: "rgba(10,30,26,.55)", "stroke-width": 1.5, "stroke-linejoin": "round" };
    function add(name, a) { for (var k in edge) a[k] = edge[k]; el(name, a, g); }
    if (parts[0] === "o") add("rect", { x: cx - 15, y: cy - 15, width: 30, height: 30, rx: 8 });
    else if (parts[0] === "*") add("polygon", { points: starPoints(cx, cy) });
    else if (parts[0] === "P") {
      var m = b.p.poly[parts[2]], cells = [];
      m.forEach(function (row, j) { row.forEach(function (q, i) { if (q) cells.push([i, j]); }); });
      var xs = cells.map(function (c) { return c[0]; }), ys = cells.map(function (c) { return c[1]; });
      var x0 = Math.min.apply(0, xs), y0 = Math.min.apply(0, ys), w = Math.max.apply(0, xs) - x0 + 1, h = Math.max.apply(0, ys) - y0 + 1;
      cells.forEach(function (c) { add("rect", { x: cx + (c[0] - x0 - w / 2) * 14 + 1, y: cy + (c[1] - y0 - h / 2) * 14 + 1, width: 12, height: 12, rx: 1.5 }); });
    } else {
      var n = parts[0].charCodeAt(0) - 64;
      for (var t = 0; t < n; t++) {
        var tx = cx + (t - (n - 1) / 2) * 19;
        add("polygon", { points: (tx - 8) + "," + (cy + 7) + " " + tx + "," + (cy - 8) + " " + (tx + 8) + "," + (cy + 7) });
      }
    }
  }
  function exitTip(b) {
    var x = b.end[0], y = b.end[1];
    if (x === 0) return [-26, 0];
    if (x === b.cols - 1) return [26, 0];
    return y === 0 ? [0, -26] : [0, 26];
  }
  function drawBoard(svg, b) {
    svg.textContent = "";
    var W = PAD * 2 + (b.cols - 1) * U, H = PAD * 2 + (b.rows - 1) * U;
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    var g = el("g", {}, svg), x, y;
    for (y = 1; y < b.rows; y += 2) for (x = 1; x < b.cols; x += 2) el("rect", { x: px(x) - 37, y: px(y) - 37, width: 74, height: 74, rx: 5, fill: "#00a07a" }, g);
    var track = { stroke: "#4a5f5b", "stroke-width": 18, "stroke-linecap": "round" };
    function line(x1, y1, x2, y2, butt) {
      el("line", { x1: x1, y1: y1, x2: x2, y2: y2, stroke: track.stroke, "stroke-width": 18, "stroke-linecap": butt ? "butt" : "round" }, g);
    }
    for (y = 0; y < b.rows; y++) for (x = 0; x < b.cols; x++) {
      if ((x % 2) === (y % 2)) continue;
      var hor = x % 2 === 1, a = hor ? [px(x - 1), px(y)] : [px(x), px(y - 1)], z = hor ? [px(x + 1), px(y)] : [px(x), px(y + 1)];
      if (b.grid[y][x] === "G") {
        line(a[0], a[1], a[0] + (hor ? 32 : 0), a[1] + (hor ? 0 : 32), true);
        line(z[0], z[1], z[0] - (hor ? 32 : 0), z[1] - (hor ? 0 : 32), true);
      } else line(a[0], a[1], z[0], z[1]);
    }
    for (y = 0; y < b.rows; y += 2) for (x = 0; x < b.cols; x += 2) el("circle", { cx: px(x), cy: px(y), r: 9, fill: track.stroke }, g);
    var tip = exitTip(b);
    line(px(b.end[0]), px(b.end[1]), px(b.end[0]) + tip[0], px(b.end[1]) + tip[1]);
    el("circle", { cx: px(b.start[0]), cy: px(b.start[1]), r: 21, fill: track.stroke }, g);
    b.grid.forEach(function (row, yy) {
      row.forEach(function (v, xx) { if (xx % 2 && yy % 2 && v !== "N") symbol(g, b, v, xx, yy); });
    });
    var path = el("path", { class: "t-line", fill: "none", stroke: "#fff", "stroke-width": 18, "stroke-linecap": "round", "stroke-linejoin": "round" }, svg);
    var head = el("circle", { class: "t-head", r: 21, fill: "#fff", cx: px(b.start[0]), cy: px(b.start[1]) }, svg);
    var dots = el("g", { "pointer-events": "none" }, svg);
    b.grid.forEach(function (row, yy) {
      row.forEach(function (v, xx) { if (v === ".") el("circle", { cx: px(xx), cy: px(yy), r: 6.5, fill: "#111" , stroke: "#fff", "stroke-width": 1.5 }, dots); });
    });
    return { path: path, head: head, tip: tip };
  }

  /* ---------- The test ---------- */
  var RULES = {
    ".": ["dot", "Dots", "The line must pass through every dot."],
    G: ["gap", "Gaps", "The line cannot cross a gap."],
    o: ["stone", "Stones", "The line must keep stones of different colours in separate regions."],
    "*": ["star", "Stars", "Each star shares its region with exactly one other symbol of its colour."],
    A: ["triangle", "Triangles", "The number of triangles is the number of sides of that cell the line must touch."],
    P: ["poly", "Shapes", "The region around a shape must have exactly that shape. It cannot be turned or mirrored. Two shapes in one region add up."]
  };
  var $ = function (id) { return document.getElementById(id); };
  var svg = $("t-board"), state = null, data = null, rates = window.SPARC_RATES;

  function pickSet() {
    return [1, 2, 3, 4, 5].map(function (lv) { return data[lv][Math.floor(Math.random() * data[lv].length)]; });
  }
  function start() {
    state = { set: pickSet(), i: 0, results: [] };
    $("t-result").hidden = true;
    $("t-play").hidden = false;
    load();
  }
  function load() {
    var b = parse(state.set[state.i]);
    state.b = b;
    svg.dataset.id = b.p.id;
    state.line = [b.start.slice()];
    state.tries = 0;
    state.done = false;
    state.t0 = null;
    state.ui = drawBoard(svg, b);
    svg.classList.remove("is-right", "is-wrong");
    $("t-step").textContent = "Puzzle " + (state.i + 1) + " of 5 (level " + (state.i + 1) + ")";
    message("Draw a line from the large circle to the exit.");
    $("t-next").hidden = true;
    $("t-skip").hidden = false;
    $("t-undo").disabled = false;
    var kinds = {}, list = $("t-rules");
    b.grid.forEach(function (r) { r.forEach(function (v) { if (!/^[+NSE]$/.test(v)) kinds[/^[ABCD]-/.test(v) ? "A" : v[0]] = true; }); });
    list.textContent = "";
    Object.keys(RULES).forEach(function (k) {
      if (!kinds[k]) return;
      var li = document.createElement("li"), img = new Image(56, 56), div = document.createElement("div"), s = document.createElement("strong");
      img.src = "/graphics/images/rules/" + RULES[k][0] + ".png";
      img.alt = "";
      s.textContent = RULES[k][1];
      div.appendChild(s);
      div.appendChild(document.createTextNode(" " + RULES[k][2]));
      li.appendChild(img);
      li.appendChild(div);
      list.appendChild(li);
    });
    render();
  }
  function message(text) { $("t-msg").textContent = text; }
  function atEnd() { var h = state.line[state.line.length - 1]; return h[0] === state.b.end[0] && h[1] === state.b.end[1]; }
  function render() {
    var d = state.line.map(function (c, i) { return (i ? "L" : "M") + px(c[0]) + " " + px(c[1]); }).join(" ");
    var end = atEnd() && state.line.length > 1;
    if (end) d += " L" + (px(state.b.end[0]) + state.ui.tip[0]) + " " + (px(state.b.end[1]) + state.ui.tip[1]);
    state.ui.path.setAttribute("d", d);
    $("t-check").disabled = !end || state.done;
  }
  /* Straight move from the head to a lattice point; going back over the line removes it. */
  function moveTo(x, y) {
    if (state.done) return;
    var line = state.line;
    for (var i = 0; i < line.length; i++) if (line[i][0] === x && line[i][1] === y) { line.length = i + 1; return changed(); }
    var h = line[line.length - 1];
    if ((h[0] !== x) === (h[1] !== y)) return;
    var dx = Math.sign(x - h[0]), dy = Math.sign(y - h[1]), add = [], cx = h[0], cy = h[1];
    if (atEnd() && line.length > 1) return;
    while (cx !== x || cy !== y) {
      cx += dx; cy += dy;
      var used = line.some(function (c) { return c[0] === cx && c[1] === cy; });
      if (!walkable(state.b, cx, cy) || used) break;
      add.push([cx, cy]);
      if (cx === state.b.end[0] && cy === state.b.end[1]) break;
    }
    // Stop on a node or the exit, never halfway along an edge.
    while (add.length) {
      var l = add[add.length - 1];
      if ((l[0] % 2 === 0 && l[1] % 2 === 0) || (l[0] === state.b.end[0] && l[1] === state.b.end[1])) break;
      add.pop();
    }
    if (!add.length) return;
    state.line = line.concat(add);
    changed();
  }
  function changed() {
    if (!state.t0) state.t0 = Date.now();
    svg.classList.remove("is-wrong");
    render();
    message(atEnd() ? "You reached the exit. Check your line." : "Keep going to the exit. Move back along the line to undo.");
  }
  function key2(dir) {
    var h = state.line[state.line.length - 1], d = DIRS[dir], prev = state.line[state.line.length - 2];
    if (prev && prev[0] === h[0] + d[0] && prev[1] === h[1] + d[1]) return undo();
    var x = h[0] + d[0], y = h[1] + d[1];
    if ((x % 2 || y % 2) && !(x === state.b.end[0] && y === state.b.end[1])) { x += d[0]; y += d[1]; }
    moveTo(x, y);
  }
  function undo() {
    if (state.done || state.line.length < 2) return;
    do { state.line.pop(); var h = state.line[state.line.length - 1]; } while (state.line.length > 1 && (h[0] % 2 || h[1] % 2));
    changed();
  }
  function check() {
    if (state.done || !atEnd()) return;
    state.tries++;
    if (isSolution(state.b, state.line)) {
      svg.classList.add("is-right");
      finish(state.tries === 1 ? "first" : "later");
      message(state.tries === 1 ? "Solved on the first try." : "Solved after " + state.tries + " tries.");
    } else {
      svg.classList.add("is-wrong");
      message(brokenRule(state.b, state.line) + " Move back and try again.");
    }
  }
  function finish(how) {
    state.done = true;
    state.results.push({ how: how, s: state.t0 ? Math.round((Date.now() - state.t0) / 1000) : null });
    $("t-check").disabled = true;
    $("t-undo").disabled = true;
    $("t-skip").hidden = true;
    $("t-next").hidden = false;
    $("t-next").textContent = state.i === 4 ? "See your result" : "Next puzzle";
    $("t-next").focus({ preventScroll: true });
  }
  function skip() {
    if (state.done) return;
    state.line = decode(state.b, state.b.p.sol[0]);
    render();
    finish("no");
    message("This is one valid solution.");
  }
  function next() {
    if (state.i < 4) { state.i++; load(); return; }
    var first = state.results.filter(function (r) { return r.how === "first"; }).length;
    var solved = state.results.filter(function (r) { return r.how !== "no"; }).length;
    $("t-play").hidden = true;
    $("t-result").hidden = false;
    $("t-score").textContent = "You solved " + solved + " of 5, " + first + " on the first try.";
    var body = $("t-table").tBodies[0];
    body.textContent = "";
    state.results.forEach(function (r, i) {
      var tr = body.insertRow(), lv = String(i + 1);
      [lv, { first: "Solved, first try", later: "Solved, later try", no: "Not solved" }[r.how], r.how === "no" || r.s === null ? "–" : r.s + " s",
        rates.human[lv].toFixed(1) + "%", rates.best[lv].toFixed(1) + "%", rates.paper[lv].toFixed(1) + "%"].forEach(function (v, c) {
        var td = tr.insertCell();
        td.textContent = v;
        if (c > 1) td.className = "num";
      });
    });
    $("t-share").dataset.text = "I solved " + solved + " of 5 SPaRC spatial reasoning puzzles, " + first + " on the first try. " +
      rates.bestName + " averages " + rates.bestOfFive + " of 5. https://sparc.gipplab.org/spatial-reasoning-test/";
    $("t-score").focus({ preventScroll: true });
    $("t-result").scrollIntoView({ block: "nearest" });
  }

  function pointAt(e) {
    var r = svg.getScreenCTM(), pt = new DOMPoint(e.clientX, e.clientY).matrixTransform(r.inverse());
    var x = Math.round((pt.x - PAD) / U), y = Math.round((pt.y - PAD) / U), b = state.b;
    x = Math.max(0, Math.min(b.cols - 1, x));
    y = Math.max(0, Math.min(b.rows - 1, y));
    if (x === b.end[0] && y === b.end[1]) return [x, y];
    // Snap edge midpoints and cells to the nearest node.
    var nx = Math.max(0, Math.min(b.cols - 1, 2 * Math.round((pt.x - PAD) / U / 2)));
    var ny = Math.max(0, Math.min(b.rows - 1, 2 * Math.round((pt.y - PAD) / U / 2)));
    if (x === b.start[0] && y === b.start[1]) return [x, y];
    return [nx, ny];
  }
  var dragging = false;
  svg.addEventListener("pointerdown", function (e) { if (!state) return; dragging = true; svg.setPointerCapture(e.pointerId); var p = pointAt(e); moveTo(p[0], p[1]); });
  svg.addEventListener("pointermove", function (e) { if (!dragging) return; var p = pointAt(e); moveTo(p[0], p[1]); });
  ["pointerup", "pointercancel"].forEach(function (n) { svg.addEventListener(n, function () { dragging = false; }); });
  svg.addEventListener("keydown", function (e) {
    var d = { ArrowRight: "R", ArrowLeft: "L", ArrowDown: "D", ArrowUp: "U" }[e.key];
    if (d) { e.preventDefault(); key2(d); }
    else if (e.key === "Backspace") { e.preventDefault(); undo(); }
    else if (e.key === "Enter") { e.preventDefault(); check(); }
  });
  $("t-check").addEventListener("click", check);
  $("t-undo").addEventListener("click", undo);
  $("t-skip").addEventListener("click", skip);
  $("t-next").addEventListener("click", next);
  $("t-again").addEventListener("click", start);
  $("t-share").addEventListener("click", function () {
    var btn = this;
    navigator.clipboard.writeText(btn.dataset.text).then(function () {
      btn.textContent = "Copied";
      setTimeout(function () { btn.textContent = "Copy result"; }, 1500);
    }, function () { window.prompt("Copy your result:", btn.dataset.text); });
  });
  fetch("/spatial-reasoning-test/boards.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) { data = d; start(); })
    .catch(function () { message("The puzzles could not be loaded. Please reload the page."); });
})(this);
