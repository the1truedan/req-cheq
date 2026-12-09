#!/usr/bin/env python3
"""R.E.Q.-C.H.E.Q.: the checks an agent is REQUIRED to make before it works, done for it by two hooks.

Needs a running AgentsView daemon (session history of your coding agents) and, for the agent's own follow-up
searches, the AgentsView MCP server. Standard library only.

  --gist   SessionStart hook. Prints the G.I.S.T.: the last sessions of this project (id, name, when, the user's last
           asks, the agent's last report), git state and, when a job board URL is set, live job states. A new session
           lifts the work from this; no handoff file is needed.
  (none)   UserPromptSubmit hook. One line of the most recent sessions plus up to 3 keyword hits for the prompt.
  --pretool  PreToolUse hook for CLIs that do not add session-start output to the model's context (Grok Build).
           On the first tool call of a session it returns the G.I.S.T. as additionalContext; after that, nothing.
  --text   with --gist: read no stdin, use the current folder (for a pi extension or a manual run).
  --cheq   Print the stamp as one JSON object: status "REQ-CHEQ'd", the quant, the sessions found, git state.
  --doctor Check the requirements and which CLIs are wired. Prints a short report.
  --bump   PreToolUse gate on local, web, browser, Agent, Artifact and question tools: blocks until an ON-TOPIC AgentsView search
           was made on this prompt AND a hit opened, or the call carries `req-cheq: new <thing>` / `agentsview down`.
  --seen   PostToolUse on mcp__agentsview__*: records the check; an off-topic search does not count.

Environment (all optional):
  AGENTSVIEW_URL     AgentsView daemon, default http://127.0.0.1:8080
  REQCHEQ_JOBS_URL   a JSON endpoint returning {"jobs":[{"label","host","state"}]}; unset = no jobs line
  REQCHEQ_OWNER      how the user is named in the output, default "user"
  REQCHEQ_RECENT     how many recent sessions to show, default 3
  REQCHEQ_GATE       0 turns the --bump gate off (it then never blocks), default 1

Output caps: --gist about 3,900 characters, per prompt about 1,000. Any error or timeout prints nothing; exit 0.
Test:  echo '{"cwd":"'$PWD'","session_id":"x"}' | python3 scripts/reqcheq.py --gist
       echo '{"cwd":"'$PWD'","prompt":"how did we set up the deploy last time"}' | python3 scripts/reqcheq.py
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

def _env(name, default):
    """0.8.0: REQCHEQ_<name>, falling back to the pre-rename REQCHEX_<name>."""
    return os.environ.get("REQCHEQ_" + name, os.environ.get("REQCHEX_" + name, default))


def _cache():
    """~/.cache/req-cheq; 0.8.0 moves a pre-rename ~/.cache/req-chex over once so the stats ledger carries on."""
    new, old = os.path.expanduser("~/.cache/req-cheq"), os.path.expanduser("~/.cache/req-chex")
    if not os.path.exists(new) and os.path.isdir(old):
        try:
            os.rename(old, new)
        except OSError:
            return old
    return new


API = os.environ.get("AGENTSVIEW_URL", "http://127.0.0.1:8080").rstrip("/") + "/api/v1"
JOBS = _env("JOBS_URL", "")
OWNER = _env("OWNER", "user")
RECENT = int(_env("RECENT", "3") or 3)
CHEQ = ("C.H.E.Q. before work: (1) what just happened: open the newest session above with agentsview get_messages; "
        "(2) agentsview search_content (hybrid) for THIS step before grep and before handing the user a step; a new thing named in the prompt is new: build it, no does-it-exist search unless asked; "
        "(3) live job state and git state from the live source, never from a note; (4) do not ask the user what the record holds. "
        "Start your first reply with one line: REQ-CHEQ'd: <ids of the sessions you opened> (or REQ-CHEQ'd: new creation, no search, when the prompt names a new thing to make).")
STOP = set("""about after again agent also asked been before being below both claude could does doing done each from
have here into just like make more most much need needs only other over please really same should some such than that
their them then there these they thing this those through under very want what when where which while will with would
your yours give going gonna know look made back still sure thanks tell think time today work working""".split())


def get(url, timeout=2.5):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.load(r)


def local(ts):
    try:
        return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%m/%d %H:%M")
    except Exception:
        return "?"


def one_line(s, n):
    return re.sub(r"\s+", " ", s or "").strip()[:n]


def recent(project, me, n):
    q = urllib.parse.urlencode({"limit": n + 2, "project": project})
    out = []
    for s in get(f"{API}/sessions?{q}").get("sessions") or []:
        if s.get("id") == me or s.get("is_automated"):
            continue
        out.append(s)
    return out[:n]


def tail(sid):
    """The user's last two typed asks and the agent's last written report in a session."""
    msgs = get(f"{API}/sessions/{sid}/messages?limit=40&direction=desc").get("messages") or []
    asks, report = [], ""
    for m in msgs:
        c = (m.get("content") or "").strip()
        if m.get("is_system") or m.get("is_sidechain") or not c:
            continue
        if m.get("role") == "user" and not c.startswith(("<", "[")) and len(asks) < 2:
            asks.append(one_line(c, 150))
        elif m.get("role") == "assistant" and not report and not c.startswith("[") and len(c) > 120:
            report = one_line(c, 400)
    return asks, report


def gist(inp):
    cwd = inp.get("cwd") or os.getcwd()
    project = os.path.basename(cwd.rstrip("/"))
    L = [f"== R.E.Q.-C.H.E.Q. G.I.S.T. ({project}, from AgentsView, {dt.datetime.now():%m/%d %H:%M}) =="]
    try:
        for s in recent(project, inp.get("session_id"), RECENT):
            sid = s["id"]
            L.append(f"- {sid} \"{one_line(s.get('display_name') or s.get('first_message'), 44)}\" ended {local(s.get('ended_at') or '')}, "
                     f"{s.get('message_count')} msgs, branch {s.get('git_branch') or '?'}")
            try:
                asks, report = tail(sid)
            except Exception:
                asks, report = [], ""
            for a in reversed(asks):
                L.append(f"    {OWNER}: {a}")
            if report:
                L.append(f"    agent's last report: {report}")
    except Exception:
        L.append(f"- AgentsView did not answer ({API}): start the daemon before relying on any handoff note.")
    try:
        g = lambda *a: subprocess.run(["git", "-C", cwd, *a], capture_output=True, text=True, timeout=4).stdout
        st = g("status", "--short").splitlines()
        if not g("rev-parse", "--abbrev-ref", "HEAD").strip():
            raise RuntimeError("not a git repository")
        L.append(f"git: branch {g('rev-parse', '--abbrev-ref', 'HEAD').strip()}, {len(st)} changed or new files, "
                 f"last commit {one_line(g('log', '--oneline', '-1'), 90)}")
    except Exception:
        pass
    if JOBS:
        try:
            jobs = get(JOBS, 2).get("jobs") or []
            if jobs:
                L.append("jobs (live): " + "; ".join(f"{one_line(j.get('label'), 42)} [{j.get('host')}: {j.get('state')}]" for j in jobs[:8]))
        except Exception:
            L.append("jobs: the job endpoint did not answer.")
    L.append(CHEQ)
    print("\n".join(L)[:3900])


def gist_text(inp):
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        gist(inp)
    return buf.getvalue().strip()


def pretool(inp):
    sid = re.sub(r"[^A-Za-z0-9_.-]", "_", str(inp.get("session_id") or inp.get("sessionId") or "nosession"))[:80]
    d = _cache(); os.makedirs(d, exist_ok=True)
    mark = os.path.join(d, sid)
    if os.path.exists(mark):
        return
    open(mark, "w").write(dt.datetime.now().isoformat())
    text = gist_text(inp)
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": text}}))


def doctor():
    import shutil
    ok = lambda b: "ok     " if b else "MISSING"
    home = os.path.expanduser("~")
    here = os.path.abspath(__file__)
    print("R.E.Q.-C.H.E.Q. doctor")
    print(f"  {ok(sys.version_info >= (3, 8))} python3 {sys.version.split()[0]}")
    print(f"  {ok(shutil.which('git'))} git")
    try:
        n = get(f"{API}/sessions?limit=1").get("total"); av = True
    except Exception:
        n, av = None, False
    print(f"  {ok(av)} AgentsView daemon at {API}" + (f" ({n} sessions)" if av else " (not answering: start it first)"))
    print(f"  {'ok     ' if shutil.which('rtk') else 'optional'} rtk token wrapper" + ("" if shutil.which("rtk") else " (not found; the checks still work)"))
    def has(path, *needles):
        try:
            t = open(os.path.join(home, path), errors="replace").read()
            return all(x in t for x in needles)
        except Exception:
            return False
    def any_has(paths, needle):
        return any(has(p, needle) for p in paths)
    rows = [("Claude Code", [".claude.json", ".claude/settings.json"], [".claude/settings.json", ".claude/plugins/installed_plugins.json"]),
            ("Grok Build", [".grok/config.toml"], [".grok/hooks/req-cheq.json"]),
            ("Codex", [".codex/config.toml"], [".codex/hooks.json"]),
            ("pi", [".pi/agent/settings.json", ".pi/agent/mcp.json", ".pi/agent/mcp-cache.json"], [".pi/agent/extensions/req-cheq.ts"])]
    print("  CLI           AgentsView MCP entry   R.E.Q.-C.H.E.Q. wired")
    for name, mcp, hook in rows:
        m = any_has(mcp, "agentsview"); h = any(has(p, "reqcheq") or has(p, "req-cheq") or has(p, "reqchex") or has(p, "req-chex") for p in hook)
        print(f"  {name:<13} {'found' if m else 'not found':<22} {'yes' if h else 'no'}")
    print(f"  script: {here}")


def cheq(inp):
    """The stamp as API-style output: what the check found, as one JSON object. The quant is the count."""
    cwd = inp.get("cwd") or os.getcwd()
    project = os.path.basename(cwd.rstrip("/"))
    out = {"status": "REQ-CHEQ'd", "meaning": "Required Evidence Query: Checked History, Entirety Quantified",
           "project": project, "at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "agentsview": API,
           "quant": {"sessions": 0, "messages": 0}, "sessions": []}
    try:
        for s in recent(project, inp.get("session_id"), 3):
            out["sessions"].append({"id": s["id"], "name": one_line(s.get("display_name"), 60), "ended": s.get("ended_at"),
                                    "messages": s.get("message_count"), "branch": s.get("git_branch")})
        out["quant"] = {"sessions": len(out["sessions"]), "messages": sum(x["messages"] or 0 for x in out["sessions"])}
    except Exception:
        out["status"] = "NOT REQ-CHEQ'd"; out["error"] = "AgentsView did not answer"
    try:
        g = lambda *a: subprocess.run(["git", "-C", cwd, *a], capture_output=True, text=True, timeout=4).stdout.strip()
        if g("rev-parse", "--abbrev-ref", "HEAD"):
            out["git"] = {"branch": g("rev-parse", "--abbrev-ref", "HEAD"), "changed_files": len(g("status", "--short").splitlines()),
                          "last_commit": g("log", "--oneline", "-1")[:90]}
    except Exception:
        pass
    print(json.dumps(out, indent=1))


def terms(prompt):
    seen, out = set(), []
    for w in re.findall(r"[A-Za-z][A-Za-z0-9_.\-]{2,}", prompt):
        k = w.lower().strip(".-_")
        if (len(k) < 4 and not any(c.isdigit() for c in k)) or k in STOP or k in seen:
            continue
        seen.add(k)
        out.append(((any(c.isdigit() for c in w)) * 3 + (w[0].isupper()) * 2 + ("." in w) * 2 + min(len(k), 12) / 12, k))
    out.sort(reverse=True)
    return [k for _, k in out[:5]]


GATE = _env("GATE", "1") != "0"
# 0.6.0: when the user says a thing already exists or was done, a search alone does not clear the gate; opening the
# record (get_messages / session overview) does, and the block names the top hit to open.
CLAIM_RX = re.compile(r"\b(already|pushed|installed|set ?up|current fix|we (have|built|did)|existing|exists|did that|is done|"
                      r"was done|in place|been (done|set|built|installed)|remember)\b", re.I)
SYSTEM_PROMPT_MARKS = ("<task-notification", "[SYSTEM NOTIFICATION", "<system-reminder", "Another Claude session sent",
                       "<agent-message", "[Subagent hand-back]", "<teammate-message")


def _state(inp):
    sid = re.sub(r"[^A-Za-z0-9_.-]", "_", str(inp.get("session_id") or "nosession"))[:80]
    d = _cache(); os.makedirs(d, exist_ok=True)
    return os.path.join(d, "turn_" + sid + ".json")


def turn_start(inp):
    """UserPromptSubmit: a new prompt opens the gate check. The prompt's key terms are kept so an off-topic search
    can't clear it. Background-task and agent notifications are not user prompts: they keep the current state."""
    prompt = inp.get("prompt") or ""
    if any(m in prompt[:300] for m in SYSTEM_PROMPT_MARKS):
        return
    try:
        t = terms(prompt) if len(prompt) >= 12 and not prompt.lstrip().startswith("/") else []
        if len(prompt) < 80:   # a short follow-up ("yep, do it") keeps the previous prompt's topic terms too
            try:
                t = list(dict.fromkeys(t + (json.load(open(_state(inp))).get("terms") or [])))[:8]
            except Exception:
                pass
        claim = 1 if CLAIM_RX.search(prompt) else 0
        json.dump({"cheq": 0 if (t or claim) else 1, "terms": t, "claim": claim}, open(_state(inp), "w"))
    except Exception:
        pass


