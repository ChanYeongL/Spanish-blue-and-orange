"""Renders README screenshots (editor mock-ups) for both themes."""
import cairosvg, html
import build  # regenerates theme JSON; exposes DARK / LIGHT palettes

CODE = [
    [("kw", "import"), ("fg", " xarray "), ("kw", "as"), ("fg", " xr")],
    [("kw", "from"), ("fg", " pathlib "), ("kw", "import"), ("type", " Path")],
    [],
    [("com", "# Peak divertor heat flux from a SOLPS-ITER run")],
    [("dec", "@cache")],
    [("kw", "def"), ("fn", " peak_heat_flux"), ("punc", "("), ("param", "run"), ("punc", ": "),
     ("type", "Path"), ("punc", ", "), ("param", "target"), ("punc", "="), ("str", '"outer"'), ("punc", ") -> "),
     ("type", "float"), ("punc", ":")],
    [("fg", "    ds "), ("punc", "= "), ("fg", "xr."), ("fn", "open_dataset"), ("punc", "("), ("fg", "run "),
     ("punc", "/ "), ("str", '"b2time.nc"'), ("punc", ")")],
    [("fg", "    q "), ("punc", "= "), ("fg", "ds"), ("punc", "["), ("str", 'f"q_{target}"'), ("punc", "]."),
     ("fn", "isel"), ("punc", "("), ("param", "time"), ("punc", "="), ("const", "-1"), ("punc", ")")],
    [("fg", "    "), ("kw", "if"), ("fg", " q."), ("fn", "max"), ("punc", "() > "), ("const", "10e6"), ("punc", ":")],
    [("fg", "        "), ("fn", "print"), ("punc", "("), ("str", '"warning: q_peak > 10 MW/m'), ("str", '²"'), ("punc", ")")],
    [("fg", "    "), ("kw", "return"), ("fn", " float"), ("punc", "("), ("fg", "q."), ("fn", "max"),
     ("punc", "() / "), ("const", "1e6"), ("punc", ")")],
]
FILES = [("folder_open", "kstar_run_034", 0), ("b2", "b2fstate", 1), ("b2", "b2.transport.parameters", 1),
         ("eirene", "fort.44", 1), ("netcdf", "b2time.nc", 1), ("python", "heat_flux.py", 1),
         ("notebook", "analysis.ipynb", 1), ("fortran", "b2mod_user.F90", 1), ("job", "run.slurm", 1),
         ("yaml", "torax_config.yaml", 1), ("hwp", "report.hwpx", 1), ("slides", "group_meeting.pptx", 1)]

def shot(p, variant, out):
    role = {"kw": p["kw"], "fg": p["fg"], "type": p["type"], "com": p["grey"], "dec": p["const"],
            "fn": p["strong"], "punc": p["grey_lt"], "param": p["param"], "str": p["str"],
            "const": p["const"]}
    W, H, SB, TOP = 1200, 560, 300, 40
    e = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="{p["bg"]}"/>',
         f'<rect width="{SB}" height="{H}" fill="{p["bg_dark"]}"/>',
         f'<rect x="{SB}" width="{W-SB}" height="{TOP}" fill="{p["bg_dark"]}"/>',
         f'<rect x="{SB}" width="200" height="{TOP}" fill="{p["bg"]}"/>',
         f'<rect x="{SB}" width="200" height="2" fill="{p["orange"]}"/>',
         f'<rect y="{H-26}" width="{W}" height="26" fill="{p["blue"]}"/>',
         f'<text x="14" y="{H-9}" font-family="Inter" font-size="13" fill="#FFFFFF" xml:space="preserve">main  ·  SOLPS-ITER  ·  Python 3.11</text>',
         f'<text x="20" y="26" font-family="Inter" font-size="12" font-weight="bold" fill="{p["strong"]}">EXPLORER</text>']
    tab_icon = open(f"icons/{variant}/python.svg").read().split('viewBox="0 0 32 32">', 1)[1][:-6]
    e.append(f'<svg x="{SB+14}" y="12" width="16" height="16" viewBox="0 0 32 32">{tab_icon}</svg>')
    e.append(f'<text x="{SB+38}" y="25" font-family="Inter" font-size="13" fill="{p["strong"]}">heat_flux.py</text>')
    for i, (ic, name, ind) in enumerate(FILES):
        y = 52 + i * 30
        if name == "heat_flux.py":
            e.append(f'<rect y="{y-4}" width="{SB}" height="28" fill="{p["blue_dk"]}"/>')
        inner = open(f"icons/{variant}/{ic}.svg").read().split('viewBox="0 0 32 32">', 1)[1][:-6]
        x = 20 + ind * 20
        e.append(f'<svg x="{x}" y="{y+2}" width="18" height="18" viewBox="0 0 32 32">{inner}</svg>')
        e.append(f'<text x="{x+28}" y="{y+16}" font-family="Inter" font-size="14" fill="{p["sidebar_fg"]}">{name}</text>')
    for i, line in enumerate(CODE):
        y = TOP + 34 + i * 24
        if i == 5:
            e.append(f'<rect x="{SB}" y="{y-17}" width="{W-SB}" height="24" fill="{p["line_hl"]}"/>')
        num_col = p["const"] if i == 5 else p["linenum"]
        e.append(f'<text x="{SB+44}" y="{y}" font-family="DejaVu Sans Mono" font-size="14.5" fill="{num_col}" text-anchor="end">{i+1}</text>')
        spans = []
        for r, t in line:
            style = ' font-weight="bold"' if r == "fn" else (' font-style="italic"' if r in ("com", "param") else "")
            spans.append(f'<tspan fill="{role[r]}"{style}>{html.escape(t)}</tspan>')
        e.append(f'<text x="{SB+64}" y="{y}" font-family="DejaVu Sans Mono" font-size="14.5" xml:space="preserve">{"".join(spans)}</text>')
    e.append(f'<rect x="{SB+64+8.73*28}" y="{TOP+34+5*24-15}" width="2" height="19" fill="{p["orange"]}"/>')
    e.append("</svg>")
    cairosvg.svg2png(bytestring="".join(e).encode(), write_to=out)

shot(build.DARK, "dark", "images/screenshot-dark.png")
shot(build.LIGHT, "light", "images/screenshot-light.png")
print("shots ok")
