#!/usr/bin/env node
/**
 * Zero-dependency multi-agent CLI installer for task-force (spec-ops C2 doctrine).
 *
 * Supports Antigravity (agy), Claude Code, OpenAI Codex, OpenCode, and Cursor.
 * Uses only Node.js built-ins (node:fs, node:path, node:os, node:child_process, node:readline).
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import readline from "node:readline/promises";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PKG_ROOT = path.resolve(__dirname, "..");
const PKG_META = JSON.parse(fs.readFileSync(path.join(PKG_ROOT, "plugin.json"), "utf8"));
const VERSION = PKG_META.version || "0.3.5";

const AGY_RUNTIME_FILES = [
  "plugin.json",
  "hooks.json",
  ".antigravity-plugin/marketplace.json",
  "rules/AGENTS.md",
  "hooks/ipb_map.py",
  "hooks/bingo_watchdog.py",
  "hooks/roe_gate.py",
  "assets/logo.svg",
  "assets/logo-light.svg",
  "assets/logo-dark.svg",
];

const AGENT_NAMES = [
  "alpha", "bravo", "charlie", "delta", "echo",
  "foxtrot", "golf", "hotel", "india", "juliet",
];

function getTargets(homeDir) {
  return {
    agy: {
      label: "Antigravity (CLI & IDE)",
      detectDir: path.join(homeDir, ".gemini", "config"),
      destDir: path.join(homeDir, ".gemini", "config", "plugins", "task-force"),
      mode: "full-plugin",
    },
    claude: {
      label: "Claude Code",
      detectDir: path.join(homeDir, ".claude"),
      destDir: path.join(homeDir, ".claude", "skills", "spec-ops"),
      mode: "skill-only",
    },
    codex: {
      label: "OpenAI Codex CLI",
      detectDir: path.join(homeDir, ".codex"),
      destDir: path.join(homeDir, ".codex", "skills", "spec-ops"),
      mode: "skill-only",
    },
    opencode: {
      label: "OpenCode CLI",
      detectDir: path.join(homeDir, ".config", "opencode"),
      destDir: path.join(homeDir, ".config", "opencode", "skills", "spec-ops"),
      mode: "skill-only",
    },
    cursor: {
      label: "Cursor",
      detectDir: path.join(homeDir, ".cursor"),
      destDir: path.join(homeDir, ".cursor", "skills", "spec-ops"),
      mode: "skill-only",
    },
  };
}

function parseArgs(argv) {
  const opts = {
    command: "install",
    target: "auto",
    dryRun: false,
    yes: false,
    home: os.homedir(),
    help: false,
    version: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "install" || a === "uninstall" || a === "status") {
      opts.command = a;
    } else if (a === "--uninstall") {
      opts.command = "uninstall";
    } else if (a === "--dry-run") {
      opts.dryRun = true;
    } else if (a === "--yes" || a === "-y") {
      opts.yes = true;
    } else if (a === "--help" || a === "-h") {
      opts.help = true;
    } else if (a === "--version" || a === "-v") {
      opts.version = true;
    } else if (a === "--target" || a === "-t") {
      opts.target = (argv[++i] || "auto").toLowerCase();
    } else if (a.startsWith("--target=")) {
      opts.target = a.slice("--target=".length).toLowerCase();
    } else if (a === "--home") {
      opts.home = path.resolve(argv[++i] || os.homedir());
    } else if (a.startsWith("--home=")) {
      opts.home = path.resolve(a.slice("--home=".length));
    } else {
      throw new Error(`Unknown argument: ${a}`);
    }
  }
  return opts;
}

function printHelp() {
  console.log(`task-force v${VERSION} - Zero-dependency multi-agent C2 installer

Usage:
  task-force [install|uninstall|status] [options]

Options:
  --target <name>   Target agent(s): auto | all | agy | claude | codex | opencode | cursor (comma-separated)
  --dry-run         Preview exact paths without modifying any files
  --yes, -y         Skip interactive confirmation prompt
  --uninstall       Remove installed task-force files for selected targets
  --home <dir>      Override home directory (useful for isolated testing)
  --version, -v     Print version
  --help, -h        Show this help`);
}

function copyDirRecursive(src, dst, dryRun) {
  let count = 0;
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (entry.name === "__pycache__" || entry.name.endsWith(".pyc")) continue;
    const s = path.join(src, entry.name);
    const d = path.join(dst, entry.name);
    if (entry.isDirectory()) {
      if (!dryRun) fs.mkdirSync(d, { recursive: true });
      count += copyDirRecursive(s, d, dryRun);
    } else if (entry.isFile()) {
      if (!dryRun) {
        fs.mkdirSync(path.dirname(d), { recursive: true });
        fs.copyFileSync(s, d);
      }
      count += 1;
    }
  }
  return count;
}

function installTarget(key, spec, dryRun) {
  let count = 0;
  if (spec.mode === "full-plugin") {
    const files = [...AGY_RUNTIME_FILES, ...AGENT_NAMES.map((u) => `agents/${u}.md`)];
    for (const rel of files) {
      const s = path.join(PKG_ROOT, rel);
      if (!fs.existsSync(s)) continue;
      const d = path.join(spec.destDir, rel);
      if (!dryRun) {
        fs.mkdirSync(path.dirname(d), { recursive: true });
        fs.copyFileSync(s, d);
      }
      count += 1;
    }
    count += copyDirRecursive(
      path.join(PKG_ROOT, "skills", "spec-ops"),
      path.join(spec.destDir, "skills", "spec-ops"),
      dryRun,
    );
  } else {
    count += copyDirRecursive(
      path.join(PKG_ROOT, "skills", "spec-ops"),
      spec.destDir,
      dryRun,
    );
  }
  return count;
}

function resolveSelection(targetArg, targets) {
  const valid = Object.keys(targets);
  if (targetArg === "all") return valid;
  if (targetArg === "auto") {
    const detected = valid.filter((k) => fs.existsSync(targets[k].detectDir));
    return detected.length > 0 ? detected : ["agy"];
  }
  const picked = targetArg.split(",").map((s) => s.trim()).filter(Boolean);
  for (const k of picked) {
    if (!valid.includes(k)) {
      throw new Error(`Unsupported target '${k}'. Valid: auto, all, ${valid.join(", ")}`);
    }
  }
  return picked;
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.version) {
    console.log(VERSION);
    return;
  }
  if (opts.help) {
    printHelp();
    return;
  }

  const targets = getTargets(opts.home);

  if (opts.command === "status") {
    console.log(`task-force v${VERSION} installation status (home: ${opts.home}):`);
    for (const [k, spec] of Object.entries(targets)) {
      const installed = fs.existsSync(spec.destDir);
      const detected = fs.existsSync(spec.detectDir);
      const state = installed ? "INSTALLED" : detected ? "agent detected, not installed" : "not detected";
      console.log(`  - ${k.padEnd(9)} ${spec.label.padEnd(25)} [${state}] -> ${spec.destDir}`);
    }
    return;
  }

  const selected = resolveSelection(opts.target, targets);
  const action = opts.command === "uninstall" ? "UNINSTALL" : "INSTALL";
  console.log(`task-force v${VERSION} (${action}${opts.dryRun ? " DRY-RUN" : ""})`);
  for (const k of selected) {
    const spec = targets[k];
    console.log(`  [${k}] ${spec.label} (${spec.mode}) -> ${spec.destDir}`);
  }

  if (!opts.dryRun && !opts.yes && process.stdin.isTTY) {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
    const ans = (await rl.question("\nProceed with these paths? [Y/n] ")).trim().toLowerCase();
    rl.close();
    if (ans && ans !== "y" && ans !== "yes") {
      console.log("Canceled. Zero files modified.");
      return;
    }
  }

  for (const k of selected) {
    const spec = targets[k];
    if (opts.command === "uninstall") {
      if (fs.existsSync(spec.destDir)) {
        if (!opts.dryRun) fs.rmSync(spec.destDir, { recursive: true, force: true });
        console.log(`  ${opts.dryRun ? "[DRY-RUN] Would remove" : "Removed"}: ${spec.destDir}`);
      } else {
        console.log(`  Already absent: ${spec.destDir}`);
      }
    } else {
      const n = installTarget(k, spec, opts.dryRun);
      console.log(`  ${opts.dryRun ? "[DRY-RUN] Would write" : "Installed"} ${n} runtime files -> ${spec.destDir}`);
    }
  }

  if (!opts.dryRun && opts.command === "install" && selected.includes("agy")) {
    const agyBin = process.platform === "win32" ? "agy.cmd" : "agy";
    const check = spawnSync(agyBin, ["plugin", "validate", "--strict", targets.agy.destDir], {
      encoding: "utf8",
    });
    if (check.status === 0) {
      console.log("  [OK] agy plugin validate --strict passed.");
    } else if (!check.error) {
      console.log("  [NOTE] Run 'agy plugin enable task-force' if not already enabled.");
    }
  }
}

main().catch((err) => {
  console.error(`Error: ${err.message}`);
  process.exit(1);
});
