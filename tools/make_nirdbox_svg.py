#!/usr/bin/env python3
"""Write docs/nirdbox.svg: one looping 24-second animation in three scenes.

  1. D.A.N.S.P.L.A.I.N.  Dan yells context at the CLI agents. It bounces off.
  2. The light bulb.     The record already holds it (AgentsView).
  3. N.I.R.D. B.O.X.     On the typed prompt, session dots swarm each agent, poke it, and settle as the SAME row
                         of dots under every agent. Each agent takes a knee first.

Every animated element shares one 24 s timeline and takes its position in it from the CSS variable --t, so a still
frame for checking is the same file with --t set and the animations paused:

  python3 tools/make_nirdbox_svg.py                 # writes docs/nirdbox.svg
  python3 tools/make_nirdbox_svg.py --frame 13 out.svg   # paused at 13 s
"""
import math
import os
import sys

DUR = 24.0
HERE = os.path.dirname(os.path.abspath(__file__))
AGENTS = [("claude", 62), ("grok", 162), ("codex", 262)]   # name, top y
AX, AW, AH = 640, 200, 62                                   # agent box x, width, height
HUB = (410, 70)
MOUTH = (172, 178)
DOTS = ["#d9483b", "#e09f1f", "#2f9e8f", "#3b6fd9", "#8a4fd0", "#5c6b73"]
YELLS = ["we did this already", "it's in the record", "check the sessions", "CONTEXT!", "like I said..."]


def p(t):
    return f"{max(0.0, min(100.0, t / DUR * 100)):.2f}%"


def kf(name, frames):
    """frames: list of (seconds, css declarations). Adds 0% and 100% holds."""
    frames = sorted(frames)
    out = [f"@keyframes {name}{{"]
    if frames[0][0] > 0:
        out.append(f"0%{{{frames[0][1]}}}")
    for t, d in frames:
        out.append(f"{p(t)}{{{d}}}")
    if frames[-1][0] < DUR:
        out.append(f"100%{{{frames[-1][1]}}}")
    out.append("}")
    return "".join(out)


def fade(name, t_in, t_out, d=0.35):
    return kf(name, [(max(0, t_in - d), "opacity:0"), (t_in, "opacity:1"), (t_out, "opacity:1"), (min(DUR, t_out + d), "opacity:0")])


