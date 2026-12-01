"""Writes iTerm2 color presets (.itermcolors) for Spanish Night and Spanish Day."""
import plistlib
import build  # DARK / LIGHT palettes

def col(hexc, alpha=1.0):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return {"Alpha Component": alpha, "Red Component": r, "Green Component": g,
            "Blue Component": b, "Color Space": "sRGB"}

def preset(p, dark):
    d = {f"Ansi {i} Color": col(c) for i, c in enumerate(p["ansi"])}
    d.update({
        "Background Color": col(p["bg"]),
        "Foreground Color": col(p["fg"]),
        "Bold Color": col(p["strong"]),
        "Cursor Color": col(p["orange"]),
        "Cursor Text Color": col("#FFFFFF"),
        "Selection Color": col("#003D66" if dark else "#CFE4F4"),
        "Selected Text Color": col(p["strong"]),
        "Link Color": col(p["kw"]),
        "Badge Color": col(p["orange"], 0.5),
        "Cursor Guide Color": col(p["blue"], 0.25),
        "Tab Color": col(p["bg_dark"]),
        "Underline Color": col(p["orange"]),
    })
    return d

for name, p, dark in (("Spanish Night", build.DARK, True), ("Spanish Day", build.LIGHT, False)):
    with open(f"ports/iterm2/{name}.itermcolors", "wb") as f:
        plistlib.dump(preset(p, dark), f)
print("iterm ok")
