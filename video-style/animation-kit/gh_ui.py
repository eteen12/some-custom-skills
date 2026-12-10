"""GitHub-faithful UI kit for [your name]'s reel animations (v2).

Everything should look like a cropped piece of real GitHub (dark theme, Primer colours):
Projects table, issue timeline comments, PR diffs, checks, merge box, labels, octicons.
Agents are drawn as GitHub users whose avatars are the real logos:
  Opus orchestrator  -> Claude logo   (~/Videos/insta/logos/claude.png)
  Sonnet subagents   -> Claude Code   (~/Videos/insta/logos/claudeCode.png)

Coordinates are 1080x1920 frame pixels. Draw on a `Frame` (2x supersampled, cropped to the top
of the frame so it's fast), then `frame.result()` gives the RGBA 1080x1920 layer.
UI scale: GitHub's 14px text is drawn at ~24px so it reads on a phone.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math

W, H = 1080, 1920
SS = 2
TOP = 820            # frames only allocate the top TOP px (safe area is y 120..780)
SAFE = (40, 120, 1040, 780)

# ---- Primer dark tokens ------------------------------------------------------
CANVAS = (13, 17, 23)        # #0d1117 page
SUBTLE = (22, 27, 34)        # #161b22 headers, table header, comment header
INSET = (1, 4, 9)            # #010409 top nav
BORDER = (48, 54, 61)        # #30363d
BORDER_MUTED = (33, 38, 45)  # #21262d row dividers
FG = (230, 237, 243)         # #e6edf3
MUTED = (139, 148, 158)      # #8b949e
ACCENT = (68, 147, 248)      # #4493f8 links / focus
GREEN = (63, 185, 80)        # #3fb950 open / success fg
GREEN_EM = (35, 134, 54)     # #238636 buttons, Done border
PURPLE = (163, 113, 247)     # #a371f7 merged / in review fg
PURPLE_EM = (137, 87, 229)   # #8957e5
RED = (248, 81, 73)          # #f85149
RED_EM = (218, 54, 51)       # #da3633
AMBER = (210, 153, 34)       # #d29922
ADD_BG = (18, 38, 30)        # diff added line  (rgba(46,160,67,0.15) on canvas)
ADD_NUM = (25, 60, 40)
DEL_BG = (42, 22, 26)        # diff deleted line
DEL_NUM = (68, 30, 34)
HL = (28, 42, 64)            # selected / highlighted row (accent tint)
CLAUDE_ORANGE = (217, 119, 87)

LOGO_CLAUDE = "~/Videos/insta/logos/claude.png"
LOGO_CC = "~/Videos/insta/logos/claudeCode.png"
LOGO_GITHUB = "~/Videos/insta/logos/github.png"

_F = {
    "regular": "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "bold": "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "monobold": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
}
_fc = {}


def font(size, kind="regular"):
    """size in frame px (already scaled inside draw helpers)."""
    k = (size, kind)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(_F[kind], int(size * SS))
    return _fc[k]


# ---- motion (same vocabulary as v1) -------------------------------------------
FADE, POP, STAGGER = 0.18, 0.28, 0.12


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def fade(t, s, e, d=FADE):
    if t < s or t > e:
        return 0.0
    return clamp(min((t - s) / d, (e - t) / d))


def pop(t, start, d=POP):
    """(alpha, dy): fade + 10px rise for an element appearing at `start`."""
    p = ease_out((t - start) / d); return p, (1 - p) * 10


def lerp(a, b, p):
    return a + (b - a) * p


# ---- frame -------------------------------------------------------------------
class Frame:
    """2x canvas covering only the top TOP px. Each helper draws into its own small layer
    cropped to its box and composites it with alpha, so drawing is cheap."""

    def __init__(self):
        self.im = Image.new("RGBA", (W * SS, TOP * SS), (0, 0, 0, 0))

    def put(self, lay, xy, alpha=1.0):
        """Composite a 2x RGBA sprite `lay` with its top-left at frame px `xy`."""
        if alpha <= 0:
            return
        if alpha < 1:
            lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
        self.im.alpha_composite(lay, (int(xy[0] * SS), int(xy[1] * SS)))

    def result(self):
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.paste(self.im.resize((W, TOP), Image.LANCZOS), (0, 0))
        return out


class Sprite:
    """Small 2x drawing surface of size (w, h) frame px. Use .d (ImageDraw) with .s() to scale."""

    def __init__(self, w, h, pad=0):
        self.w, self.h, self.pad = w, h, pad
        self.im = Image.new("RGBA", (int((w + 2 * pad) * SS), int((h + 2 * pad) * SS)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def s(self, v):
        return int(round((v + self.pad) * SS))

    def box(self, x0, y0, x1, y1):
        return (self.s(x0), self.s(y0), self.s(x1), self.s(y1))

    def text(self, xy, txt, size, color=FG, kind="regular", anchor="la"):
        self.d.text((self.s(xy[0]), self.s(xy[1])), txt, font=font(size, kind), fill=color + (255,), anchor=anchor)

    def tlen(self, txt, size, kind="regular"):
        return self.d.textlength(txt, font=font(size, kind)) / SS


def with_shadow(sp, r=12):
    """Return a padded copy of sprite image with a soft drop shadow (call once, cache it)."""
    pad = 24
    w, h = sp.im.size
    out = Image.new("RGBA", (w + pad * 2 * SS, h + pad * 2 * SS), (0, 0, 0, 0))
    m = Image.new("L", out.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((pad * SS, (pad + 6) * SS, pad * SS + w, (pad + 6) * SS + h), r * SS, fill=150)
    sh = Image.merge("RGBA", (Image.new("L", out.size, 0),) * 3 + (m.filter(ImageFilter.GaussianBlur(14 * SS)),))
    sh.alpha_composite(sp.im, (pad * SS, pad * SS))
    return sh, pad + sp.pad


_cache = {}


def cached(key, build):
    """Memoise a static sprite: cached(('table', 3), lambda: ...) -> (image, pad)."""
    if key not in _cache:
        _cache[key] = build()
    return _cache[key]


# ---- avatars & logos ---------------------------------------------------------
_img = {}


def _load(path):
    if path not in _img:
        _img[path] = Image.open(path).convert("RGBA")
    return _img[path]


def avatar(sp, xy, size, who="claude", ring=None):
    """Circular GitHub avatar at top-left xy. who: 'claude' (Opus, Claude logo),
    'cc' (Sonnet subagent, Claude Code mascot), 'github', 'client' (grey person), or a png path."""
    x, y = xy
    S = sp.s
    bg = {"claude": (38, 33, 31), "cc": (38, 33, 31), "github": (240, 246, 252)}.get(who, (48, 54, 61))
    sp.d.ellipse((S(x), S(y), S(x + size), S(y + size)), fill=bg + (255,), outline=(ring or BORDER) + (255,), width=max(2, int(SS * (2 if ring else 1))))
    path = {"claude": LOGO_CLAUDE, "cc": LOGO_CC, "github": LOGO_GITHUB}.get(who, who if str(who).endswith(".png") else None)
    if path:
        k = int(size * SS * (0.62 if who != "github" else 0.8))
        lg = _load(path).copy(); lg.thumbnail((k, k), Image.LANCZOS)
        sp.im.alpha_composite(lg, (S(x + size / 2) - lg.width // 2, S(y + size / 2) - lg.height // 2))
    else:  # generic person
        c = MUTED + (255,)
        sp.d.ellipse((S(x + size * .35), S(y + size * .2), S(x + size * .65), S(y + size * .5)), fill=c)
        sp.d.pieslice((S(x + size * .2), S(y + size * .55), S(x + size * .8), S(y + size * 1.1)), 180, 360, fill=c)


_octo = {}


def octocat(size, color=(240, 246, 252)):
    """White (or `color`) octocat mark as a 2x RGBA image, from the GitHub logo's dark pixels."""
    if (size, color) in _octo:
        return _octo[(size, color)]
    src = _load(LOGO_GITHUB)
    lum = src.convert("L"); a = src.getchannel("A")
    px_l, px_a = lum.load(), a.load()
    m = Image.new("L", src.size, 0); pm = m.load()
    for yy in range(src.height):
        for xx in range(src.width):
            if px_a[xx, yy] > 100 and px_l[xx, yy] < 128:
                pm[xx, yy] = 255
    g = Image.new("RGBA", src.size, color + (0,)); g.putalpha(m)
    g = g.crop(g.getbbox())
    g.thumbnail((int(size * SS), int(size * SS)), Image.LANCZOS)
    _octo[(size, color)] = g
    return g