def _on_topic(query, t):
    """True when the search text shares a key term with the prompt (5-letter prefix match, either direction)."""
    if not t:
        return True
    q = query.lower(); words = re.findall(r"[a-z0-9][a-z0-9_.\-]{2,}", q)
    return any(k in q or any(w[:5] == k[:5] for w in words if len(w) >= 4 and len(k) >= 4) for k in t)


def seen(inp):
    """PostToolUse on an AgentsView MCP tool. A check is a search about the prompt, then an opened hit
    (0.7.0; the 0.5.0 fix: before it, ANY AgentsView call cleared the gate, even a search on another topic)."""
    try:
        f = _state(inp); st = json.load(open(f)) if os.path.exists(f) else {}
        tool = inp.get("tool_name") or ""; ti = inp.get("tool_input") or {}
        if "search" in tool or "recall" in tool:
            q = " ".join(str(ti.get(k) or "") for k in ("pattern", "query", "q", "question"))
            if not _on_topic(q, st.get("terms") or []):
                st["offtopic"] = q[:80]; json.dump(st, open(f, "w")); return
            try:  # 0.6.0: remember the top hit so the block message can say exactly what to open
                txt = json.dumps(inp.get("tool_response") or "")
                m = re.search(r'session_id\\?"\s*:\s*\\?"([^"\\]+)', txt); o = re.search(r'ordinal\\?"\s*:\s*(\d+)', txt)
                if m:
                    st["hit"] = m.group(1) + (f" around ordinal {o.group(1)}" if o else "")
            except Exception:
                pass
            st["searched"] = 1   # 0.7.0: a search is not a read; only a search with no hits clears by itself
            if st.get("claim") or st.get("hit"):
                json.dump(st, open(f, "w")); return
        elif st.get("terms") and not st.get("searched"):
            json.dump(st, open(f, "w")); return   # opening a session with no search on this prompt's words is not a check
        st["cheq"] = 1; json.dump(st, open(f, "w"))
    except Exception:
        pass


