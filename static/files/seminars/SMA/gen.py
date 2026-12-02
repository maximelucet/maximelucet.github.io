#!/usr/bin/env python3
"""Generate index.html (reveal.js) for the 'Multilevel Fair Allocation' talk.

Usage:  python3 gen.py      (no dependency; writes index.html next to this file)

Animated slides work with a 'data-step' attribute that deck.js puts on the
current slide (= number of fragment groups shown).  The Anim class below
writes, for each step, the CSS state of every animated element.
"""
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))

INK = "#1f1b2e"
MUTED = "#6e6a80"
EDGE = "#c5c0d6"
ACC = "#5b2ea6"        # purple accent
ACC2 = "#efe8fb"       # light purple
OR = "#f07f1d"         # orange accent / highlights
ORL = "#fff1e3"        # light orange
BLUE = "#3366c2"
BLUEL = "#e6eefb"
ITEM = {1: "#3366c2", 2: "#2f8a55", 3: "#128a8a", 4: "#b03a48", 5: "#c0587e", 6: "#55657e"}

ANIM_CSS = []


class Anim:
    """Per-step CSS states for one slide (fill-forward between defined steps)."""
    def __init__(self, sid, n):
        self.sid, self.n = sid, n

    def state(self, sel, states):
        cur = states.get(0, "")
        if cur:
            ANIM_CSS.append(f"#{self.sid} {sel}{{{cur}}}")
        for s in range(1, self.n + 1):
            if s in states:
                cur = states[s]
            ANIM_CSS.append(f'#{self.sid}[data-step="{s}"] {sel}{{{cur}}}')

    def only(self, sel, steps, on, off):
        """Style `on` at the listed steps, `off` elsewhere."""
        self.state(sel, {s: (on if s in steps else off) for s in range(0, self.n + 1)})

    def from_(self, sel, step, on, off):
        self.state(sel, {0: off, step: on})

    def show(self, sel, steps):
        self.only(sel, steps, "opacity:1;visibility:visible;transform:none;",
                  "opacity:0;visibility:hidden;transform:translateY(10px);")


def T(x, y):
    return f"transform:translate({x}px,{y}px);"


# ---------------------------------------------------------------- SVG pieces
def person(x, y, cls=""):
    return (f'<g class="person {cls}" transform="translate({x},{y})">'
            f'<rect class="pbg" x="-14" y="-20" width="28" height="40" rx="8"/>'
            f'<circle class="pf" cx="0" cy="-8" r="5.5" fill="#5d5a70"/>'
            f'<path class="pf" d="M-9 13 C-9 2 9 2 9 13 Z" fill="#5d5a70"/></g>')


def hospital(x, y, s=1.0, cls=""):
    return (f'<g class="hosp {cls}" transform="translate({x},{y}) scale({s})">'
            '<rect x="-12" y="-14" width="24" height="28" rx="3" fill="#fff" stroke="#5d5a70" stroke-width="2"/>'
            '<rect x="-3" y="-10" width="6" height="14" fill="#d64545"/><rect x="-7" y="-6" width="14" height="6" fill="#d64545"/>'
            '<rect x="-4" y="7" width="8" height="7" fill="#5d5a70"/></g>')


def wbub(x, y, text, cls="wchip"):
    """Weight: solid purple bubble."""
    w = max(22, 9 * len(text) + 12)
    return (f'<g class="{cls}"><rect x="{x-w/2}" y="{y-11}" width="{w}" height="22" rx="11" fill="{ACC}"/>'
            f'<text x="{x}" y="{y+5}" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">{text}</text></g>')


def cpill(x, y, text, cls="cc", color=OR):
    """Counter: outlined pill (picks / weight)."""
    w = 9.5 * len(text) + 16
    return (f'<g class="{cls}"><rect x="{x-w/2}" y="{y-11}" width="{w}" height="22" rx="5" fill="#fff" '
            f'stroke="{color}" stroke-width="2" stroke-dasharray="0"/><text x="{x}" y="{y+5}" text-anchor="middle" '
            f'font-size="14" font-weight="700" fill="{color}">{text}</text></g>')


def tag(x, y, text, color, cls=""):
    return (f'<g class="tag {cls}"><circle cx="{x}" cy="{y}" r="15" fill="{color}"/>'
            f'<text x="{x}" y="{y+7}" text-anchor="middle" font-size="21" font-style="italic" font-weight="400" '
            f'font-family="KaTeX_Math" fill="#fff">{text}</text></g>')


def token(item, cls="", ghost=False):
    c = ITEM[item]
    if ghost:
        body = (f'<rect x="-17" y="-12" width="34" height="24" rx="7" fill="#fff" stroke="{c}" stroke-width="2" stroke-dasharray="4 3"/>'
                f'<text x="-2" y="5" text-anchor="middle" font-size="16" font-style="italic" fill="{c}">g<tspan font-size="11" dy="3" font-style="normal">{item}</tspan></text>')
    else:
        body = (f'<rect x="-17" y="-12" width="34" height="24" rx="7" fill="{c}"/>'
                f'<text x="-2" y="5" text-anchor="middle" font-size="16" font-style="italic" fill="#fff">g<tspan font-size="11" dy="3" font-style="normal">{item}</tspan></text>')
    return f'<g class="tok {cls}">{body}</g>'


class Tree:
    """Small tree-drawing helper: boxes, circles, people, hospitals, curved edges."""
    def __init__(self, W, H, cls="tree"):
        self.W, self.H, self.cls = W, H, cls
        self.nodes, self.edges, self.extra = {}, [], []

    def box(self, key, x, y, label, level, weight=None):
        w = max(70, 9.4 * len(label) + 30)
        self.nodes[key] = dict(kind="box", x=x, y=y, label=label, level=level, w=w, top=y - 17, bot=y + 17, weight=weight)

    def circ(self, key, x, y, label, level, weight=None, r=16):
        self.nodes[key] = dict(kind="circ", x=x, y=y, label=label, level=level, r=r, top=y - r, bot=y + r, weight=weight)

    def leaf(self, key, x, y, kind="person"):
        self.nodes[key] = dict(kind=kind, x=x, y=y, top=y - 20, bot=y + 16)

    def dots(self, key, x, y):
        self.nodes[key] = dict(kind="dots", x=x, y=y, top=y - 8, bot=y)

    def mid(self, key, x, y):
        """Intermediate levels, drawn as a vertical ellipsis."""
        self.nodes[key] = dict(kind="mid", x=x, y=y, top=y - 11, bot=y + 11)

    def edge(self, p, c, dashed=False):
        self.edges.append((p, c, dashed))

    def svg(self, chips=True, extra_after=""):
        o = [f'<svg viewBox="0 0 {self.W} {self.H}" class="{self.cls}">']
        for p, c, d in self.edges:
            a, b = self.nodes[p], self.nodes[c]
            x1, y1, x2, y2 = a["x"], a["bot"], b["x"], b["top"]
            my = (y1 + y2) / 2
            da = ' stroke-dasharray="3 5"' if d else ""
            o.append(f'<path class="e e-{p}-{c}" d="M{x1} {y1} C{x1} {my} {x2} {my} {x2} {y2}" fill="none" stroke="{EDGE}" stroke-width="2"{da}/>')
        o.extend(self.extra)
        for k, n in self.nodes.items():
            if n["kind"] == "box":
                fill, stroke, tc, fw = {0: (ACC, ACC, "#fff", 700), 1: (ACC2, "#c3b2e6", INK, 600)}.get(n["level"], ("#f7f5fb", "#d3cde3", INK, 500))
                o.append(f'<g class="nd nd-{k}"><rect x="{n["x"]-n["w"]/2}" y="{n["y"]-17}" width="{n["w"]}" height="34" rx="17" '
                         f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/><text x="{n["x"]}" y="{n["y"]+5}" text-anchor="middle" '
                         f'font-size="17" font-weight="{fw}" fill="{tc}">{html.escape(n["label"])}</text></g>')
                if chips and n["weight"] is not None:
                    o.append(wbub(n["x"] + n["w"] / 2 + 2, n["y"] - 16, str(n["weight"]), cls=f"wchip wc-{k}"))
            elif n["kind"] == "circ":
                fill = {0: ACC, 1: ACC2}.get(n["level"], "#fff")
                tc = "#fff" if n["level"] == 0 else INK
                o.append(f'<g class="nd nd-{k}"><circle cx="{n["x"]}" cy="{n["y"]}" r="{n["r"]}" fill="{fill}" stroke="#5d5a70" stroke-width="1.5"/>'
                         f'<text x="{n["x"]}" y="{n["y"]+5}" text-anchor="middle" font-size="{14 if n["r"]<15 else 17}" fill="{tc}" font-weight="600">{n["label"]}</text></g>')
                if chips and n["weight"] is not None:
                    o.append(wbub(n["x"] + n["r"] + 3, n["y"] - n["r"], str(n["weight"]), cls=f"wchip wc-{k}"))
            elif n["kind"] == "person":
                o.append(person(n["x"], n["y"], cls=f"nd-{k}"))
            elif n["kind"] == "hosp":
                o.append(hospital(n["x"], n["y"], cls=f"nd-{k}"))
            elif n["kind"] == "dots":
                o.append(f'<text class="dts" x="{n["x"]}" y="{n["y"]+4}" text-anchor="middle" font-size="18" fill="{MUTED}">…</text>')
            elif n["kind"] == "mid":
                o.append(f'<g class="midg nd-{k}">' + "".join(f'<circle cx="{n["x"]}" cy="{n["y"]+dy}" r="2.6" fill="{MUTED}"/>' for dy in (-7, 0, 7)) + '</g>')
        o.append(extra_after)
        o.append("</svg>")
        return "".join(o)


