#!/usr/bin/env python3
# Copyright © 2026 LudaLunizz
# SPDX-License-Identifier: GPL-3.0-only

"""Put an anatomy figure on ludalunizz.com the way the figures already there sit.

  place_figure.py FIGURE.html SITE_DIR [--as NAME.html] [--replace]  ->  SITE_DIR/assets/anatomy/NAME.html
    - the licence header (figure copyright + the anatomy kit's MIT notice) is the one most site figures carry, with this year
    - the house plate: the width most site figures use (a wider figure keeps its width) and, at that width, the drawing
      padded (centred) to the shape most of those figures have, so every frame on a page is the same size.
      A figure with a <canvas> (WebGL drawn for its own viewBox) or with layers that differ keeps its shape
    - NAME: the file name on the site (default: FIGURE's name); an existing file is overwritten only with --replace
  place_figure.py --selftest
"""
import argparse, collections, datetime, fractions, pathlib, re, sys, tempfile

WIDTH = re.compile(r"(\.iso-page\{width:min\()(\d+)(px)")
SVG = re.compile(r"""<svg\b(?:[^>"']|"[^"]*"|'[^']*')*>""")
ISO = re.compile(r'\bclass="(?:[^"]*\s)?iso-svg(?:\s[^"]*)?"')
VIEWBOX = re.compile(r'(\bviewBox=")([^"]*)(")')


def layers(text):
    # the drawing's SVG layers (one, or stacked ones that must stay aligned) and their viewBoxes; None = not plain numbers
    tags = [m for m in SVG.finditer(text) if ISO.search(m.group())]
    boxes = []
    for m in tags:
        v = VIEWBOX.search(m.group())
        try:
            boxes.append(tuple(float(n) for n in v.group(2).replace(",", " ").split()) if v else None)
        except ValueError:
            boxes.append(None)
    return tags, boxes


def shape(text):
    _, boxes = layers(text)
    if len(set(boxes)) != 1 or None in boxes or len(boxes[0]) != 4:
        return None
    return fractions.Fraction(boxes[0][2] / boxes[0][3]).limit_denominator(20)


def num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def house_style(anatomy, skip=None):
    texts = [f.read_text(encoding="utf-8") for f in sorted(anatomy.glob("*.html")) if f != skip]
    texts = [t for t in texts if "<html" in t]
    year = re.compile(r"(Copyright © )\d{4}( LudaLunizz)")
    heads = collections.Counter(year.sub(r"\g<1>YEAR\2", t[:t.find("<html")]) for t in texts
                                if "MIT License" in t[:t.find("<html")] and "LudaLunizz" in t[:t.find("<html")])
    if not heads:
        sys.exit(f"no figure in {anatomy} carries the licence header to copy")
    header = heads.most_common(1)[0][0].replace("YEAR", str(datetime.date.today().year), 1)
    widths = {i: int(m.group(2)) for i, t in enumerate(texts) if (m := WIDTH.search(t))}
    width = collections.Counter(widths.values()).most_common(1)[0][0] if widths else None
    shapes = collections.Counter(s for i, w in widths.items() if w == width and (s := shape(texts[i])))
    return header, width, shapes.most_common(1)[0][0] if shapes else None


def pad(box, aspect):
    x, y, w, h = box
    if abs(w / h - aspect) < 1e-3:
        return box
    if w / h > aspect:  # flatter than the house shape: room above and below
        return x, y - (w / aspect - h) / 2, w, w / aspect
    return x - (h * aspect - w) / 2, y, h * aspect, h  # taller: room left and right


def place(src, site, name=None, replace=False):
    src, anatomy = pathlib.Path(src), pathlib.Path(site) / "assets" / "anatomy"
    dest = anatomy / (name or src.name)
    if not re.fullmatch(r"[a-z0-9-]+\.html", dest.name):
        sys.exit(f"{dest.name}: site figures are named in a-z, 0-9 and -, ending in .html (give --as NAME.html)")
    if src.stem.endswith("-light"):
        sys.exit(f"{src}: the site takes the dark figure, not the -light one")
    if dest.exists() and not replace:
        sys.exit(f"{dest} exists already: a redrawn figure is a change, not an addition (back it up, ask, then --replace)")
    text = src.read_text(encoding="utf-8")
    if "iso-page" not in text or "<html" not in text:
        sys.exit(f"{src}: not an anatomy-kit figure (no .iso-page or <html>)")
    body = text[text.find("<html"):]
    if "MIT License" in body:
        sys.exit(f"{src}: already carries a licence notice inside; check it by hand")
    header, width, aspect = house_style(anatomy, skip=dest)
    w, report = None, "no .iso-page width found, left as it is"
    if (m := WIDTH.search(body)):
        w = max(int(m.group(2)), width or 0)
        body = body[:m.start(2)] + str(w) + body[m.end(2):]
        report = f"width {w} px"
    tags, boxes = layers(body)
    if w != width or not aspect:
        report += ", wider than the house plate: shape kept" if w and width and w > width else ""
    elif "<canvas" in body:
        report += ", shape kept: it has a <canvas> (a WebGL layer drawn for its own viewBox)"
    elif len(set(boxes)) != 1 or None in boxes or len(boxes[0]) != 4:
        report += ", shape kept: no single plain viewBox on its iso-svg layers"
    elif (new := pad(boxes[0], aspect)) == boxes[0]:
        report += f", shape already {aspect.numerator}:{aspect.denominator}"
    else:
        new = " ".join(num(v) for v in new)
        for t in reversed(tags):  # back to front, so the earlier positions stay right
            tag = VIEWBOX.sub(lambda v: v.group(1) + new + v.group(3), t.group(), count=1)
            body = body[:t.start()] + tag + body[t.end():]
        report += f", viewBox {' '.join(num(v) for v in boxes[0])} -> {new} ({aspect.numerator}:{aspect.denominator})"
    dest.write_text(header + body, encoding="utf-8")
    print(f"placed {dest.name}: {report}")