def _tag_ok(tag, st):
    """'' when the tag may clear the gate, else the reason. A typed 'checked <id>' is a claim, not a check: the tools record
    real checks. 'new <thing>' must name something from this prompt; 'agentsview down' is tested."""
    k = tag.lower()
    if k.startswith("new "):
        return "" if _on_topic(k[4:], st.get("terms") or []) else "that 'new' tag is not about this prompt."
    if "agentsview" in k and "down" in k:
        try:
            get(API + "/sessions?limit=1"); return "AgentsView answers, so it is not down."
        except Exception as e:   # an HTTP error is still an answer
            return "AgentsView answers, so it is not down." if hasattr(e, "code") else ""
    return "a typed 'checked' tag no longer clears the gate; open the record with the tool."


def bump(inp):
    """PreToolUse. Blocks (exit 2) until the record was checked on
    THIS prompt's topic, or the call carries a tag `req-cheq: <reason>` (e.g. a Bash comment `# req-cheq: new
    widget` for a new creation, or `# req-cheq: agentsview down`). A tag clears the gate for the prompt and is ledgered.
    No free retry: repeating the call without a check or a tag stays blocked."""
    if not GATE:
        return 0
    try:
        f = _state(inp); st = json.load(open(f)) if os.path.exists(f) else {"cheq": 1}
        if st.get("cheq") or (inp or {}).get("agent_id"):   # subagents run on their parent's check
            return 0
        m = re.search(r"req-cheq:\s*([^\"\n\\]{2,60})", json.dumps(inp.get("tool_input") or {}), re.I)
        why = _tag_ok(m.group(1).strip(), st) if m else ""
        if m and not why:
            st["cheq"] = 1; st["tag"] = m.group(1).strip(); json.dump(st, open(f, "w"))
            _ledger("tag", m.group(1).strip(), inp)
            return 0
        st["stops"] = st.get("stops", 0) + 1; json.dump(st, open(f, "w"))
    except Exception:
        return 0
    if why:
        sys.stderr.write("REQ-CHEQ: " + why + " Search agentsview on this prompt's words (" + ", ".join(st.get("terms") or []) + "), then open a hit with get_messages.\n")
        return 2
    t = ", ".join(st.get("terms") or [])
    off = f" Your last search (\"{st['offtopic']}\") was not about this prompt." if st.get("offtopic") else ""
    if st.get("claim") and st.get("searched"):
        hit = f" Open the top hit: get_messages on {st['hit']}." if st.get("hit") else " Open the top hit with get_messages."
        sys.stderr.write("REQ-CHEQ: the user says this already exists or was done. A search is not enough: read the record "
                         f"before acting or proposing an alternative.{hit} Opening a session clears the gate.\n")
        return 2
    sys.stderr.write(f"REQ-CHEQ: no on-topic AgentsView check yet on this prompt (key terms: {t}).{off} Run agentsview "
                     "search_content (hybrid) with at least one of those terms and open the hit, before this local call. If the "
                     "prompt names a NEW thing to make (or AgentsView is down), tag the call instead: a Bash comment "
                     "`# req-cheq: new <thing>`. Repeating the call without either stays blocked.\n")
    return 2


