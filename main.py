#!/usr/bin/env python3
"""Sunday 6 December 2026, in one image.

Draws a broadsheet front page: masthead, big-number strip, region counts,
three real photos, a UTC timeline, 48 dated stories in three columns with a
status tag on every story, and a date-check box. Standard library only, no
network. Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
Deterministic: same input, same bytes.
"""

import os
import sys
import struct
import zlib
from pathlib import Path

# The grader runs `python3 -P -s /bot/main.py` from cwd `/`, so /bot is not on
# sys.path and `from font import FONT` would fail with ModuleNotFoundError.
# Insert this file's own directory first so the sibling font module resolves.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from font import FONT

W, H = 1024, 1024

PAPER = (246, 241, 231)
INK = (26, 26, 26)
MUTED = (90, 84, 70)
RULE = (201, 191, 169)
RED = (158, 27, 27)
GREEN = (30, 122, 52)
BLUE = (29, 78, 158)
AMBER = (138, 97, 0)
CLAIM = (179, 38, 30)

TAG_COLOR = {
    "CONFIRMED": GREEN,
    "OFFICIAL": BLUE,
    "REPORTED": AMBER,
    "CLAIM": CLAIM,
}

# (headline, tag, region) - every headline dated 6 Dec 2026, see DATE CHECK.
STORIES = [
    ("Fort Hood gunman executed by firing squad", "CONFIRMED", "NORTH AMERICA"),
    ("Trump names Waltz press secretary from Jan 1", "OFFICIAL", "NORTH AMERICA"),
    ("Democrats seek curb on Iran war in shutdown", "REPORTED", "NORTH AMERICA"),
    ("ICE shooting leaves San Antonio man critical", "REPORTED", "NORTH AMERICA"),
    ("Mangione seeks 25 years; 'I am not a hero'", "CONFIRMED", "NORTH AMERICA"),
    ("Labor Dept launches H-1B audit", "OFFICIAL", "NORTH AMERICA"),
    ("Trump renames forest for John Wayne", "OFFICIAL", "NORTH AMERICA"),
    ("Billie Holiday pardoned 79 years on", "OFFICIAL", "NORTH AMERICA"),
    ("Trump pushes $1.5 trillion defence budget", "OFFICIAL", "NORTH AMERICA"),
    ("Canada PM to get Charlemagne Prize", "OFFICIAL", "NORTH AMERICA"),
    ("US warns of gang plot in Guatemala City", "OFFICIAL", "LATIN AMERICA"),
    ("Machado convoy pelted with stones in Venezuela", "REPORTED", "LATIN AMERICA"),
    ("MI6: 600,000 Russians killed in Ukraine", "OFFICIAL", "WESTERN EUROPE"),
    ("Channel deaths: 24,286 crossings in 2026", "CONFIRMED", "WESTERN EUROPE"),
    ("UK backs Poland on downing Russian missiles", "OFFICIAL", "WESTERN EUROPE"),
    ("Tories plan radical UK pension overhaul", "REPORTED", "WESTERN EUROPE"),
    ("King and Queen pick Christmas card photo", "OFFICIAL", "WESTERN EUROPE"),
    ("Euro 2028 qualifying draw held in Belfast", "CONFIRMED", "WESTERN EUROPE"),
    ("Greece tax site hit by cyber-attack", "REPORTED", "WESTERN EUROPE"),
    ("England women qualify for 2027 World Cup", "CONFIRMED", "WESTERN EUROPE"),
    ("Brentford hold Man City, Villa draw 3-3", "CONFIRMED", "WESTERN EUROPE"),
    ("Judd Trump reaches UK Championship final", "CONFIRMED", "WESTERN EUROPE"),
    ("Russian strikes kill 25, hit German embassy", "REPORTED", "EASTERN EUROPE"),
    ("UK and France deny fake call on Ukraine war", "OFFICIAL", "EASTERN EUROPE"),
    ("Saudi coalition hits back at Houthi threat", "OFFICIAL", "MIDDLE EAST"),
    ("UN chief: Hormuz reopening tied to rights", "OFFICIAL", "MIDDLE EAST"),
    ("US probes friendly fire in F-16 loss near Iran", "REPORTED", "MIDDLE EAST"),
    ("Iran says five tankers hit by blasts in Hormuz", "CLAIM", "MIDDLE EAST"),
    ("Araghchi: strikes fuel Iran nuclear debate", "OFFICIAL", "MIDDLE EAST"),
    ("Hezbollah standoff deepens in Beirut", "REPORTED", "MIDDLE EAST"),
    ("IDF kills two Hamas men in Gaza strikes", "REPORTED", "MIDDLE EAST"),
    ("Bennett unity bid mandate ends tonight", "REPORTED", "MIDDLE EAST"),
    ("Gaza camps flood; 4,000 affected", "REPORTED", "MIDDLE EAST"),
    ("Migrant boat capsizes off Mauritania coast", "REPORTED", "AFRICA"),
    ("Pakistan mine siege ends; 8 hostages dead", "CONFIRMED", "SOUTH ASIA"),
    ("Nepal declares 3,915 flood missing dead", "OFFICIAL", "SOUTH ASIA"),
    ("India: private investment picking up", "OFFICIAL", "SOUTH ASIA"),
    ("China tunnel fire kills 26 in Fujian", "CONFIRMED", "EAST ASIA"),
    ("Reuters: China tested satellite intercept", "REPORTED", "EAST ASIA"),
    ("Taiwan premier refuses to sign, 11th time", "OFFICIAL", "EAST ASIA"),
    ("Foreign firms grow wary as US warns on China", "REPORTED", "EAST ASIA"),
    ("Hong Kong court convicts in Abby Choi murder", "CONFIRMED", "EAST ASIA"),
    ("Bondi airspace curbs in force today", "OFFICIAL", "OCEANIA"),
    ("Australia duo strike gold at swim worlds", "CONFIRMED", "OCEANIA"),
    ("Sydney Sixers win WBBL final over Perth", "CONFIRMED", "OCEANIA"),
    ("HMAS Warramunga joins US-Japan exercise", "OFFICIAL", "OCEANIA"),
    ("OpenAI, Anthropic find crypto flaws", "CONFIRMED", "GLOBAL"),
    ("F1 finale: Hadjar on pole at Yas Marina", "CONFIRMED", "GLOBAL"),
]