def restos(root="Restos du cœur", w=(2, 1), g=((3, 2), (3, 2)), leaf="person", leaves=True, W=1000, H=None, cls="tree"):
    mid = leaves and leaf == "person"
    H = H or (295 if mid else 255)
    t = Tree(W, H, cls)
    t.box("root", W / 2, 25, root, 0)
    kids = [("idf", "Île-de-France", W * 0.27), ("occ", "Occitanie", W * 0.73)]
    grand = [[("ssd", "Seine-Saint-Denis", W * 0.12), ("par", "Paris", W * 0.38)],
             [("her", "Hérault", W * 0.62), ("hg", "Haute-Garonne", W * 0.88)]]
    for i, (k, lab, x) in enumerate(kids):
        t.box(k, x, 100, lab, 1, w[i])
        t.edge("root", k)
        for j, (gk, gl, gx) in enumerate(grand[i]):
            t.box(gk, gx, 172, gl, 2, g[i][j])
            t.edge(k, gk)
            if not leaves:
                continue
            src, ly = gk, 228
            if mid:
                t.mid(f"{gk}m", gx, 215)
                t.edge(gk, f"{gk}m", dashed=True)
                src, ly = f"{gk}m", 268
            for m, dx in enumerate((-26, 26)):
                t.leaf(f"{gk}{m}", gx + dx, ly, leaf)
                t.edge(src, f"{gk}{m}")
            t.dots(f"{gk}d", gx + 66, ly - 2)
            t.edge(src, f"{gk}d", dashed=True)
    return t


def legend(kind="w"):
    if kind == "w":
        ic = (f'<svg viewBox="0 0 26 22" width="26" height="22"><rect x="1" y="1" width="24" height="20" rx="10" fill="{ACC}"/>'
              f'<text x="13" y="16" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">w</text></svg>')
        return f'<div class="legend">{ic} weight</div>'
    ic = (f'<svg viewBox="0 0 44 22" width="44" height="22"><rect x="1" y="1" width="42" height="20" rx="5" fill="#fff" stroke="{OR}" stroke-width="2"/>'
          f'<text x="22" y="16" text-anchor="middle" font-size="13" font-weight="700" fill="{OR}">t/w</text></svg>')
    return f'<div class="legend">{ic} picks / weight</div>'


# ---------------------------------------------------------------- slide helpers
KIND = {"def": "Definition", "thm": "Theorem", "rmk": "Remark", "alg": "Algorithm", "key": "Key idea",
        "res": "Results", "q": "Open questions", "ref": "References", "ex": "Example", "cor": "Corollary",
        "nb": "Note", "bad": "Results"}


def box(kind, title="", body="", label=None, cls="", frag=None, right=""):
    lab = label if label is not None else KIND[kind]
    t = f'<span class="bt">{title}</span>' if title else ""
    r = f'<span class="br">{right}</span>' if right else ""
    f = ""
    if frag is not None:
        cls += " fragment fade-up"
        if frag != "":
            f = f' data-fragment-index="{frag}"'
    return f'<div class="box {kind} {cls}"{f}><div class="bh"><span class="bk">{lab}</span>{t}{r}</div><div class="bb">{body}</div></div>'


def fr(x, idx=None, style="fade-up", tag="div", cls=""):
    i = f' data-fragment-index="{idx}"' if idx is not None else ""
    return f'<{tag} class="fragment {style} {cls}"{i}>{x}</{tag}>'


def trig(idx):
    return f'<span class="fragment trig" data-fragment-index="{idx}"></span>'


def trigs(n):
    return "".join(trig(i) for i in range(n))


def cite(k):
    return f'<span class="cite">[{k}]</span>'


def slide(kicker, title, body, sid=None, attrs="", cls=""):
    i = f' id="{sid}"' if sid else ""
    return (f'<section{i} class="std {cls}" {attrs}><div class="frame"><header class="hd"><div class="kick">{kicker}</div><h1>{title}</h1></header>'
            f'<div class="bd">{body}</div></div></section>')


PARTS = [("I", "Classical Fair Allocation", []),
         ("II", "Multilevel Fair Allocation", ["Model", "Theoretical and experimental results", "Take-away message"]),
         ("III", "Multilevel Fair Allocation with Two-Sided Preferences", ["Model", "Algorithm", "Perspectives"]),
         ("IV", "Conclusion", [])]


def section(p, sub=None):
    num, title, subs = PARTS[p]
    items = "".join(f'<li class="{"cur" if sub == j else ""}">{s}</li>' for j, s in enumerate(subs))
    agenda = "".join(f'<li class="{"cur" if q == p else ""}"><span>Part {n}</span>{t}</li>' for q, (n, t, _) in enumerate(PARTS))
    if sub is None:
        head = f'<div class="pnum">Part {num}</div><h2>{title}</h2>'
    else:
        head = f'<div class="pnum">Part {num} · {title}</div><h2>{subs[sub]}</h2>'
    subl = f'<ul class="subs">{items}</ul>' if subs else ""
    return (f'<section data-state="plain" class="sect"><div class="sl">{head}{subl}</div>'
            f'<ol class="agenda">{agenda}</ol></section>')


S = []

# ================================================================= TITLE
deco = ['<svg viewBox="0 0 420 420" class="deco">']
pts = {"r": (210, 60), "a": (110, 170), "b": (310, 170), "c": (55, 290), "d": (165, 290), "e": (255, 290), "f": (365, 290)}
for p, c in [("r", "a"), ("r", "b"), ("a", "c"), ("a", "d"), ("b", "e"), ("b", "f")]:
    (x1, y1), (x2, y2) = pts[p], pts[c]
    deco.append(f'<path d="M{x1} {y1} C{x1} {(y1+y2)/2} {x2} {(y1+y2)/2} {x2} {y2}" stroke="#d6caf0" stroke-width="3" fill="none"/>')
for k, (x, y) in pts.items():
    deco.append(f'<circle cx="{x}" cy="{y}" r="{22 if k == "r" else 17}" fill="{ACC if k == "r" else ACC2}" stroke="{ACC}" stroke-width="2"/>')
for i, x in enumerate((35, 75, 145, 185, 235, 275, 345, 385)):
    deco.append(f'<g transform="translate({x},370)">{token(i % 6 + 1)}</g>')
deco.append("</svg>")
S.append(f'''<section data-state="plain" class="title">
<div class="tl"><div class="kick">Seminar · LIP6</div>
<h1>Multilevel Fair Allocation</h1><div class="sub">on fair allocation in hierarchical structures</div>
<div class="authors"><span class="me">Maxime LUCET</span>, Nawal Benabbou, Aurélie Beynier, Nicolas Maudet</div>
<div class="inst">LIP6, CNRS, Sorbonne Université</div><div class="date">December 07, 2026</div></div>
<div class="tr">{"".join(deco)}</div></section>''')

# ================================================================= MOTIVATIONS
S.append(slide("Fair Allocation", "Motivations", f'''<div class="timeline">
<div class="tli"><div class="dot"></div><p>Fair allocation deals with the design of algorithms to allocate fairly some resources. {cite("Ste48; Fol67")}</p></div>
{fr(f'<div class="dot"></div><p>Traditionally, it focused on <span class="alert">fairness between individuals</span>, e.g. divorce settlements or inheritance. {cite("LMMS04; CKM+19")}</p>', cls="tli")}
{fr(f'<div class="dot"></div><p>More recently, <span class="alert">fair allocation between groups of individuals</span> drew interest, e.g. allocating office spaces to teams of a laboratory. {cite("CFSV19; BCEZ19; VZ23")}</p>', cls="tli")}
</div>'''))

S.append(section(0))

S.append(slide("Classical Fair Allocation", "Model",
    box("def", "A simple model", r'''<ul>
<li>a set of agents $\mathcal{N}=\{1,\dots,n\}$</li>
<li>a set of indivisible resources $\mathcal{G}=\{g_1,\dots,g_m\}$</li>
<li>an agent $i\in\mathcal{N}$ has an additive utility function over $\mathcal{G}$, s.t. $v_i(S)=\sum_{g\in S} v_i(\{g\})$ for $S\subseteq\mathcal{G}$</li></ul>''')
    + box("def", "Allocation", r'''$A:\mathcal{N}\to 2^{\mathcal{G}}$ is an allocation if<ul>
<li>$\bigcup_{i\in\mathcal{N}} A(i)\subseteq\mathcal{G}$</li>
<li>$A(i)\cap A(j)=\emptyset$ for any $i\neq j\in\mathcal{N}$</li></ul>''', frag="")))

# ---- Fairness: approaches -> examples -> envy-freeness (one slide, 8 steps)
a = Anim("fair", 5)
ON = f"border-color:{ACC};background:{ACC2};box-shadow:0 0 0 3px {ACC2}, 0 8px 22px rgba(60,30,120,.14);opacity:1;"
OFF = "border-color:#e4e0ee;background:#fff;box-shadow:none;opacity:.45;"
NEU = "border-color:#e4e0ee;background:#fff;box-shadow:0 6px 18px rgba(30,20,60,.06);opacity:1;"
a.state(".ap-opt", {0: NEU, 1: ON, 3: OFF})
a.state(".ap-axi", {0: NEU, 1: OFF, 3: ON})
a.only(".panel", list(range(1, 6)), "opacity:1;transform:none;", "opacity:0;transform:translateY(14px);")
a.show(".L1", [1, 2]); a.show(".L3", [3, 4, 5])
for sel, st in [(".o1", 1), (".o2", 2), (".e1", 3), (".e2", 4), (".e3", 5)]:
    a.show(sel, list(range(st, 6)))
L1 = r"""<div class="lh">Optimization-based fairness</div>
<div class="it o1"><b>maxmin</b>: maximizing the lowest utility
$$A\in\arg\underset{A'}{\max}\ \underset{i\in\mathcal{N}}{\min}\ v_i(A'(i))$$</div>
<div class="it o2"><b>leximin</b>: maximizing the lowest utility, subject to that, maximizing the second lowest utility, and so on.
$$A\in\arg\underset{A'}{\mathrm{lex}\max}\ \underset{i\in\mathcal{N}}{\min}\ \big(v_1(A'(1)),\,\dots,\,v_n(A'(n))\big)$$
<div class="small">i.e. compare the utility vectors sorted increasingly, lexicographically.</div></div>"""
L3 = ('<div class="lh it e1">Axiomatic fairness · <span class="lhn">A popular notion of fairness is envy-freeness.</span></div>'
      + box("def", "Envy-freeness (EF)", r'Allocation $A$ is envy-free if for any pair of agents $i,j\in\mathcal{N}$, we have $$v_i(A(i))\ \ge\ v_i(A(j))$$', cls="it e1")
      + box("rmk", "", r'An EF allocation is not guaranteed to exist: suppose 2 agents, and 1 item.', cls="it e2")
      + box("def", "Envy-freeness up to one good (EF1)", r'Allocation $A$ is envy-free up to one good if for any pair of agents $i,j\in\mathcal{N}$, we have $$v_i(A(i))\ \ge\ v_i(A(j)\setminus\{g\})\quad\text{for some } g\in A(j).$$', cls="it e3"))
