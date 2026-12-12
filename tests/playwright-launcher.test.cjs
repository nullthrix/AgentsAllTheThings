"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const { launchSpec } = require("../mcp/playwright-mcp.cjs");

function fixture(version = "0.0.83") {
  const state = path.join(__dirname, "..", ".test-state");
  fs.mkdirSync(state, { recursive: true });
  const home = fs.mkdtempSync(path.join(state, "launcher-"));
  const root = path.join(home, "opencode", "tools", "playwright-mcp", "node_modules");
  const pkg = path.join(root, "@playwright", "mcp");
  const pw = path.join(root, "playwright");
  const executable = path.join(home, "synthetic-chromium");
  fs.mkdirSync(pkg, { recursive: true });
  fs.mkdirSync(pw, { recursive: true });
  fs.writeFileSync(path.join(pkg, "package.json"), JSON.stringify({ version }));
  fs.writeFileSync(path.join(pkg, "cli.js"), "// synthetic: never executed\n");
  fs.writeFileSync(executable, "synthetic: never executed\n");
  fs.writeFileSync(path.join(pw, "index.js"), `exports.chromium = { executablePath: () => ${JSON.stringify(executable)} };`);
  return { home, executable, remove: () => fs.rmSync(home, { recursive: true, force: true }) };
}

test("persistent headed direct launch, local CLI, one UA argument; no profile mutation", () => {
  const f = fixture();
  try {
    const ua = "Synthetic UA with spaces";
    const spec = launchSpec(f.home, { PW_MCP_UA: ua });
    assert.equal(spec.command, process.execPath);
    assert.equal(spec.args.at(-1), ua);
    assert.equal(spec.args.filter((item) => item === ua).length, 1);
    assert.ok(spec.args.includes("--user-data-dir"));
    assert.ok(spec.args.includes(f.executable));
    assert.ok(!spec.args.some((item) => /headless|isolated|proxy-server|npx|burp/i.test(item)));
    assert.equal(fs.existsSync(spec.profile), false);
  } finally { f.remove(); }
});

test("missing browser fails closed without downloading", () => {
  const f = fixture();
  try {
    fs.unlinkSync(f.executable);
    assert.throws(() => launchSpec(f.home, {}), /Chromium is missing/);
  } finally { f.remove(); }
});

test("wrong MCP pin fails closed", () => {
  const f = fixture("0.0.0");
  try { assert.throws(() => launchSpec(f.home, {}), /0\.0\.83/); }
  finally { f.remove(); }
});
