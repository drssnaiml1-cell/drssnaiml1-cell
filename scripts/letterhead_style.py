"""Restyle SVG figures in the AlgoProfessor letterhead style.

    python tools/letterhead_style.py FILE.svg [FILE.svg ...]            # ivory paper, gold waves, 3D blocks
    python tools/letterhead_style.py --keep-colours FILE.svg [...]      # 3D blocks only (e.g. tricolour figures)

What it does to each file, in place:
  * a full-size background is replaced by ivory paper with gold waves and a gold rule (letterhead);
  * dark cards become white cards, and every card or badge gets a 3D top and side face
    (the style of the AlgoLang paper figures);
  * text that would lose contrast on its new background is switched to navy (or white on colour).
Running it twice is safe: a restyled file carries a marker and is skipped.
Standard library only.
"""
from __future__ import annotations

import math
import re
import sys
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
MARK = "algoprofessor-letterhead"


def Q(t):
    return f"{{{SVG}}}{t}"


PAPER0, PAPER1, PAPER2 = "#FFFEFA", "#FCF8EE", "#F7EFDC"
WAVE1, WAVE2, RULE = "#EADBB4", "#F3E8CC", "#E4D3A6"
INK, GOLD, GOLDTXT = "#14284B", "#C9A227", "#9A7414"
SKIP_PARENTS = {"defs", "pattern", "clipPath", "mask", "marker", "symbol", "linearGradient", "radialGradient", "filter"}
NAMED = {"white": "#ffffff", "black": "#000000", "none": None, "transparent": None, "navy": "#000080", "gold": "#ffd700"}


# ─────────────── colours ───────────────
def parse_col(v):
    if v is None:
        return None
    v = v.strip().lower()
    if v in NAMED:
        return NAMED[v]
    m = re.fullmatch(r"#([0-9a-f]{3})", v)
    if m:
        return "#" + "".join(c * 2 for c in m.group(1))
    if re.fullmatch(r"#[0-9a-f]{6}", v):
        return v
    m = re.fullmatch(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+).*\)", v)
    if m:
        r, g, b = (int(v) for v in m.groups())
        return f"#{r:02x}{g:02x}{b:02x}"
    return None


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb(c)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def sat(c):
    r, g, b = (v / 255 for v in rgb(c))
    mx, mn = max(r, g, b), min(r, g, b)
    return 0 if mx == 0 else (mx - mn) / mx