S.append(slide("Classical Fair Allocation", "Fairness",
    '<p class="lead">Researchers have proposed different approaches to fairness:</p>'
    '<div class="appr"><div class="ap ap-opt">Optimization-based fairness</div><div class="ap ap-axi">Axiomatic fairness</div></div>'
    f'<div class="panel"><div class="layer L1">{L1}</div><div class="layer L3">{L3}</div></div>'
    + trigs(5), sid="fair", cls="top"))

# ---- Round robin + animation
RR_PICKS = [(1, 1), (2, 3), (3, 2), (1, 4), (2, 5), (3, 6)]   # (agent, item)
RR_RANK = {1: [1, 2, 3, 4, 5, 6], 2: [1, 3, 2, 5, 4, 6], 3: [2, 1, 4, 3, 6, 5]}
a = Anim("rr", 6)
ax = {1: 110, 2: 290, 3: 470}
pool_x = {i: 140 + 66 * (i - 1) for i in range(1, 7)}
o = ['<svg viewBox="0 0 580 270" class="rrsvg">']
o.append(f'<text x="20" y="35" font-size="16" fill="{MUTED}">items</text>')
o.append(f'<text x="20" y="96" font-size="16" fill="{MUTED}">sequence</text>')
for k, (ag, it) in enumerate(RR_PICKS):
    x = 140 + 66 * k
    o.append(f'<g class="seq seq{k+1}"><rect x="{x-18}" y="74" width="36" height="32" rx="9"/><text x="{x}" y="97" text-anchor="middle" font-size="18" font-weight="600">{ag}</text></g>')
    a.only(f".seq{k+1} rect", [k + 1], f"fill:{OR};stroke:{OR};", "fill:#fff;stroke:#d3cde3;")
for ag, x in ax.items():
    o.append(f'<g class="ag ag{ag}"><rect x="{x-70}" y="135" width="140" height="38" rx="19"/><text x="{x}" y="160" text-anchor="middle" font-size="18" font-weight="700">Agent {ag}</text></g>')
    steps = [k + 1 for k, (g_, _) in enumerate(RR_PICKS) if g_ == ag]
    a.only(f".ag{ag} rect", steps, f"fill:{ORL};stroke:{OR};stroke-width:3;", "fill:#f7f5fb;stroke:#d3cde3;stroke-width:1.5;")
    a.only(f".rr-a{ag}", steps, f"background:{ORL};border-color:{OR};", "background:#fff;border-color:#e4e0ee;")
got = {1: 0, 2: 0, 3: 0}
for k, (ag, it) in enumerate(RR_PICKS):
    o.append(token(it, cls=f"t{it}"))
    dx = -22 + 44 * got[ag]
    got[ag] += 1
    a.state(f".t{it}", {0: T(pool_x[it], 30), k + 1: T(ax[ag] + dx, 210)})
    for ag2 in ax:
        a.from_(f".k-a{ag2}-{it}", k + 1, "opacity:.25;text-decoration:line-through;", "opacity:1;text-decoration:none;")
o.append("</svg>")
rr_ranks = "".join(f'<div class="rrow inl rr-a{ag}"><span class="rn">Agent {ag}</span><span class="rk">'
                   + r" $\succ$ ".join(f'<span class="k-a{ag}-{g}">$g_{g}$</span>' for g in RR_RANK[ag]) + '</span></div>' for ag in ax)
S.append(slide("Classical Fair Allocation", "Round robin algorithm",
    '<div class="cols"><div class="c40"><p>The simplest algorithm to compute an EF1 allocation is the Round Robin picking sequence.</p>'
    + box("alg", "Round Robin", r"""<ul><li>Fix a sequence $1,2,\dots,n,1,2,\dots$ of length $m$.</li>
<li>Iterate over this sequence, letting each agent pick her favorite item among the remaining ones.</li></ul>""")
    + '</div><div class="c60 demo">' + "".join(o) + rr_ranks + '<div class="demo-cap">Illustration: 3 agents, 6 items, agents’ rankings.</div></div></div>'
    + trigs(6), sid="rr"))

S.append(slide("Classical Fair Allocation", "Additional desirable properties",
    '<p class="lead">In addition to EF1, one may wish for efficiency, e.g., <i>Pareto-optimality</i>.</p>'
    + box("def", "Pareto-optimality", r"An allocation $A$ is Pareto-optimal if there exists no allocation $A'$ s.t. $v_i(A'(i))\ge v_i(A(i))$ <span class='nw'>for all $i\in\mathcal{N}$,</span> and the inequality is strict for at least one agent.")
    + fr('<p class="question">Is an EF1 + PO allocation guaranteed to exist?</p>', idx=0)
    + box("thm", body=f"{cite('CKM+19')} show that the allocation maximizing the Nash welfare is EF1 + PO. Formally, "
          + r"$$A\in\arg\max_{A'}\ \prod_{i\in\mathcal{N}} v_i(A'(i))$$", label="Theorem", title="For additive utilities, yes!", frag=1)
    + fr(f'<p>The existence of a polytime algorithm remains open.<sup>1</sup></p><div class="footnote"><sup>1</sup> {cite("BKV18")} provide a pseudo-polynomial time algorithm to compute an EF1 + PO allocation.</div>', idx=1)))

S.append(section(1))

ICONS = {
 "territory": '<path d="M24 4c-8 0-14 6-14 14 0 10 14 26 14 26s14-16 14-26c0-8-6-14-14-14z" fill="none" stroke="currentColor" stroke-width="3"/><circle cx="24" cy="18" r="5" fill="currentColor"/>',
 "univ": '<path d="M6 18 L24 8 L42 18 Z" fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/><path d="M11 22v14M19 22v14M29 22v14M37 22v14M6 40h36" stroke="currentColor" stroke-width="3"/>',
 "robot": '<rect x="10" y="14" width="28" height="24" rx="6" fill="none" stroke="currentColor" stroke-width="3"/><circle cx="19" cy="25" r="3" fill="currentColor"/><circle cx="29" cy="25" r="3" fill="currentColor"/><path d="M24 14V7M20 32h8M6 24v6M42 24v6" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><circle cx="24" cy="6" r="2.5" fill="currentColor"/>',
}
def icard(icon, text):
    return f'<div class="ic"><svg viewBox="0 0 48 48">{ICONS[icon]}</svg></div><div>{text}</div>'
S.append(slide("Multilevel Fair Allocation", "Motivations",
    '<p class="lead">Classical fair allocation is great, but in real life, agents may belong to groups, which themselves belong to higher-level groups, ultimately forming a <b>hierarchical structure</b>.</p><div class="cards three">'
    + fr(icard("territory", "Allocation of resources across a territory"), cls="card icard")
    + fr(icard("univ", "Allocation of materials in a hierarchical organization, e.g. a university"), cls="card icard")
    + fr(icard("robot", f"Allocation of tasks to robots with organizational roles {cite('GGLP26')}"), cls="card icard")
    + '</div>'))

S.append('''<section data-state="plain" class="paper"><div class="pcard">
<div class="kick">Paper</div><h2>Multilevel Fair Allocation under Additive Preferences</h2>
<p class="authors">Maxime Lucet · Nawal Benabbou · Aurélie Beynier · Nicolas Maudet</p>
<p class="venue">9<sup>th</sup> International Conference on Algorithmic Decision Theory (ADT 2026)</p>
<p class="cite">Paper: [LBBM26]</p></div></section>''')

# ---- Restos tree, built level by level
t = restos(cls="tree build")
a = Anim("mot2", 3)
for k, n in t.nodes.items():
    lvl = 0 if k == "root" else 1 if k in ("idf", "occ") else 2
    a.from_(f".nd-{k}", lvl, "opacity:1;", "opacity:0;")
    a.from_(f".wc-{k}", lvl, "opacity:1;", "opacity:0;")
for p, c, _ in t.edges:
    lvl = 1 if p == "root" else 2
    a.from_(f".e-{p}-{c}", lvl, "opacity:1;", "opacity:0;")
a.from_(".dts", 2, "opacity:1;", "opacity:0;")
S.append(slide("Multilevel Fair Allocation", "Motivations",
    '<div class="fig">' + t.svg() + legend() + '<div class="caption">Simplified structure of <i>Les Restos du cœur</i></div></div>'
    + trig(0) + trig(1)
    + box("key", "Multilevel Fair Allocation", 'We introduce a fair division model within a hierarchical structure, called <span class="em">multilevel fair allocation</span>.', label="Contribution", frag=2),
    sid="mot2"))

S.append(section(1, 0))

S.append(slide("Multilevel Fair Allocation · Model", "Hierarchical structure",
    box("def", "Notations", r'''<ul><li>a set of entities $\mathcal{N}=\{1,\dots,n\}$, structured as a tree;</li>
<li>each node $i\in\mathcal{N}$ has a weight $w_i$;</li>
<li>a set of items $\mathcal{G}=\{g_1,\dots,g_m\}$ to allocate.</li></ul>''')
    + '<div class="fig sm">' + restos().svg() + legend() + '<div class="caption">Simplified structure of <i>Les Restos du cœur</i>.</div></div>'))

S.append(slide("Multilevel Fair Allocation · Model", "Multilevel allocation",
    box("def", "Complete multilevel allocation", r'''A <span class="em">complete multilevel allocation</span> $\pi:\mathcal{N}\to 2^{\mathcal{G}}$ maps any node to a bundle of items such that:<ul>
<li>for any internal node $i$, $\pi(i)=\bigcup_{j\in\mathrm{children}(i)}\pi(j)$;</li>
<li>given two siblings $i,j$, we have $\pi(i)\cap\pi(j)=\emptyset$.</li></ul>''')
    + box("nb", "", r'We denote $\pi_{|\mathrm{children}(i)}$ the local allocation of $i$’s bundle to its children.', label="Notation", frag="")))

