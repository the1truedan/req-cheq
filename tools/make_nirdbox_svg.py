#!/usr/bin/env python3
"""Write docs/nirdbox.svg: one looping 34-second animation in two acts.

  Act 1, without focus.  Dan prompts. The agents send their questions out through the TOOL TOLL to the internet and
                         the files. Each trip costs tokens, comes back empty, and is tried anew. Dan dansplains;
                         it bounces off. The agents sag.
  The light bulb.        The record already holds it (AgentsView).
  Act 2, N.I.R.D. B.O.X. Dan prompts again. The dots head for the toll; the nudger (R.E.Q. + C.H.E.X.) has the gates
                         down and sends them to AgentsView, which fires the context back at each agent. Each agent
                         acknowledges the record BEFORE its first token, then works with full context: the same dots
                         under every agent, and a token meter that stays low.

Every animated element shares one timeline and takes its position in it from the CSS variable --t, so a still frame
for checking is the same file with --t set and the animations paused:

  python3 tools/make_nirdbox_svg.py                      # writes docs/nirdbox.svg
  python3 tools/make_nirdbox_svg.py --frame 19.8 out.svg # paused at 19.8 s
"""
import os
import sys

DUR = 34.0
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1000, 570
AGENTS = [("claude", 90), ("grok", 210), ("codex", 330)]    # name, top y
AX, AW, AH = 242, 172, 58
TOLL_X = 600
HUB = (600, 446)
MOUTH = (132, 222)
PROMPT = (104, 345)
DOTS = ["#d9483b", "#e09f1f", "#2f9e8f", "#3b6fd9", "#8a4fd0", "#5c6b73"]
TOKENS = ["8k", "21k", "37k", "64k", "98k", "141k", "190k", "262k", "340k"]
EMPTY = ["0 results", "not found", "wrong file", "no match", "0 results", "guess", "not found", "0 results", "no match"]
YELLS = ["we did this already", "it's in the record", "like I said..."]
END = 33.3


def p(t):
    return f"{max(0.0, min(100.0, t / DUR * 100)):.2f}%"


def kf(name, frames):
    frames = sorted(frames, key=lambda f: f[0])
    out = [f"@keyframes {name}{{"]
    if frames[0][0] > 0:
        out.append(f"0%{{{frames[0][1]}}}")
    out += [f"{p(t)}{{{d}}}" for t, d in frames]
    if frames[-1][0] < DUR:
        out.append(f"100%{{{frames[-1][1]}}}")
    return "".join(out) + "}"


def fade(name, t_in, t_out, d=0.3):
    return kf(name, [(max(0, t_in - d), "opacity:0"), (t_in, "opacity:1"), (t_out, "opacity:1"), (min(DUR, t_out + d), "opacity:0")])


def at(x, y, extra=""):
    return f"transform:translate({x:.0f}px,{y:.0f}px){extra}"


