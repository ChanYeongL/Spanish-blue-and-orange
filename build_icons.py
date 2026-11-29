"""Generates flat SVG file icons (dark + light variants) and the icon theme JSON."""
import json, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

def load(path, n=None):
    f = TTFont(path, fontNumber=n) if n is not None else TTFont(path)
    return dict(gs=f.getGlyphSet(), cmap=f.getBestCmap(),
                cap=f["OS/2"].sCapHeight or 0.727 * f["head"].unitsPerEm)

INTER = load("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf")
CJK = load("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0)

def text_path(text, cap_px, cx, cy, xscale=1.0, tracking=0, font=None):
    """SVG path of `text` whose cap height is cap_px, centred at (cx, cy)."""
    font = font or INTER
    GS, CMAP, CAP = font["gs"], font["cmap"], font["cap"]
    s = cap_px / CAP
    names = [CMAP[ord(ch)] for ch in text]
    width = sum(GS[n].width for n in names) + tracking * (len(names) - 1)
    x0 = cx - width * s * xscale / 2
    pen = SVGPathPen(GS)
    x = 0
    for n in names:
        tp = TransformPen(pen, (s * xscale, 0, 0, -s, x0 + x * s * xscale, cy + cap_px / 2))
        GS[n].draw(tp)
        x += GS[n].width + tracking
    return pen.getCommands()

def svg(*els):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
            + "".join(els) + "</svg>")

def rect(x, y, w, h, fill, rx=0, op=None):
    o = f' fill-opacity="{op}"' if op else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{o}/>'

def path(d, fill, op=None):
    o = f' fill-opacity="{op}"' if op else ""
    return f'<path d="{d}" fill="{fill}"{o}/>'

def circle(cx, cy, r, fill):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'

def tile(color, text, fg="#FFFFFF", cap=12, xscale=1.0, dy=0, tracking=0):
    return svg(rect(3, 3, 26, 26, color, rx=6),
               path(text_path(text, cap, 16, 16 + dy, xscale, tracking), fg))

BLUE, ORANGE = "#0070B8", "#E86100"

V = {  # per-variant colours
    "dark":  dict(ink="#E6E9ED", inv="#0B0C0E", page="#5E6673", page2="#8A929C",
                  muted="#2A3039", yaml="#F59A5C", folder="#0070B8", folder2="#3D9BE9",
                  md="#5E6673", cpp="#3D9BE9", hdr="#1F3A52", hdr_fg="#8CC8F5",
                  cells=["#003D66", "#0070B8", "#3D9BE9", "#0070B8", "#8CC8F5",
                         "#3D9BE9", "#3D9BE9", "#E86100", "#8CC8F5"]),
    "light": dict(ink="#1B1F24", inv="#FFFFFF", page="#A9B0B8", page2="#CDD2D8",
                  muted="#1B1F24", yaml="#C75400", folder="#0070B8", folder2="#5AAEEB",
                  md="#7A828D", cpp="#2B8FD9", hdr="#D3E6F5", hdr_fg="#0070B8",
                  cells=["#003D66", "#0070B8", "#3D9BE9", "#0070B8", "#8CC8F5",
                         "#3D9BE9", "#3D9BE9", "#E86100", "#8CC8F5"]),
}