# ---- utility models: internal node first, then leaf
t = restos(cls="tree")
idf, ssd0 = t.nodes["idf"], t.nodes["ssd0"]
tags = (tag(idf["x"] - idf["w"] / 2 - 20, idf["y"], "i", OR, cls="tg-i")
        + f'<circle class="ring" cx="{ssd0["x"]}" cy="{ssd0["y"]}" r="25" fill="none" stroke="{BLUE}" stroke-width="3"/>'
        + tag(ssd0["x"] - 40, ssd0["y"] - 10, "x", BLUE, cls="tg-x"))
a = Anim("util", 2)
a.from_(".tg-i", 1, "opacity:1;", "opacity:0;")
a.from_(".nd-idf rect", 1, f"fill:{ORL};stroke:{OR};stroke-width:3;", "")
for c in ("ssd", "par"):
    a.from_(f".e-idf-{c}", 1, f"stroke:{OR};stroke-width:4;", "")
    a.from_(f".nd-{c} rect", 1, f"stroke:{OR};stroke-width:2.5;", "")
a.from_(".tg-x", 2, "opacity:1;", "opacity:0;")
a.from_(".ring", 2, "opacity:1;animation:pulse 1.6s ease-in-out infinite;", "opacity:0;animation:none;")
a.from_(".nd-ssd0 .pbg", 2, f"fill:{BLUEL};stroke:{BLUE};stroke-width:2.5;", "fill:transparent;stroke:none;")
a.from_(".nd-ssd0 .pf", 2, f"fill:{BLUE};", "")
a.from_(".e-ssdm-ssd0", 2, f"stroke:{BLUE};stroke-width:3.5;", "")
S.append(slide("Multilevel Fair Allocation · Model", "Utility models",
    '<div class="fig xs">' + t.svg(extra_after=tags) + '</div><div class="cols eq">'
    + box("def", '<span class="tagdot or">$i$</span> Internal node’s utility', r"The utility $v_i$ of an internal node $i$ is the sum of the utility of its children, i.e. $$v_i(\pi)=\sum_{j\in\mathrm{children}(i)} v_j(\pi)$$", frag=0)
    + box("def", '<span class="tagdot bl">$x$</span> Leaf’s utility', r"The utility $u_x$ of a leaf $x$ is additive “over the items”, i.e. $$u_x(S)=\sum_{g\in S} u_x(g)$$", frag=1)
    + '</div>', sid="util"))

S.append(slide("Multilevel Fair Allocation · Model", "Envy-based fairness",
    box("def", "Multilevel fairness", r'A multilevel allocation $\pi$ is <span class="em">multilevel fair</span> if, for any internal node $i$, the allocation $\pi_{|\mathrm{children}(i)}$ is fair.')
    + box("def", "WEF: weighted envy-freeness", r"For any pair of siblings $i,j$, $$\frac{i\text{'s utility}}{i\text{'s weight}}\ \ge\ \frac{i\text{'s utility for } j\text{'s bundle}}{j\text{'s weight}}$$", frag="")
    + box("rmk", "", "How does an internal node evaluate the bundle of one of its siblings?", label="Problem", frag="")))

S.append(slide("Multilevel Fair Allocation · Model", "Estimated utility functions",
    '<p class="lead">We assume internal nodes estimate the value they could derive from a sibling’s bundle:</p><div class="cards three est">'
    + fr(r'<div class="sym">$\hat v$</div><div class="ch">Optimistic utility</div><p>computes a <i>utilitarian-optimal</i> allocation to its leaves, and measures the utilitarian welfare.</p>', cls="card opt")
    + fr(r'<div class="sym">$\check v$</div><div class="ch">Pessimistic utility</div><p>computes a <i>utilitarian-pessimal</i> allocation to its leaves, and measures the utilitarian welfare.</p>', cls="card pes")
    + fr(r'<div class="sym">$\bar v$</div><div class="ch">Agnostic utility</div><p>computes the weighted average utility of the bundle to its leaves.</p>', cls="card agn")
    + '</div>'))

# ---- Example (animated estimates)
t = Tree(560, 330, "tree ex")
P = {1: (280, 32), 2: (140, 105), 3: (420, 105), 4: (70, 180), 5: (210, 180), 6: (350, 180), 7: (490, 180)}
W_ = {1: 4, 2: 2, 3: 2, 4: 1, 5: 1, 6: 1, 7: 1}
for n_, (x, y) in P.items():
    t.circ(f"n{n_}", x, y, n_, 0 if n_ == 1 else 1 if n_ < 4 else 2, W_[n_])
for p_, c_ in [(1, 2), (1, 3), (2, 4), (2, 5), (3, 6), (3, 7)]:
    t.edge(f"n{p_}", f"n{c_}")
toks = []
real = {1: (4, -19), 5: (4, 19), 3: (5, 0), 2: (6, 0), 4: (7, 0)}
for it in real:
    toks.append(token(it, cls=f"r{it}"))
ghostA = {1: -38, 3: 0, 5: 38}
for it in ghostA:
    toks.append(token(it, cls=f"ga{it}", ghost=True))
    toks.append(token(it, cls=f"gb{it}", ghost=True))
lbl = (f'<text class="lab lab7" x="490" y="314" text-anchor="middle" font-size="18" fill="{MUTED}">1+1+1 = 3</text>'
       f'<text class="lab lab6" x="350" y="314" text-anchor="middle" font-size="18" fill="{MUTED}">2+2+2 = 6</text>')
svg = t.svg(extra_after="".join(toks) + lbl)
a = Anim("ex", 4)
for it, (leaf, dx) in real.items():
    a.state(f".r{it}", {0: T(P[leaf][0] + dx, 230) + "opacity:0;", 1: T(P[leaf][0] + dx, 230) + "opacity:1;"})
for it, dx in ghostA.items():
    src = T(P[real[it][0]][0] + real[it][1], 230)
    a.state(f".ga{it}", {0: src + "opacity:0;", 1: src + "opacity:0;", 2: T(490 + dx, 278) + "opacity:1;", 3: T(350 + dx, 278) + "opacity:1;"})
    a.state(f".gb{it}", {0: src + "opacity:0;", 2: T(490 + dx, 278) + "opacity:0;", 3: T(490 + dx, 278) + "opacity:1;", 4: T(490 + dx, 278) + "opacity:0;"})
a.only(".lab7", [2, 3], "opacity:1;", "opacity:0;")
a.only(".lab6", [3, 4], "opacity:1;", "opacity:0;")
a.from_(".nd-n3 circle", 2, f"fill:{ORL};stroke:{OR};stroke-width:3;", "")
a.from_(".nd-n2 circle", 1, f"fill:{BLUEL};stroke:{BLUE};stroke-width:3;", "")
for c_ in (6, 7):
    a.from_(f".e-n3-n{c_}", 2, f"stroke:{OR};stroke-width:3;", "")
bar = lambda name, sym, val, w, idx, cls: (f'<div class="fragment barrow {cls}" data-fragment-index="{idx}"><span class="bn">{name}</span>'
       f'<span class="bm">{sym}</span><span class="track"><span class="fill" style="--w:{w}%"></span></span><span class="bv">{val}</span></div>')
S.append(slide("Multilevel Fair Allocation · Model", "Example",
    '<div class="cols"><div class="c50">' + svg
    + '''<table class="pref"><tr><th>Items</th><th>$g_1$</th><th>$g_2$</th><th>$g_3$</th><th>$g_4$</th><th>$g_5$</th></tr>
<tr><td>4</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td></tr>
<tr><td>5</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td></tr>
<tr><td>6</td><td>2</td><td>2</td><td>2</td><td>2</td><td>2</td></tr>
<tr><td>7</td><td>1</td><td>1</td><td>1</td><td>1</td><td>1</td></tr></table>
<div class="caption">Leaves’ preferences</div></div><div class="c50">'''
    + box("ex", "", r'''$$\left.\begin{array}{l}\pi(4)=\{g_1,g_5\}\\ \pi(5)=\{g_3\}\end{array}\right\}\ \pi(2)=\{g_1,g_3,g_5\}$$
$$\left.\begin{array}{l}\pi(6)=\{g_2\}\\ \pi(7)=\{g_4\}\end{array}\right\}\ \pi(3)=\{g_2,g_4\}$$''', label="Example of allocation", frag=0)
    + box("def", r"of node 3 for $\{g_1,g_3,g_5\}$", bar("Pessimistic", r"$\check v_3$", "3", 50, 1, "pes") + bar("Agnostic", r"$\bar v_3$", "4.5", 75, 2, "agn")
          + bar("Optimistic", r"$\hat v_3$", "6", 100, 3, "opt"), label="Estimated utilities", frag=1)
    + '</div></div>' + trig(2) + trig(3), sid="ex"))

S.append(slide("Multilevel Fair Allocation · Model", "M[$\\mathcal{E}$]-WEF1: multilevel estimated weighted envy-freeness",
    box("def", "M[$\\mathcal{E}$]-WEF1", r'''Multilevel allocation $\pi$ is <i>estimated multilevel weighted envy-free up to one good</i> for $\mathcal{E}\in\{\text{pess},\text{agno},\text{opt}\}$ (denoted by M[$\mathcal{E}$]-WEF1), if for any internal node $i$, and any pair of its children $j,k$, we have
$$\frac{v_j(\pi)}{w_j}\ \ge\ \frac{\tilde v_j(\pi(k)\setminus\{g\})}{w_k}$$
for some $g\in\pi(k)$, where $\tilde v$ denotes $\check v$, $\bar v$ or $\hat v$ for $\mathcal{E}=$ pess, agno, or opt, respectively.''', cls="big")))

S.append(section(1, 1))

S.append(slide("Multilevel Fair Allocation · Results", "Multilevel Weighted Round Robin (MWRR)",
    f'<p class="lead">Multilevel extension of the Weighted Round Robin {cite("CISZ21")}.</p>'
    + box("alg", "MWRR", '''At every iteration:<ol>
<li class="fragment">starting at the root, pick recursively a node that is the least picked child relative to its weight, until a leaf is selected;</li>
<li class="fragment">let this leaf pick her favorite remaining item;</li>
<li class="fragment">repeat until all items are allocated.</li></ol>''')))