# ---- octicons (drawn) --------------------------------------------------------
def icon_issue_open(sp, c, r=9, color=GREEN):
    x, y = c; S = sp.s
    sp.d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), outline=color + (255,), width=int(2.2 * SS))
    sp.d.ellipse((S(x - r * .28), S(y - r * .28), S(x + r * .28), S(y + r * .28)), fill=color + (255,))


def icon_issue_closed(sp, c, r=9, color=PURPLE):
    x, y = c; S = sp.s
    sp.d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), outline=color + (255,), width=int(2.2 * SS))
    sp.d.line((S(x - r * .45), S(y), S(x - r * .1), S(y + r * .4), S(x + r * .5), S(y - r * .35)), fill=color + (255,), width=int(2.2 * SS))


def icon_pr(sp, c, r=9, color=GREEN):
    """git-pull-request octicon. color GREEN = open, PURPLE = merged, MUTED = draft."""
    x, y = c; S = sp.s; w = int(2.2 * SS); cr = r * .3
    for (cx, cy) in ((x - r * .55, y - r * .7), (x - r * .55, y + r * .7), (x + r * .55, y + r * .7)):
        sp.d.ellipse((S(cx - cr), S(cy - cr), S(cx + cr), S(cy + cr)), outline=color + (255,), width=w)
    sp.d.line((S(x - r * .55), S(y - r * .4), S(x - r * .55), S(y + r * .4)), fill=color + (255,), width=w)
    sp.d.line((S(x + r * .55), S(y + r * .4), S(x + r * .55), S(y - r * .3), S(x + r * .1), S(y - r * .7)), fill=color + (255,), width=w)


