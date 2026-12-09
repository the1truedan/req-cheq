#!/usr/bin/env python3
"""R.E.Q.-C.H.E.Q. stats: how often the record was checked first, and what was spent before it was.

Reads only what is already on this machine (stdlib only, streams files, small memory):
  transcripts   ~/.claude/projects/*/*.jsonl                 every tool call, in order, per prompt
  codeburn      `codeburn export -f json` (if installed)     cost of every API call, joined to the prompts by time
  AgentsView    http://127.0.0.1:8080/api/v1/usage/summary   tokens and list-price cost, all agents
  rtk           `rtk gain -f json` (if installed)            tokens trimmed from command output
  hook ledger   ~/.cache/req-cheq/ledger.tsv                 what the hook put in front of the model before its first token

REQ-CHEQ rate   of the prompts that led to any tool call, the share whose FIRST tool call was an AgentsView call.
Spend buckets   checked first / spent before a later check / never checked. Counts from the record, not a claim of money
                saved: a prompt that needed no history lands in "never checked" the same as one that did.

  python3 scripts/reqcheq_stats.py [--since 2026-11-01] [--json | --bake docs/mockup.html]
"""
import bisect, collections, datetime as dt, glob, json, os, re, statistics, subprocess, sys, urllib.request

HOME = os.path.expanduser("~")
CACHE = os.path.join(HOME, ".cache", "req-cheq")
if not os.path.exists(CACHE) and os.path.isdir(os.path.join(HOME, ".cache", "req-chex")):   # 0.8.0 rename: carry the old ledger over
    os.rename(os.path.join(HOME, ".cache", "req-chex"), CACHE)
os.makedirs(CACHE, exist_ok=True)
API = os.environ.get("AGENTSVIEW_URL", "http://127.0.0.1:8080") + "/api/v1"
TOOL = re.compile(r'"type":"tool_use","id":"[^"]*","name":"([^"]+)"')
TS = re.compile(r'"timestamp":"([0-9T:.\-]+)Z?"')
AV = "mcp__agentsview__"
VER = "2"


def scan_file(path):
    """-> prompts: [t_start, first_tool_is_av, tools, av_calls, calls_before_check, t_check]"""
    out, cur = [], None
    with open(path, errors="replace") as f:
        for line in f:
            if '"type":"user"' in line and '"tool_result"' not in line and '"isMeta":true' not in line and '"isSidechain":true' not in line and '"type":"tool_use"' not in line:
                m = TS.search(line)
                cur = [m.group(1) if m else "", 0, 0, 0, 0, ""]; out.append(cur)
                continue
            if cur is None or '"tool_use"' not in line:
                continue
            for name in TOOL.findall(line):
                is_av = name.startswith(AV) or name.startswith("mcp__plugin_req-cheq_agentsview__")
                if is_av and cur[3] == 0:
                    m = TS.search(line); cur[5] = m.group(1) if m else ""
                    if cur[2] == 0:
                        cur[1] = 1
                cur[2] += 1
                if is_av:
                    cur[3] += 1
                elif cur[3] == 0:
                    cur[4] += 1
    return out


def transcripts(since):
    cp = os.path.join(CACHE, "stats_cache.json")
    try:
        cache = json.load(open(cp))
    except Exception:
        cache = {}
    new, sessions = {}, {}
    for path in glob.glob(os.path.join(HOME, ".claude", "projects", "*", "*.jsonl")):
        st = os.stat(path); key = f"{VER}:{int(st.st_mtime)}:{st.st_size}"
        c = cache.get(path)
        rows = c[1] if c and c[0] == key else scan_file(path)
        new[path] = [key, rows]
        sessions[os.path.basename(path)[:-6]] = [r for r in rows if r[0][:10] >= since]
    json.dump(new, open(cp, "w"))
    return sessions