def counters(t, a, WG, cnt, nsteps, dx=8):
    out = []
    for k in WG:
        n = t.nodes[k]
        x, y = n["x"] + n["w"] / 2 - 6, n["y"] - 25
        for s in range(nsteps + 1):
            out.append(f'<g class="cnt c-{k}-{s}">' + cpill(x, y, f"{cnt[k][s]}/{WG[k]}") + '</g>')
            a.only(f".c-{k}-{s}", [s], "opacity:1;", "opacity:0;")
    return out


# ---- MWRR animation (with a layer of leaves of weight 1 under each département)
DEPTS = ("ssd", "par", "her", "hg")
PATH = {"ssd": "idf", "par": "idf", "her": "occ", "hg": "occ"}
ABBR = {"ssd": "SSD", "par": "Par", "her": "Hér", "hg": "HG"}
# (leaf, item) per step; leaves are <dept><0|1>
MW = [("ssd0", 1), ("her0", 3), ("par0", 2), ("ssd1", 4), ("hg0", 5), ("par1", 6)]
WG = {"idf": 2, "occ": 1, "ssd": 3, "par": 2, "her": 3, "hg": 2}
for d in DEPTS:
    WG[d + "0"] = 1
    WG[d + "1"] = 1
RANK = {"ssd0": [1, 2, 4, 6, 5, 3], "ssd1": [2, 4, 1, 5, 6, 3], "par0": [3, 1, 2, 6, 4, 5], "par1": [4, 6, 2, 1, 3, 5],
        "her0": [1, 3, 5, 2, 4, 6], "her1": [5, 3, 6, 1, 2, 4], "hg0": [5, 6, 1, 2, 3, 4], "hg1": [6, 2, 5, 1, 4, 3]}
t = restos(leaves=False, W=1000, H=372, cls="tree mw")
for d in DEPTS:
    gx = t.nodes[d]["x"]
    for m, dx in ((0, -42), (1, 42)):
        t.leaf(f"{d}{m}", gx + dx, 244)
        t.edge(d, f"{d}{m}")


def chain(lf):
    return [PATH[lf[:-1]], lf[:-1], lf]


a = Anim("mwrr", 6)
cnt = {k: [0] * 7 for k in WG}
for s, (lf, _) in enumerate(MW, 1):
    for k in WG:
        cnt[k][s] = cnt[k][s - 1] + (1 if k in chain(lf) else 0)
extra = []
for k in WG:
    n = t.nodes[k]
    if n["kind"] == "box":
        x, y = n["x"] + n["w"] / 2 - 6, n["y"] - 25
    else:
        x, y = n["x"] + 34, n["y"] - 20
    for s in range(7):
        extra.append(f'<g class="cnt c-{k}-{s}">' + cpill(x, y, f"{cnt[k][s]}/{WG[k]}") + '</g>')
        a.only(f".c-{k}-{s}", [s], "opacity:1;", "opacity:0;")
for d in DEPTS:
    for m in (0, 1):
        n = t.nodes[f"{d}{m}"]
        extra.append(f'<text x="{n["x"]}" y="{n["y"]+36}" text-anchor="middle" font-size="15" fill="{MUTED}">{ABBR[d]}<tspan font-size="11" dy="4">{m+1}</tspan></text>')
pool = {i: 290 + 76 * (i - 1) for i in range(1, 7)}
extra.append(f'<text x="240" y="350" font-size="16" fill="{MUTED}" text-anchor="end">items</text>')
for s, (lf, it) in enumerate(MW, 1):
    extra.append(token(it, cls=f"m{it}"))
    a.state(f".m{it}", {0: T(pool[it], 344), s: T(t.nodes[lf]["x"], 308)})
    for lf2 in RANK:
        a.from_(f".k-{lf2}-{it}", s, "opacity:.25;text-decoration:line-through;", "opacity:1;text-decoration:none;")
for k in WG:
    steps = [s for s, (lf, _) in enumerate(MW, 1) if k in chain(lf)]
    if t.nodes[k]["kind"] == "box":
        a.only(f".nd-{k} rect", steps, f"fill:{ORL};stroke:{OR};stroke-width:3;", "")
    else:
        a.only(f".nd-{k} .pbg", steps, f"fill:{ORL};stroke:{OR};stroke-width:2.5;", "fill:transparent;stroke:none;")
for p_, c_, _ in t.edges:
    steps = [s for s, (lf, _) in enumerate(MW, 1) if (p_ == "root" and c_ == chain(lf)[0]) or (c_ in chain(lf)[1:] and p_ in chain(lf)[:2])]
    a.only(f".e-{p_}-{c_}", steps, f"stroke:{OR};stroke-width:4.5;", f"stroke:{EDGE};stroke-width:2;")
for lf in RANK:
    steps = [s for s, (l_, _) in enumerate(MW, 1) if l_ == lf]
    a.only(f".rr-{lf}", steps, f"background:{ORL};border-color:{OR};", "background:#fff;border-color:#e4e0ee;")
svg = t.svg(chips=False, extra_after="".join(extra))
ranks = "".join(f'<div class="rrow inl sm rr-{lf}"><span class="rn">{ABBR[lf[:-1]]}<sub>{int(lf[-1])+1}</sub></span><span class="rk">'
                + r" $\succ$ ".join(f'<span class="k-{lf}-{g}">$g_{g}$</span>' for g in RANK[lf]) + '</span></div>' for lf in RANK)
L = lambda d, m: f"{ABBR[d]}<sub>{m}</sub>"
CAPS = ["Counters show <b>picks / weight</b>; leaves have weight 1. Ties are broken towards the left-most child.",
        f"Île-de-France 0/2 = Occitanie 0/1 (tie) → Île-de-France; Seine-Saint-Denis 0/3 = Paris 0/2 (tie) → Seine-Saint-Denis; {L('ssd',1)} = {L('ssd',2)} (tie) → <b>{L('ssd',1)} picks $g_1$</b>.",
        f"Occitanie 0/1 &lt; Île-de-France 1/2 → Occitanie; Hérault 0/3 = Haute-Garonne 0/2 (tie) → Hérault; {L('her',1)} = {L('her',2)} (tie) → <b>{L('her',1)} picks $g_3$</b> ($g_1$ is gone).",
        f"Île-de-France 1/2 &lt; Occitanie 1/1 → Île-de-France; Paris 0/2 &lt; Seine-Saint-Denis 1/3 → Paris; {L('par',1)} = {L('par',2)} (tie) → <b>{L('par',1)} picks $g_2$</b>.",
        f"Île-de-France 2/2 = Occitanie 1/1 (tie) → Île-de-France; Seine-Saint-Denis 1/3 &lt; Paris 1/2 → Seine-Saint-Denis; {L('ssd',2)} 0/1 &lt; {L('ssd',1)} 1/1 → <b>{L('ssd',2)} picks $g_4$</b>.",
        f"Occitanie 1/1 &lt; Île-de-France 3/2 → Occitanie; Haute-Garonne 0/2 &lt; Hérault 1/3 → Haute-Garonne; {L('hg',1)} = {L('hg',2)} (tie) → <b>{L('hg',1)} picks $g_5$</b>.",
        f"Île-de-France 3/2 &lt; Occitanie 2/1 → Île-de-France; Paris 1/2 &lt; Seine-Saint-Denis 2/3 → Paris; {L('par',2)} 0/1 &lt; {L('par',1)} 1/1 → <b>{L('par',2)} picks $g_6$</b>. All items are allocated."]
caps = "".join(f'<p class="scap sc{s}">{c}</p>' for s, c in enumerate(CAPS))
for s in range(7):
    a.only(f".sc{s}", [s], "opacity:1;", "opacity:0;")
S.append(slide("Multilevel Fair Allocation · Results", "MWRR, step by step",
    '<div class="cols mwcols"><div class="c70 rel">' + svg + legend("c") + '</div><div class="c30"><div class="rtitle">Leaves’ rankings</div>' + ranks
    + '</div></div>' + f'<div class="scaps">{caps}</div>' + trigs(6), sid="mwrr"))

S.append(slide("Multilevel Fair Allocation · Results", "MWRR guarantees M[pess]-WEF1",
    box("thm", "", "MWRR always returns an M[pess]-WEF1 allocation.", cls="big")
    + box("rmk", "", "We show that under identical valuations all three notions coincide, and hence MWRR guarantees our three notions.", frag="")))


def big_tree(cls="tree big"):
    """Counterexample tree: 4 has children 8-11, 5 has 12-13, 6 has 14-17, 7 has 18-19."""
    t = Tree(660, 268, cls)
    oy = 18
    P = {1: (330, 25 + oy), 2: (165, 90 + oy), 3: (495, 90 + oy),
         4: (85, 160 + oy), 5: (245, 160 + oy), 6: (415, 160 + oy), 7: (575, 160 + oy)}
    Wt = {1: 12, 2: 6, 3: 6, 4: 4, 5: 2, 6: 4, 7: 2}
    for n_, (x, y) in P.items():
        t.circ(f"n{n_}", x, y, n_, 0 if n_ == 1 else 1 if n_ < 4 else 2, Wt[n_])
    for p_, c_ in [(1, 2), (1, 3), (2, 4), (2, 5), (3, 6), (3, 7)]:
        t.edge(f"n{p_}", f"n{c_}")
    kids = {4: [8, 9, 10, 11], 5: [12, 13], 6: [14, 15, 16, 17], 7: [18, 19]}
    for par, ls in kids.items():
        k = len(ls)
        for i, l in enumerate(ls):
            t.circ(f"n{l}", P[par][0] + (i - (k - 1) / 2) * 38, 228 + oy, l, 3, r=14)
            t.edge(f"n{par}", f"n{l}")
    return t