def icon_check(sp, c, r=9, color=GREEN, filled=False):
    x, y = c; S = sp.s
    if filled:
        sp.d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), fill=color + (255,))
        col = (255, 255, 255, 255)
    else:
        col = color + (255,)
    sp.d.line((S(x - r * .5), S(y), S(x - r * .12), S(y + r * .4), S(x + r * .55), S(y - r * .4)), fill=col, width=int(2.4 * SS))


def icon_x(sp, c, r=9, color=RED, filled=False):
    x, y = c; S = sp.s
    if filled:
        sp.d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), fill=color + (255,)); col = (255, 255, 255, 255)
    else:
        col = color + (255,)
    k = r * .42
    sp.d.line((S(x - k), S(y - k), S(x + k), S(y + k)), fill=col, width=int(2.4 * SS))
    sp.d.line((S(x - k), S(y + k), S(x + k), S(y - k)), fill=col, width=int(2.4 * SS))


def icon_dot(sp, c, r=7, color=AMBER):
    x, y = c; S = sp.s
    sp.d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), fill=color + (255,))


def icon_chevron(sp, c, r=6, color=MUTED, down=False):
    x, y = c; S = sp.s; w = int(2 * SS)
    if down:
        sp.d.line((S(x - r), S(y - r * .5), S(x), S(y + r * .5), S(x + r), S(y - r * .5)), fill=color + (255,), width=w)
    else:
        sp.d.line((S(x - r * .5), S(y - r), S(x + r * .5), S(y), S(x - r * .5), S(y + r)), fill=color + (255,), width=w)


# ---- primitives --------------------------------------------------------------
def box(sp, b, fill=CANVAS, outline=BORDER, r=10, width=1.0):
    sp.d.rounded_rectangle(sp.box(*b), int(r * SS), fill=fill + (255,), outline=outline + (255,) if outline else None, width=int(max(1, width) * SS))


def status_pill(sp, xy, label, kind=None, size=18):
    """Projects-table status pill like the screenshot: Done (green), In review (purple),
    In progress (amber), Todo (muted), Blocked (red). Returns width."""
    kind = kind or {"Done": "green", "In review": "purple", "In progress": "amber", "Todo": "muted", "Blocked": "red", "Open": "green", "Merged": "purple"}.get(label, "muted")
    col = {"green": GREEN, "purple": PURPLE, "amber": AMBER, "muted": MUTED, "red": RED}[kind]
    bg = tuple(int(c * 0.18 + CANVAS[i] * 0.82) for i, c in enumerate(col))
    w = sp.tlen(label, size, "bold") + 20
    h = size + 12
    x, y = xy
    sp.d.rounded_rectangle(sp.box(x, y, x + w, y + h), int(h / 2 * SS), fill=bg + (255,), outline=col + (255,), width=int(1.5 * SS))
    sp.text((x + w / 2, y + h / 2), label, size, col, "bold", "mm")
    return w