def codeburn(since, sessions):
    """Join each API call's cost to the prompt it fell in; split by whether the record had been checked yet."""
    tmp = os.path.join(CACHE, "codeburn_export.json")
    try:
        subprocess.run(["codeburn", "export", "-f", "json", "-o", tmp, "--from", since, "--to", str(dt.date.today())], capture_output=True, timeout=300, check=True)
        j = json.load(open(tmp))
    except Exception as e:
        return dict(error=str(e)[:80])
    b = collections.Counter(); n = collections.Counter()
    for r in j.get("records") or []:
        P = sessions.get(r.get("sessionId"))
        t = (r.get("timestamp") or "").rstrip("Z")
        if not P:
            b["no transcript"] += r["cost"]; continue
        i = bisect.bisect_right([p[0] for p in P], t) - 1
        if i < 0:
            b["no transcript"] += r["cost"]; continue
        p = P[i]
        k = "no tool used" if not p[2] else "checked first" if p[1] else "never checked" if not p[3] else ("before a later check" if t < p[5] else "after a later check")
        b[k] += r["cost"]; n[k] += 1
    s = (j.get("summary") or [{}])[0]
    act = sorted(((a.get("category") or a.get("activity") or "?", round(a.get("cost", 0), 2)) for a in (j.get("periods") or [{}])[0].get("activity") or []), key=lambda x: -x[1])[:6]
    tools = [(t["tool"], t["calls"]) for t in (j.get("tools") or [])[:8]]
    return dict(cost=round(s.get("cost", 0), 2), api_calls=s.get("apiCalls"), sessions=s.get("sessions"), spend_by_bucket={k: round(v, 2) for k, v in b.most_common()},
                api_calls_by_bucket=dict(n), top_activity=act, top_tools=tools)


def usage(since):
    try:
        j = json.load(urllib.request.urlopen(f"{API}/usage/summary?from={since}&to={dt.date.today()}", timeout=20)); t = j["totals"]
        return dict(sessions=j["sessionCounts"]["total"], by_agent=j["sessionCounts"]["byAgent"], first_day=(j.get("daily") or [{}])[0].get("date", ""),
                    input=t["inputTokens"], output=t["outputTokens"], cache_write=t["cacheCreationTokens"], cache_read=t["cacheReadTokens"],
                    list_price_usd=round(t["totalCost"]["microdollars"] / 1e6, 2))
    except Exception as e:
        return dict(error=str(e)[:80])


def rtk():
    try:
        s = json.loads(subprocess.run(["rtk", "gain", "-f", "json"], capture_output=True, text=True, timeout=20).stdout)["summary"]
        return dict(commands=s["total_commands"], tokens_in=s["total_input"], tokens_saved=s["total_saved"], saved_pct=round(s["avg_savings_pct"], 1))
    except Exception as e:
        return dict(error=str(e)[:80])


def ledger(since):
    p = os.path.join(CACHE, "ledger.tsv"); rows = []
    if os.path.exists(p):
        rows = [a for a in (l.rstrip("\n").split("\t") for l in open(p, errors="replace")) if len(a) >= 3 and a[0][:10] >= since]
    by = collections.defaultdict(list)
    for a in rows:
        by[a[1]].append(int(a[2] or 0))
    return dict(since=rows[0][0] if rows else "", runs=len(rows), stops=len(by.get("stop", [])),
                by_mode={k: dict(n=len(v), avg_chars=round(sum(v) / len(v)), approx_tokens_each=round(sum(v) / len(v) / 4)) for k, v in by.items() if k != "stop"})