def selftest():
    year = datetime.date.today().year
    fig = lambda w, vb, extra="": (f'<html><style>.iso-page{{width:min({w}px,100% - 32px)}}</style>'
                                   f'<svg xmlns="http://www.w3.org/2000/svg" class="iso-svg" viewBox="{vb}" aria-label="a > b">{extra}</svg></html>')
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        site, a = d / "site", d / "site" / "assets" / "anatomy"
        a.mkdir(parents=True)
        head = "<!doctype html>\n<!--\nFigure: Copyright © 2020 LudaLunizz. All rights reserved.\nMIT License\n-->\n"
        for n, w, vb in (("a", 760, "0 0 720 540"), ("b", 760, "0 0 900 675"), ("c", 960, "0 0 900 560")):
            (a / f"{n}.html").write_text(head + fig(w, vb), encoding="utf-8")
        (a / "0.html").write_text(head + head[16:] + fig(760, "0 0 680 420"), encoding="utf-8")  # a doubled notice must not be copied
        cases = {"flat": (650, "0 0 900 600", "", "min(760px", 'viewBox="0 -37.5 900 675"'),  # = numericaltop-bench on the site
                 "tall": (700, "0 0 600 600", "", "min(760px", 'viewBox="-100 0 800 600"'),
                 "wide": (980, "0 0 1000 470", "", "min(980px", 'viewBox="0 0 1000 470"'),
                 "webgl": (650, "0 0 640 470", "<canvas></canvas>", "min(760px", 'viewBox="0 0 640 470"'),
                 "fits": (760, "0 0 720 540", "", "min(760px", 'viewBox="0 0 720 540"')}
        for n, (w, vb, extra, want_w, want_vb) in cases.items():
            (d / f"{n}.html").write_text("<!doctype html>" + fig(w, vb, extra), encoding="utf-8")
            place(d / f"{n}.html", site)
            out = (a / f"{n}.html").read_text(encoding="utf-8")
            assert want_w in out and want_vb in out, (n, out[-300:])
            assert out.startswith(head.replace("2020", str(year))) and out.count("MIT License") == 1, n
        # stacked layers stay aligned: every iso-svg layer gets the same box, other SVGs (legend swatches) keep theirs
        (d / "stack.html").write_text("<!doctype html>" + fig(650, "0 0 640 340").replace(
            "</html>", '<svg class="iso-svg front" viewBox="0 0 640 340"></svg><svg class="iso-swatch" viewBox="0 0 16 10"></svg></html>'), encoding="utf-8")
        place(d / "stack.html", site, "site-stack.html")
        out = (a / "site-stack.html").read_text(encoding="utf-8")
        assert out.count('viewBox="0 -70 640 480"') == 2 and 'viewBox="0 0 16 10"' in out  # = numericaltopo2d-mbb
        for args in ((d / "flat.html", site), (d / "flat.html", site, "Bad Name.html"), (d / "flat-light.html", site, "x.html")):
            try:
                place(*args)
                raise AssertionError(f"accepted {args[1:]}")
            except SystemExit:
                pass
        (d / "flat.html").write_text("<!doctype html>" + fig(650, "0 0 720 540"), encoding="utf-8")
        place(d / "flat.html", site, replace=True)
        assert 'viewBox="0 0 720 540"' in (a / "flat.html").read_text(encoding="utf-8")
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
        ap.add_argument("figure")
        ap.add_argument("site")
        ap.add_argument("--as", dest="name", help="file name on the site (a-z, 0-9, -, .html)")
        ap.add_argument("--replace", action="store_true", help="overwrite the figure already there (a redrawn figure)")
        o = ap.parse_args()
        place(o.figure, o.site, o.name, o.replace)
