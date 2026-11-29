"""Exercise the rendered status badge without starting the overlay or showing a window."""
import sys
import tkinter as tk
import unittest
from pathlib import Path

from PIL import ImageTk

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ui_main import Pill, Theme


class StatusPillTests(unittest.TestCase):
    def test_paused_no_reset_at_supported_sizes(self):
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        for percent in (60, 80, 100, 125, 200):
            for discreet in (False, True):
                with self.subTest(percent=percent, discreet=discreet):
                    theme = Theme(root, percent / 100, ROOT / "assets" / "fonts", True, None, discreet)
                    pill = Pill(root, theme, theme.shell)
                    pill.set("paused", "Paused · No Reset")
                    body = ImageTk.getimage(pill._photos[0])
                    center = body.getpixel((body.width // 2, body.height // 2))
                    self.assertEqual(center[3], 255)
                    if discreet:
                        self.assertGreater(min(center[:3]), 190)
                    else:
                        self.assertLess(max(center[:3]), 70)
                    self.assertEqual(pill.itemcget(pill._txt, "fill"), theme.tile_text)
                    self.assertEqual(pill.itemcget(pill._txt, "text"), "Paused · No Reset")
                    self.assertLessEqual(pill.bbox(pill._txt)[2], body.width)
                    pill.destroy()


if __name__ == "__main__":
    unittest.main()
