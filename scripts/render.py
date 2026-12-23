#!/usr/bin/env python3
"""Draws the profile graphics into assets/ (one dark and one light SVG each).

    pip install fonttools uharfbuzz
    python scripts/render.py

Text is converted to outlines, so the SVGs look the same everywhere and need no web fonts.
Fonts (all SIL OFL 1.1) are downloaded into .fonts/ on the first run.
To update a number, edit it below and run the script again.
"""
import io
import itertools
import json
import math
import random
import urllib.request
import zipfile
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONTS, ASSETS, DATA = ROOT / ".fonts", ROOT / "assets", ROOT / "scripts" / "data"
W = 880

# ------------------------------------------------------------------ fonts

INTER = "https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip"
MONO = "https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip"
MONT = "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf"


def fetch(url):
    print("downloading", url)
    with urllib.request.urlopen(url) as r:
        return r.read()


def ensure_fonts():
    FONTS.mkdir(exist_ok=True)
    for url, prefix, names in (
        (INTER, "extras/ttf/", ["Inter-Regular.ttf", "Inter-SemiBold.ttf"]),
        (MONO, "fonts/ttf/", ["JetBrainsMono-Regular.ttf", "JetBrainsMono-Bold.ttf"]),
    ):
        if not all((FONTS / x).exists() for x in names):
            z = zipfile.ZipFile(io.BytesIO(fetch(url)))
            for x in names:
                (FONTS / x).write_bytes(z.read(prefix + x))
    if not (FONTS / "Montserrat-Bold.ttf").exists():
        f = TTFont(io.BytesIO(fetch(MONT)))
        instantiateVariableFont(f, {"wght": 700}).save(FONTS / "Montserrat-Bold.ttf")


