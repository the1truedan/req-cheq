#!/usr/bin/env python3
"""Wire R.E.Q.-C.H.E.Q. into the CLIs that do not take Claude Code plugins. Safe to run again; makes a backup of any
file it changes.

  python3 install.py grok|codex|pi|all [--owner NAME] [--jobs-url URL] [--agentsview-url URL]
  python3 install.py --remove grok|codex|pi|all

Grok Build: ~/.grok/hooks/req-cheq.json. Grok does not add session-start or prompt hook output to the model's context,
            so the G.I.S.T. goes in as additionalContext on the first tool call of each session (PreToolUse).
Codex:      ~/.codex/hooks.json, SessionStart (G.I.S.T.) and UserPromptSubmit (per-prompt block).
pi:         ~/.pi/agent/extensions/req-cheq.ts (before_agent_start message).
Claude Code: use the plugin (see README), not this file.
"""
import json, os, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "scripts", "reqcheq.py")
HOME = os.path.expanduser("~")


def opt(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else ""


ENVV = {k: v for k, v in (("REQCHEQ_OWNER", opt("--owner")), ("REQCHEQ_JOBS_URL", opt("--jobs-url")), ("AGENTSVIEW_URL", opt("--agentsview-url"))) if v}
PRE = ("env " + " ".join(f"{k}={v}" for k, v in ENVV.items()) + " ") if ENVV else ""
CMD = f'{PRE}python3 "{SCRIPT}"'


def backup(p):
    if os.path.exists(p):
        shutil.copy2(p, p + ".bak-req-cheq-" + time.strftime("%Y%m%d-%H%M%S"))


def drop_old(p):
    """0.8.0 rename: remove the file the pre-rename installer wrote (req-chex.*) so nothing runs twice."""
    if os.path.exists(p):
        os.remove(p)


def grok(remove):
    p = os.path.join(HOME, ".grok", "hooks", "req-cheq.json")
    drop_old(os.path.join(HOME, ".grok", "hooks", "req-chex.json"))
    if remove:
        if os.path.exists(p):
            os.remove(p)
        return "removed"
    if not os.path.isdir(os.path.join(HOME, ".grok")):
        return "skipped: ~/.grok not found"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump({"hooks": {"PreToolUse": [{"matcher": ".*", "hooks": [{"type": "command", "command": CMD + " --pretool", "timeout": 10}]}]}}, open(p, "w"), indent=2)
    return p


def codex(remove):
    p = os.path.join(HOME, ".codex", "hooks.json")
    if not os.path.isdir(os.path.join(HOME, ".codex")):
        return "skipped: ~/.codex not found"
    j = json.load(open(p)) if os.path.exists(p) else {"hooks": {}}
    backup(p)
    H = j.setdefault("hooks", {})
    for ev in ("SessionStart", "UserPromptSubmit"):
        H[ev] = [g for g in H.get(ev, []) if not any(n in h.get("command", "") for n in ("reqcheq.py", "reqchex.py") for h in g.get("hooks", []))]
    if not remove:
        H["SessionStart"].append({"hooks": [{"type": "command", "command": CMD + " --gist", "timeout": 10}]})
        H["UserPromptSubmit"].append({"hooks": [{"type": "command", "command": CMD, "timeout": 5}]})
    json.dump(j, open(p, "w"), indent=2)
    return "removed" if remove else p


def pi(remove):
    d = os.path.join(HOME, ".pi", "agent", "extensions"); p = os.path.join(d, "req-cheq.ts")
    drop_old(os.path.join(d, "req-chex.ts"))
    if remove:
        if os.path.exists(p):
            os.remove(p)
        return "removed"
    if not os.path.isdir(os.path.join(HOME, ".pi", "agent")):
        return "skipped: ~/.pi/agent not found"
    os.makedirs(d, exist_ok=True)
    t = open(os.path.join(HERE, "install", "pi", "req-cheq.ts")).read()
    open(p, "w").write(t.replace("__REQCHEQ_PATH__", SCRIPT).replace("__REQCHEQ_ENV__", json.dumps(ENVV)))
    return p


if __name__ == "__main__":
    remove = "--remove" in sys.argv
    want = [a for a in sys.argv[1:] if a in ("grok", "codex", "pi", "all")]
    if not want:
        print(__doc__); sys.exit(1)
    for name, fn in (("grok", grok), ("codex", codex), ("pi", pi)):
        if name in want or "all" in want:
            print(f"{name}: {fn(remove)}")
    print("Run: python3 scripts/reqcheq.py --doctor")
