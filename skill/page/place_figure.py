#!/usr/bin/env python3
"""Put an anatomy figure on ludalunizz.com the way the figures already there sit.

  place_figure.py FIGURE.html SITE_DIR   ->  SITE_DIR/assets/anatomy/FIGURE.html
    - the licence header (figure copyright + the anatomy kit's MIT notice) is copied from a figure already on the site, with this year
    - the figure's .iso-page gets the width most site figures use; a wider figure keeps its width
    - an existing file is never overwritten
  place_figure.py --selftest
"""
import collections, datetime, pathlib, re, sys, tempfile

WIDTH = re.compile(r"(\.iso-page\{width:min\()(\d+)(px)")


def house_style(anatomy):
    figs = sorted(anatomy.glob("*.html"))
    texts = [f.read_text() for f in figs]
    header = next((t[:t.find("<html")] for t in texts if "MIT License" in t[:t.find("<html")] and "LudaLunizz" in t[:t.find("<html")]), None)
    if not header:
        sys.exit(f"no figure in {anatomy} carries the licence header to copy")
    widths = collections.Counter(int(m.group(2)) for t in texts if (m := WIDTH.search(t)))
    return header, widths.most_common(1)[0][0] if widths else None


def place(src, site):
    src, anatomy = pathlib.Path(src), pathlib.Path(site) / "assets" / "anatomy"
    dest = anatomy / src.name
    if dest.exists():
        sys.exit(f"{dest} exists already: that is a change, not an addition (back it up and ask first)")
    text = src.read_text()
    if "iso-page" not in text or "<html" not in text:
        sys.exit(f"{src}: not an anatomy-kit figure (no .iso-page or <html>)")
    body = text[text.find("<html"):]
    if "MIT License" in body:
        sys.exit(f"{src}: already carries a licence notice inside; check it by hand")
    header, width = house_style(anatomy)
    header = re.sub(r"(Copyright © )\d{4}( LudaLunizz)", rf"\g<1>{datetime.date.today().year}\2", header)
    if width:
        body = WIDTH.sub(lambda m: m.group(1) + str(max(int(m.group(2)), width)) + m.group(3), body, count=1)
    dest.write_text(header + body)
    print(f"placed {dest.name} (width {WIDTH.search(body).group(2) if WIDTH.search(body) else '?'} px)")


def selftest():
    year = datetime.date.today().year
    with tempfile.TemporaryDirectory() as d:
        site, a = pathlib.Path(d) / "site", pathlib.Path(d) / "site" / "assets" / "anatomy"
        a.mkdir(parents=True)
        head = "<!doctype html>\n<!--\nFigure: Copyright © 2020 LudaLunizz. All rights reserved.\nMIT License\n-->\n"
        for n, w in (("a", 760), ("b", 760), ("c", 960)):
            (a / f"{n}.html").write_text(head + f"<html><style>.iso-page{{width:min({w}px,100% - 32px)}}</style></html>")
        for n, w in (("narrow", 650), ("wide", 980)):
            (pathlib.Path(d) / f"{n}.html").write_text(f"<!doctype html><html><style>.iso-page{{width:min({w}px,100% - 32px)}}</style></html>")
            place(pathlib.Path(d) / f"{n}.html", site)
        narrow, wide = (a / "narrow.html").read_text(), (a / "wide.html").read_text()
        assert narrow.startswith("<!doctype html>\n<!--\nFigure: Copyright © %d LudaLunizz" % year) and "MIT License" in narrow
        assert "min(760px" in narrow and "min(980px" in wide
        try:
            place(pathlib.Path(d) / "narrow.html", site)
            raise AssertionError("overwrote an existing figure")
        except SystemExit:
            pass
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) == 3:
        place(*sys.argv[1:])
    else:
        sys.exit(__doc__)
