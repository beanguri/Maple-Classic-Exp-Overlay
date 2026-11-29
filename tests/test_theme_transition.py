"""Run directly on Windows. Exercise open dialogs without mapping the overlay or starting capture."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


class ThemeTransitionTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "win32", "Windows skin")
    def test_open_notes_keep_current_page_when_settings_changes_theme(self):
        with tempfile.TemporaryDirectory() as profile, patch.dict(os.environ, MAPLE_EXP_DATA=profile):
            import maple_exp as m
            from ui_main import Button, Toggle

            self.assertEqual(m.DATA_DIR, Path(profile))
            m.save_config(dict(m.DEFAULTS, check_updates=False, share_health=False, share_runs=False,
                               hotkeys_on=False, topmost=False))
            root = m.tk.Tk()
            root.withdraw()
            try:
                with patch.object(m.App, "_worker"):
                    app = m.App(root, None)
                    app._worker_thread.join()
                def sun():
                    return next(w for w in descendants(app.view.head)
                                if isinstance(w, Button) and w.icon in ("sun", "sun-filled"))

                session = app.session
                sun()._fire()
                root.update_idletasks()
                self.assertIsNone(app.settings_win)
                self.assertEqual(sun().icon, "sun-filled")
                app.open_settings()
                app._whats_new([("First", "One", []), ("Second", "Two", ["Item"])], None)
                news = next(w for w in root.winfo_children()
                            if isinstance(w, m.tk.Toplevel) and w.title() == "What's new")
                next(w for w in descendants(news) if isinstance(w, Button) and w.text == "Next").command()
                for enabled in (False, True):
                    toggle = next(w for w in descendants(app.settings_win)
                                  if isinstance(w, Toggle) and w.text.startswith("Discreet Mode"))
                    self.assertEqual(toggle.on, not enabled)
                    if enabled:
                        sun()._fire()
                    else:
                        toggle.toggle()
                    root.update_idletasks()
                    self.assertEqual(sun().icon, "sun-filled" if enabled else "sun")
                    self.assertIs(app.session, session)
                    for status in ("Looking for the game", "Can't read the EXP bar", "Paused · No Reset"):
                        app.view.pill.set("waiting", status)
                        root.update_idletasks()
                        self.assertLessEqual(app.view.head.winfo_reqwidth(), app.theme.px(328))
                    self.assertEqual(m.load_config()["discreet_mode"], enabled)
                    self.assertEqual(app.settings_win["bg"], app.theme.bg)
                    self.assertEqual(news["bg"], app.theme.bg)
                    labels = [w for w in descendants(news) if isinstance(w, m.tk.Label)]
                    self.assertIn("Second", [w["text"] for w in labels])
                    self.assertTrue(all(w["bg"] == app.theme.bg for w in labels))
                    self.assertFalse(news.winfo_ismapped())
            finally:
                root.destroy()


if __name__ == "__main__":
    unittest.main()