PREF_EQ = "".join(f'<tr><td>children({n_})</td>' + "".join(f"<td>{v}</td>" for v in [2 if n_ in (4, 6) else 1] * 5) + "</tr>" for n_ in (4, 5, 6, 7))
S.append(slide("Multilevel Fair Allocation · Results", "M[agno]-WEF1 is not guaranteed to exist",
    box("thm", "", "Under general additive valuations, an M[agno]-WEF1 allocation need not exist.")
    + '<div class="cols mid"><div class="c62">' + fr(big_tree().svg(), idx=0) + '</div><div class="c38">' + fr('''<table class="pref"><tr><th>Items</th><th>$g_1$</th><th>$g_2$</th><th>$g_3$</th><th>$g_4$</th><th>$g_5$</th></tr>
''' + PREF_EQ + '''</table>
<div class="caption">Leaves’ preferences over items</div>''', idx=0) + '</div></div>'))

S.append(slide("Multilevel Fair Allocation · Results", "MWRR does not guarantee M[agno]-WEF1", sid="mwrr-noagno", body=
    box("thm", "", "Under general additive valuations, MWRR does not guarantee an M[agno]-WEF1 allocation, even when it exists.",
        right='<a class="applink" href="#/appendix-mwrr">counterexample ↗</a>')
    + fr('<p class="punch">⇒ It cannot even be approximated!</p>')
    + box("cor", "", "Under general additive valuations, MWRR does not guarantee an M[opt]-WEF1 allocation, even when it exists.", frag="")))

S.append(slide("Multilevel Fair Allocation · Results", "Beyond worst-case: experimental tests",
    '''<div class="proto"><div class="pt">Experimental protocol</div>
<div class="prow"><span class="pl">Trees</span><span class="pill">balanced</span><span class="pill">comb</span><span class="pill">partially unbalanced</span></div>
<div class="prow"><span class="pl">Weights</span><span class="pill">random</span><span class="pill">dependent on the number of leaves</span></div>
<div class="prow"><span class="pl">Preferences</span><span class="pill">Mallows</span><span class="pill">resampling-Dirichlet</span><span class="pill">cost utilities</span><span class="pill">correlated preferences</span></div></div>'''
    + '<div class="cols eq res2">'
    + box("res", "", '<div class="stat"><div class="num">35</div><div class="sd">allocations returned by MWRR were <b>not M[agno]-WEF1</b>, out of <b>200,000</b> generated instances.</div></div>',
          label="✓ M[agno]-WEF1 · all instances", frag=0)
    + box("bad", "", '<div class="stat"><div class="num">≈100%</div><div class="sd">M[opt]-WEF1 is much more challenging: <b>in some settings</b>, close to 100% of the returned allocations were <b>not fair</b>.</div></div>',
          label="✗ M[opt]-WEF1 · some settings", frag=1)
    + '</div>'))

S.append(section(1, 2))

S.append(slide("Multilevel Fair Allocation", "Take-away message",
    '<p class="lead">In this paper, we studied a fair allocation problem within a hierarchical structure. We showed that:</p><ul class="big">'
    + '<li class="fragment">Adapting fairness notions to the multilevel setting is <b>not neutral</b>.</li>'
    + '<li class="fragment">A multilevel extension of the WRR guarantees the weakest fairness notion, but not the stronger ones – but behaved very well experimentally.</li></ul>'
    + box("q", "", '''<ul><li>Is M[agno]-WEF1 guaranteed to exist under normalized utilities?</li>
<li>What if the hierarchical organization is a DAG instead of a tree?</li></ul>''', label="Open questions and future directions", frag="")))

S.append(section(2))

S.append(slide("Two-sided preferences", "Motivations",
    '<div class="fig">' + restos(root="France", w=(1, 1), g=((2, 1), (1, 1)), leaf="hosp").svg() + legend()
    + '<div class="caption">Territorial distributions of hospitals.</div></div>'
    + box("ref", "", f"This paper is a cross-over between the paper I just presented {cite('LBBM26')} and a paper on fairness in many-to-one matchings {cite('IKSS23')}.", frag="")))

S.append(section(2, 0))

S.append(slide("Two-sided preferences · Model", "Same structure, new objects",
    '<p class="lead">Part of the model is identical to the previous paper:</p><ul class="big"><li>a set of entities $\\mathcal{N}$, structured in a tree</li><li>each node $i\\in\\mathcal{N}$ has a weight</li></ul>'
    + box("key", "", "We do not allocate simple resources, now we allocate <b>individuals</b> with ordinal preferences over the leaves of the tree.", label="Novelty", frag="")))

S.append(slide("Two-sided preferences · Model", "Fairness properties",
    box("def", "M[pess]-WEF1", r'''Multilevel allocation $\pi$ is <i>M[pess]-WEF1</i>, if for any internal node $i$, and any pair of its children $j,k$, we have
$$\frac{v_j(\pi)}{w_j}\ \ge\ \frac{\check v_j(\pi(k)\setminus\{g\})}{w_k}\qquad\text{for some } g\in\pi(k).$$''')
    + box("def", "Upper quota", r'''Multilevel allocation $\pi$ satisfies <i>upper quota</i> if for any internal node $i$ and any child $j$ of $i$, we have
$$|\pi(j)|\ \le\ \left\lceil |\pi(i)|\cdot\frac{w_j}{w_{\mathrm{children}(i)}}\right\rceil$$''', frag="")))

S.append(slide("Two-sided preferences · Model", "Stability properties",
    box("def", "Swap stability", "Multilevel allocation $\\pi$ is <i>swap stable</i> if there exists no swap of leaves between two individuals s.t. every individual and leaf involved is not worse-off, and at least one is strictly better-off.")
    + box("def", "Individual stability", "Multilevel allocation $\\pi$ is <i>individually stable</i> if no individual can profitably deviate to another leaf, while making neither involved leaf worse-off.", frag="")))

S.append(section(2, 1))

# ---- Algorithm 1 on the two-sided tree: build Q with MWRR, then the bipartite graph
def inner(svg):
    return svg[svg.index(">") + 1:-len("</svg>")]


HOSP = {"ssd": "AB", "par": "CD", "her": "EF", "hg": "GH"}
t = Tree(1150, 470)
t.box("root", 575, 28, "France", 0)
t.box("idf", 300, 95, "Île-de-France", 1, 1)
t.box("occ", 850, 95, "Occitanie", 1, 1)
for d, lab, x, par, w in (("ssd", "Seine-Saint-Denis", 175, "idf", 2), ("par", "Paris", 425, "idf", 1),
                          ("her", "Hérault", 725, "occ", 1), ("hg", "Haute-Garonne", 975, "occ", 1)):
    t.box(d, x, 165, lab, 2, w)
    t.edge(par, d)
    for m, dx in ((0, -45), (1, 45)):
        h = HOSP[d][m]
        t.leaf(h, x + dx, 236, "hosp")
        t.edge(d, h)
t.edge("root", "idf"); t.edge("root", "occ")
TW = {"idf": 1, "occ": 1, "ssd": 2, "par": 1, "her": 1, "hg": 1, **{h: 1 for h in "ABCDEFGH"}}
DEPT_OF = {h: d for d, hs in HOSP.items() for h in hs}
REG_OF = {"ssd": "idf", "par": "idf", "her": "occ", "hg": "occ"}
QSEQ = ["A", "E", "C", "G"]
chainq = lambda h: [REG_OF[DEPT_OF[h]], DEPT_OF[h], h]
NS = 8
a = Anim("alg", NS)
cnt = {k: [0] * 5 for k in TW}
for s, h in enumerate(QSEQ, 1):
    for k in TW:
        cnt[k][s] = cnt[k][s - 1] + (1 if k in chainq(h) else 0)
ph1 = []
for k in TW:
    n = t.nodes[k]
    x, y = (n["x"] + n["w"] / 2 - 6, n["y"] - 25) if n["kind"] == "box" else (n["x"] + 32, n["y"] - 18)
    for s in range(5):
        ph1.append(f'<g class="cnt c-{k}-{s}">' + cpill(x, y, f"{cnt[k][s]}/{TW[k]}") + '</g>')
        a.only(f".c-{k}-{s}", [s], "opacity:1;", "opacity:0;")
for h in "ABCDEFGH":
    n = t.nodes[h]
    ph1.append(f'<text x="{n["x"]}" y="{n["y"]+36}" text-anchor="middle" font-size="18" font-weight="700" fill="{INK}">{h}</text>')
QX1 = [455, 575, 695, 815]
QY1 = 335
ph1.append(f'<text x="395" y="{QY1+8}" font-size="24" font-style="italic" font-family="KaTeX_Math">Q</text>')
for k in range(4):
    ph1.append(f'<rect x="{QX1[k]-38}" y="{QY1-17}" width="76" height="34" rx="9" fill="none" stroke="#d3cde3" stroke-width="1.6" stroke-dasharray="5 4"/>')
for k in TW:
    steps = [s for s, h in enumerate(QSEQ, 1) if k in chainq(h)]
    if t.nodes[k]["kind"] == "box":
        a.only(f".nd-{k} rect", steps, f"fill:{ORL};stroke:{OR};stroke-width:3;", "")
    else:
        a.only(f".nd-{k} rect:first-child", steps, f"fill:{ORL};stroke:{OR};stroke-width:3;", "")
for p_, c_, _ in t.edges:
    steps = [s for s, h in enumerate(QSEQ, 1) if (p_ == "root" and c_ == chainq(h)[0]) or (c_ in chainq(h)[1:] and p_ in chainq(h)[:2])]
    a.only(f".e-{p_}-{c_}", steps, f"stroke:{OR};stroke-width:4.5;", f"stroke:{EDGE};stroke-width:2;")
tree_inner = inner(t.svg(chips=False, extra_after="".join(ph1)))

# phase 2: bipartite graph
QX2 = [95, 245, 395, 545]
QY2, PY2 = 62, 330
UT = {"A": [5, 5, 2, 1], "E": [4, 4, 3, 1], "C": [2, 2, 2, 2], "G": [1, 1, 2, 1]}
badges = [5, 4, 2, 2]
PREFS = [["E", "A", "C", "G"], ["A", "E", "C", "G"], ["G", "A", "C", "E"], ["C", "A", "E", "G"]]
mu = {(0, 0), (1, 1), (2, 3), (3, 2)}                     # (turn, individual)
mustar = {(0, 1), (1, 0), (2, 3), (3, 2)}
gstar = {(q, p) for q in range(4) for p in range(4) if UT[QSEQ[q]][p] == badges[q]}
ph2 = [f'<text x="18" y="{QY2+8}" font-size="24" font-style="italic" font-family="KaTeX_Math">Q</text>',
       f'<text x="18" y="{PY2+8}" font-size="24" font-style="italic" font-family="KaTeX_Math">P</text>']
