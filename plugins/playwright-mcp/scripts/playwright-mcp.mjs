// Starts the Playwright MCP server (stdio). Node instead of bash so it also runs on Windows, where
// there may be no bash. Uses a preinstalled Chromium when one exists (Claude Code cloud:
// /opt/pw-browsers/chromium); otherwise Playwright's own Chromium. AGENT_PLUGIN_DRYRUN=1 prints the
// command instead of running it.
import { spawn } from "node:child_process";
import { accessSync, constants, existsSync, mkdirSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join } from "node:path";

const env = process.env;
const version = env.AGENT_PLUGIN_PLAYWRIGHT_MCP_VERSION || "0.0.83";
const out = join(env.XDG_CACHE_HOME || join(homedir(), ".cache"), "agent-plugin", "playwright-mcp");
try { mkdirSync(out, { recursive: true }); } catch {}

const args = ["--headless", "--isolated", "--browser", "chromium", "--output-dir", out];
for (const c of [env.AGENT_PLUGIN_CHROMIUM, "/opt/pw-browsers/chromium"]) {
  if (!c) continue;
  try { accessSync(c, constants.X_OK); args.push("--executable-path", c); break; } catch {}
}
// Chromium refuses to start as root without --no-sandbox (cloud containers run as root).
if (typeof process.getuid === "function" && process.getuid() === 0) args.push("--no-sandbox");
args.push(...process.argv.slice(2));

const pkg = `@playwright/mcp@${version}`;
// Run npm's own npx-cli.js with this node when it can be found: no shell, so paths with spaces are
// safe and Windows needs no npx.cmd. Otherwise fall back to the npx on PATH.
const bin = dirname(process.execPath);
const npxCli = [
  join(bin, "node_modules", "npm", "bin", "npx-cli.js"),
  join(bin, "..", "lib", "node_modules", "npm", "bin", "npx-cli.js"),
].find((p) => existsSync(p));
const win = process.platform === "win32";
const quote = (a) => (/[\s"&|<>^()%!]/.test(a) ? `"${a.replace(/"/g, '\\"')}"` : a);

let cmd, cmdArgs, opts = { stdio: "inherit" };
if (npxCli) {
  cmd = process.execPath;
  cmdArgs = [npxCli, "-y", pkg, ...args];
} else if (win) {
  cmd = ["npx.cmd", "-y", pkg, ...args].map(quote).join(" ");
  cmdArgs = [];
  opts = { stdio: "inherit", shell: true };
} else {
  cmd = "npx";
  cmdArgs = ["-y", pkg, ...args];
}

if (env.AGENT_PLUGIN_DRYRUN === "1") {
  console.log(JSON.stringify({ cmd, args: cmdArgs, shell: !!opts.shell }));
  process.exit(0);
}

const child = spawn(cmd, cmdArgs, opts);
child.on("error", (e) => { console.error(`playwright-mcp: cannot start npx: ${e.message}`); process.exit(1); });
child.on("exit", (code, signal) => process.exit(code ?? (signal ? 1 : 0)));
for (const s of ["SIGINT", "SIGTERM"]) process.on(s, () => child.kill(s));
