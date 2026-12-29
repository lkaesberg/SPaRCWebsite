// node _src/check_test.js: every stored solution must count as solved, and no broken rule may be reported for it.
const fs = require("fs"), path = require("path"), assert = require("assert");
const dir = path.join(__dirname, "..", "spatial-reasoning-test");
const T = require(path.join(dir, "test.js"));
const data = JSON.parse(fs.readFileSync(path.join(dir, "boards.json"), "utf8"));
let puzzles = 0, solutions = 0;
for (const level of Object.keys(data)) for (const p of data[level]) {
  const b = T.parse(p);
  puzzles++;
  for (const s of p.sol) {
    const line = T.decode(b, s), end = line[line.length - 1];
    solutions++;
    assert(T.isSolution(b, line), p.id);
    assert.deepStrictEqual(end, b.end, p.id);
    assert(line.every(([x, y]) => T.walkable(b, x, y)), p.id + " leaves the track");
    assert.strictEqual(T.brokenRule(b, line), "A shape does not fit the region around it.", p.id); // the fallback: nothing else broken
    assert(!T.isSolution(b, line.slice(0, -1)), p.id);
  }
}
console.log(`${puzzles} puzzles, ${solutions} solutions: all fine`);