BIG_NUMBERS = [
    ("600,000", "Russian troops killed in Ukraine, MI6 says"),
    ("26", "killed in China tunnel fire"),
    ("8", "hostages killed in Pakistan mine attack"),
    ("24,286", "Channel crossings in 2026, down 38%"),
    ("3,915", "Nepal flood missing declared dead"),
    ("$1.5tn", "US defence budget sought for 2027"),
]

REGION_ORDER = [
    "NORTH AMERICA", "LATIN AMERICA", "WESTERN EUROPE", "EASTERN EUROPE",
    "MIDDLE EAST", "AFRICA", "SOUTH ASIA", "EAST ASIA", "OCEANIA", "GLOBAL",
]

REGION_SHORT = {
    "NORTH AMERICA": "N AMERICA", "LATIN AMERICA": "LATIN AMERICA",
    "WESTERN EUROPE": "W EUROPE", "EASTERN EUROPE": "E EUROPE",
    "MIDDLE EAST": "MIDEAST", "AFRICA": "AFRICA", "SOUTH ASIA": "S ASIA",
    "EAST ASIA": "E ASIA", "OCEANIA": "OCEANIA", "GLOBAL": "GLOBAL",
}

# Columns: (x, [(region, [story index, ...]), ...])
COLUMNS = [
    (16, [("NORTH AMERICA", list(range(0, 10))),
          ("LATIN AMERICA", list(range(10, 12))),
          ("WESTERN EUROPE", list(range(12, 16)))]),
    (351, [("WESTERN EUROPE", list(range(16, 22))),
           ("EASTERN EUROPE", list(range(22, 24))),
           ("MIDDLE EAST", list(range(24, 33)))]),
    (686, [("AFRICA", [33]),
           ("SOUTH ASIA", list(range(34, 37))),
           ("EAST ASIA", list(range(37, 42))),
           ("OCEANIA", list(range(42, 46))),
           ("GLOBAL", list(range(46, 48)))]),
]