def state_badge(sp, xy, label="Open", kind="open", size=20):
    """Big filled issue/PR state badge (green 'Open', purple 'Merged', red 'Closed') with icon."""
    col = {"open": GREEN_EM, "merged": PURPLE_EM, "closed": RED_EM, "draft": (110, 118, 129)}[kind]
    w = sp.tlen(label, size, "bold") + 56
    h = size + 18
    x, y = xy
    sp.d.rounded_rectangle(sp.box(x, y, x + w, y + h), int(h / 2 * SS), fill=col + (255,))
    ic = (x + 22, y + h / 2)
    if kind == "merged":
        icon_pr(sp, ic, 9, (255, 255, 255))
    else:
        icon_issue_open(sp, ic, 9, (255, 255, 255))
    sp.text((x + 38, y + h / 2), label, size, (255, 255, 255), "bold", "lm")
    return w


def label_chip(sp, xy, label, color, size=16):
    """GitHub issue label (coloured pill, dark-theme style: tinted bg, bright text)."""
    bg = tuple(int(c * 0.22 + CANVAS[i] * 0.78) for i, c in enumerate(color))
    w = sp.tlen(label, size, "bold") + 18; h = size + 10
    x, y = xy
    sp.d.rounded_rectangle(sp.box(x, y, x + w, y + h), int(h / 2 * SS), fill=bg + (255,), outline=tuple(int(c * .6) for c in color) + (255,), width=SS)
    sp.text((x + w / 2, y + h / 2), label, size, color, "bold", "mm")
    return w


def button(sp, b, label, kind="primary", size=20):
    col = {"primary": GREEN_EM, "default": (33, 38, 45), "danger": (33, 38, 45)}[kind]
    out = {"primary": (46, 160, 67), "default": BORDER, "danger": BORDER}[kind]
    sp.d.rounded_rectangle(sp.box(*b), int(8 * SS), fill=col + (255,), outline=out + (255,), width=SS)
    sp.text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), label, size, (255, 255, 255) if kind == "primary" else FG, "bold", "mm")


