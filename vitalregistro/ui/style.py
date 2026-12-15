import json
from time import monotonic
from kivy.event import EventDispatcher
from kivy.properties import BooleanProperty, ColorProperty
from kivy.utils import get_color_from_hex


class Style(EventDispatcher):
    dark = BooleanProperty(False)
    sound = BooleanProperty(True)
    bg = ColorProperty()
    fg = ColorProperty()
    panel = ColorProperty()
    line = ColorProperty()
    accent = ColorProperty()
    clip = None
    last = 0

    def load(self, folder, asset):
        self.path = folder / "interface.json"
        try:
            prefs = json.loads(self.path.read_text(encoding="utf8"))
            self.dark = prefs.get("dark") is True
            self.sound = prefs.get("sound") is not False
        except (OSError, ValueError, AttributeError):
            self.dark, self.sound = False, True
        self.palette()
        try:
            from kivy.core.audio import SoundLoader
            self.clip = SoundLoader.load(str(asset))
        except Exception:
            self.clip = None

    def palette(self):
        colors = ("101722","edf3fa","1b2635","39495e","306bb6") if self.dark else (
            "edf2f7","172a43","ffffff","ceddeb","2563b8")
        self.bg,self.fg,self.panel,self.line,self.accent = map(get_color_from_hex, colors)
        series = ("ff717b","66a9ff","cd99ff","45c9df","ffb75a","4ee4ac") if self.dark else (
            "d12b42","245cc6","822db4","007c96","a34d00","00845d")
        self.series = dict(zip(("systolic","diastolic","pulse","weight","glucose","spo2"),map(get_color_from_hex,series)))

    def toggle(self, key):
        setattr(self, key, not getattr(self, key))
        self.palette()
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(dict(sound=self.sound, dark=self.dark)), encoding="utf8")
        temp.replace(self.path)

    def click(self):
        if self.sound and self.clip and monotonic()-self.last > .075:
            self.last = monotonic()
            try:
                self.clip.play()
            except Exception:
                self.clip = None


style = Style()
style.palette()