def icons(v):
    c = V[v]
    I = {}
    I["c"] = tile(BLUE, "C", cap=14)
    I["cpp"] = tile(c["cpp"], "C++", cap=11, xscale=0.82, tracking=-20)
    I["h"] = tile(c["hdr"], "H", fg=c["hdr_fg"], cap=13)
    I["python"] = tile(ORANGE, "Py", cap=12, dy=-0.5)
    I["r"] = tile("#8CC8F5", "R", fg="#00395F", cap=14)
    I["fortran"] = tile(c["ink"], "F", fg=c["inv"], cap=14)
    # notebook: orange cover, label, binding rings
    I["notebook"] = svg(
        rect(8, 3, 20, 26, ORANGE, rx=3),
        rect(13, 8, 11, 5, "#FFFFFF", rx=1.5, op=0.9),
        rect(13, 16, 11, 2, "#FFFFFF", rx=1, op=0.45),
        rect(13, 20, 7, 2, "#FFFFFF", rx=1, op=0.45),
        *[rect(4, y, 7, 3, c["ink"], rx=1.5) for y in (7, 14.5, 22)])
    # yaml: indented list bars
    y = c["yaml"]
    I["yaml"] = svg(rect(4, 6, 16, 4, y, rx=2),
                    circle(11, 16, 2, y), rect(15, 14, 13, 4, y, rx=2),
                    circle(11, 24, 2, y), rect(15, 22, 9, 4, y, rx=2))
    # netCDF: gridded data array
    cells = []
    for i in range(3):
        for j in range(3):
            cells.append(rect(3.5 + j * 8.75, 3.5 + i * 8.75, 7.5, 7.5, c["cells"][i * 3 + j], rx=1.6))
    I["netcdf"] = svg(*cells)
    # csv: table with header row
    I["table"] = svg(rect(3, 5, 26, 6, BLUE, rx=2),
                     *[rect(3 + j * 9, 13 + i * 6, 8, 4.5, c["page"], rx=1.2)
                       for i in range(3) for j in range(3)])
    I["json"] = svg(path(text_path("{ }", 18, 16, 16, 0.9), y))
    I["markdown"] = svg(rect(3, 7, 26, 18, c["md"], rx=4),
                        path(text_path("M", 10, 11.5, 16), "#FFFFFF"),
                        path("M21 11h4v5h3l-5 5-5-5h3z", "#FFFFFF"))
    I["shell"] = svg(rect(3, 5, 26, 22, c["muted"], rx=4),
                     path("M8 11.2l1.6-1.7 6.2 6.5-6.2 6.5L8 20.8 12.6 16z", ORANGE),
                     rect(17, 20.5, 8, 2.6, "#FFFFFF", rx=1.3))
    # generic file: page with folded corner
    I["file"] = svg(path("M8 3h11l7 7v16a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3z", c["page"]),
                    path("M19 3l7 7h-5a2 2 0 0 1-2-2z", c["page2"]))
    I["folder"] = svg(path("M3 8a3 3 0 0 1 3-3h6l3 3h11a3 3 0 0 1 3 3v13a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3z", c["folder"]),
                      rect(3, 11, 26, 16, c["folder2"], rx=3))
    I["folder_open"] = svg(path("M3 8a3 3 0 0 1 3-3h6l3 3h11a3 3 0 0 1 3 3v2H3z", c["folder"]),
                           path("M6.5 13h23a1.5 1.5 0 0 1 1.4 2l-3.2 10a3 3 0 0 1-2.9 2H5a2 2 0 0 1-2-2.4l2-10.1a2 2 0 0 1 1.5-1.5z", c["folder2"]))

    # ---- documents / reporting: page silhouette + white mark ----
    PAGE = "M8 3h11l7 7v16a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3z"
    FOLD = "M19 3l7 7h-5a2 2 0 0 1-2-2z"
    def page(color, *inner):
        return svg(path(PAGE, color), path(FOLD, "#FFFFFF", op=0.45), *inner)
    W = "#FFFFFF"
    I["hwp"] = page(BLUE, path(text_path("\ud55c", 11, 15.5, 19.5, font=CJK), W))
    I["word"] = page(c["cpp"], path(text_path("W", 10, 15.5, 19), W))
    I["pdf"] = page("#D9363E", path(text_path("PDF", 7, 15.5, 19.5, 0.9), W))
    I["text"] = page(c["page"], *[rect(9, y, w, 2.4, W, rx=1.2, op=0.9)
                                  for y, w in ((13, 13), (17.5, 13), (22, 8))])
    I["log"] = page(c["page"], rect(9, 13, 13, 2.4, W, rx=1.2, op=0.9),
                    rect(9, 17.5, 13, 2.4, ORANGE, rx=1.2), rect(9, 22, 8, 2.4, W, rx=1.2, op=0.9))
    I["data"] = page(c["page"], *[rect(9 + j * 4.6, 13 + i * 4.6, 3.4, 3.4, W, rx=0.8, op=0.9)
                                  for i in range(3) for j in range(3)])
    # presentation: slide screen with bars + stand
    I["slides"] = svg(rect(3, 5, 26, 18, ORANGE, rx=3),
                      rect(8, 14, 3.4, 5, W, rx=1), rect(14.3, 11, 3.4, 8, W, rx=1),
                      rect(20.6, 9, 3.4, 10, W, rx=1),
                      rect(14.8, 23, 2.4, 4, c["page"]), rect(10, 26.5, 12, 2.5, c["page"], rx=1.25))
    I["sheet"] = svg(rect(3, 5, 26, 6, "#2E8B57", rx=2),
                     *[rect(3 + j * 9, 13 + i * 6, 8, 4.5, "#2E8B57" if j == 0 else c["page"], rx=1.2)
                       for i in range(3) for j in range(3)])
    I["tex"] = tile("#004E80" if v == "light" else "#1F3A52",
                    "TeX", fg="#FFFFFF" if v == "light" else "#8CC8F5", cap=9.5, xscale=0.85, tracking=-30)
    I["image"] = svg(rect(3, 5, 26, 22, c["cpp"], rx=4),
                     circle(22, 11.5, 2.8, ORANGE),
                     path("M3 23l7.5-8.5 5.5 6 3-3 8 7.5v.5a2.5 2.5 0 0 1-2.5 2.5h-19A2.5 2.5 0 0 1 3 25z", BLUE))
    I["archive"] = page(c["page"], *[rect(14 if k % 2 == 0 else 16.5, 4 + k * 2.6, 2.5, 2.6, W, op=0.85)
                                     for k in range(7)], rect(13.5, 22, 5.5, 5, W, rx=1.2))
    # ---- scientific data ----
    I["hdf5"] = svg(*[rect(4, 4 + k * 8.5, 24, 6.8, col, rx=3.4)
                      for k, col in enumerate((BLUE, c["cpp"], "#8CC8F5"))],
                    *[circle(8, 7.4 + k * 8.5, 1.4, W) for k in range(3)])
    mat_ink = c["yaml"]
    I["matdata"] = svg(path(text_path("[ ]", 20, 16, 16, 0.95), mat_ink),
                       *[circle(13 + j * 6, 13 + i * 6, 2.1, BLUE if (i + j) % 2 else c["ink"])
                         for i in range(2) for j in range(2)])
    I["matlab"] = tile(c["ink"], "M", fg=ORANGE, cap=13)
    # eqdsk: nested flux surfaces
    I["eqdsk"] = svg(path("M16 2c7 0 12 6 12 14s-5 14-12 14c-4 0-7-3-7-7V9c0-4 3-7 7-7z", BLUE),
                     path("M16.5 7c4.4 0 7.5 4 7.5 9s-3.1 9-7.5 9c-2.5 0-4.5-2-4.5-4.5v-9C12 9 14 7 16.5 7z", c["cpp"]),
                     path("M17 12c2 0 3.5 1.8 3.5 4s-1.5 4-3.5 4c-1.2 0-2-.9-2-2v-4c0-1.1.8-2 2-2z", ORANGE))
    # SOLPS: B2 and EIRENE
    sol_bg = "#1F3A52" if v == "dark" else "#D3E6F5"
    I["b2"] = tile(sol_bg, "b2", fg=ORANGE, cap=12, dy=-0.5)
    I["eirene"] = tile(sol_bg, "Ei", fg=c["cpp"] if v == "dark" else BLUE, cap=12)
    # config: slider knobs
    I["config"] = svg(*[rect(4, y, 24, 3, c["page"], rx=1.5) for y in (7.5, 14.5, 21.5)],
                      circle(20, 9, 3.6, ORANGE), circle(11, 16, 3.6, BLUE), circle(17, 23, 3.6, c["ink"]))
    I["make"] = tile(c["muted"] if v == "dark" else "#3A414A", "mk", fg=ORANGE, cap=10, dy=-1)
    I["job"] = svg(rect(3, 5, 26, 22, c["muted"], rx=4),
                   path("M12 10.5v11l9-5.5z", ORANGE), rect(22, 10.5, 3, 11, W, rx=1.5, op=0.85))
    return I