def _ledger(kind, note, inp):
    try:
        d = _cache(); os.makedirs(d, exist_ok=True)
        with open(d + "/ledger.tsv", "a") as fh:
            fh.write("\t".join([dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"), kind, note[:60].replace("\t", " "),
                                str((inp or {}).get("session_id", ""))[:8]]) + "\n")
    except Exception:
        pass


def prompt_block(inp):
    turn_start(inp)
    prompt = inp.get("prompt") or ""
    if len(prompt) < 12 or prompt.lstrip().startswith("/"):
        return
    me = inp.get("session_id") or ""
    project = os.path.basename((inp.get("cwd") or os.getcwd()).rstrip("/"))
    L = ["== R.E.Q.-C.H.E.Q. (AgentsView, auto) =="]
    try:
        rs = recent(project, me, RECENT)
        if rs:
            L.append("recent: " + "; ".join(f"{s['id']} \"{one_line(s.get('display_name'), 30)}\" {local(s.get('ended_at') or '')}" for s in rs))
    except Exception:
        return
    t, hits = terms(prompt), []
    for n in (4, 3, 2):
        if len(t) >= n:
            try:
                hits = [h for h in get(API + "/search?" + urllib.parse.urlencode({"q": " ".join(t[:n]), "limit": 5})).get("results") or []
                        if h.get("session_id") != me]
            except Exception:
                hits = []
            if hits:
                break
    for h in hits[:3]:
        snip = one_line(re.sub(r"</?mark>", "", h.get("snippet") or ""), 100)
        L.append(f"hit: {(h.get('session_ended_at') or '')[:10]} {h.get('session_id', '')} \"{one_line(h.get('name'), 34)}\" ord {h.get('ordinal')}: {snip}")
    L.append("Open with agentsview get_messages; search_content (hybrid) for this step before grep and before asking the user. A new creation named in the prompt needs no does-it-exist search.")
    print("\n".join(L)[:1000])