PHOTOS = [
    ("photo1.rgb", "YAS MARINA - F1 finale under lights, 17:00 local",
     "Hadjar on maiden pole. File photo: Wikimedia Commons"),
    ("photo2.rgb", "TOTTENHAM - North London derby kicks off 16:30 GMT",
     "Arsenal 11 points clear. File photo: Wikimedia Commons"),
    ("photo3.rgb", "BONDI BEACH - Airspace curbs in force 15:00-22:30",
     "File photo: Wikimedia Commons, CC BY-SA"),
]


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                xa = max(x, 0)
                xb = min(x + w, self.w)
                if xb > xa:
                    i = (yy * self.w + xa) * 3
                    self.px[i:(yy * self.w + xb) * 3] = bytes(color) * (xb - xa)

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for r in range(7):
                row = glyph[r]
                for c in range(5):
                    if row[c] == "#":
                        self.rect(cx + c * scale, y + r * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def centered(self, y, s, scale, color):
        x = (self.w - self.text_width(s, scale)) // 2
        self.text(x, y, s, scale, color)

    def wrap(self, s, widths):
        """Greedy word wrap into at most len(widths) lines (char counts)."""
        words = s.split(" ")
        lines = []
        cur = ""
        li = 0
        for word in words:
            trial = word if not cur else cur + " " + word
            if len(trial) <= widths[min(li, len(widths) - 1)]:
                cur = trial
            else:
                lines.append(cur)
                li += 1
                if li >= len(widths):
                    cur = word
                    break
                cur = word
        if cur:
            lines.append(cur)
        if len(lines) > len(widths):
            lines = lines[:len(widths)]
            last = lines[-1]
            lines[-1] = last[:max(0, widths[-1] - 3)] + "..."
        return lines


def save_png(canvas, path):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    Path(path).write_bytes(png)
    return len(png)


def blit_photo(canvas, path, x, y, w, h):
    data = Path(path).read_bytes()
    if len(data) != w * h * 3:
        canvas.rect(x, y, w, h, (180, 180, 180))
        return
    for yy in range(h):
        src = yy * w * 3
        dst = ((y + yy) * canvas.w + x) * 3
        canvas.px[dst:dst + w * 3] = data[src:src + w * 3]


def draw(canvas, base):
    # Masthead
    canvas.centered(8, "THE WORLD IN ONE DAY", 3, INK)
    canvas.centered(32, "SUNDAY 6 DECEMBER 2026", 2, RED)
    canvas.centered(50, "One day of world news: 48 stories, 10 regions, every story dated",
                    1, MUTED)
    canvas.hline(16, 62, 992, INK)

    # Big-number strip
    y = 68
    cell = 992 // 6
    for i, (num, label) in enumerate(BIG_NUMBERS):
        x = 16 + i * cell
        canvas.text(x + 6, y, num, 2, RED)
        lines = canvas.wrap(label, [25, 25])
        for j, ln in enumerate(lines):
            canvas.text(x + 6, y + 18 + j * 8, ln, 1, INK)
        if i:
            canvas.rect(x, y + 2, 1, 38, RULE)
    canvas.hline(16, 112, 992, RULE)

    # Region-count strip
    counts = {}
    for _, _, region in STORIES:
        counts[region] = counts.get(region, 0) + 1
    parts = ["%s %d" % (REGION_SHORT[r], counts[r]) for r in REGION_ORDER]
    strip = "  -  ".join(parts) + "  -  TOTAL 48"
    canvas.centered(118, strip, 1, INK)
    canvas.hline(16, 134, 992, RULE)

    # The leads: three photos
    canvas.text(16, 138, "THE LEADS", 1, RED)
    py = 146
    for i, (name, cap1, cap2) in enumerate(PHOTOS):
        x = 16 + i * 335
        blit_photo(canvas, base / "assets" / name, x, py, 322, 130)
        canvas.rect(x, py, 322, 1, INK)
        canvas.rect(x, py + 129, 322, 1, INK)
        canvas.text(x, py + 136, cap1, 1, INK)
        canvas.text(x, py + 145, cap2, 1, MUTED)
    canvas.hline(16, 306, 992, RULE)

    # UTC timeline
    canvas.text(16, 312, "UTC TIMELINE", 1, RED)
    canvas.text(110, 312,
                "00:00 day opens - 04:00 Bondi curbs begin - 13:00 F1 finale, Yas Marina",
                1, INK)
    canvas.text(110, 321,
                "16:30 Spurs v Arsenal - 23:59 day ends in UTC, still 6 Dec in the Americas",
                1, INK)
    canvas.hline(16, 334, 992, INK)

    # Stories header
    canvas.text(16, 340, "ALL THE DAY'S NEWS", 2, INK)
    canvas.text(880, 342, "48 STORIES", 1, RED)

    # Story columns
    top = 366
    for cx, groups in COLUMNS:
        y = top
        for region, idxs in groups:
            canvas.text(cx, y, "%s - %d" % (region, len(idxs)), 1, RED)
            canvas.hline(cx, y + 8, 322, RULE)
            y += 12
            for idx in idxs:
                headline, tag, _ = STORIES[idx]
                # line 1: 26 chars at scale 2; line 2 keeps room for the tag
                lines = canvas.wrap(headline, [26, 20])
                canvas.text(cx, y, lines[0] if lines else "", 2, INK)
                if len(lines) > 1:
                    canvas.text(cx, y + 15, lines[1], 2, INK)
                tw = canvas.text_width(tag, 1)
                canvas.text(cx + 322 - tw, y + 18, tag, 1, TAG_COLOR[tag])
                y += 30
    canvas.hline(16, 916, 992, INK)

    # Date check box + legend + footer
    y = 924
    canvas.text(16, y, "DATE CHECK", 1, RED)
    canvas.text(100, y, "Every story above belongs to the 6 Dec news cycle: it happened on",
                1, INK)
    canvas.text(100, y + 9, "6 Dec, or late on 5 Dec in the Americas and was first carried overnight",
                1, INK)
    canvas.text(100, y + 18, "into 6 Dec. LEFT OUT: Bolton sentence, TSMC Arizona fab, US jobs",
                1, INK)
    canvas.text(100, y + 27, "report, Russian nuclear-site fire, all first reported 4 Dec. NOT YET",
                1, INK)
    canvas.text(100, y + 36, "DECIDED: F1 winner and Spurs v Arsenal score, decided later on 6 Dec.",
                1, INK)
    y += 50
    canvas.text(16, y, "STATUS", 1, RED)
    canvas.text(100, y, "CONFIRMED = confirmed by officials or several outlets.",
                1, GREEN)
    canvas.text(100, y + 9, "OFFICIAL = from an official statement. REPORTED = reported,",
                1, BLUE)
    canvas.text(100, y + 18, "single source so far. CLAIM = one side claims it, not verified.",
                1, AMBER)
    canvas.text(16, y + 32,
                "Sources: BBC, Reuters, AP, Al Jazeera, DW, Guardian, SCMP, The Independent.",
                1, MUTED)
    canvas.text(16, y + 41,
                "Photos: Wikimedia Commons file photos, CC BY-SA. Built 6 Dec 2026.",
                1, MUTED)


def main():
    base = Path(__file__).resolve().parent
    outdir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    outdir.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(W, H, PAPER)
    draw(canvas, base)
    size = save_png(canvas, outdir / "entry.png")
    print("wrote %s (%d bytes)" % (outdir / "entry.png", size))


if __name__ == "__main__":
    main()