def shade(c, f):
    r, g, b = rgb(c)
    if f >= 0:
        r, g, b = (round(v + (255 - v) * f) for v in (r, g, b))
    else:
        r, g, b = (round(v * (1 + f)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def is_dark(c):
    return c is not None and lum(c) < 0.06


def map_dark_fill(c):
    """Dark navy surfaces become white or paper."""
    return "#ffffff" if lum(c) < 0.03 else PAPER1


# ─────────────── geometry ───────────────
def num(v, d=0.0):
    try:
        return float(re.match(r"\s*(-?[\d.]+(?:e-?\d+)?)", str(v)).group(1))
    except (AttributeError, ValueError, TypeError):
        return d


def mat_mul(a, b):
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


def parse_tf(t):
    m = (1, 0, 0, 1, 0, 0)
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", t or ""):
        a = [float(v) for v in re.findall(r"-?[\d.]+(?:e-?\d+)?", args)]
        if name == "translate":
            n = (1, 0, 0, 1, a[0], a[1] if len(a) > 1 else 0)
        elif name == "scale":
            n = (a[0], 0, 0, a[1] if len(a) > 1 else a[0], 0, 0)
        elif name == "matrix" and len(a) == 6:
            n = tuple(a)
        elif name in ("skewX", "skewY") and a:
            t = math.tan(math.radians(a[0]))
            n = (1, 0, t, 1, 0, 0) if name == "skewX" else (1, t, 0, 1, 0, 0)
        elif name == "rotate" and a:
            r = math.radians(a[0])
            n = (math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0, 0)
            if len(a) == 3:
                n = mat_mul(mat_mul((1, 0, 0, 1, a[1], a[2]), n), (1, 0, 0, 1, -a[1], -a[2]))
        else:
            continue
        m = mat_mul(m, n)
    return m


def apply(m, x, y):
    return m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]


# ─────────────── style helpers ───────────────
def style_get(el, prop):
    st = el.get("style") or ""
    m = re.search(rf"(?:^|;)\s*{prop}\s*:\s*([^;]+)", st)
    return m.group(1).strip() if m else el.get(prop)


def style_set(el, prop, val):
    """Write an inline style declaration (it overrides both attributes and <style> rules)."""
    st = el.get("style") or ""
    if re.search(rf"(?:^|;)\s*{prop}\s*:", st):
        st = re.sub(rf"((?:^|;)\s*{prop}\s*:\s*)[^;]+", rf"\g<1>{val}", st)
    else:
        st = (st.rstrip("; ") + ";" if st.strip() else "") + f"{prop}:{val}"
    el.set("style", st)
    if el.get(prop) is not None:
        el.set(prop, val)


def css_rules(root):
    """class → {prop: value} from <style> blocks (simple single-class selectors only)."""
    rules = {}
    for st in root.iter(Q("style")):
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", st.text or ""):
            for cls in re.findall(r"\.([\w-]+)", sel):
                d = rules.setdefault(cls, {})
                for k, v in re.findall(r"([\w-]+)\s*:\s*([^;]+)", body):
                    d[k.strip()] = v.strip()
    return rules


def eff(el, prop, rules, parents):
    """Effective paint property: inline style > class CSS > attribute > inherited."""
    node = el
    while node is not None:
        st = node.get("style") or ""
        m = re.search(rf"(?:^|;)\s*{prop}\s*:\s*([^;]+)", st)
        if m:
            return m.group(1).strip()
        for cls in (node.get("class") or "").split():
            if prop in rules.get(cls, {}):
                return rules[cls][prop]
        if node.get(prop) is not None:
            return node.get(prop)
        node = parents.get(node)
    return "#000000" if prop == "fill" else None


def recolor_css(root):
    """Inside <style>: dark fills become white/paper, very light text colours stay (fixed per element later)."""
    for st in root.iter(Q("style")):
        if not st.text:
            continue

        def sub(m):
            prop, val = m.group(1), m.group(2)
            c = parse_col(val)
            if c and prop in ("fill", "background", "background-color") and is_dark(c):
                return f"{prop}: {map_dark_fill(c)}"
            if c and prop == "stop-color" and is_dark(c):
                return f"{prop}: {PAPER1}"
            return m.group(0)
        st.text = re.sub(r"(fill|stop-color|background-color|background)\s*:\s*(#[0-9a-fA-F]{3,6}\b|rgba?\([^)]*\))", sub, st.text)


# ─────────────── main transform ───────────────
def restyle(path, keep_colours=False):
    with open(path, encoding="utf-8") as fh:
        raw = fh.read()
    if MARK in raw:
        return "skipped (already restyled)"
    tree = ET.ElementTree(ET.fromstring(raw))
    root = tree.getroot()
    vb = [num(v) for v in (root.get("viewBox") or "").replace(",", " ").split()]
    W, H = (vb[2], vb[3]) if len(vb) == 4 else (num(root.get("width"), 800), num(root.get("height"), 400))
    X0, Y0 = (vb[0], vb[1]) if len(vb) == 4 else (0, 0)
    parents = {c: p for p in root.iter() for c in p}
    rules = css_rules(root)
    defs = root.find(Q("defs"))
    if defs is None:
        defs = ET.Element(Q("defs"))
        root.insert(0, defs)
        parents[defs] = root

    def local(el):
        return el.tag.split("}")[-1]

    def in_skip(el):
        p = parents.get(el)
        while p is not None:
            if local(p) in SKIP_PARENTS:
                return True
            p = parents.get(p)
        return False

    def ctm(el):
        chain, node = [], el
        while node is not None:
            chain.append(node.get("transform"))
            node = parents.get(node)
        m = (1, 0, 0, 1, 0, 0)
        for t in reversed(chain):
            m = mat_mul(m, parse_tf(t))
        return m

    # gradients: dark stops → paper (keeps their structure, lightens the look)
    grads = {g.get("id"): g for g in root.iter() if local(g) in ("linearGradient", "radialGradient")}
    if not keep_colours:
        for g in grads.values():
            for s in g.iter(Q("stop")):
                c = parse_col(style_get(s, "stop-color"))
                if c and is_dark(c):
                    style_set(s, "stop-color", PAPER1 if lum(c) >= 0.02 else "#ffffff")
        recolor_css(root)

    def paint(el, prop="fill"):
        v = eff(el, prop, rules, parents)
        if v and v.startswith("url("):
            g = grads.get(v[5:-1] if v.startswith("url(#") else "")
            if g is not None:
                cols = [parse_col(style_get(s, "stop-color")) for s in g.iter(Q("stop"))]
                cols = [c for c in cols if c]
                if cols:
                    r = [sum(rgb(c)[i] for c in cols) // len(cols) for i in range(3)]
                    return f"#{r[0]:02x}{r[1]:02x}{r[2]:02x}"
            return None
        return parse_col(v)

    def own(node, prop):
        st = node.get("style") or ""
        m = re.search(rf"(?:^|;)\s*{prop}\s*:\s*([^;]+)", st)
        if m:
            return m.group(1).strip()
        for cls in (node.get("class") or "").split():
            if prop in rules.get(cls, {}):
                return rules[cls][prop]
        return node.get(prop)

    def opacity(el):
        o, node = 1.0, el
        while node is not None:
            for k in (("opacity", "fill-opacity") if node is el else ("opacity",)):
                v = own(node, k)
                if v is not None:
                    try:
                        o *= float(v)
                    except ValueError:
                        pass
            node = parents.get(node)
        return o

    # 1. full-size background
    shapes = [e for e in root.iter() if local(e) in ("rect", "circle", "ellipse", "polygon") and not in_skip(e)]
    bg_done = False
    if not keep_colours:
        for e in shapes:
            if local(e) != "rect":
                continue
            m = ctm(e)
            x1, y1 = apply(m, num(e.get("x")), num(e.get("y")))
            w, h = num(e.get("width")) * m[0], num(e.get("height")) * m[3]
            if w >= 0.97 * W and h >= 0.9 * H and abs(x1 - X0) < 0.03 * W:
                c = paint(e)
                later_dark = bg_done and c is not None and lum(c) < 0.06 and opacity(e) > 0.9
                if not bg_done or later_dark:
                    style_set(e, "fill", "url(#lhBg)")
                    for k in ("fill-opacity", "opacity"):
                        if e.get(k):
                            del e.attrib[k]
                if not bg_done:
                    bg_done = True
                    par = parents[e]
                    idx = list(par).index(e)
                    for j, extra in enumerate(waves(X0, Y0, W, H)):
                        par.insert(idx + 1 + j, extra)
                        parents[extra] = par
        ET.SubElement(defs, Q("linearGradient"), id="lhBg", x1="0", y1="0", x2="1", y2="1").extend(
            [ET.Element(Q("stop"), offset=o, **{"stop-color": c}) for o, c in (("0", PAPER0), (".6", PAPER1), ("1", PAPER2))])
        wv = ET.SubElement(defs, Q("linearGradient"), id="lhWave", x1="0", y1="0", x2="0", y2="1")
        wv.extend([ET.Element(Q("stop"), offset="0", **{"stop-color": WAVE2}), ET.Element(Q("stop"), offset="1", **{"stop-color": WAVE1})])
        if not bg_done:  # transparent canvas: put paper underneath everything
            first = [ET.Element(Q("rect"), x=str(X0), y=str(Y0), width=str(W), height=str(H), fill="url(#lhBg)")] + waves(X0, Y0, W, H)
            pos = list(root).index(defs) + 1
            for j, el in enumerate(first):
                root.insert(pos + j, el)
                parents[el] = root
        border = ET.Element(Q("rect"), x=str(X0 + .75), y=str(Y0 + .75), width=str(W - 1.5), height=str(H - 1.5), fill="none",
                            stroke=RULE, **{"stroke-width": "1.5"})
        root.append(border)
        parents[border] = root

    # 2. dark shape fills → white/paper; light strokes → gold rule
    if not keep_colours:
        def big(e):
            t = local(e)
            if t == "rect":
                return num(e.get("width")) * num(e.get("height")) >= 1500
            if t in ("circle", "ellipse"):
                r = num(e.get("r")) or max(num(e.get("rx")), num(e.get("ry")))
                return r >= 18
            if t == "polygon":
                pts = [float(v) for v in re.findall(r"-?[\d.]+", e.get("points") or "")]
                xs, ys = pts[0::2], pts[1::2]
                return bool(xs) and (max(xs) - min(xs)) * (max(ys) - min(ys)) >= 1500
            return False

        for e in shapes + [e for e in root.iter() if local(e) == "path" and not in_skip(e)]:
            if style_get(e, "fill") == "url(#lhBg)":
                continue
            for prop in ("fill", "stroke"):
                if prop == "fill" and not big(e):
                    continue
                raw_v = style_get(e, prop)
                c = parse_col(raw_v) if raw_v else None
                if c is None:
                    continue
                if prop == "fill" and is_dark(c):
                    style_set(e, "fill", map_dark_fill(c))
                    if parse_col(style_get(e, "stroke")) is None and local(e) != "path":
                        style_set(e, "stroke", RULE)
                elif prop == "stroke" and lum(c) > 0.85:
                    style_set(e, "stroke", RULE)

    # 3. 3D faces on cards and badges
    resize = set()
    for st in root.iter(Q("style")):
        for name, body in re.findall(r"@keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*[^{}]*)\}", st.text or ""):
            if re.search(r"\bwidth\b|\bheight\b|scale|transform", body):
                resize.add(name)
    widthy = {cls for cls, d in rules.items()
              if any(n in (d.get("animation", "") + " " + d.get("animation-name", "")).split() for n in resize)}
    added = 0
    for e in shapes:
        if local(e) != "rect" or style_get(e, "fill") == "url(#lhBg)":
            continue
        w, h = num(e.get("width")), num(e.get("height"))
        if w < 26 or h < 18 or w >= 0.9 * W:
            continue
        if any(local(c) in ("animate", "animateTransform", "set") for c in e):
            continue
        m_ = ctm(e)
        if abs(m_[1]) > 1e-6 or abs(m_[2]) > 1e-6:  # rotated or skewed: faces would not line up
            continue
        if set((e.get("class") or "").split()) & widthy:
            continue
        f = paint(e)
        if f is None or opacity(e) < 0.5:
            continue
        s = paint(e, "stroke")
        base = s if s and sat(s) > 0.25 and lum(s) < 0.75 else (f if sat(f) > 0.25 and lum(f) < 0.75 else GOLD)
        d = max(3.0, min(9.0, h * 0.18, w * 0.08))
        x0, y0 = num(e.get("x")), num(e.get("y"))
        if num(e.get("rx")) > 4:
            e.set("rx", "2")
            e.set("ry", "2")
            if "rx" in (e.get("style") or ""):
                style_set(e, "rx", "2")
        top = ET.Element(Q("polygon"), points=f"{x0:.1f},{y0:.1f} {x0 + d:.1f},{y0 - d:.1f} {x0 + w + d:.1f},{y0 - d:.1f} {x0 + w:.1f},{y0:.1f}",
                         fill=shade(base, .35), stroke=shade(base, -.3), **{"stroke-width": ".6"})
        side = ET.Element(Q("polygon"), points=f"{x0 + w:.1f},{y0:.1f} {x0 + w + d:.1f},{y0 - d:.1f} {x0 + w + d:.1f},{y0 + h - d:.1f} {x0 + w:.1f},{y0 + h:.1f}",
                          fill=shade(base, -.28), stroke=shade(base, -.35), **{"stroke-width": ".6"})
        for k in ("transform",):
            if e.get(k):
                top.set(k, e.get(k))
                side.set(k, e.get(k))
        par = parents[e]
        idx = list(par).index(e)
        par.insert(idx, side)
        par.insert(idx, top)
        parents[top] = parents[side] = par
        added += 1

    # 4. text contrast on the new backgrounds
    fixed = 0
    if not keep_colours:
        order = list(root.iter())
        boxes = []
        for i, e in enumerate(order):
            if local(e) not in ("rect", "circle", "ellipse") or in_skip(e):
                continue
            f = paint(e)
            if f is None or opacity(e) < 0.4:
                continue
            m = ctm(e)
            if local(e) == "rect":
                a = apply(m, num(e.get("x")), num(e.get("y")))
                b = apply(m, num(e.get("x")) + num(e.get("width")), num(e.get("y")) + num(e.get("height")))
            else:
                cx, cy = num(e.get("cx")), num(e.get("cy"))
                rx = num(e.get("r")) or num(e.get("rx"))
                ry = num(e.get("r")) or num(e.get("ry"))
                a, b = apply(m, cx - rx, cy - ry), apply(m, cx + rx, cy + ry)
            boxes.append((i, min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), f))
        index = {e: i for i, e in enumerate(order)}
        for e in order:
            if local(e) not in ("text", "tspan") or in_skip(e):
                continue
            col = paint(e)
            if col is None:
                continue
            m = ctm(e)
            node = e
            while local(node) == "tspan" and node.get("x") is None:
                node = parents.get(node)
            px, py = apply(m, num(node.get("x")), num(node.get("y")) - 4)
            bgc = PAPER1
            for i, x1, y1, x2, y2, f in reversed(boxes):
                if i < index[e] and x1 <= px <= x2 and y1 <= py <= y2:
                    bgc = f
                    break
            if contrast(col, bgc) < 3.0:
                if lum(bgc) > 0.45:
                    new = GOLDTXT if sat(col) > 0.35 and rgb(col)[0] > rgb(col)[2] else INK
                    if contrast(new, bgc) < 3:
                        new = INK
                else:
                    new = "#ffffff"
                style_set(e, "fill", new)
                fixed += 1

    root.set("data-style", MARK)
    out = ET.tostring(root, encoding="unicode")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(out if out.startswith("<?xml") else out + "\n")
    return f"{added} blocks, {fixed} text fixes" + ("" if keep_colours else ", letterhead background")


def waves(X0, Y0, W, H):
    """Two soft gold waves along the bottom edge, at most ~60 px tall whatever the figure height."""
    b, k = Y0 + H, min(H, 500)
    a = ET.Element(Q("path"), d=f"M{X0} {b - .12 * k:.1f} C {X0 + .22 * W:.1f} {b - .2 * k:.1f}, {X0 + .45 * W:.1f} {b - .04 * k:.1f}, "
                   f"{X0 + .7 * W:.1f} {b - .11 * k:.1f} S {X0 + .9 * W:.1f} {b - .18 * k:.1f}, {X0 + W} {b - .13 * k:.1f} "
                   f"L{X0 + W} {b} L{X0} {b} Z", fill="url(#lhWave)", opacity=".8")
    c = ET.Element(Q("path"), d=f"M{X0} {b - .06 * k:.1f} C {X0 + .3 * W:.1f} {b - .12 * k:.1f}, {X0 + .55 * W:.1f} {b - .01 * k:.1f}, "
                   f"{X0 + .8 * W:.1f} {b - .07 * k:.1f} S {X0 + .95 * W:.1f} {b - .08 * k:.1f}, {X0 + W} {b - .05 * k:.1f} "
                   f"L{X0 + W} {b} L{X0} {b} Z", fill=WAVE1, opacity=".5")
    return [a, c]


SKIP_NAMES = ("logo", "favicon")


def restyle_dir(folder, keep_colours=False):
    """Restyle every SVG under a folder (logos and favicons excluded). Generators call this after writing."""
    from pathlib import Path
    for f in sorted(Path(folder).rglob("*.svg")):
        if not any(k in f.name.lower() for k in SKIP_NAMES):
            restyle(str(f), keep_colours)


def main(argv):
    keep = "--keep-colours" in argv
    files = [a for a in argv if not a.startswith("--")]
    import os
    files = [str(p) for a in files for p in (__import__("pathlib").Path(a).rglob("*.svg") if os.path.isdir(a) else [a])
             if not any(k in os.path.basename(str(p)).lower() for k in SKIP_NAMES)]
    for f in files:
        try:
            print(f"{f}: {restyle(f, keep)}")
        except ET.ParseError as e:
            print(f"{f}: not valid XML, left unchanged ({e})")


if __name__ == "__main__":
    main(sys.argv[1:])