if __name__ == "__main__":
    import contextlib, io
    code, data, buf = 0, {}, io.StringIO()
    mode = next((m for m in ("doctor", "cheq", "pretool", "bump", "seen", "gist") if "--" + m in sys.argv), "prompt")
    try:
        try:
            data = {} if ("--doctor" in sys.argv or "--text" in sys.argv or "--cheq" in sys.argv) else json.load(sys.stdin)
        except Exception:
            data = {}
        with contextlib.redirect_stdout(buf):
            if mode == "doctor":
                doctor()
            elif mode == "pretool":
                pretool(data)
            elif mode == "bump":
                code = bump(data)
            elif mode == "seen":
                seen(data)
            elif mode == "cheq":
                cheq(data)
            elif mode == "gist":
                gist(data)
            else:
                prompt_block(data)
    except Exception:
        code = 0
    out = buf.getvalue(); sys.stdout.write(out)
    try:    # ledger for reqcheq_stats.py: what reached the model before its first token (time, mode, characters, session)
        if mode in ("prompt", "gist") or (mode == "bump" and code):
            d = _cache(); os.makedirs(d, exist_ok=True)
            import datetime as _dt
            with open(d + "/ledger.tsv", "a") as f:
                f.write("\t".join([_dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"), "stop" if mode == "bump" else mode, str(len(out)), str((data or {}).get("session_id", ""))[:8]]) + "\n")
    except Exception:
        pass
    sys.exit(code)