# ---- composite components ------------------------------------------------------
def project_table(rows, width=1000, title="Example Project", cols=("Title", "Assignee", "Status"),
                  col_x=(0, 0.62, 0.78), row_h=54, highlight=None, show_nav=True, size=21):
    """Sprite of a GitHub Projects table (like the real board).
    rows: list of dicts {title, num, kind:'issue'|'pr'|'merged'|'closed', status, who:'claude'|'cc'|None,
                         indent:0|1, expanded:bool}. highlight: set of row indexes tinted blue.
    Returns Sprite. Height = nav(56) + header(44) + rows*row_h."""
    nav = 58 if show_nav else 0
    h = nav + 44 + len(rows) * row_h + 2
    sp = Sprite(width, h)
    box(sp, (0, 0, width, h), CANVAS, BORDER, 10)
    if show_nav:
        sp.d.rounded_rectangle(sp.box(0, 0, width, nav), int(10 * SS), fill=INSET + (255,))
        sp.d.rectangle(sp.box(0, nav - 12, width, nav), fill=INSET + (255,))
        g = octocat(30)
        sp.im.alpha_composite(g, (sp.s(18), sp.s(nav / 2) - g.height // 2))
        sp.text((62, nav / 2), "your-org  /  Projects  /", size - 2, MUTED, "regular", "lm")
        tx = 62 + sp.tlen("your-org  /  Projects  /", size - 2) + 8
        sp.text((tx, nav / 2), title, size - 2, FG, "bold", "lm")
        sp.d.line(sp.box(0, nav, width, nav), fill=BORDER + (255,), width=SS)
    # header
    hy = nav
    sp.d.rectangle(sp.box(1, hy + 1, width - 1, hy + 44), fill=SUBTLE + (255,))
    for c, fx in zip(cols, col_x):
        sp.text((18 + fx * width + (46 if fx == 0 else 0), hy + 22), c, size - 4, MUTED, "bold", "lm")
    sp.d.line(sp.box(0, hy + 44, width, hy + 44), fill=BORDER + (255,), width=SS)
    for i, r in enumerate(rows):
        y = hy + 44 + i * row_h
        if highlight and i in highlight:
            sp.d.rectangle(sp.box(1, y + 1, width - 1, y + row_h - 1), fill=HL + (255,))
            sp.d.rectangle(sp.box(1, y + 1, 5, y + row_h - 1), fill=ACCENT + (255,))
        if i:
            sp.d.line(sp.box(0, y, width, y), fill=BORDER_MUTED + (255,), width=SS)
        cy = y + row_h / 2
        sp.text((30, cy), str(i + 1), size - 5, MUTED, "regular", "mm")
        ind = 26 * r.get("indent", 0)
        icon_chevron(sp, (62 + ind, cy), 5, MUTED, r.get("expanded", False))
        ix = 88 + ind
        k = r.get("kind", "issue")
        if k == "issue":
            icon_issue_open(sp, (ix, cy), 9)
        elif k == "closed":
            icon_issue_closed(sp, (ix, cy), 9)
        elif k == "merged":
            icon_pr(sp, (ix, cy), 9, PURPLE)
        else:
            icon_pr(sp, (ix, cy), 9, GREEN)
        t = r["title"]
        maxw = col_x[1] * width - (ix + 18) - 70
        while sp.tlen(t, size) > maxw and len(t) > 4:
            t = t[:-2].rstrip() + "…" if not t.endswith("…") else t[:-2] + "…"
        sp.text((ix + 18, cy), t, size, FG, "regular", "lm")
        if r.get("num"):
            sp.text((ix + 26 + sp.tlen(t, size), cy), f"#{r['num']}", size - 2, MUTED, "regular", "lm")
        if r.get("who"):
            avatar(sp, (col_x[1] * width + 18, cy - 15), 30, r["who"])
            sp.text((col_x[1] * width + 56, cy), {"claude": "opus", "cc": "sonnet"}.get(r["who"], "client"), size - 4, MUTED, "regular", "lm")
        if r.get("status"):
            status_pill(sp, (col_x[2] * width + 18, cy - 15), r["status"], size=size - 5)
    return sp


def comment(author, who, body, width=820, action="commented", when="now", bot=True, size=21, header_tint=None, badge=None):
    """Sprite of a GitHub timeline comment: avatar on the left, bordered box with a grey header
    ('**author** commented now', 'bot' label) and markdown body lines.
    body: list of str or (str, style) where style in {'h','b','code','check','li','muted'}.
    header_tint: optional colour for the header bg (e.g. HL for the comment being read)."""
    av = 44
    lh = size + 14
    body_h = 20 + len(body) * lh + 6
    h = 48 + body_h
    sp = Sprite(width, h)
    avatar(sp, (0, 2), av, who)
    bx = av + 16
    box(sp, (bx, 0, width, h), CANVAS, BORDER, 8)
    sp.d.rounded_rectangle(sp.box(bx, 0, width, 48), int(8 * SS), fill=(header_tint or SUBTLE) + (255,))
    sp.d.rectangle(sp.box(bx + 1, 30, width - 1, 48), fill=(header_tint or SUBTLE) + (255,))
    sp.d.line(sp.box(bx, 48, width, 48), fill=BORDER + (255,), width=SS)
    # caret
    sp.d.polygon([(sp.s(bx - 8), sp.s(24)), (sp.s(bx + 1), sp.s(16)), (sp.s(bx + 1), sp.s(32))], fill=(header_tint or SUBTLE) + (255,), outline=BORDER + (255,))
    x = bx + 16
    sp.text((x, 24), author, size - 1, FG, "bold", "lm"); x += sp.tlen(author, size - 1, "bold") + 8
    if bot:
        w = sp.tlen("bot", size - 6, "bold") + 14
        sp.d.rounded_rectangle(sp.box(x, 12, x + w, 36), int(12 * SS), outline=BORDER + (255,), width=SS)
        sp.text((x + w / 2, 24), "bot", size - 6, MUTED, "bold", "mm"); x += w + 8
    sp.text((x, 24), f"{action} {when}", size - 3, MUTED, "regular", "lm")
    if badge:
        label_chip(sp, (width - 16 - sp.tlen(badge[0], 15, "bold") - 18, 11), badge[0], badge[1], 15)
    y = 48 + 18
    for line in body:
        s, st = (line, None) if isinstance(line, str) else line
        tx = bx + 18
        if st == "h":
            sp.text((tx, y + lh / 2 - 2), s, size + 1, FG, "bold", "lm")
        elif st == "check":
            sp.d.rounded_rectangle(sp.box(tx, y + 6, tx + 20, y + 26), int(4 * SS), fill=ACCENT + (255,))
            icon_check(sp, (tx + 10, y + 16), 9, (255, 255, 255))
            sp.text((tx + 32, y + lh / 2 - 2), s, size, FG, "regular", "lm")
        elif st == "li":
            sp.d.ellipse(sp.box(tx + 4, y + 13, tx + 11, y + 20), fill=FG + (255,))
            sp.text((tx + 22, y + lh / 2 - 2), s, size, FG, "regular", "lm")
        elif st == "code":
            w = sp.tlen(s, size - 3, "mono") + 16
            sp.d.rounded_rectangle(sp.box(tx, y + 2, tx + w, y + lh - 4), int(6 * SS), fill=(110, 118, 129, 70))
            sp.text((tx + 8, y + lh / 2 - 1), s, size - 3, FG, "mono", "lm")
        elif st == "muted":
            sp.text((tx, y + lh / 2 - 2), s, size - 2, MUTED, "regular", "lm")
        else:
            sp.text((tx, y + lh / 2 - 2), s, size, FG, "bold" if st == "b" else "regular", "lm")
        y += lh
    return sp


def diff_view(path, lines, width=1000, size=19, scan=None, adds="+12", dels="-3"):
    """Sprite of a PR 'Files changed' diff: file header bar (chevron, path, +/- counts) and lines.
    lines: list of (old_no, new_no, kind, text) with kind in {' ', '+', '-', '@'}.
    scan: optional set of line indexes drawn with an accent outline (reviewer looking at them)."""
    lh = size + 13
    h = 46 + len(lines) * lh
    sp = Sprite(width, h)
    box(sp, (0, 0, width, h), CANVAS, BORDER, 8)
    sp.d.rounded_rectangle(sp.box(0, 0, width, 46), int(8 * SS), fill=SUBTLE + (255,))
    sp.d.rectangle(sp.box(1, 30, width - 1, 46), fill=SUBTLE + (255,))
    sp.d.line(sp.box(0, 46, width, 46), fill=BORDER + (255,), width=SS)
    icon_chevron(sp, (22, 23), 6, MUTED, True)
    sp.text((42, 23), path, size, FG, "mono", "lm")
    tx = 42 + sp.tlen(path, size, "mono") + 14
    sp.text((tx, 23), adds, size - 2, GREEN, "bold", "lm"); tx += sp.tlen(adds, size - 2, "bold") + 8
    sp.text((tx, 23), dels, size - 2, RED, "bold", "lm")
    num_w = 46
    for i, (o, n, k, s) in enumerate(lines):
        y = 46 + i * lh
        bg, nb, fg, sign = None, None, FG, " "
        if k == "+":
            bg, nb, sign = ADD_BG, ADD_NUM, "+"
        elif k == "-":
            bg, nb, sign = DEL_BG, DEL_NUM, "-"
        elif k == "@":
            bg, nb, fg = (21, 34, 56), (21, 34, 56), MUTED
        if bg:
            sp.d.rectangle(sp.box(1, y, width - 1, y + lh), fill=bg + (255,))
            sp.d.rectangle(sp.box(1, y, num_w * 2, y + lh), fill=nb + (255,))
        if k != "@":
            if o:
                sp.text((num_w - 8, y + lh / 2), str(o), size - 3, MUTED, "mono", "rm")
            if n:
                sp.text((num_w * 2 - 8, y + lh / 2), str(n), size - 3, MUTED, "mono", "rm")
        sp.text((num_w * 2 + 10, y + lh / 2), sign, size, fg if k == " " else (GREEN if k == "+" else RED), "mono", "lm")
        sp.text((num_w * 2 + 30, y + lh / 2), s, size, fg, "mono", "lm")
        if scan and i in scan:
            sp.d.rectangle(sp.box(2, y + 1, width - 2, y + lh - 1), outline=ACCENT + (255,), width=int(2 * SS))
    return sp


def checks_box(checks, width=1000, size=20, title=None):
    """Sprite of the PR merge/checks box. checks: list of (name, state) state in
    {'pass','fail','running'}. Title auto: 'All checks have passed' / 'Some checks were not successful'."""
    lh = size + 26
    h = 64 + len(checks) * lh
    sp = Sprite(width, h)
    box(sp, (0, 0, width, h), CANVAS, BORDER, 8)
    allp = all(s == "pass" for _, s in checks)
    anyf = any(s == "fail" for _, s in checks)
    t = title or ("All checks have passed" if allp else "Some checks were not successful" if anyf else "Some checks haven't completed yet")
    col = GREEN if allp else RED if anyf else AMBER
    if allp:
        icon_check(sp, (34, 32), 14, GREEN, True)
    elif anyf:
        icon_x(sp, (34, 32), 14, RED, True)
    else:
        icon_dot(sp, (34, 32), 10, AMBER)
    sp.text((62, 32), t, size + 1, FG, "bold", "lm")
    sp.d.line(sp.box(0, 64, width, 64), fill=BORDER + (255,), width=SS)
    for i, (name, st) in enumerate(checks):
        y = 64 + i * lh + lh / 2
        if st == "pass":
            icon_check(sp, (34, y), 10, GREEN)
        elif st == "fail":
            icon_x(sp, (34, y), 10, RED)
        else:
            icon_dot(sp, (34, y), 7, AMBER)
        sp.text((62, y), name, size, FG, "regular", "lm")
        sp.text((width - 20, y), {"pass": "Successful", "fail": "Failing", "running": "In progress"}[st], size - 3, MUTED, "regular", "rm")
    return sp


def issue_header(title, num, state="open", width=1000, size=30, labels=()):
    """Sprite of an issue/PR page title: 'Title #num' and state badge + labels below."""
    h = 128
    sp = Sprite(width, h)
    box(sp, (0, 0, width, h), CANVAS, BORDER, 10)
    sp.text((22, 36), title, size, FG, "regular", "lm")
    sp.text((22 + sp.tlen(title, size) + 12, 36), f"#{num}", size, MUTED, "regular", "lm")
    w = state_badge(sp, (22, 70), {"open": "Open", "merged": "Merged", "closed": "Closed"}[state], state)
    x = 22 + w + 14
    for name, col in labels:
        x += label_chip(sp, (x, 76), name, col) + 8
    return sp


def place(fr, sprite, xy, alpha=1.0, shadow=True, key=None):
    """Composite a Sprite (or cached (img,pad) tuple) at frame px xy (top-left of the UI, not the shadow).
    Pass key= to cache the shadowed version of a static sprite across frames."""
    if isinstance(sprite, tuple):
        img, pad = sprite
    elif shadow:
        img, pad = cached(key, lambda: with_shadow(sprite)) if key else with_shadow(sprite)
    else:
        img, pad = sprite.im, sprite.pad
    fr.put(img, (xy[0] - pad, xy[1] - pad), alpha)


def preview(fn, out_prefix, dur, cues=None, bg="~/Videos/insta/animations/preview_bg.jpg",
            stills=(0.2, 0.45, 0.7, 0.92), fps=30, video=True):
    """Write out_prefix_0..3.jpg stills and out_prefix.mp4 of fn(t, dur, cues) over the test background."""
    import subprocess
    base = Image.open(bg).convert("RGBA")
    for i, f in enumerate(stills):
        fr = base.copy(); fr.alpha_composite(fn(f * dur, dur, cues or {}))
        fr.convert("RGB").save(f"{out_prefix}_{i}.jpg", quality=88)
    if not video:
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-vf", "scale=540:960", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", f"{out_prefix}.mp4"], stdin=subprocess.PIPE)
    for k in range(int(dur * fps)):
        fr = base.copy(); fr.alpha_composite(fn(k / fps, dur, cues or {}))
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