for q in range(4):
    for p in range(4):
        cls = ["be"] + (["mu"] if (q, p) in mu else []) + (["gs"] if (q, p) in gstar else []) + (["ms"] if (q, p) in mustar else [])
        ph2.append(f'<line class="{" ".join(cls)}" pathLength="1" x1="{QX2[q]}" y1="{QY2+17}" x2="{QX2[p]}" y2="{PY2-17}"/>')


def ptoken(p, cls=""):
    c = ITEM[p + 1]
    return (f'<g class="{cls}"><rect x="-28" y="-17" width="56" height="34" rx="9" fill="{c}"/>'
            f'<text x="-3" y="6" text-anchor="middle" font-size="18" font-style="italic" font-family="KaTeX_Math" fill="#fff">p<tspan font-size="13" dy="4" font-family="KaTeX_Main" font-style="normal">{p+1}</tspan></text></g>')


for p in range(4):
    ph2.append(f'<g transform="translate({QX2[p]},{PY2})">' + ptoken(p) + '</g>')
    sp = "".join(f'<tspan class="pp pp{p}-{h}">{h}</tspan>' + ('<tspan fill="#9a96aa"> ≻ </tspan>' if i < 3 else "") for i, h in enumerate(PREFS[p]))
    ph2.append(f'<text x="{QX2[p]}" y="{PY2+44}" text-anchor="middle" font-size="18" font-family="KaTeX_Main" fill="{MUTED}">{sp}</text>')
for q in range(4):
    ph2.append(f'<g class="tb">' + cpill(QX2[q] + 50, QY2 - 22, str(badges[q]), color=ACC) + '</g>')
copies = "".join(ptoken(p, cls=f"pc pc{p}") for p in range(4))


def qchip(k, h, cls=""):
    return (f'<g class="qc {cls}"><rect x="-38" y="-17" width="76" height="34" rx="9" fill="{ACC2}" stroke="#c3b2e6" stroke-width="1.6"/>'
            f'<text x="0" y="6" text-anchor="middle" font-size="17" font-weight="700" fill="{INK}">{k} : {h}</text></g>')


chips_ = ""
for s, h in enumerate(QSEQ, 1):
    chips_ += qchip(s, h, cls=f"q{s}")
    hn = t.nodes[h]
    a.state(f".q{s}", {0: T(hn["x"], hn["y"]) + "opacity:0;", s: T(QX1[s - 1], QY1) + "opacity:1;", 5: T(QX2[s - 1], QY2) + "opacity:1;"})
svg = (f'<svg viewBox="0 0 1150 470" class="twosvg"><g class="ph1">{tree_inner}</g><g class="ph2">{"".join(ph2)}</g>'
       f'{copies}{chips_}</svg>')
a.state(".ph1", {0: "opacity:1;", 5: "opacity:0;"})
a.state(".ph2", {0: "opacity:0;", 5: "opacity:1;"})
a.state(".tsr", {0: "opacity:0;transform:translateX(20px);", 5: "opacity:1;transform:none;"})
# edges
a.state(".be", {0: "stroke-dashoffset:1;stroke:#9a96aa;stroke-width:1.6;opacity:1;", 5: "stroke-dashoffset:0;stroke:#9a96aa;stroke-width:1.6;opacity:1;",
                6: "stroke-dashoffset:0;stroke:#e6e3ee;stroke-width:1.6;opacity:1;", 7: "stroke-dashoffset:0;opacity:0;"})
a.state(".be.mu", {0: "", 6: f"stroke:{ACC};stroke-width:5;opacity:1;", 7: "opacity:0;"})
a.state(".be.gs", {0: "", 7: "opacity:1;stroke:#9a96aa;stroke-width:2;"})
a.state(".be.gs.mu", {0: "", 6: f"stroke:{ACC};stroke-width:5;opacity:1;", 7: "opacity:1;stroke:#9a96aa;stroke-width:2;"})
a.state(".be.gs.ms", {0: "", 8: f"opacity:1;stroke:{OR};stroke-width:5;"})
a.state(".tb", {0: "opacity:0;", 6: "opacity:1;"})
MU = {0: "A", 1: "E", 2: "G", 3: "C"}          # individual -> hospital
MUS = {0: "E", 1: "A", 2: "G", 3: "C"}
for p in range(4):
    a.only(f".pp{p}-{MU[p]}", [6, 7], f"fill:{ACC};font-weight:700;", "")
    a.state(f".pp{p}-{MUS[p]}", {0: "", 8: f"fill:{OR};font-weight:700;"})
TURN_OF = {QSEQ.index(MUS[p]) if MUS[p] != "A" else 0: p for p in range(4)}
for (q, p) in mustar:
    a.state(f".pc{p}", {0: T(QX2[p], PY2) + "opacity:0;", 8: T(QX2[q], QY2 + 50) + "opacity:1;"})
# table
cells_mu = {(QSEQ[q], p) for q, p in mu}
cells_g = {(QSEQ[q], p) for q, p in gstar}
cells_ms = {(QSEQ[q], p) for q, p in mustar}
for h in UT:
    for p in range(4):
        st = {0: "background:transparent;color:inherit;"}
        st[6] = f"background:{ACC2};color:{ACC};font-weight:700;" if (h, p) in cells_mu else "background:transparent;color:#b5b1c2;"
        st[7] = "background:#eeecf3;color:inherit;font-weight:600;" if (h, p) in cells_g else "background:transparent;color:#c9c5d4;"
        st[8] = f"background:{ORL};color:{OR};font-weight:800;" if (h, p) in cells_ms else ("background:transparent;color:inherit;" if (h, p) in cells_g else "background:transparent;color:#c9c5d4;")
        a.state(f".u-{h}-{p}", st)
for k in range(4):
    st = {}
    for s in range(NS + 1):
        cur = s - 5
        if cur == k:
            st[s] = f"opacity:1;border-color:{OR};background:#fff;box-shadow:0 6px 18px rgba(30,20,60,.08);"
        elif cur > k:
            st[s] = "opacity:.6;border-color:#d8d3e6;background:transparent;box-shadow:none;"
        else:
            st[s] = "opacity:.3;border-color:#e4e0ee;background:transparent;box-shadow:none;"
    a.state(f".st{k}", st)
tbl = ('<table class="pref u"><tr><th>$u$</th>' + "".join(f'<th style="color:{ITEM[p+1]}">$p_{p+1}$</th>' for p in range(4)) + "</tr>"
       + "".join(f"<tr><td>${h}$</td>" + "".join(f'<td class="u-{h}-{p}">{UT[h][p]}</td>' for p in range(4)) + "</tr>" for h in UT) + "</table>")
STEPS = [("Complete bipartite graph", r"$G$: turns $Q$ (MWRR order) vs. individuals $P$."),
         ("Matching", r"<span class='mu-c'>$\mu$</span>: compute a lexicographically-maximal perfect matching."),
         ("Tight edges", r"$G^*$: keep only the edges whose weight equals the turn’s badge."),
         ("Re-matching", r"<span class='ms-c'>$\mu^*$</span>: same utilities, sum of ranks 4 instead of 6 for $\mu$.")]
stepper = '<div class="stepper">' + "".join(
    f'<div class="st st{i}"><div class="sth">Step {i+1} · {t_}</div><div class="stx">{x}</div></div>' for i, (t_, x) in enumerate(STEPS)) + '</div>'
QCAPS = [r"$Q$ is the MWRR picking sequence of the tree (hospitals have weight 1; ties → left-most child).",
         "Île-de-France 0/1 = Occitanie 0/1 (tie) → Île-de-France; Seine-Saint-Denis 0/2 = Paris 0/1 (tie) → Seine-Saint-Denis; A = B (tie) → <b>turn 1 : A</b>.",
         "Occitanie 0/1 &lt; Île-de-France 1/1 → Occitanie; Hérault 0/1 = Haute-Garonne 0/1 (tie) → Hérault; E = F (tie) → <b>turn 2 : E</b>.",
         "Île-de-France 1/1 = Occitanie 1/1 (tie) → Île-de-France; Paris 0/1 &lt; Seine-Saint-Denis 1/2 → Paris; C = D (tie) → <b>turn 3 : C</b>.",
         r"Occitanie 1/1 &lt; Île-de-France 2/1 → Occitanie; Haute-Garonne 0/1 &lt; Hérault 1/1 → Haute-Garonne; G = H (tie) → <b>turn 4 : G</b>. Hence $Q=(A,E,C,G)$."]
for s in range(5):
    a.only(f".qcap{s}", [s], "opacity:1;", "opacity:0;")
S.append(slide("Two-sided preferences · Algorithm", "Algorithm 1 on an example",
    '<div class="ts">' + svg + legend("c").replace('class="legend"', 'class="legend ph1l"')
    + f'<div class="tsr">{tbl}<div class="badgenote">badge <span class="bdg">5</span> = utility of the turn in $\\mu$</div>{stepper}</div></div>'
    + '<div class="scaps">' + "".join(f'<p class="scap qcap{s}">{c}</p>' for s, c in enumerate(QCAPS)) + '</div>'
    + trigs(NS), sid="alg"))
a.state(".ph1l", {0: "opacity:1;", 5: "opacity:0;"})

S.append(slide("Two-sided preferences · Algorithm", "Guarantees of Algorithm 1",
    box("thm", "", "Algorithm 1 is M[pess]-WEF1, weighted balanced, and swap stable for non-negative individuals.", label="Theorem 1")
    + box("thm", "", "Algorithm 1 is M[pess]-WEF1, swap stable, and individually stable for non-negative individuals when adding enough dummy individuals.", label="Theorem 2", frag="")))

S.append(section(2, 2))