def main():
    frame = None
    out_path = os.path.join(HERE, "..", "docs", "nirdbox.svg")
    if "--frame" in sys.argv:
        i = sys.argv.index("--frame"); frame = float(sys.argv[i + 1]); out_path = sys.argv[i + 2]
    css, body, top = [], [], []
    A = lambda name, cls="", st="opacity:0": f'class="a {cls}" style="animation-name:{name};{st}"'

    # ---------------- captions
    caps = [(0.4, 5.4, "Without focus", "Dan prompts. The agents go out through the tool toll to work out what he means."),
            (5.9, 12.5, "D.A.N.S.P.L.A.I.N.", "The tools come up empty and try anew. The tokens tally up. Dan Again Narrates Something Previously Logged."),
            (13.0, 15.5, "The record already holds it.", "Every session of every agent is in AgentsView."),
            (16.0, 26.4, "N.I.R.D. B.O.X.", "Tools and the web wait until a search and an opened hit. No Improvising: Read Dots. Before Operating, eXamine."),
            (26.9, END, "REQ-CHEQ'd", "Searched, opened, then the first token. Repeat prompts down 69% across 254 real sessions (AgentsView signals).")]
    for i, (a, b, h, s) in enumerate(caps):
        css.append(fade(f"cap{i}", a, b))
        body.append(f'<g {A(f"cap{i}")}><text class="h" x="{W / 2}" y="528" text-anchor="middle">{h}</text>'
                    f'<text class="s" x="{W / 2}" y="552" text-anchor="middle">{s}</text></g>')

    # ---------------- the internet and the files (where unfocused trips go)
    css.append(kf("cloud", [(12.8, "opacity:1"), (15.4, "opacity:.3"), (END, "opacity:.3"), (DUR - 0.2, "opacity:1")]))
    body.append(f'<g {A("cloud", st="")}><path class="card mutes" d="M770 150 q-36 6 -30 44 q-34 22 -8 54 q-22 36 14 54 q-4 40 40 36 q24 30 60 6 q40 22 60 -14 '
                'q42 -4 34 -46 q30 -30 2 -58 q10 -42 -34 -48 q-16 -36 -58 -20 q-34 -30 -80 -8 z"/>'
                '<text class="lab" x="850" y="232" text-anchor="middle">the internet</text><text class="s2" x="850" y="250" text-anchor="middle">every file · every guess</text></g>')

    # ---------------- tool toll: gantry, sign, three gates (up in act 1, down from 15 s)
    css.append(kf("gate", [(15.0, "transform:rotate(-80deg)"), (15.6, "transform:rotate(0deg)"), (END, "transform:rotate(0deg)"), (DUR - 0.1, "transform:rotate(-80deg)")]))
    css.append(kf("gatec", [(15.0, "fill:var(--mute)"), (15.6, "fill:var(--cool)"), (END, "fill:var(--cool)"), (DUR - 0.1, "fill:var(--mute)")]))
    body.append(f'<path class="mutes dash" d="M{TOLL_X} 74 V402" fill="none"/><rect class="card inks" x="{TOLL_X - 52}" y="40" width="104" height="30" rx="6"/>'
                f'<text class="lab" x="{TOLL_X}" y="60" text-anchor="middle">TOOL TOLL</text>')
    for _, y in AGENTS:
        body.append(f'<g transform="translate({TOLL_X} {y + AH / 2 - 26})"><g class="a gate" style="animation-name:gate;transform:rotate(-80deg)">'
                    '<rect class="a" style="animation-name:gatec;fill:var(--mute)" x="-3.5" y="0" width="7" height="52" rx="3.5"/></g></g>')

    # ---------------- nudger sign on the toll
    css.append(kf("nudge", [(14.4, "opacity:0;transform:scale(.6)"), (14.8, "opacity:1;transform:scale(1.12)"), (15.1, "opacity:1;transform:scale(1)"),
                            (END, "opacity:1;transform:scale(1)"), (DUR - 0.2, "opacity:0;transform:scale(1)")]))
    css.append(kf("nudgeb", [(17.6, "transform:translateY(0)"), (17.9, "transform:translateY(7px)"), (18.3, "transform:translateY(0)"), (18.7, "transform:translateY(7px)"), (19.1, "transform:translateY(0)")]))
    body.append(f'<g transform="translate({TOLL_X + 92} 104)"><g {A("nudge", "fb")}><g class="a" style="animation-name:nudgeb">'
                '<rect class="coolbg" x="-74" y="-17" width="148" height="34" rx="8"/><text class="yt" x="0" y="-1" text-anchor="middle">R.E.Q. + C.H.E.X.</text>'
                '<text class="yt2" x="0" y="11" text-anchor="middle">the nudger: record first</text>'
                '<path class="cool ln" d="M-62 26 l-22 26 m0 0 l2 -11 m-2 11 l11 -3" fill="none"/></g></g></g>')

    # ---------------- AgentsView hub
    css.append(kf("hub", [(13.3, "opacity:0"), (13.8, "opacity:1"), (END, "opacity:1"), (DUR - 0.2, "opacity:0")]))
    css.append(kf("hubp", [(18.9, "transform:scale(1)"), (19.3, "transform:scale(1.3)"), (19.7, "transform:scale(1)"), (20.1, "transform:scale(1.18)"), (20.6, "transform:scale(1)")]))
    ring = "".join(f'<circle cx="{24 * __import__("math").cos(a / 57.3):.1f}" cy="{24 * __import__("math").sin(a / 57.3):.1f}" r="2.6" fill="{DOTS[i % 6]}"/>'
                   for i, a in enumerate(range(0, 360, 30)))
    body.append(f'<g transform="translate({HUB[0]} {HUB[1]})"><g {A("hub")}><g class="a fb" style="animation-name:hubp"><circle r="32" class="card cools"/>{ring}</g>'
                '<text class="lab" x="44" y="-2">AgentsView</text><text class="s2" x="44" y="14">every session, every agent</text></g></g>')

    # ---------------- token meter
    body.append('<text class="s2b" x="720" y="34">TOKENS SPENT</text><rect class="track" x="720" y="42" width="240" height="12" rx="6"/>')
    passes = []  # (time of toll pass, lane y) filled by the trips below
    trips = []
    for a in range(3):
        for k in range(3):
            trips.append((k, [2.0, 6.0, 9.7][a] + k * 0.55))
    trips.sort(key=lambda x: x[1])
    red = [(0.0, "transform:scaleX(0)")]
    for n, (k, ts) in enumerate(trips):
        tp = ts + 0.7
        red += [(tp - 0.02, f"transform:scaleX({(n) / 9:.3f})"), (tp + 0.25, f"transform:scaleX({(n + 1) / 9:.3f})")]
        t_next = trips[n + 1][1] + 0.7 if n + 1 < len(trips) else 14.6
        css.append(kf(f"tk{n}", [(tp - 0.01, "opacity:0"), (tp + 0.1, "opacity:1"), (t_next - 0.02, "opacity:1"), (t_next + 0.1, "opacity:0")]))
        top.append(f'<text {A(f"tk{n}", "tokn hotf2")} x="960" y="34" text-anchor="end">{TOKENS[n]}</text>')
    red += [(14.6, "transform:scaleX(1)"), (15.0, "transform:scaleX(0)")]
    css.append(kf("red", red))
    css.append(kf("grn", [(19.3, "transform:scaleX(0)"), (19.8, "transform:scaleX(.02)"), (22.6, "transform:scaleX(.035)"), (END, "transform:scaleX(.06)"), (DUR - 0.2, "transform:scaleX(0)")]))
    body.append('<rect class="a hotf sx" style="animation-name:red;transform:scaleX(0)" x="720" y="42" width="240" height="12" rx="6"/>'
                '<rect class="a coolf sx" style="animation-name:grn;transform:scaleX(0)" x="720" y="42" width="240" height="12" rx="6"/>')
    for n, (ta, tb, v) in enumerate([(15.1, 19.6, "0k"), (19.7, 22.5, "5k"), (22.6, 27.5, "9k"), (27.6, END, "14k")]):
        css.append(kf(f"gk{n}", [(ta - 0.01, "opacity:0"), (ta + 0.1, "opacity:1"), (tb, "opacity:1"), (tb + 0.1, "opacity:0")]))
        top.append(f'<text {A(f"gk{n}", "tokn coolf2")} x="960" y="34" text-anchor="end">{v}</text>')

    # ---------------- Dan, the yelling, the bulb, the prompt bar
    css.append(fade("yell", 6.3, 12.2, 0.2))
    css.append("@keyframes mouth{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1.5)}}")
    css.append(kf("flat", [(0.0, "opacity:1"), (6.1, "opacity:1"), (6.3, "opacity:0"), (12.2, "opacity:0"), (12.4, "opacity:1"), (13.2, "opacity:1"), (13.5, "opacity:0"), (DUR - 0.2, "opacity:0"), (DUR, "opacity:1")]))
    css.append(kf("calm", [(13.2, "opacity:0"), (13.5, "opacity:1"), (END, "opacity:1"), (DUR - 0.2, "opacity:0")]))
    body.append('<g transform="translate(92 250)"><path class="ink" d="M-34 62 q0 -52 34 -52 q34 0 34 52 z"/><circle class="ink" cx="0" cy="-22" r="27"/>'
                '<circle class="bgf" cx="9" cy="-28" r="3.2"/>'
                f'<g {A("yell")}><ellipse class="bgf mouth" cx="14" cy="-12" rx="5.5" ry="5"/><path class="hot ln" d="M40 -30 l16 -8 M43 -14 l18 0 M40 2 l16 8"/></g>'
                f'<path {A("flat", "bgs", "")} d="M7 -10 h14" fill="none"/><path {A("calm", "bgs")} d="M6 -11 q8 6 16 0" fill="none"/>'
                '<text class="lab" x="0" y="84" text-anchor="middle">Dan</text></g>')
    css.append(kf("bulb", [(12.8, "opacity:0;transform:scale(.5)"), (13.1, "opacity:1;transform:scale(1.2)"), (13.4, "opacity:1;transform:scale(1)"),
                           (END, "opacity:1;transform:scale(1)"), (DUR - 0.2, "opacity:0;transform:scale(1)")]))
    css.append(kf("glow", [(12.8, "opacity:0"), (13.1, "opacity:.55"), (14.0, "opacity:.25"), (15.0, "opacity:.5"), (END, "opacity:.3"), (DUR - 0.2, "opacity:0")]))
    body.append(f'<g transform="translate(92 152)"><circle {A("glow")} r="30" fill="#f2c230"/><g {A("bulb", "fb")}><circle r="14" fill="#f2c230"/>'
                '<rect x="-6" y="12" width="12" height="9" rx="2" class="ink"/><path class="hot ln" d="M0 -22 v-9 M-17 -14 l-7 -6 M17 -14 l7 -6"/></g></g>')
    body.append('<rect class="card inks" x="14" y="352" width="180" height="32" rx="8"/>')
    for n, (ta, tb, txt) in enumerate([(0.5, 12.6, "&gt; like last time"), (15.7, END, "&gt; next task")]):
        css.append(fade(f"pt{n}", ta, tb, 0.25))
        body.append(f'<text {A(f"pt{n}", "mono")} x="26" y="373">{txt}</text>')
    for n, t0 in enumerate([1.0, 16.2]):                                   # the prompt reaches every agent
        for k, (_, y) in enumerate(AGENTS):
            css.append(kf(f"pr{n}{k}", [(t0 - 0.05, "opacity:0;" + at(PROMPT[0] + 80, 368)), (t0, "opacity:1;" + at(PROMPT[0] + 80, 368)),
                                        (t0 + 0.7, "opacity:1;" + at(AX - 6, y + AH / 2)), (t0 + 0.8, "opacity:0;" + at(AX - 6, y + AH / 2))]))
            body.append(f'<circle {A(f"pr{n}{k}", "inkf")} r="4.5"/>')

    # ---------------- agents
    css.append(kf("sag", [(7.6, "transform:translate(0,0) rotate(0deg)"), (9.6, "transform:translate(0,9px) rotate(3deg)"), (20.2, "transform:translate(0,9px) rotate(3deg)"),
                          (20.7, "transform:translate(0,0) rotate(0deg)")]))
    sts = [("idle", 0.0, 1.7, "waiting"), ("q", 1.9, 20.1, "what does Dan mean?"), ("ack", 20.3, 21.7, "1 · searched + opened"),
           ("ft", 21.8, 22.7, "2 · first token"), ("wk", 22.8, END, "REQ-CHEQ'd · full context")]
    for nm, ta, tb, _ in sts:
        css.append(kf(f"st_{nm}", [(max(0, ta - 0.15), "opacity:0" if ta > 0 else "opacity:1"), (ta, "opacity:1"), (tb, "opacity:1"), (tb + 0.15, "opacity:0")]))
    css.append(kf("prog", [(22.8, "transform:scaleX(0)"), (END, "transform:scaleX(1)"), (DUR - 0.2, "transform:scaleX(0)")]))
    css.append(kf("lit", [(20.2, "stroke:var(--ink)"), (20.5, "stroke:var(--cool)"), (END, "stroke:var(--cool)"), (DUR - 0.2, "stroke:var(--ink)")]))
    for k, (name, y) in enumerate(AGENTS):
        st = "".join(f'<text {A(f"st_{nm}", "s2" + (" coolf2" if nm in ("ack", "ft", "wk") else ""), "opacity:1" if nm == "idle" else "opacity:0")} x="12" y="40">{txt}</text>'
                     for nm, _, _, txt in sts)
        body.append(f'<g transform="translate({AX} {y})"><g class="a fb" style="animation-name:sag">'
                    f'<rect class="a card" style="animation-name:lit;stroke:var(--ink);stroke-width:2" width="{AW}" height="{AH}" rx="9"/>'
                    f'<text class="mono" x="12" y="23">&gt;_ {name}</text>{st}'
                    f'<rect class="a coolf sx" style="animation-name:prog;transform:scaleX(0)" x="12" y="47" width="{AW - 24}" height="4" rx="2"/></g></g>')

    # ---------------- act 1: trips through the toll that come back empty
    for n, (k, ts) in enumerate(trips):
        _, y = AGENTS[k]
        cy = y + AH / 2
        cxp, cyp = 790 + (n * 37) % 110, 190 + (n * 53) % 120
        a0 = (AX + AW + 6, cy)
        css.append(kf(f"o{n}", [(ts - 0.05, "opacity:0;" + at(*a0)), (ts, "opacity:1;" + at(*a0)), (ts + 0.7, "opacity:1;" + at(TOLL_X, cy)),
                                (ts + 1.4, "opacity:1;" + at(cxp, cyp)), (ts + 1.55, "opacity:0;" + at(cxp, cyp))]))
        css.append(kf(f"b{n}", [(ts + 1.75, "opacity:0;" + at(cxp, cyp)), (ts + 1.85, "opacity:1;" + at(cxp, cyp)), (ts + 2.5, "opacity:1;" + at(TOLL_X, cy)),
                                (ts + 3.1, "opacity:1;" + at(*a0)), (ts + 3.2, "opacity:0;" + at(*a0))]))
        css.append(kf(f"e{n}", [(ts + 1.4, "opacity:0;" + at(cxp, cyp - 12)), (ts + 1.55, "opacity:1;" + at(cxp, cyp - 16)), (ts + 2.3, "opacity:1;" + at(cxp, cyp - 22)),
                                (ts + 2.6, "opacity:0;" + at(cxp, cyp - 26))]))
        css.append(kf(f"c{n}", [(ts + 0.65, "opacity:0;" + at(TOLL_X + 14, cy - 12)), (ts + 0.75, "opacity:1;" + at(TOLL_X + 14, cy - 16)),
                                (ts + 1.5, "opacity:0;" + at(TOLL_X + 14, cy - 38))]))
        body.append(f'<circle {A(f"o{n}")} r="6" fill="{DOTS[k]}"/><circle {A(f"b{n}", "ring")} r="5.5"/>')
        top.append(f'<text {A(f"e{n}", "emp")} text-anchor="middle">{EMPTY[n]}</text><text {A(f"c{n}", "coin")}>+tokens</text>')

    # ---------------- act 1: the dansplain bounces off
    for i, txt in enumerate(YELLS):
        t0 = 6.6 + i * 1.75
        _, y = AGENTS[i]
        w = 16 + len(txt) * 7.3
        ix, iy = AX - 12 - w, y + AH / 2
        css.append(kf(f"y{i}", [(t0 - 0.05, "opacity:0;" + at(*MOUTH)), (t0, "opacity:1;" + at(*MOUTH)), (t0 + 0.8, "opacity:1;" + at(ix, iy)),
                                (t0 + 1.05, "opacity:1;" + at(ix - 30, iy + 16)), (t0 + 1.7, "opacity:0;" + at(ix - 46, iy + 74))]))
        css.append(kf(f"r{i}", [(t0 + 0.8, "transform:rotate(0deg)"), (t0 + 1.7, f"transform:rotate({-20 if i % 2 else 20}deg)")]))
        css.append(kf(f"s{i}", [(t0 + 0.7, "opacity:0"), (t0 + 0.82, "opacity:1"), (t0 + 1.2, "opacity:0")]))
        top.append(f'<g {A(f"y{i}")}><g class="a fb" style="animation-name:r{i}"><rect class="hotf" x="0" y="-13" width="{w:.0f}" height="26" rx="13"/>'
                   f'<text class="yt" x="{w / 2:.0f}" y="5" text-anchor="middle">{txt}</text></g></g>')
        top.append(f'<path {A(f"s{i}", "hot ln")} d="M{AX - 8} {y + 6} q-12 {AH / 2 - 6} 0 {AH - 12}" fill="none"/>')

    # ---------------- act 2: dots stopped at the toll, sent to AgentsView, laser back, same dots under every agent
    for k, (name, y) in enumerate(AGENTS):
        cy = y + AH / 2
        for j in range(3):
            ts = 17.0 + k * 0.14 + j * 0.16
            a0 = (AX + AW + 6, cy + (j - 1) * 9)
            css.append(kf(f"n{k}{j}", [(ts - 0.05, "opacity:0;" + at(*a0)), (ts, "opacity:1;" + at(*a0)), (ts + 0.7, "opacity:1;" + at(TOLL_X - 14, a0[1])),
                                       (ts + 0.85, "opacity:1;" + at(TOLL_X - 30, a0[1])), (ts + 1.05, "opacity:1;" + at(TOLL_X - 16, a0[1])),
                                       (ts + 1.9, "opacity:1;" + at(HUB[0] - 16 + j * 16, HUB[1] - 40)), (ts + 2.15, "opacity:0;" + at(*HUB))]))
            body.append(f'<circle {A(f"n{k}{j}")} r="6" fill="{DOTS[(k * 2 + j) % 6]}"/>')
        x1, y1 = AX + AW + 4, cy
        css.append(kf(f"lz{k}", [(19.3 + k * 0.12, "opacity:0"), (19.4 + k * 0.12, "opacity:1"), (19.6 + k * 0.12, "opacity:.45"), (19.8 + k * 0.12, "opacity:1"),
                                 (20.3 + k * 0.1, "opacity:.9"), (20.7 + k * 0.1, "opacity:0")]))
        body.append(f'<g {A(f"lz{k}")}><line class="lz1" x1="{HUB[0]}" y1="{HUB[1]}" x2="{x1}" y2="{y1}"/><line class="lz2" x1="{HUB[0]}" y1="{HUB[1]}" x2="{x1}" y2="{y1}"/>'
                    f'<circle cx="{x1}" cy="{y1}" r="9" class="lz3"/></g>')
        for j in range(6):
            t0 = 20.4 + j * 0.09 + k * 0.05
            css.append(kf(f"d{k}{j}", [(t0 - 0.05, "opacity:0;transform:scale(.2)"), (t0 + 0.12, "opacity:1;transform:scale(1.35)"), (t0 + 0.3, "opacity:1;transform:scale(1)"),
                                       (END, "opacity:1;transform:scale(1)"), (DUR - 0.2, "opacity:0;transform:scale(1)")]))
            body.append(f'<circle {A(f"d{k}{j}", "fb")} cx="{AX + 16 + j * 22}" cy="{y + AH + 13}" r="5.5" fill="{DOTS[j]}"/>')
    css.append(fade("same", 21.2, END, 0.4))
    body.append(f'<text {A("same", "s2 coolf2")} x="{AX + AW / 2}" y="{AGENTS[-1][1] + AH + 38}" text-anchor="middle">the same dots for every agent</text>')

    paused = f".a,.mouth{{animation-play-state:paused}}svg{{--t:{frame}s}}" if frame is not None else ""
    style = ("svg{--bg:#fbfaf7;--ink:#1c1b19;--mute:#8d887d;--card:#fff;--hot:#b3401f;--cool:#1f6f6b;--track:#e6e2d8;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}"
             "@media (prefers-color-scheme:dark){svg{--bg:#121311;--ink:#ecebe6;--mute:#8f8b82;--card:#1c1e1b;--hot:#f08a63;--cool:#6fd1c8;--track:#2a2c28}}"
             f".a{{animation-duration:{DUR:.0f}s;animation-timing-function:ease-in-out;animation-iteration-count:infinite;animation-fill-mode:both;animation-delay:calc(var(--t,0s) * -1)}}"
             ".fb{transform-box:fill-box;transform-origin:center}.sx{transform-box:fill-box;transform-origin:left center}.gate{transform-box:fill-box;transform-origin:50% 0%}"
             ".mouth{transform-box:fill-box;transform-origin:center;animation:mouth .32s ease-in-out infinite}"
             ".ink{fill:var(--ink)}.inkf{fill:var(--ink)}.bgf{fill:var(--bg)}.bgs{stroke:var(--bg);stroke-width:2.4;stroke-linecap:round}"
             ".card{fill:var(--card)}.inks{stroke:var(--ink);stroke-width:2}.cools{stroke:var(--cool);stroke-width:2.5}.mutes{stroke:var(--mute);stroke-width:2}"
             ".hot{stroke:var(--hot)}.hotf{fill:var(--hot)}.cool{stroke:var(--cool)}.coolf{fill:var(--cool)}.coolbg{fill:var(--cool)}.track{fill:var(--track)}"
             ".hotf2{fill:var(--hot)}.coolf2{fill:var(--cool)!important;font-weight:700}"
             ".ln{stroke-width:3;stroke-linecap:round}.dash{stroke-dasharray:3 7;stroke-linecap:round}.ring{fill:none;stroke:var(--mute);stroke-width:2;stroke-dasharray:3 3}"
             ".h{fill:var(--ink);font-size:22px;font-weight:700;letter-spacing:.04em}.s{fill:var(--mute);font-size:13px}"
             ".s2{fill:var(--mute);font-size:11.5px}.s2b{fill:var(--mute);font-size:11px;font-weight:700;letter-spacing:.1em}.lab{fill:var(--ink);font-size:14px;font-weight:700}"
             ".mono{fill:var(--ink);font-size:13.5px}.yt{fill:#fff;font-size:12px;font-weight:700}.yt2{fill:#fff;font-size:9.5px;opacity:.9}"
             ".tokn{font-size:15px;font-weight:700}.emp{fill:var(--hot);font-size:12px;font-weight:700}.coin{fill:var(--hot);font-size:11px;font-weight:700}"
             ".lz1{stroke:var(--cool);stroke-width:11;opacity:.28;stroke-linecap:round}.lz2{stroke:var(--cool);stroke-width:3.5;stroke-linecap:round}.lz3{fill:var(--cool);opacity:.6}"
             "@media (prefers-reduced-motion:reduce){.a,.mouth{animation-play-state:paused}svg{--t:29s}}" + paused + "".join(css))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">'
           '<title id="t">From dansplain to N.I.R.D. B.O.X.</title>'
           '<desc id="d">Act one: Dan prompts three command-line agents. Their questions go out through a tool toll to the internet and the files. '
           'Each trip adds to a token meter and comes back empty, and is tried again, while Dan repeats himself and it bounces off. '
           'A light bulb comes on: the record is in AgentsView. Act two: Dan prompts again. The toll gates are down; a nudger named R.E.Q. + C.H.E.X. '
           'sends the questions to AgentsView, which fires the context back to each agent. Each agent acknowledges the record before its first token '
           'and works with full context. The same row of dots sits under every agent and the token meter stays low.</desc>'
           f'<style>{style}</style><rect width="{W}" height="{H}" fill="var(--bg)"/>' + "".join(body) + "".join(top) + "</svg>")
    open(out_path, "w").write(svg)
    print(os.path.relpath(out_path), len(svg), "bytes")


if __name__ == "__main__":
    main()
