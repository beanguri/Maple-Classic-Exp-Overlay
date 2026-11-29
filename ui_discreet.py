"""Windows HUD skin. Pixel geometry follows the status bar and the inventory in tests/frames."""
import numpy as np
from PIL import Image, ImageDraw

import exp_font
from ui_gfx import Gfx, PANEL_TOP, PANEL_BOTTOM


SHELL = "#dae4eb"
INK = "#23394b"
MUTED = "#405a6e"
PAPER = ("#f7f5ec", "#dedacd")
STEEL = ("#8198aa", "#485f72")
CHARCOAL = ("#414d53", "#242d32")

BUTTONS = {
    "primary": {"normal": ("#ffdb78", "#ec961b"), "hover": ("#fff19e", "#ffb430"),
                "press": ("#da861d", "#f4b94e"), "fg": "#3f2609", "fg_hover": "#302008", "border": 1},
    "secondary": {"normal": STEEL, "hover": ("#8aaabd", "#516f88"), "press": ("#425d70", "#7592a6"),
                  "fg": "#ffffff", "fg_hover": "#ffffff", "border": 1},
    "ghost": {"normal": STEEL, "hover": ("#749bb3", "#476b85"), "press": ("#3f596c", "#67879d"),
              "fg": "#ffffff", "fg_hover": "#ffffff", "border": 1},
}


class DiscreetGfx(Gfx):
    def __init__(self, scale, fonts_dir):
        super().__init__(scale, fonts_dir)
        try:
            self.digits = exp_font.load()["glyphs"]
        except (OSError, ValueError, KeyError):
            self.digits = {}

    def panel(self, w, h, radius=4, top=PANEL_TOP, bottom=PANEL_BOTTOM, border=1):
        """A double rim with a one-pixel highlight and clipped corners, like the game windows."""
        def make():
            img = Image.fromarray(self._gradient(w, h, top, bottom)).convert("RGBA")
            d = ImageDraw.Draw(img)
            u = max(1, min(self.px(1), (min(w, h) - 1) // 6))
            if min(w, h) < 6 * u:
                return img
            d.rectangle((0, 0, w - 1, h - 1), outline="#344959", width=u)
            d.line([(u, h - 2*u), (u, u), (w - 2*u, u)], fill="#fffdf1", width=u)
            d.line([(w - 2*u, 2*u), (w - 2*u, h - 2*u), (2*u, h - 2*u)], fill="#8092a0", width=u)
            d.rectangle((2*u, 2*u, w - 2*u - 1, h - 2*u - 1), outline="#a4b4bd", width=u)
            for x, y in ((0, 0), (w-u, 0), (0, h-u), (w-u, h-u)):
                d.rectangle((x, y, x+u-1, y+u-1), fill=(0, 0, 0, 0))
            return img
        return self.cached(("frame", w, h, top, bottom), make)

    def hero_panel(self, w, h, radius):
        def make():
            img = self.panel(w, h, top=CHARCOAL[0], bottom=CHARCOAL[1]).copy()
            d = ImageDraw.Draw(img)
            u = self.px(1)
            # The glossy silver lip sits above a recessed charcoal readout on the status bar.
            for row, colour in enumerate(("#f2f7f9", "#b3c5cf", "#7b929f", "#526875", "#27353e"), 1):
                d.rectangle((3*u, row*u, w-3*u-1, (row+1)*u-1), fill=colour)
            d.line((3*u, 6*u, 3*u, h-4*u), fill="#24313a", width=u)
            d.line((3*u, h-4*u, w-4*u, h-4*u), fill="#536572", width=u)
            return img
        return self.cached(("status-frame", w, h), make)

    def glyph(self, ch, weight, size, top, bottom=None, glow=None):
        glyph = self.digits.get(ch)
        if not glyph:
            return super().glyph(ch, weight, size, top, bottom)

        def make():
            # The source font is the overlay's existing seven-pixel EXP alphabet.
            unit = max(1, round(size * self.s * 0.10))
            mask = Image.fromarray(np.asarray(glyph["rows"], dtype=np.uint8))
            mask = mask.resize((glyph["w"] * unit, glyph["h"] * unit), Image.Resampling.NEAREST)
            advance = (6 if ch.isdigit() else glyph["w"] + 1) * unit
            height, y = 7 * unit, (6 + glyph["y0"]) * unit
            x = (advance - mask.width) // 2
            edge = self.px(1)
            img = Image.new("RGBA", (max(advance, mask.width) + edge, height + edge), (0, 0, 0, 0))
            img.paste("#152028", (x + edge, y + edge), mask)
            img.paste("#ffdb61" if glow else "#acb7be", (x, y), mask)
            return img, advance, height, 0
        return self.cached(("digit", ch, size, bool(glow)), make)

    def bar(self, w, h, frac, pad=6):
        def make():
            img = Image.new("RGBA", (w, h + 2 * pad), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rectangle((0, pad, w - 1, pad + h - 1), fill="#25333e", outline="#d9e7ec")
            u = self.px(1)
            fill = round((w - 2*u) * max(0, min(1, frac)))
            if fill > 0 and h > 2*u:
                d.rectangle((u, pad + u, u + fill - 1, pad + h - u - 1), fill="#eeaa16")
                d.rectangle((u, pad + u, u + fill - 1, pad + max(u, h // 2 - 1)), fill="#ffe66c")
            return img
        return self.cached(("exp-bar", w, h, frac, pad), make)