EXT = {
    "c": ["c"],
    "cpp": ["cpp", "cc", "cxx", "c++", "cu"],
    "h": ["h", "hpp", "hh", "hxx", "cuh"],
    "python": ["py", "pyw", "pyi", "pyx", "pxd"],
    "r": ["r", "rmd", "rdata", "rds"],
    "fortran": ["f", "for", "f77", "f90", "f95", "f03", "f08", "ftn", "fpp", "inc", "mod"],
    "notebook": ["ipynb"],
    "yaml": ["yaml", "yml"],
    "netcdf": ["nc", "nc4", "cdf", "netcdf"],
    "table": ["csv", "tsv"],
    "json": ["json", "jsonc"],
    "markdown": ["md", "markdown"],
    "shell": ["sh", "bash", "zsh", "csh", "tcsh", "ksh"],
    "hwp": ["hwp", "hwpx"],
    "word": ["doc", "docx", "odt", "rtf"],
    "pdf": ["pdf"],
    "text": ["txt", "text"],
    "log": ["log", "out", "err"],
    "data": ["dat", "asc"],
    "slides": ["ppt", "pptx", "key", "odp"],
    "sheet": ["xls", "xlsx", "xlsm", "ods"],
    "tex": ["tex", "bib", "sty", "cls"],
    "image": ["png", "jpg", "jpeg", "gif", "svg", "eps", "tif", "tiff", "bmp", "webp"],
    "archive": ["zip", "tar", "gz", "tgz", "bz2", "xz", "7z", "rar"],
    "hdf5": ["h5", "hdf5", "hdf", "he5", "nxs"],
    "matdata": ["mat", "npy", "npz", "pkl", "pickle", "sav"],
    "matlab": ["m", "mlx", "fig"],
    "eqdsk": ["eqdsk", "geqdsk", "gfile"],
    "b2": ["parameters"],
    "config": ["ini", "cfg", "conf", "toml", "nml", "namelist", "in", "env"],
    "make": ["mk", "cmake"],
    "job": ["slurm", "sbatch", "pbs", "job", "lsf"],
}
NAMES = {
    "shell": [".cshrc", ".tcshrc", ".bashrc", ".zshrc", ".bash_profile", ".login"],
    "b2": ["b2fstate", "b2fstati", "b2fgmtry", "b2fplasmf", "b2fparam", "b2frates", "b2fpardf",
           "b2mn.dat", "b2ag.dat", "b2ah.dat", "b2ai.dat", "b2mn.prt", "b2fplasma", "b2.sputter.parameters",
           "b2yt.dat", "b2tallies.nc", "b2time.nc", "b2rad.dat", "b2ar.dat"],
    "eirene": ["input.dat", "fort.30", "fort.31", "fort.32", "fort.33", "fort.34", "fort.35",
               "fort.44", "fort.46", "fort.13", "fort.15", "fort.21", "fort.22", "AMJUEL", "HYDHEL",
               "H2VIBR", "SPUTER", "METHANE", "PHOTON", "eirene.log"],
    "make": ["Makefile", "makefile", "GNUmakefile", "CMakeLists.txt", "Makefile.local",
             "config.sh"],
    "log": ["run.log"],
}
LANG = {"c": ["c"], "cpp": ["cpp", "cuda-cpp"], "python": ["python"], "r": ["r", "rmd"],
        "fortran": ["fortran", "FortranFreeForm", "FortranFixedForm", "fortran-modern",
                    "fortran_free-form", "fortran_fixed-form"],
        "yaml": ["yaml"], "json": ["json", "jsonc"], "markdown": ["markdown"],
        "shell": ["shellscript", "csh", "tcsh"], "matlab": ["matlab"], "tex": ["latex", "tex", "bibtex"],
        "make": ["makefile", "cmake"], "config": ["ini", "toml"], "text": ["plaintext"], "log": ["log"]}

def mapping(suffix):
    m = {"file": "file" + suffix, "folder": "folder" + suffix,
         "folderExpanded": "folder_open" + suffix,
         "rootFolder": "folder" + suffix, "rootFolderExpanded": "folder_open" + suffix,
         "fileExtensions": {e: k + suffix for k, es in EXT.items() for e in es},
         "fileNames": {n: k + suffix for k, ns in NAMES.items() for n in ns},
         "languageIds": {l: k + suffix for k, ls in LANG.items() for l in ls}}
    return m

defs = {}
for v, suffix in (("dark", ""), ("light", "_light")):
    os.makedirs(f"icons/{v}", exist_ok=True)
    for name, s in icons(v).items():
        with open(f"icons/{v}/{name}.svg", "w") as f:
            f.write(s)
        defs[name + suffix] = {"iconPath": f"./{v}/{name}.svg"}

theme = {"iconDefinitions": defs, **mapping(""), "light": mapping("_light"),
         "hidesExplorerArrows": False}
with open("icons/spanish-icons.json", "w") as f:
    json.dump(theme, f, indent=2)
print("ok", len(defs), "icon definitions")
