"""Extension icon: Pillars of Hercules + Plus Ultra ribbon (shared by the Second Republic
and the 1978 constitutional arms), optional Second Republic tricolor band."""
import cairosvg, sys
BG, BLUE, ORANGE, WHITE = "#0B0C0E", "#0070B8", "#E86100", "#F4F6F8"
TRI = ["#C8102E", "#F1BF00", "#6C2D82"]

def pillar(cx):
    return (f'<rect x="{cx-30}" y="56" width="60" height="14" rx="4" fill="{WHITE}"/>'
            f'<rect x="{cx-22}" y="72" width="44" height="8" rx="3" fill="{WHITE}"/>'
            f'<rect x="{cx-16}" y="82" width="32" height="112" rx="2" fill="{BLUE}"/>'
            f'<rect x="{cx-22}" y="196" width="44" height="8" rx="3" fill="{WHITE}"/>'
            f'<rect x="{cx-30}" y="206" width="60" height="14" rx="4" fill="{WHITE}"/>')

def logo(tricolor):
    clip = '<clipPath id="c"><rect width="256" height="256" rx="52"/></clipPath>'
    # ribbon behind pillars (back loop) and in front (front sweep)
    back = (f'<path d="M84 112 C 120 98, 136 98, 172 112" fill="none" stroke="#9A4100" '
            f'stroke-width="16" stroke-linecap="round"/>')
    front = (f'<path d="M34 108 C 60 150, 104 156, 128 140 S 196 124, 222 166" fill="none" '
             f'stroke="{ORANGE}" stroke-width="18" stroke-linecap="round"/>')
    band = ""
    if tricolor:
        band = "".join(f'<rect x="0" y="{226 + i*10}" width="256" height="10" fill="{c}"/>'
                       for i, c in enumerate(TRI))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">{clip}'
            f'<g clip-path="url(#c)"><rect width="256" height="256" fill="{BG}"/>'
            f'{pillar(84)}{pillar(172)}{front}{band}</g></svg>')

for name, tri in (("icon-republic", True), ("icon-pillars", False)):
    s = logo(tri)
    open(f"images/{name}.svg", "w").write(s)
    cairosvg.svg2png(bytestring=s.encode(), write_to=f"images/{name}.png",
                     output_width=256, output_height=256)
print("ok")