S.append(slide("Two-sided preferences", "Perspectives",
    box("res", "", '''<ul><li class="fragment">We adapt Algorithm 1 to work with non-positive individuals.</li>
<li class="fragment">Under binary additive utilities, we obtain M[pess]-WEF1 along with Pareto-optimality with another algorithm.</li>
<li class="fragment">We extend algorithms from ''' + cite("IKK+25") + ''', which achieve better properties for the individuals, at the expense of weaker fairness properties in the tree.</li></ul>''',
        label="Additional results")
    + box("q", "", '''<ul><li>Run some experiments to see if we obtain M[agno]-WEF1 experimentally.</li>
<li>Think about proper relaxations for negative-utility individuals.</li></ul>''', label="Future directions", frag="")))

S.append(section(3))

S.append(slide("Conclusion", "What we covered in this presentation", '<div class="concl">'
    + fr('<div class="cn">1</div><div>Introduced Fair Division</div>', cls="crow")
    + fr('<div class="cn">2</div><div>Presented <i>Multilevel Fair Allocation under Additive Preferences</i>, showing the challenges coming with the multilevel setting, in particular related to the adaptation of existing fairness notions.</div>', cls="crow")
    + fr('<div class="cn">3</div><div>Presented on-going work mixing multilevel fair division and many-to-one matchings: it is possible to achieve great properties for very common allocation problems.</div>', cls="crow")
    + '</div>'))

S.append('''<section data-state="plain" class="thanks"><div class="tk"><h1>Thanks for your attention</h1>
<p class="authors">Maxime LUCET · LIP6, CNRS, Sorbonne Université</p></div></section>''')

# ================================================================= APPENDIX
t = big_tree(cls="tree big app")
alloc = {1: 8, 5: 9, 3: 12, 2: 14, 4: 18}
LX = {l: t.nodes[f"n{l}"]["x"] for l in range(8, 20)}
toks = "".join(token(it, cls=f"ap{it}") for it in alloc)
svg = t.svg(extra_after=toks).replace('viewBox="0 0 660 268"', 'viewBox="0 0 660 305"')
a = Anim("appendix-mwrr", 3)
for it, l in alloc.items():
    a.state(f".ap{it}", {0: T(LX[l], 286) + "opacity:0;", 1: T(LX[l], 286) + "opacity:1;"})
a.from_(".nd-n3 circle", 2, f"fill:{ORL};stroke:{OR};stroke-width:3;", "")
for it in (2, 4):
    a.only(f".ap{it} rect", [2], f"stroke:{OR};stroke-width:4;", "")
a.from_(".ap1", 3, T(LX[8], 286) + "opacity:.25;", T(LX[8], 286))
for it in (3, 5):
    a.only(f".ap{it} rect", [3], f"stroke:{OR};stroke-width:4;", "")
for n_ in (2, 4, 5):
    a.only(f".nd-n{n_} circle", [3], f"stroke:{BLUE};stroke-width:3;", "")
PREF_APP = {4: ["5/21", "5/21", "1/21", "5/21", "5/21"], 5: ["1/5"] * 5, 6: ["5/21", "5/21", "5/21", "1/21", "5/21"], 7: ["1/5"] * 5}
rows = "".join(f"<tr><td>children({n_})</td>" + "".join(f"<td>{v}</td>" for v in vs) + "</tr>" for n_, vs in PREF_APP.items())
S.append(slide("Appendix", "MWRR does not guarantee M[agno]-WEF1",
    '<a class="backbtn" href="#/mwrr-noagno">↩ Back</a>'
    + '<div class="cols"><div class="c62">' + svg
    + r'<table class="pref sm"><tr><th>Items</th><th>$g_1$</th><th>$g_2$</th><th>$g_3$</th><th>$g_4$</th><th>$g_5$</th></tr>' + rows + '</table>'
    + '<div class="caption">Leaves’ preferences</div></div><div class="c38">'
    + box("ex", "", r'''<ul class="compact"><li>$\pi(8)=\{g_1\}$</li><li>$\pi(9)=\{g_5\}$</li><li>$\pi(12)=\{g_3\}$</li><li>$\pi(14)=\{g_2\}$</li><li>$\pi(18)=\{g_4\}$</li></ul>''', label="Returned allocation", frag=0)
    + box("rmk", "", fr(r"$v_3(\pi)=0.438$", idx=1, style="fade-in") + fr(r"$\bar v_3(\pi(2)\setminus\{g_1\})=0.451$", idx=2, style="fade-in"), label="Non-M[agno]-WEF1 allocation", frag=1)
    + '</div></div>', sid="appendix-mwrr", attrs="data-appendix"))

BIB = [
 ("BCEZ19", "Nawal Benabbou, Mithun Chakraborty, Edith Elkind, and Yair Zick.", "Fairness towards groups of agents in the allocation of indivisible items.", "In <i>Proceedings of IJCAI’19</i>, pages 95–101, 2019."),
 ("BKV18", "Siddharth Barman, Sanath Kumar Krishnamurthy, and Rohit Vaish.", "Finding fair and efficient allocations.", "In <i>Proceedings of EC ’18</i>, pages 557–574. ACM, 2018."),
 ("CFSV19", "Vincent Conitzer, Rupert Freeman, Nisarg Shah, and Jennifer Wortman Vaughan.", "Group fairness for the allocation of indivisible goods.", "In <i>Proceedings of AAAI’19</i>. AAAI Press, 2019."),
 ("CISZ21", "Mithun Chakraborty, Ayumi Igarashi, Warut Suksompong, and Yair Zick.", "Weighted envy-freeness in indivisible item allocation.", "<i>ACM Trans. Econ. Comput.</i>, 9(3), 2021."),
 ("CKM+19", "Ioannis Caragiannis, David Kurokawa, Hervé Moulin, Ariel D. Procaccia, Nisarg Shah, and Junxing Wang.", "The unreasonable fairness of maximum Nash welfare.", "<i>ACM Trans. Econ. Comput.</i>, 7(3):12:1–12:32, 2019."),
 ("Fol67", "Duncan K. Foley.", "Resource allocation and the public sector.", "<i>Yale Economic Essays</i>, 7:45–98, 1967."),
 ("GGLP26", "V. Guillet, C. Grand, C. Lesire, and G. Picard.", "Solving organizational multi-robot task allocation problems with consensus-based auctions.", "In <i>MASSpace-26</i>, Paphos, Cyprus, 2026."),
 ("IKK+25", "Ayumi Igarashi, Naoyuki Kamiyama, Yasushi Kawase, Warut Suksompong, Hanna Sumita, and Yu Yokoi.", "Two-sided fairness in many-to-one matching.", "2025."),
 ("IKSS23", "Ayumi Igarashi, Yasushi Kawase, Warut Suksompong, and Hanna Sumita.", "Fair division with two-sided preferences.", "In <i>Proceedings of IJCAI-23</i>, pages 2756–2764, 2023."),
 ("LBBM26", "Maxime Lucet, Nawal Benabbou, Aurélie Beynier, and Nicolas Maudet.", "Multilevel fair allocation under additive preferences.", "In <i>ADT 2026</i>, 2026."),
 ("LMMS04", "Richard J. Lipton, Evangelos Markakis, Elchanan Mossel, and Amin Saberi.", "On approximately fair allocations of indivisible goods.", "In <i>Proceedings of EC-2004</i>, pages 125–131. ACM, 2004."),
 ("Ste48", "Hugo Steinhaus.", "The problem of fair division.", "<i>Econometrica</i>, 16(1):101–104, 1948."),
 ("VZ23", "Vignesh Viswanathan and Yair Zick.", "A general framework for fair allocation under matroid rank valuations.", "In <i>Proceedings of EC 2023</i>, pages 1129–1152. ACM, 2023."),
]
for chunk in (BIB[:7], BIB[7:]):
    li = "".join(f'<li><span class="bkey">{k}</span><div><span class="bau">{a_}</span> <span class="bti">{t_}</span> <span class="bve">{v}</span></div></li>' for k, a_, t_, v in chunk)
    S.append(slide("Appendix", "Bibliography", f'<ul class="bib">{li}</ul>', attrs="data-appendix", cls="top"))

# ---------------------------------------------------------------- page
CSS = open(os.path.join(HERE, "style.css"), encoding="utf-8").read()


def katex_css():
    """KaTeX stylesheet with its fonts embedded (base64 woff2), so they load in every browser, even from file://."""
    import base64
    import re as _re
    kdir = os.path.join(HERE, "lib", "katex")
    css = open(os.path.join(kdir, "katex.min.css"), encoding="utf-8").read()

    def sub(m):
        data = base64.b64encode(open(os.path.join(kdir, "fonts", m.group(1) + ".woff2"), "rb").read()).decode()
        return f'src:url(data:font/woff2;base64,{data}) format("woff2")'
    pat = r'src:url\(fonts/([^)]+)\.woff2\) format\("woff2"\),url\([^)]+\) format\("woff"\),url\([^)]+\) format\("truetype"\)'
    return _re.sub(pat, sub, css)


KCSS = katex_css()
JS = open(os.path.join(HERE, "deck.js"), encoding="utf-8").read()
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/>
<title>Multilevel Fair Allocation – M. Lucet (LIP6)</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<link rel="stylesheet" href="lib/reveal/reset.css"/>
<link rel="stylesheet" href="lib/reveal/reveal.css"/>
<link rel="stylesheet" href="lib/reveal/theme/white.css"/>
<style>{KCSS}</style>
<style>{CSS}
/* ---- generated animation states ---- */
{chr(10).join(ANIM_CSS)}</style></head>
<body><div class="reveal"><div class="slides">
{chr(10).join(S)}
</div>
<div id="footer"><span>Maxime LUCET · Multilevel Fair Allocation · November 13, 2026</span><span id="fnum"></span></div>
</div>
<script src="lib/katex/katex.min.js"></script>
<script src="lib/katex/auto-render.min.js"></script>
<script src="lib/reveal/reveal.js"></script>
<script src="lib/plugin/notes/notes.js"></script>
<script>{JS}</script>
</body></html>'''
with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
    f.write(page)
print("slides:", len(S), "| animation rules:", len(ANIM_CSS))