class Font:
    def __init__(self, key, file, plain=False):
        raw = (FONTS / file).read_bytes()
        self.key, self.hb = key, hb.Font(hb.Face(raw))
        tt = TTFont(io.BytesIO(raw))
        self.upm, self.set, self.order = tt["head"].unitsPerEm, tt.getGlyphSet(), tt.getGlyphOrder()
        self.feat = {"liga": False, "calt": False} if plain else {}

    def shape(self, s):
        b = hb.Buffer()
        b.add_str(s)
        b.guess_segment_properties()
        hb.shape(self.hb, b, self.feat)
        assert all(i.codepoint for i in b.glyph_infos), f"missing glyph in {s!r}"
        return [(i.codepoint, p.x_advance, p.x_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]

    def width(self, s, size, track=0):
        g = self.shape(s)
        return (sum(a for _, a, _ in g) / self.upm + track * (len(g) - 1)) * size


ensure_fonts()
BODY = Font("b", "Inter-Regular.ttf")
SEMI = Font("s", "Inter-SemiBold.ttf")
CODE = Font("c", "JetBrainsMono-Regular.ttf", True)
CODEB = Font("k", "JetBrainsMono-Bold.ttf", True)
HEAD = Font("h", "Montserrat-Bold.ttf")

# ------------------------------------------------------------------ themes: the SeekStorm logo colors

DARK = dict(name="dark", bg="#0d1117", panel="#111922", line="#2b3440", soft="#1c2530", text="#eef3f8",
            mid="#a3afbc", low="#8593a1", dim="#3a4653",
            blue="#3b9fe6", teal="#2bb3cc", orange="#f79b22", green="#93cf63", red="#f7615f")
LIGHT = dict(name="light", bg="#ffffff", panel="#f5f8fb", line="#d3dce5", soft="#e6edf3", text="#14202c",
             mid="#4b5a69", low="#5f6e7d", dim="#b9c5d0",
             blue="#0b72b5", teal="#0f7a91", orange="#b26000", green="#43801f", red="#cf3231")
LOGO = dict(blue="#0d7fc2", teal="#29a9c4", green="#93cf63", orange="#f79b22", red="#f44747")


def r(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Svg:
    def __init__(self, t, h, title):
        self.t, self.h, self.title = t, h, title
        self.glyphs, self.defs, self.css, self.out = {}, [], [], []

    def __call__(self, s):
        self.out.append(s)

    def text(self, f, s, x, y, size, color, anchor="l", track=0.0):
        w = f.width(s, size, track)
        x -= {"l": 0, "m": w / 2, "r": w}[anchor]
        k, pen, uses = size / f.upm, 0, []
        for gid, adv, dx in f.shape(s):
            key = f"{f.key}{gid}"
            if key not in self.glyphs:
                p = SVGPathPen(f.set, ntos=lambda v: str(round(v)))
                f.set[f.order[gid]].draw(p)
                self.glyphs[key] = p.getCommands()
            if self.glyphs[key]:
                uses.append(f'<use href="#{key}" x="{round(pen + dx)}"/>')
            pen += adv + track * f.upm
        self(f'<g fill="{color}" transform="translate({r(x)} {r(y)}) scale({k:.5f} {-k:.5f})">{"".join(uses)}</g>')
        return w

    def para(self, f, s, x, y, size, color, width, lead):
        line = ""
        for word in s.split():
            if line and f.width(line + " " + word, size) > width:
                self.text(f, line, x, y, size, color)
                y, line = y + lead, word
            else:
                line = (line + " " + word).strip()
        self.text(f, line, x, y, size, color)
        return y

    def rect(self, x, y, w, h, rx=0, fill="none", stroke=None, extra=""):
        st = f' stroke="{stroke}"' if stroke else ""
        self(f'<rect x="{r(x)}" y="{r(y)}" width="{r(w)}" height="{r(h)}" rx="{rx}" fill="{fill}"{st} {extra}/>')

    def path(self, d, stroke="none", w=1.0, fill="none", extra=""):
        self(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>')

    def diamond(self, x, y, s, fill, stroke="none", w=1):
        self.path(f"M{r(x)} {r(y - s)}L{r(x + s)} {r(y)} {r(x)} {r(y + s)} {r(x - s)} {r(y)}Z", stroke, w, fill)

    def chip(self, s, x, y, size=12):
        w = CODE.width(s, size) + 18
        self.rect(x, y, w, 24, 4, self.t["panel"], self.t["line"])
        self.text(CODE, s, x + 9, y + 16.2, size, self.t["mid"])
        return w

    def save(self, name):
        css = "".join(self.css)
        if css:  # the still image is always the complete one
            css = f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        g = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.glyphs.items() if d)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" '
               f'role="img"><title>{esc(self.title)}</title>{css}<defs>{g}{"".join(self.defs)}</defs>'
               f'{"".join(self.out)}</svg>\n')
        (ASSETS / f'{name}-{self.t["name"]}.svg').write_text(svg, encoding="utf-8")


# ------------------------------------------------------------------ card frame

PX, PY, PW = 446, 20, 414  # right-hand panel


def card(t, hue, h, title, kicker, link, desc, stats, chips, ptitle, psub):
    s, c = Svg(t, h, title), t[hue]
    s.defs.append(f'<clipPath id="card"><rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12"/></clipPath>')
    s.rect(.5, .5, W - 1, h - 1, 12, t["bg"])
    s('<g clip-path="url(#card)">')  # folded corner, cut like the triangles in the logo
    s.path("M0 0H34L0 34Z", fill=LOGO[hue])
    s("</g>")
    s.rect(.5, .5, W - 1, h - 1, 12, "none", t["line"])
    x = 36
    s.text(CODEB, kicker.upper(), x, 56, 12, c, track=.07)
    s.text(HEAD, title, x - 1, 93, 31, t["text"], track=-.02)
    s.text(CODE, link + " ↗", x, 117, 12, t["low"])
    s.para(BODY, desc, x, 146, 15, t["mid"], 386, 22)
    y, end = h - 112, 0
    for (num, a, b), sx in zip(stats, (x, x + 134, x + 262)):
        sx = max(sx, end + 20)
        end = sx + max(HEAD.width(num, 24, -.02), BODY.width(a, 12), BODY.width(b, 12))
        s.text(HEAD, num, sx - 1, y, 24, t["text"], track=-.02)
        s.text(BODY, a, sx, y + 20, 12, t["mid"])
        s.text(BODY, b, sx, y + 36, 12, t["mid"])
    cx = x
    for q in chips:
        cx += s.chip(q, cx, h - 46) + 7
    s.rect(PX, PY, PW, h - 40, 8, t["panel"], t["soft"])
    s.text(SEMI, ptitle, PX + 20, PY + 30, 14, t["text"])
    s.text(CODE, psub, PX + 20, PY + 49, 11.5, t["low"])
    return s, c


# ------------------------------------------------------------------ banner

def banner(t):
    h = 300
    s = Svg(t, h, "Wolf Garbe: advancing search, from novel algorithms to production")
    s.rect(.5, .5, W - 1, h - 1, 12, t["bg"], t["line"])

    x = 36
    s.text(CODEB, "FOUNDER OF SEEKSTORM & FAROO", x, 66, 12, t["blue"], track=.07)
    s.text(HEAD, "Wolf Garbe", x - 3, 124, 54, t["text"], track=-.03)
    for i, line in enumerate(("Advancing search: from novel algorithms,", "through hardware-level engineering,",
                              "to systems in production.")):
        s.text(BODY, line, x, 166 + i * 25, 18, t["mid"])
    s.text(CODE, "Warsaw · Rust, C# · open source", x, 253, 13, t["low"])

    # a vector space: the projects are cluster centers, "search" is the query between them
    qx, qy, ring, size = 648, 150, 116, 16
    projects = [("SeekStorm", "blue", 728, 88, "l"), ("SymSpell", "orange", 570, 80, "r"),
                ("PruningRadixTrie", "green", 712, 226, "l"), ("FAROO", "red", 556, 204, "r")]
    words = [("search", qx + 16, qy + 5, "l"), ("speed", qx - 16, qy + 5, "r"),
             ("algorithms", qx, qy - 44, "m"), ("architecture", qx - 12, qy + 58, "m")]
    boxes = []
    for name, _, px, py, side in projects:
        w = SEMI.width(name, size) + 14
        boxes.append((px + 6, py - 13, px + 6 + w, py + 13) if side == "l" else (px - 6 - w, py - 13, px - 6, py + 13))
    for word, wx, wy, side in words:
        w = CODE.width(word, 13)
        l = wx - {"l": 0, "m": w / 2, "r": w}[side]
        boxes.append((l - 3, wy - 13, l + w + 3, wy + 6))
    rnd = random.Random(11)
    dots = []

    def scatter(px, py, sd, color, count, strength):
        for _ in range(count):
            u, v = rnd.gauss(px, sd * 1.15), rnd.gauss(py, sd)
            size_ = rnd.choice((.8, 1, 1, 1.3, 1.7))
            if not (432 < u < W - 14 and 14 < v < h - 14) or any(l - 3 < u < r_ + 3 and o - 2 < v < d + 2 for l, o, r_, d in boxes):
                continue
            if any(math.hypot(u - a, v - b_) < size_ + c_ + 1.4 for a, b_, c_, *_ in dots):
                continue
            near = math.exp(-math.hypot(u - px, v - py) / (sd * 1.7))
            edge = min(1, (u - 432) / 70)
            dots.append((u, v, size_, color, max(.12, strength * (.35 + .65 * near)) * edge))

    for _, hue, px, py, _ in projects:
        scatter(px, py, 25, t[hue], 125, 1)
    scatter(655, 150, 95, t["low"], 420, .5)
    for u, v, q, color, o in dots:
        s(f'<circle cx="{r(u)}" cy="{r(v)}" r="{q}" fill="{color}" opacity="{r(o)}"/>')
    s(f'<circle cx="{qx}" cy="{qy}" r="{ring}" fill="none" stroke="{t["low"]}" stroke-dasharray="2 5" opacity=".7"/>')
    for (name, hue, px, py, side), (l, o, r_, d) in zip(projects, boxes):
        s.path(f"M{qx} {qy}L{px} {py}", t[hue], 1.4)
        s.rect(l, o, r_ - l, d - o, 4, t["bg"])
        s(f'<circle cx="{px}" cy="{py}" r="10" fill="{t[hue]}" opacity=".22"/>'
          f'<circle cx="{px}" cy="{py}" r="5" fill="{t[hue]}"/>')
        s.text(SEMI, name, px + 13 if side == "l" else px - 13, py + 5.6, size, t["text"], side)
    s(f'<circle cx="{qx}" cy="{qy}" r="6" fill="{t["text"]}" stroke="{t["bg"]}" stroke-width="2"/>')
    for word, wx, wy, side in words:
        s.text(CODE, word, wx, wy, 13, t["mid"], side)
    s.save("banner")


# ------------------------------------------------------------------ SeekStorm

def seekstorm(t):
    h = 384
    s, c = card(t, "blue", h, "SeekStorm", "Search engine library · Rust", "SeekStorm/SeekStorm",
                "Open-source vector, lexical and hybrid search. Embed it in-process, or run it as a multi-tenancy "
                "server. New documents are searchable immediately, and AI agents can connect over MCP.",
                [("11.2×", "lower average", "latency than Lucene"), ("19.9×", "lower P99", "than Lucene"),
                 ("188 µs", "vector search, 95%", "recall, SIFT1M")],
                ["Rust", "BM25F", "IVF ANN", "SIMD", "MCP"],
                "Query latency, lower is better", "5M Wikipedia docs · all query types · µs")
    # source: SeekStorm README, "Benchmarks", search_benchmark_game
    groups = [("Average", [("SeekStorm", 256), ("Infino", 967), ("Tantivy", 1906), ("Lucene", 2869)]),
              ("P99 tail", [("SeekStorm", 1822), ("Infino", 9988), ("Tantivy", 22016), ("Lucene", 36225)])]
    x0, full, y = PX + 98, 240, PY + 82
    for g, rows in groups:
        s.text(CODEB, g, PX + 20, y, 12, t["mid"])
        s.path(f"M{x0} {y-4}H{PX+PW-20}", t["soft"], 1)
        y += 13
        top = max(v for _, v in rows)
        for name, v in rows:
            us = name == "SeekStorm"
            w = v / top * full
            s.text(SEMI if us else BODY, name, PX + 20, y + 13, 13, t["text"] if us else t["mid"])
            s.rect(x0, y + 2, w, 14, 2, c if us else t["dim"])
            # one pass of the light = one query, slowed down in proportion
            dur = v / top * 5.6
            if g == "Average":
                s(f'<rect class="q" style="--w:{r(w-4)}px;animation-duration:{r(dur)}s" x="{x0}" y="{r(y+2)}" '
                  f'width="4" height="14" rx="2" fill="{t["text"]}" opacity="0"/>')
            s.text(CODEB if us else CODE, f"{v:,}", x0 + w + 7, y + 13.2, 12, t["text"] if us else t["low"])
            y += 23
        y += 24
    s.css.append(".q{animation:q linear infinite}@keyframes q{0%{opacity:.85;transform:none}"
                 "100%{opacity:.85;transform:translateX(var(--w))}}")
    s.save("seekstorm")


# ------------------------------------------------------------------ SeekStorm SaaS

def saas(t):
    h = 384
    s, c = card(t, "teal", h, "SeekStorm SaaS", "Search as a service", "seekstorm.com",
                "Affordable, high-performance search without running servers. The same engine as the open-source "
                "library, managed for you. Your index moves in and out as it is, so there is no lock-in.",
                [("2020", "first year in", "production"), ("1", "index format for", "library, server, cloud"),
                 ("0", "re-indexing", "when you move")],
                ["REST API", "multi-tenant", "crawler", "MCP"],
                "One index, three places to run it", "same binary files · move in any direction")
    bw, gap, y = 112, 19, PY + 82
    xs = [PX + 20 + i * (bw + gap) for i in range(3)]
    for i, (a, b) in enumerate((("Library", "in-process"), ("Server", "self-hosted"), ("Cloud", "managed"))):
        on = i == 2
        s.rect(xs[i], y, bw, 54, 6, t["bg"], c if on else t["line"], 'stroke-width="1.5"' if on else "")
        s.text(SEMI, a, xs[i] + bw / 2, y + 24, 14, t["text"], "m")
        s.text(CODE, b, xs[i] + bw / 2, y + 41, 11.5, c if on else t["low"], "m")
    iy, ix, iw = y + 108, PX + 77, 260
    mid = ix + iw / 2
    for i, xx in enumerate(xs):
        a = xx + bw / 2
        d = f"M{a} {y+54}V{y+79}H{mid}V{iy}" if i != 1 else f"M{a} {y+54}V{iy}"
        s.path(d, t["dim"], 1.5)
        s.path(d, c, 2, extra='class="fl" stroke-dasharray="5 9" stroke-linecap="round"')
    s.rect(ix, iy, iw, 66, 6, t["bg"], t["line"])
    for i, (f, hue) in enumerate((("index.bin", "green"), ("vector.bin", "teal"), ("facet.bin", "orange"), ("docstore.bin", "red"))):
        fx, fy = ix + 20 + (i % 2) * 122, iy + 26 + (i // 2) * 24
        s.diamond(fx + 4, fy - 4, 5, LOGO[hue])
        s.text(CODE, f, fx + 16, fy, 12, t["text"])
    fy = iy + 98
    s.text(CODE, "clients", PX + 20, fy + 10, 11.5, t["low"])
    cx = PX + 80
    for q in ("Python", "TypeScript", "Rust", "C#", "Java"):
        cx += s.text(SEMI, q, cx, fy + 10, 12, t["mid"]) + 17
    s.css.append(".fl{animation:fl 1.6s linear infinite}@keyframes fl{to{stroke-dashoffset:-28}}")
    s.save("seekstorm-saas")


# ------------------------------------------------------------------ SymSpell

def symspell(t):
    h = 428
    s, c = card(t, "orange", h, "SymSpell", "Spelling correction · C#, Rust", "wolfgarbe/SymSpell",
                "Fuzzy search and spelling correction that generates only deletes instead of deletes + transposes + "
                "replaces + inserts, cutting edit candidates from Norvig's O((A·ℓ)ᵈ) to O(ℓᵈ), independent of "
                "alphabet size A (ℓ = word length, d = maximum edit distance).",
                [("1,000,000×", "faster than Norvig,", "edit distance 3"), ("1,870×", "faster than", "BK-tree, dist. 3"),
                 ("33 µs", "per word at", "edit distance 2")],
                ["C#", "Rust", "fuzzy search", "any language"],
                "All 25 deletes of “storm”", "maximum edit distance 3")
    word, typo = "storm", "strom"
    n = len(word)
    kept = {k: ["".join(x) for x in itertools.combinations(word, n - k)] for k in (1, 2, 3)}
    assert sum(map(len, kept.values())) == 25
    cut = lambda w: {w[:i] + w[i + 1:] for i in range(len(w))}
    shared = cut(word) & cut(typo)
    ys = {0: PY + 86, 1: PY + 150, 2: PY + 218, 3: PY + 286}
    L, R_ = PX + 58, PX + PW - 30
    pos = {word: (L + 80, ys[0])}
    ones = sorted(kept[1], key=lambda w: w in shared)
    for i, w in enumerate(ones):
        pos[w] = (L + 14 + i * (R_ - L - 28) / 4, ys[1])
    for k in (2, 3):
        up = kept[k - 1]
        bary = lambda w: sum(pos[p][0] for p in up if w in cut(p)) / sum(w in cut(p) for p in up)
        for i, w in enumerate(sorted(kept[k], key=bary)):
            pos[w] = (L + i * (R_ - L) / 9, ys[k])
    for k in (1, 2, 3):
        ups = [word] if k == 1 else kept[k - 1]
        for p in ups:
            for w in kept[k]:
                if w in cut(p):
                    (x1, y1), (x2, y2) = pos[p], pos[w]
                    hot = k == 1 and w in shared
                    y1, y2 = y1 + (13 if k == 1 else 9), y2 - 11
                    s.path(f"M{r(x1)} {r(y1)}C{r(x1)} {r(y1+24)} {r(x2)} {r(y2-24)} {r(x2)} {r(y2)}",
                           c if hot else t["dim"], 2 if hot else .9)
    qx = R_ - 44
    for w in shared:
        x2, y2 = pos[w]
        s.path(f"M{r(qx)} {ys[0]+13}C{r(qx)} {ys[0]+37} {r(x2)} {y2-35} {r(x2)} {y2-11}", t["red"], 2,
               extra='class="fl" stroke-dasharray="4 4"')
    for w, x, col, lab in ((word, pos[word][0], c, "dictionary"), (typo, qx, t["red"], "typo")):
        s.rect(x - 32, ys[0] - 13, 64, 26, 5, t["bg"], col, 'stroke-width="1.5"')
        s.text(CODEB, w, x, ys[0] + 5, 14, t["text"], "m")
        if lab == "typo":
            s.text(CODE, lab, x - 40, ys[0] + 4, 11.5, t["low"], "r")
        else:
            s.text(CODE, lab, x - 40, ys[0] + 4, 11.5, t["low"], "r")
    for k in (1, 2, 3):
        s.text(CODE, f"−{k}", PX + 20, ys[k] + 4, 12, t["low"])
        for w in kept[k]:
            x, y = pos[w]
            if w in shared:
                s.rect(x - 24, y - 11, 48, 22, 4, LOGO["orange"])
                s.text(CODEB, w, x, y + 4.5, 13, "#1b1205", "m")
            else:
                s.text(CODE, w, x, y + 4, 12 if k < 3 else 11.5, t["mid"], "m")
    s.path(f"M{PX+20} {h-97}H{PX+PW-20}", t["line"])
    s.para(BODY, "An average 5-letter word has about 3 million possible spelling errors within distance 3. "
           "SymSpell needs only 25 deletes to cover them all.", PX + 20, h - 75, 13, t["mid"], PW - 40, 19)
    s.css.append(".fl{animation:fl 1.2s linear infinite}@keyframes fl{to{stroke-dashoffset:-16}}")
    s.save("symspell")


# ------------------------------------------------------------------ PruningRadixTrie

def trie(t):
    h = 384
    s, c = card(t, "green", h, "PruningRadixTrie", "Auto-complete · C#, Rust", "wolfgarbe/PruningRadixTrie",
                "A radix trie for prefix search that knows where not to look. Every node stores the best rank "
                "below it, so a top-10 lookup skips each branch that cannot win.",
                [("1000×", "faster than an", "ordinary radix trie"), ("110", "candidates checked,", "not 459,735"),
                 ("6M", "terms in the", "test dictionary")],
                ["C#", "Rust", "top-k", "query completion"],
                "Top-10 for the prefix “m”", "6M-term dictionary · gray branches are skipped")
    d = json.loads((DATA / "trie_m.json").read_text())
    nodes = d["nodes"]  # [parent, visited, result term or ""], in lookup order
    kids = {}
    for i, (p, *_ ) in enumerate(nodes):
        kids.setdefault(p, []).append(i)
    # y by leaf order, x by depth
    leaves, ypos, depth = 0.0, {}, {}

    def walk(i, dep):
        nonlocal leaves
        depth[i] = dep
        ch = kids.get(i, [])
        if not ch:
            leaves += 6 if nodes[i][1] else 1
            ypos[i] = leaves
        else:
            for k in ch:
                walk(k, dep + 1)
            ypos[i] = (ypos[ch[0]] + ypos[ch[-1]]) / 2
    walk(0, 0)
    top, bot, x0 = PY + 72, h - 40, PX + 44
    lo, hi = min(ypos.values()), max(ypos.values())
    Y = lambda i: top + (ypos[i] - lo) / (hi - lo) * (bot - top)
    X = lambda i: x0 + 178 * (1 - .66 ** depth[i])
    win = set()
    for i, nd in enumerate(nodes):
        if nd[2]:
            while i >= 0:
                win.add(i)
                i = nodes[i][0]
    link = lambda x1, y1, x2, y2: f"M{r(x1)} {r(y1)}C{r((x1+x2)/2)} {r(y1)} {r((x1+x2)/2)} {r(y2)} {r(x2)} {r(y2)}"
    layers = {"pruned": [], "seen": [], "win": []}
    for i, (p, vis, _) in enumerate(nodes):
        if p >= 0:
            layers["win" if i in win else "seen" if vis else "pruned"].append(link(X(p), Y(p), X(i), Y(i)))
    s.path("".join(layers["pruned"]), t["dim"], .5, extra='opacity=".75"')
    s.path("".join(layers["seen"]), c, .8, extra='opacity=".5"')
    s.path("".join(layers["win"]), c, 1.8)
    where = {nd[2]: i for i, nd in enumerate(nodes) if nd[2]}
    order = sorted(d["results"], key=lambda q: Y(where[q[0]]))
    lx, best = PX + 268, max(v for _, v in d["results"])
    for j, (term, cnt) in enumerate(order):
        y = top + 8 + j * (bot - top - 16) / 9
        i = where[term]
        s.path(link(X(i), Y(i), lx - 8, y), c, 1.2, extra='stroke-dasharray="2 3"')
        s(f'<circle cx="{r(X(i))}" cy="{r(Y(i))}" r="3" fill="{c}"/>')
        first = cnt == best
        s.text(CODEB if first else CODE, term, lx, y + 4.3, 13, t["text"])
        s.text(CODE, f"{cnt:,}", PX + PW - 20, y + 4.3, 12, t["low"], "r")
    s(f'<circle cx="{x0}" cy="{r(Y(0))}" r="13" fill="{LOGO["green"]}"/>')
    s.text(CODEB, "m", x0, Y(0) + 4.5, 15, "#10200a", "m")
    s.save("pruningradixtrie")


# ------------------------------------------------------------------ FAROO

def faroo(t):
    h = 362
    s, c = card(t, "red", h, "FAROO", "Peer-to-peer web search", "seekstorm.com/about",
                "A London-based, venture-backed web search engine with no data center. Crawling, indexing and "
                "ranking all ran on the computers of its users, fully decentralized.",
                [("~2M", "peers, as reported", "in 2010"), ("0", "central", "servers"),
                 ("3", "jobs shared: crawl,", "index, rank")],
                ["P2P", "distributed index", "web crawler"],
                "Every peer is the search engine", "illustration · one query crossing the network")
    R, n, cx, cy = 122, 230, PX + PW / 2, PY + 189
    pts = []
    for i in range(n):  # evenly spread peers on a sphere, tilted
        z = 1 - 2 * (i + .5) / n
        a, q = i * math.pi * (3 - 5 ** .5), math.sqrt(1 - z * z)
        x, y = q * math.cos(a), q * math.sin(a)
        b = .5
        pts.append((x, z * math.cos(b) - y * math.sin(b), z * math.sin(b) + y * math.cos(b)))
    dist = lambda i, j: math.dist(pts[i], pts[j])
    near = {i: sorted((j for j in range(n) if j != i), key=lambda j: dist(i, j))[:5] for i in range(n)}
    P = lambda i: (cx + R * pts[i][0], cy + R * pts[i][1])
    edges = {tuple(sorted((i, j))) for i in near for j in near[i]}
    for i, j in sorted(edges, key=lambda e: pts[e[0]][2] + pts[e[1]][2]):
        z = (pts[i][2] + pts[j][2]) / 2
        (x1, y1), (x2, y2) = P(i), P(j)
        if z < 0:
            s.path(f"M{r(x1)} {r(y1)}L{r(x2)} {r(y2)}", t["dim"], .5, extra='opacity=".45"')
        else:
            s.path(f"M{r(x1)} {r(y1)}L{r(x2)} {r(y2)}", t["dim"], r(.7 + .5 * z))
    for i in range(n):
        if pts[i][2] > -.05:
            x, y = P(i)
            s(f'<circle cx="{r(x)}" cy="{r(y)}" r="{r(1.4 + 1.3*max(0, pts[i][2]))}" fill="{t["low"]}"/>')
    # greedy routes from the asking peer to three peers that hold the answer
    pick = lambda x, y: min((i for i in range(n) if pts[i][2] > .1), key=lambda i: math.hypot(pts[i][0] - x, pts[i][1] - y))
    graph = {i: set() for i in range(n)}
    for i, j in edges:
        graph[i].add(j), graph[j].add(i)
    src = pick(-.62, .28)
    for k, tgt in enumerate((pick(.3, -.72), pick(.8, -.08), pick(.35, .66))):
        cur, route = src, [src]
        while cur != tgt:
            nxt = min(graph[cur], key=lambda j: dist(j, tgt))
            if dist(nxt, tgt) >= dist(cur, tgt):
                break
            cur = nxt
            route.append(cur)
        assert cur == tgt
        d = "M" + "L".join(f"{r(P(i)[0])} {r(P(i)[1])}" for i in route)
        s.path(d, c, 2, extra='stroke-linejoin="round"')
        s.path(d, t["text"], 2.4, extra=f'class="hop" pathLength="100" stroke-dasharray="7 200" stroke-dashoffset="8" '
                                        f'stroke-linecap="round" style="animation-delay:{k*.35}s"')
        for i in route[1:-1]:
            s(f'<circle cx="{r(P(i)[0])}" cy="{r(P(i)[1])}" r="2.8" fill="{c}"/>')
        s.diamond(*P(tgt), 7, LOGO["orange"], t["panel"], 2)
    x, y = P(src)
    s(f'<circle cx="{r(x)}" cy="{r(y)}" r="7.5" fill="{c}" stroke="{t["panel"]}" stroke-width="2"/>')
    ly = h - 36
    s(f'<circle cx="{PX+24}" cy="{ly-4}" r="4.5" fill="{c}"/>')
    s.text(BODY, "asks", PX + 34, ly, 12, t["mid"])
    s.diamond(PX + PW - 77, ly - 4, 5.5, LOGO["orange"])
    s.text(BODY, "answers", PX + PW - 20, ly, 12, t["mid"], "r")
    s.css.append(".hop{animation:hop 3.6s ease-in-out infinite}@keyframes hop{0%{stroke-dashoffset:8}"
                 "60%,100%{stroke-dashoffset:-101}}")
    s.save("faroo")


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for theme in (DARK, LIGHT):
        for draw in (banner, seekstorm, saas, symspell, trie, faroo):
            draw(theme)
    print("wrote", len(list(ASSETS.glob("*.svg"))), "files to", ASSETS)
