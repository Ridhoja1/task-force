(function () {
  "use strict";

  var PLATFORMS = {
    agy: {
      note: "Antigravity CLI & IDE (full plugin: rules, 10 agents, spec-ops skill, and 3 zero-LLM hooks).",
      cmd: "agy plugin install https://github.com/Ridhoja1/task-force.git\nagy plugin list"
    },
    win: {
      note: "Windows PowerShell inspection-first install (clones pinned tag v0.3.5, previews paths before writing).",
      cmd: "git clone --branch v0.3.5 --depth 1 https://github.com/Ridhoja1/task-force.git\ncd task-force\npowershell -ExecutionPolicy Bypass -File .\\install.ps1 -DryRun\npowershell -ExecutionPolicy Bypass -File .\\install.ps1 -Target auto"
    },
    unix: {
      note: "macOS / Linux POSIX shell install (auto-detects installed agent configs; supports --dry-run and --uninstall).",
      cmd: "git clone --branch v0.3.5 --depth 1 https://github.com/Ridhoja1/task-force.git\ncd task-force\nsh ./install.sh --dry-run\nsh ./install.sh --target auto"
    },
    multi: {
      note: "Works across 30+ agents (Claude Code, OpenAI Codex, OpenCode, Cursor, Windsurf) via Vercel skills CLI or bundled installer.",
      cmd: "# Option A: Vercel skills CLI\nnpx skills add Ridhoja1/task-force --skill spec-ops\n\n# Option B: Bundled zero-dep Node installer (from clone)\nnode bin/cli.mjs --target claude,codex,opencode,cursor --dry-run"
    },
    pkg: {
      note: "Zero-dependency @ridhoja1/task-force installer published on GitHub Packages (<85 KB, 0 npm deps).",
      cmd: "# Configure GitHub Packages scope once:\nnpm config set @ridhoja1:registry https://npm.pkg.github.com\n\n# Run interactive multi-agent installer:\nnpx @ridhoja1/task-force@0.3.5 --dry-run"
    },
    py: {
      note: "Pure-stdlib Python CLI & SDK (task-force-c2, 0 pip deps: check-roe, ipb, sanitize).",
      cmd: "pip install git+https://github.com/Ridhoja1/task-force.git@v0.3.5\ntask-force-c2 status\ntask-force-c2 check-roe \"git push\""
    }
  };

  var CHART_SRCS = {
    version_progression: {
      light: "./assets/charts/version_progression-light.svg",
      dark: "./assets/charts/version_progression-dark.svg"
    },
    v034_task_breakdown: {
      light: "./assets/charts/v034_task_breakdown-light.svg",
      dark: "./assets/charts/v034_task_breakdown-dark.svg"
    },
    promptfoo_evolution: {
      light: "./assets/charts/promptfoo_evolution-light.svg",
      dark: "./assets/charts/promptfoo_evolution-dark.svg"
    }
  };

  function applyTheme(theme) {
    var safeTheme = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", safeTheme);
    try { localStorage.setItem("tf-theme", safeTheme); } catch (e) {}

    var navLogo = document.getElementById("nav-logo");
    if (navLogo) {
      navLogo.setAttribute("src", safeTheme === "dark" ? "./assets/logo-dark.svg" : "./assets/logo-light.svg");
    }

    var wordmark = document.getElementById("hero-wordmark");
    if (wordmark) {
      wordmark.setAttribute("src", safeTheme === "dark" ? "./assets/wordmark-dark.svg" : "./assets/wordmark-light.svg");
    }

    var charts = document.querySelectorAll("img.theme-svg");
    for (var i = 0; i < charts.length; i++) {
      var key = charts[i].getAttribute("data-chart");
      if (key && Object.prototype.hasOwnProperty.call(CHART_SRCS, key)) {
        charts[i].setAttribute("src", CHART_SRCS[key][safeTheme]);
      }
    }

    var toggle = document.getElementById("theme-toggle");
    if (toggle) {
      var isDark = safeTheme === "dark";
      toggle.textContent = isDark ? "Light mode" : "Dark mode";
      toggle.setAttribute("aria-pressed", String(isDark));
    }
  }

  var initial = document.documentElement.getAttribute("data-theme") || "light";
  applyTheme(initial);

  var toggleBtn = document.getElementById("theme-toggle");
  if (toggleBtn) {
    toggleBtn.addEventListener("click", function () {
      var cur = document.documentElement.getAttribute("data-theme") || "light";
      applyTheme(cur === "dark" ? "light" : "dark");
    });
  }

  var tabs = document.querySelectorAll(".tab-btn");
  var cmdBlock = document.getElementById("cmd-block");
  var cmdNote = document.getElementById("cmd-note");
  var panel = document.getElementById("panel-cmd");
  var copyBtn = document.getElementById("copy-btn");

  function selectPlatform(key) {
    var data = PLATFORMS[key];
    if (!data) return;
    for (var i = 0; i < tabs.length; i++) {
      var active = tabs[i].getAttribute("data-platform") === key;
      tabs[i].classList.toggle("active", active);
      tabs[i].setAttribute("aria-selected", String(active));
      if (active && panel) panel.setAttribute("aria-labelledby", tabs[i].id);
    }
    if (cmdBlock) cmdBlock.textContent = data.cmd;
    if (cmdNote) cmdNote.textContent = data.note;
    if (copyBtn) copyBtn.textContent = "Copy";
  }

  for (var j = 0; j < tabs.length; j++) {
    tabs[j].addEventListener("click", function (ev) {
      selectPlatform(ev.currentTarget.getAttribute("data-platform"));
    });
  }

  if (copyBtn && cmdBlock) {
    copyBtn.addEventListener("click", function () {
      var txt = cmdBlock.textContent || "";
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(function () {
          copyBtn.textContent = "Copied";
          setTimeout(function () { copyBtn.textContent = "Copy"; }, 1800);
        }).catch(function () {
          copyBtn.textContent = "Copy failed";
          setTimeout(function () { copyBtn.textContent = "Copy"; }, 1800);
        });
      }
    });
  }
})();