def main():
    frame = None
    out_path = os.path.join(HERE, "..", "docs", "nirdbox.svg")
    if "--frame" in sys.argv:
        i = sys.argv.index("--frame"); frame = float(sys.argv[i + 1]); out_path = sys.argv[i + 2]
    css, body = [], []

    # ---------------- captions
    caps = [(0.3, 6.7, "D.A.N.S.P.L.A.I.N.", "Dan Again Narrates Something Previously Logged. It bounces off."),
            (7.3, 10.0, "The record already holds it.", "Every session of every agent is in AgentsView."),
            (10.6, 19.4, "N.I.R.D. B.O.X.", "No Improvising: Read Dots. Before Operating, eXamine. Every agent takes a knee."),
            (20.0, 23.5, "R.E.Q. + C.H.E.X.", "The same dots for every agent, wherever it is in its journey.")]
    for i, (a, b, h, s) in enumerate(caps):
        css.append(fade(f"cap{i}", a, b))
        body.append(f'<g class="a" style="animation-name:cap{i};opacity:0"><text class="h" x="480" y="388" text-anchor="middle">{h}</text>'
                    f'<text class="s" x="480" y="412" text-anchor="middle">{s}</text></g>')

    # ---------------- Dan
    css.append(fade("yell", 0.5, 6.4, 0.2))
    css.append("@keyframes mouth{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1.5)}}")
    css.append(kf("calm", [(6.4, "opacity:0"), (6.7, "opacity:1")]))
    body.append('<g transform="translate(130 215)">'
                '<path class="ink" d="M-34 62 q0 -52 34 -52 q34 0 34 52 z"/><circle class="ink" cx="0" cy="-22" r="27"/>'
                '<circle class="bgf" cx="9" cy="-28" r="3.2"/>'
                '<g class="a" style="animation-name:yell;opacity:0">'
                '<ellipse class="bgf mouth" cx="14" cy="-12" rx="5.5" ry="5"/>'
                '<path class="hot ln" d="M40 -30 l16 -8 M43 -14 l18 0 M40 2 l16 8"/></g>'
                '<path class="a bgs" style="animation-name:calm;opacity:0" d="M6 -11 q8 5 16 0" fill="none"/>'
                '<text class="lab" x="0" y="84" text-anchor="middle">Dan</text></g>')

    # ---------------- light bulb
    css.append(kf("bulb", [(7.0, "opacity:0;transform:scale(.5)"), (7.3, "opacity:1;transform:scale(1.2)"), (7.6, "opacity:1;transform:scale(1)"),
                           (23.4, "opacity:1;transform:scale(1)"), (23.8, "opacity:0;transform:scale(1)")]))
    css.append(kf("glow", [(7.0, "opacity:0"), (7.3, "opacity:.55"), (8.2, "opacity:.25"), (9.1, "opacity:.5"), (23.4, "opacity:.3"), (23.8, "opacity:0")]))
    body.append('<g transform="translate(130 118)"><circle class="a" style="animation-name:glow;opacity:0" r="30" fill="#f2c230"/>'
                '<g class="a fb" style="animation-name:bulb;opacity:0"><circle r="14" fill="#f2c230"/><rect x="-6" y="12" width="12" height="9" rx="2" class="ink"/>'
                '<path class="hot ln" d="M0 -22 v-9 M-17 -14 l-7 -6 M17 -14 l7 -6"/></g></g>')

    # ---------------- AgentsView hub + the link from the idea to it
    css.append(kf("hub", [(8.4, "opacity:0"), (8.9, "opacity:1"), (23.4, "opacity:1"), (23.8, "opacity:0")]))
    css.append(kf("hubp", [(11.5, "transform:scale(1)"), (11.8, "transform:scale(1.25)"), (12.3, "transform:scale(1)")]))
    css.append(fade("link", 9.0, 11.2, 0.3))
    ring = "".join(f'<circle cx="{26 * math.cos(math.radians(a)):.1f}" cy="{26 * math.sin(math.radians(a)):.1f}" r="2.6" fill="{DOTS[i % 6]}"/>'
                   for i, a in enumerate(range(0, 360, 30)))
    body.append(f'<path class="a cool dash" style="animation-name:link;opacity:0" d="M152 104 Q260 40 {HUB[0] - 36} {HUB[1]}" fill="none"/>')
    body.append(f'<g transform="translate({HUB[0]} {HUB[1]})"><g class="a" style="animation-name:hub;opacity:0">'
                f'<g class="a fb" style="animation-name:hubp"><circle r="34" class="card cools"/>{ring}</g>'
                '<text class="lab" x="0" y="56" text-anchor="middle">AgentsView</text>'
                '<text class="s2" x="0" y="72" text-anchor="middle">every session, every agent</text></g></g>')

    # ---------------- typed prompt
    css.append(kf("prompt", [(10.0, "opacity:0"), (10.4, "opacity:1"), (23.4, "opacity:1"), (23.8, "opacity:0")]))
    css.append(kf("ptxt", [(10.5, "opacity:0"), (11.2, "opacity:1")]))
    css.append(kf("send", [(11.2, f"opacity:0;transform:translate(150px,318px)"), (11.3, "opacity:1;transform:translate(150px,318px)"),
                           (11.8, f"opacity:1;transform:translate({HUB[0]}px,{HUB[1]}px)"), (11.9, f"opacity:0;transform:translate({HUB[0]}px,{HUB[1]}px)")]))
    body.append('<g class="a" style="animation-name:prompt;opacity:0"><rect class="card inks" x="40" y="318" width="220" height="34" rx="8"/>'
                '<text class="a mono" style="animation-name:ptxt;opacity:0" x="54" y="340">&gt; next task</text></g>')
    body.append('<circle class="a" style="animation-name:send;opacity:0" r="5" fill="#2f9e8f"/>')

    # ---------------- agents
    css.append(kf("knee", [(12.6, "transform:translate(0,0) rotate(0deg)"), (13.6, "transform:translate(0,12px) rotate(-2.5deg)"),
                           (23.0, "transform:translate(0,12px) rotate(-2.5deg)"), (23.8, "transform:translate(0,0) rotate(0deg)")]))
    css.append(kf("stA", [(0.0, "opacity:1"), (12.6, "opacity:1"), (13.0, "opacity:0"), (23.6, "opacity:0"), (23.9, "opacity:1")]))
    css.append(kf("stB", [(15.9, "opacity:0"), (16.4, "opacity:1"), (23.4, "opacity:1"), (23.8, "opacity:0")]))
    for name, y in AGENTS:
        body.append(f'<g transform="translate({AX} {y})"><g class="a fb" style="animation-name:knee">'
                    f'<rect class="card inks" width="{AW}" height="{AH}" rx="9"/><circle cx="14" cy="13" r="3.5" class="mute"/><circle cx="26" cy="13" r="3.5" class="mute"/>'
                    f'<text class="mono" x="14" y="36">&gt;_ {name}</text>'
                    f'<text class="a s2" style="animation-name:stA" x="14" y="53">starts from scratch</text>'
                    f'<text class="a s2 coolf" style="animation-name:stB;opacity:0" x="14" y="53">same dots as every other agent</text></g></g>')

    # ---------------- yells that bounce off
    for i, txt in enumerate(YELLS):
        t0 = 0.6 + i * 1.12
        _, y = AGENTS[i % 3]
        ix, iy = AX - 14, y + AH / 2
        w = 16 + len(txt) * 7.3
        css.append(kf(f"y{i}", [(t0 - 0.05, f"opacity:0;transform:translate({MOUTH[0]}px,{MOUTH[1]}px)"), (t0, f"opacity:1;transform:translate({MOUTH[0]}px,{MOUTH[1]}px)"),
                                (t0 + 1.0, f"opacity:1;transform:translate({ix - w:.0f}px,{iy:.0f}px)"),
                                (t0 + 1.25, f"opacity:1;transform:translate({ix - w - 46:.0f}px,{iy + 14:.0f}px)"),
                                (t0 + 1.9, f"opacity:0;transform:translate({ix - w - 80:.0f}px,{iy + 78:.0f}px)")]))
        css.append(kf(f"r{i}", [(t0 + 1.0, "transform:rotate(0deg)"), (t0 + 1.9, f"transform:rotate({22 if i % 2 else -22}deg)")]))
        css.append(kf(f"s{i}", [(t0 + 0.9, "opacity:0"), (t0 + 1.02, "opacity:1"), (t0 + 1.4, "opacity:0")]))
        body.append(f'<g class="a" style="animation-name:y{i};opacity:0"><g class="a fb" style="animation-name:r{i}">'
                    f'<rect class="hotf" x="0" y="-13" width="{w:.0f}" height="26" rx="13"/><text class="yt" x="{w / 2:.0f}" y="5" text-anchor="middle">{txt}</text></g></g>')
        body.append(f'<path class="a hot ln" style="animation-name:s{i};opacity:0" d="M{AX - 8} {y + 6} q-12 {AH / 2 - 6} 0 {AH - 12}" fill="none"/>')

    # ---------------- the swarm: session dots poke each agent, then settle as the same row under every agent
    for k, (name, y) in enumerate(AGENTS):
        cx, cy = AX + AW / 2, y + AH / 2
        for j in range(6):
            t0 = 11.9 + j * 0.06 + k * 0.12
            fr = [(t0 - 0.05, f"opacity:0;transform:translate({HUB[0]}px,{HUB[1]}px)"), (t0, f"opacity:1;transform:translate({HUB[0]}px,{HUB[1]}px)")]
            t, n = t0 + 0.9, 0
            while t < 15.3:
                ang = math.radians(j * 60 + n * 43)
                rad = 1.0 if n % 2 == 0 else 0.66                      # out, then a poke toward the agent
                fr.append((t, f"opacity:1;transform:translate({cx + 128 * rad * math.cos(ang):.0f}px,{cy + 58 * rad * math.sin(ang):.0f}px)"))
                t += 0.42; n += 1
            rx, ry = AX + 34 + j * 26, y + AH + 12 + 11                 # final row, under the kneeling agent
            fr += [(16.1, f"opacity:1;transform:translate({rx}px,{ry}px)"), (23.2, f"opacity:1;transform:translate({rx}px,{ry}px)"),
                   (23.6, f"opacity:0;transform:translate({rx}px,{ry}px)")]
            css.append(kf(f"d{k}{j}", fr))
            body.append(f'<circle class="a" style="animation-name:d{k}{j};opacity:0" r="5.5" fill="{DOTS[j]}"/>')

    paused = f".a{{animation-play-state:paused}}svg{{--t:{frame}s}}" if frame is not None else ""
    style = ("svg{--bg:#fbfaf7;--ink:#1c1b19;--mute:#8d887d;--card:#fff;--hot:#b3401f;--cool:#1f6f6b;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}"
             "@media (prefers-color-scheme:dark){svg{--bg:#121311;--ink:#ecebe6;--mute:#8f8b82;--card:#1c1e1b;--hot:#f08a63;--cool:#6fd1c8}}"
             f".a{{animation-duration:{DUR:.0f}s;animation-timing-function:ease-in-out;animation-iteration-count:infinite;animation-fill-mode:both;animation-delay:calc(var(--t,0s) * -1)}}"
             ".fb{transform-box:fill-box;transform-origin:center}"
             ".mouth{transform-box:fill-box;transform-origin:center;animation:mouth .32s ease-in-out infinite}"
             ".ink{fill:var(--ink)}.bgf{fill:var(--bg)}.bgs{stroke:var(--bg);stroke-width:2.4;stroke-linecap:round}.mute{fill:var(--mute)}"
             ".card{fill:var(--card)}.inks{stroke:var(--ink);stroke-width:2}.cools{stroke:var(--cool);stroke-width:2.5}"
             ".hot{stroke:var(--hot)}.hotf{fill:var(--hot)}.cool{stroke:var(--cool)}.coolf{fill:var(--cool)!important;font-weight:700}"
             ".ln{stroke-width:3;stroke-linecap:round}.dash{stroke-width:2.5;stroke-dasharray:5 6;stroke-linecap:round}"
             ".h{fill:var(--ink);font-size:22px;font-weight:700;letter-spacing:.04em}.s{fill:var(--mute);font-size:13.5px}"
             ".s2{fill:var(--mute);font-size:11.5px}.lab{fill:var(--ink);font-size:14px;font-weight:700}.mono{fill:var(--ink);font-size:14px}"
             ".yt{fill:#fff;font-size:12px;font-weight:700}"
             "@media (prefers-reduced-motion:reduce){.a,.mouth{animation-play-state:paused}svg{--t:21s}}" + paused + "".join(css))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 430" role="img" aria-labelledby="t d">'
           '<title id="t">From dansplain to N.I.R.D. B.O.X.</title>'
           '<desc id="d">Dan yells context at three command-line agents and it bounces off. A light bulb comes on over Dan: the record already '
           'holds it, in AgentsView. On his next typed prompt, dots from AgentsView swarm each agent and poke it. Each agent takes a knee, and '
           'the same row of dots settles under every agent.</desc>'
           f'<style>{style}</style><rect width="960" height="430" fill="var(--bg)"/>' + "".join(body) + "</svg>")
    open(out_path, "w").write(svg)
    print(os.path.relpath(out_path), len(svg), "bytes")


if __name__ == "__main__":
    main()
