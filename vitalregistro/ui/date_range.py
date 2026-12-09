from kivy.core.window import Window
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from .widgets import BodyLabel, button, column, date_picker, dialog
from ..periods import custom_bounds
from ..picker_logic import format_day


class DateRangeEditor(BoxLayout):
    def __init__(self, start, end, applied, **kwargs):
        super().__init__(orientation="vertical", spacing=dp(8), **kwargs)
        self.start, self.end = start, end
        self.applied = applied
        self.start_button = button("", lambda: self.pick("start"))
        self.end_button = button("", lambda: self.pick("end"))
        form = column()
        scroll = ScrollView(do_scroll_x=False)
        self.scroll = scroll
        scroll.add_widget(form)
        self.add_widget(scroll)
        for label, widget in (("Data inicial", self.start_button), ("Data final", self.end_button)):
            form.add_widget(BodyLabel(text=label))
            form.add_widget(widget)
        self.error = BodyLabel(text="", font_size="14sp")
        form.add_widget(self.error)
        self.popup = dialog("Período personalizado", self, min(430, Window.height / dp(1) * .9))
        self.add_widget(button("Aplicar", self.apply, True))
        self.add_widget(button("Cancelar", self.popup.dismiss))
        self.refresh()

    def refresh(self):
        self.start_button.text = format_day(self.start)
        self.end_button.text = format_day(self.end)

    def pick(self, name):
        def chosen(value):
            setattr(self, name, value)
            self.error.text = ""
            self.refresh()
        date_picker(getattr(self, name), chosen)

    def apply(self):
        try:
            custom_bounds(self.start, self.end)
        except ValueError as exc:
            self.error.text = str(exc)
            Clock.schedule_once(lambda _: self.scroll.scroll_to(self.error, padding=dp(8)), 0)
            return
        self.applied(self.start, self.end)
        self.popup.dismiss()
