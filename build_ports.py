"""Ports the Spanish Night / Day palettes to Obsidian (theme.css) and Hermes Agent (skins)."""
import colorsys, json, os
import build  # DARK / LIGHT palettes

D, L = build.DARK, build.LIGHT

def hsl(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return round(h * 360), f"{round(s * 100)}%", f"{round(l * 100)}%"

def rgb(hexc):
    return ", ".join(str(int(hexc[i:i + 2], 16)) for i in (1, 3, 5))

# ---------------------------------------------------------------- Obsidian
def obsidian_vars(p, dark):
    acc = p["kw"]                     # readable accent text
    h, s, l = hsl(acc)
    ansi = p["ansi"]
    v = {
        "accent-h": h, "accent-s": s, "accent-l": l,
        "color-accent": acc, "color-accent-1": p["blue"], "color-accent-2": p["blue_dk"],
        "color-red": p["red"], "color-orange": p["orange"], "color-yellow": p["yellow"],
        "color-green": p["green"], "color-cyan": ansi[6], "color-blue": p["kw"],
        "color-purple": ansi[5], "color-pink": ansi[13],
        "color-red-rgb": rgb(p["red"]), "color-orange-rgb": rgb(p["orange"]),
        "color-yellow-rgb": rgb(p["yellow"]), "color-green-rgb": rgb(p["green"]),
        "color-cyan-rgb": rgb(ansi[6]), "color-blue-rgb": rgb(p["kw"]),
        "color-purple-rgb": rgb(ansi[5]), "color-pink-rgb": rgb(ansi[13]),
        # surfaces
        "background-primary": p["bg"],
        "background-primary-alt": p["line_hl"],
        "background-secondary": p["bg_dark"],
        "background-secondary-alt": p["bg_raised"] if dark else "#E9EDF2",
        "background-modifier-border": p["line"],
        "background-modifier-border-hover": p["indent_active"],
        "background-modifier-border-focus": p["blue"],
        "background-modifier-hover": p["bg_raised"] if dark else "#E9EDF2",
        "background-modifier-active-hover": p["blue"] + "33",
        "background-modifier-form-field": p["bg_raised"] if dark else "#FFFFFF",
        "background-modifier-error": p["red"],
        "background-modifier-success": p["green"],
        "divider-color": p["line"],
        "titlebar-background": p["bg_dark"],
        "titlebar-background-focused": p["bg_dark"],
        "ribbon-background": p["bg_dark"],
        "tab-container-background": p["bg_dark"],
        # text
        "text-normal": p["fg"], "text-muted": p["grey_lt"], "text-faint": p["grey"],
        "text-accent": acc, "text-accent-hover": p["const"],
        "text-on-accent": "#FFFFFF", "text-on-accent-inverted": "#FFFFFF",
        "text-selection": p["blue"] + ("66" if dark else "40"),
        "text-highlight-bg": p["orange"] + ("55" if dark else "33"),
        "text-highlight-bg-active": p["orange"] + "88",
        "text-error": p["red"], "text-warning": p["yellow"], "text-success": p["green"],
        "caret-color": p["orange"],
        # interactive
        "interactive-normal": p["bg_raised"] if dark else "#FFFFFF",
        "interactive-hover": p["line"] if dark else "#E9EDF2",
        "interactive-accent": p["blue"],
        "interactive-accent-hover": p["btn_hover"],
        "interactive-accent-hsl": f"{hsl(p['blue'])[0]}, {hsl(p['blue'])[1]}, {hsl(p['blue'])[2]}",
        "nav-item-color-active": p["strong"],
        "nav-item-background-active": p["blue_dk"],
        "nav-item-color-hover": p["strong"],
        "nav-item-background-hover": p["bg_raised"] if dark else "#E9EDF2",
        "checkbox-color": p["orange"], "checkbox-color-hover": p["const"],
        "checkbox-border-color": p["grey"], "checkbox-marker-color": "#FFFFFF",
        "toggle-thumb-color": "#FFFFFF",
        "scrollbar-thumb-bg": p["scroll"], "scrollbar-active-thumb-bg": p["blue"] + "AA",
        # status bar: Spanish blue like VS Code
        "status-bar-background": p["blue"], "status-bar-text-color": "#FFFFFF",
        "status-bar-border-color": p["blue"],
        # markdown
        "h1-color": p["strong"], "h2-color": p["kw"], "h3-color": p["const"],
        "h4-color": p["type"], "h5-color": p["fg"], "h6-color": p["grey_lt"],
        "inline-title-color": p["strong"],
        "bold-color": p["strong"], "italic-color": p["fg"],
        "link-color": p["kw"], "link-color-hover": p["const"],
        "link-external-color": p["kw"], "link-external-color-hover": p["const"],
        "link-unresolved-color": p["grey_lt"], "link-unresolved-decoration-color": p["grey"],
        "tag-color": p["const"], "tag-color-hover": p["const"],
        "tag-background": p["orange"] + "1F", "tag-background-hover": p["orange"] + "33",
        "tag-border-color": p["orange"] + "40",
        "blockquote-border-color": p["blue"], "blockquote-color": p["grey_lt"],
        "hr-color": p["line"],
        "list-marker-color": p["orange"], "list-marker-color-hover": p["const"],
        "table-header-background": p["bg_dark"], "table-border-color": p["line"],
        # code
        "code-background": p["peek_bg"] if dark else "#F3F5F8",
        "code-normal": p["fg"], "code-comment": p["grey"], "code-keyword": p["kw"],
        "code-string": p["str"], "code-value": p["const"], "code-function": p["strong"],
        "code-property": p["prop"], "code-operator": p["grey_lt"], "code-punctuation": p["grey_lt"],
        "code-tag": p["kw"], "code-important": p["orange"],
        # graph view
        "graph-line": p["line"] if dark else "#C9D0D8", "graph-node": p["grey_lt"],
        "graph-node-unresolved": p["grey"], "graph-node-focused": p["orange"],
        "graph-node-tag": p["kw"], "graph-node-attachment": p["type"],
        "graph-text": p["fg"],
    }
    return "\n".join(f"  --{k}: {val};" for k, val in v.items())

EXTRA_CSS = """
/* Spanish orange marks the active tab, like VS Code */
.workspace-tab-header.is-active .workspace-tab-header-inner {
  box-shadow: inset 0 2px 0 var(--color-orange);
}
.mod-root .workspace-tab-header.is-active { color: var(--text-normal); }
.status-bar, .status-bar-item { color: var(--status-bar-text-color); }
.status-bar-item .status-bar-item-icon svg { color: var(--status-bar-text-color); }
.markdown-rendered strong, .cm-strong { font-weight: 700; }
.cm-s-obsidian span.cm-formatting-header,
.markdown-rendered h1, .HyperMD-header-1 { letter-spacing: -0.01em; }
"""

def obsidian():
    out = "ports/obsidian/Spanish Night"
    os.makedirs(out, exist_ok=True)
    css = ("/* Spanish Night & Day — black / Spanish blue / white, Spanish orange accents.\n"
           "   Dark mode = Spanish Night, light mode = Spanish Day. MIT License. */\n\n"
           f".theme-dark {{\n{obsidian_vars(D, True)}\n}}\n\n"
           f".theme-light {{\n{obsidian_vars(L, False)}\n}}\n" + EXTRA_CSS)
    open(f"{out}/theme.css", "w").write(css)
    json.dump({"name": "Spanish Night", "version": "1.0.0", "minAppVersion": "1.0.0",
               "author": "Chanyeong", "authorUrl": ""}, open(f"{out}/manifest.json", "w"), indent=2)
    print("obsidian ok", len(css), "bytes")

# ---------------------------------------------------------------- Hermes
def skin_colors(p, dark):
    a = p["ansi"]
    return {
        "background": p["bg"],
        "ui_text": p["fg"], "banner_text": p["fg"],
        "ui_primary": p["strong"], "banner_title": p["strong"],
        "ui_accent": p["kw"], "banner_accent": p["const"],
        "banner_dim": p["grey_lt"],
        "ui_border": p["line"], "banner_border": p["blue"],
        "ui_ok": p["green"], "ui_warn": p["yellow"], "ui_error": p["red"],
        "ui_label": p["type"],
        "ui_tool": p["orange"] if dark else p["const"], "ui_thinking": p["grey"],
        "diff_added": p["green"], "diff_removed": p["red"],
        "diff_added_word": a[10], "diff_removed_word": a[9],
        "syntax_string": p["str"], "syntax_number": p["const"],
        "syntax_keyword": p["kw"], "syntax_comment": p["grey"],
        "prompt": p["orange"] if dark else p["const"], "shell_dollar": p["orange"] if dark else p["const"],
        "input_rule": p["line"], "response_border": p["blue"],
        "selection_bg": p["blue_dk"],
        "session_label": p["type"], "session_border": p["line"],
        "status_bar_bg": p["blue"], "status_bar_text": "#FFFFFF", "status_bar_strong": "#FFFFFF",
        "status_bar_dim": "#CFE6F8",
        "status_bar_good": "#7FD8A6", "status_bar_warn": "#FFD873",
        "status_bar_bad": "#FFB37A", "status_bar_critical": "#FF8A8D",
        "voice_status_bg": p["bg_raised"] if dark else "#E9EDF2",
        "completion_menu_bg": p["bg_raised"] if dark else "#F3F5F8",
        "completion_menu_current_bg": p["blue_dk"],
        "completion_menu_meta_bg": p["bg_raised"] if dark else "#F3F5F8",
        "completion_menu_meta_current_bg": p["blue_dk"],
    }

def yaml_block(d, indent=2):
    return "\n".join(f'{" " * indent}{k}: "{v}"' for k, v in d.items())

def skin_css(p):
    return (f"  textarea, input, [contenteditable] {{ caret-color: {p['orange']}; }}\n"
            f"  ::selection {{ background: {p['blue']}66; }}\n"
            f"  :root {{ --dt-composer-ring: {p['orange']} !important; }}")

def hermes():
    out = "ports/hermes"
    os.makedirs(out, exist_ok=True)
    for name, desc, p, other, dark in (
        ("spanish-night", "Black, Spanish blue and white with Spanish orange accents (dark)", D, L, True),
        ("spanish-day", "White, Spanish blue and black with Spanish orange accents (light)", L, D, False)):
        overlay_key = "light_colors" if dark else "dark_colors"
        text = (f"# Spanish {'Night' if dark else 'Day'} skin for Hermes Agent (CLI, TUI and Desktop).\n"
                f"# Install: copy to ~/.hermes/skins/{name}.yaml, then /skin {name}\n"
                f"name: {name}\ndescription: {desc}\n\ncolors:\n{yaml_block(skin_colors(p, dark))}\n\n"
                f"# Used by the CLI/TUI when the terminal has the opposite polarity.\n"
                f"{overlay_key}:\n{yaml_block(skin_colors(other, not dark))}\n\n"
                f"customCSS: |\n{skin_css(p)}\n")
        open(f"{out}/{name}.yaml", "w").write(text)
    print("hermes ok")

obsidian()
hermes()
