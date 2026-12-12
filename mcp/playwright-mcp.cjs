#!/usr/bin/env node
"use strict";

// Headed Chromium, persistent profile, pinned local CLI, no Burp dependency.
// Never resolve npx or install/upgrade a package during MCP startup.
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { spawn } = require("node:child_process");

function launchSpec(home = os.homedir(), env = process.env) {
  const workspace = path.join(home, "opencode");
  const packageDir = path.join(workspace, "tools", "playwright-mcp", "node_modules", "@playwright", "mcp");
  const pkg = JSON.parse(fs.readFileSync(path.join(packageDir, "package.json"), "utf8"));
  if (pkg.version !== "0.0.83") throw new Error("Expected installed @playwright/mcp@0.0.83");
  const cli = path.join(packageDir, "cli.js");
  if (!fs.existsSync(cli)) throw new Error("Installed Playwright MCP CLI is missing");
  const playwright = require(require.resolve("playwright", { paths: [packageDir] }));
  const executable = playwright.chromium.executablePath();
  if (!fs.existsSync(executable)) throw new Error("Chromium is missing; run the approved browser-install step first");
  const profile = path.join(workspace, "state", "browser-profile");
  const args = [cli, "--browser", "chromium", "--ignore-https-errors",
    "--user-data-dir", profile, "--executable-path", executable];
  if (env.PW_MCP_UA) args.push("--user-agent", env.PW_MCP_UA);
  return { command: process.execPath, args, profile };
}

function main() {
  if (process.argv.slice(2).some((arg) => arg !== "--check")) throw new Error("Only --check is supported");
  const spec = launchSpec();
  if (process.argv.includes("--check")) {
    // Offline preflight only: no process launch or profile creation.
    console.log(JSON.stringify(spec, null, 2));
    return;
  }
  fs.mkdirSync(spec.profile, { recursive: true });
  const child = spawn(spec.command, spec.args, { stdio: "inherit" });
  child.once("error", (error) => {
    console.error(`playwright-mcp: ${error.message}`);
    process.exitCode = 1;
  });
  for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => child.kill(signal));
  child.once("exit", (code, signal) => { process.exitCode = code ?? (signal ? 1 : 0); });
}

module.exports = { launchSpec };
if (require.main === module) {
  try { main(); } catch (error) {
    console.error(`playwright-mcp: ${error.message}`);
    process.exitCode = 1;
  }
}