def main():
    since = sys.argv[sys.argv.index("--since") + 1] if "--since" in sys.argv else "2020-01-01"
    S = transcripts(since)
    P = [p for rows in S.values() for p in rows if p[2]]
    n = len(P); first = sum(p[1] for p in P); with_av = sum(1 for p in P if p[3])
    before = [p[4] for p in P if not p[1]]
    months = collections.OrderedDict()
    for p in sorted(P):
        m = months.setdefault(p[0][:7], [0, 0]); m[0] += 1; m[1] += p[1]
    R = dict(generated=dt.datetime.now().strftime("%Y-%m-%d %H:%M"), since=min((p[0][:10] for p in P), default=since),
             transcripts=dict(files=len(S), prompts_with_tools=n, tool_calls=sum(p[2] for p in P), agentsview_calls=sum(p[3] for p in P),
                              req_cheq_first=first, req_cheq_rate_pct=round(100 * first / n, 1) if n else 0, checked_later=with_av - first, never_checked=n - with_av,
                              calls_before_check_total=sum(before), calls_before_check_median=statistics.median(before) if before else 0),
             by_month={k: dict(prompts=v[0], req_cheq_rate_pct=round(100 * v[1] / v[0], 1)) for k, v in months.items()},
             codeburn=codeburn(since, S), usage=usage(since), rtk=rtk(), hook=ledger(since))
    if "--bake" in sys.argv:      # write the numbers into a page's <script id="stats-data"> block (percentages on the page, no dollar figures)
        page = sys.argv[sys.argv.index("--bake") + 1]; h = open(page).read()
        pub = dict(R, usage={}); pub["codeburn"] = {k: v for k, v in R["codeburn"].items() if k == "spend_by_bucket"}
        tot = sum(pub["codeburn"].get("spend_by_bucket", {}).values()) or 1
        pub["codeburn"] = {"spend_by_bucket": {k: round(100 * v / tot, 2) for k, v in pub["codeburn"].get("spend_by_bucket", {}).items()}} if pub["codeburn"] else {}
        h = re.sub(r'(<script id="stats-data" type="application/json">).*?(</script>)', lambda m: m.group(1) + json.dumps(pub) + m.group(2), h, count=1, flags=re.S)
        open(page, "w").write(h); print("baked", page); return
    if "--json" in sys.argv:
        print(json.dumps(R, indent=1)); return
    t, c, u, k, h = R["transcripts"], R["codeburn"], R["usage"], R["rtk"], R["hook"]
    print(f"R.E.Q.-C.H.E.Q. stats, {R['since']} through {R['generated']}")
    print(f"  prompts that used a tool      {t['prompts_with_tools']:,} ({t['tool_calls']:,} tool calls, {t['files']:,} Claude Code transcripts)")
    print(f"  REQ-CHEQ'd first              {t['req_cheq_first']:,} ({t['req_cheq_rate_pct']}%) · checked later {t['checked_later']:,} · never {t['never_checked']:,}")
    print(f"  tool calls before the check   {t['calls_before_check_total']:,} total, median {t['calls_before_check_median']} per prompt · AgentsView calls {t['agentsview_calls']:,}")
    if "error" not in c:
        print(f"  codeburn                      ${c['cost']:,.2f} over {c['api_calls']:,} API calls, {c['sessions']} sessions")
        print("    spend by bucket             " + " · ".join(f"{b} ${v:,.0f}" for b, v in c["spend_by_bucket"].items()))
        print("    top activity                " + " · ".join(f"{a} ${v:,.0f}" for a, v in c["top_activity"]))
    else:
        print(f"  codeburn                      not read ({c['error']})")
    if "error" not in u:
        print(f"  all agents (AgentsView)       {u['sessions']:,} sessions since {u['first_day']} · output {u['output']/1e6:.1f}M · cache read {u['cache_read']/1e9:.2f}B tokens · list price ${u['list_price_usd']:,.0f}")
    if "error" not in k:
        print(f"  rtk                           {k['commands']:,} commands, {k['tokens_saved']:,} tokens trimmed ({k['saved_pct']}%)")
    print(f"  hook, before the first token  {h['runs']} runs since {h['since'] or 'ledger not started'}, {h['stops']} stops · " + " · ".join(f"{m}: {d['n']} x ~{d['approx_tokens_each']} tokens" for m, d in h["by_mode"].items()))
    print("  by month (prompts, rate)      " + "  ".join(f"{m} {d['prompts']} {d['req_cheq_rate_pct']}%" for m, d in R["by_month"].items()))


if __name__ == "__main__":
    main()
