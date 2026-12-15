from kivy.metrics import dp
from kivy.uix.gridlayout import GridLayout
from .widgets import button, column, ChoiceSpinner
from .date_range import DateRangeEditor
from ..chart_logic import METRICS, toggle_metric, filtered
from ..models import CONTEXTS
from ..periods import CUSTOM, PRESETS, PeriodFilter
from ..picker_logic import format_day


class Filters:
    def __init__(self, parent, changed, history=False):
        self.changed = changed
        self.limit = len(METRICS) if history else 2
        self.state = PeriodFilter()
        if history:
            self.state.preset("Todos os registros")
        self.selected = list(METRICS) if history else ["Pressão"]
        self.contexts = set(CONTEXTS)
        self.editor = None
        self.metrics = self.grid(parent, {k:k for k in METRICS}, self.toggle, 3)
        from kivy.uix.boxlayout import BoxLayout
        self.extra = BoxLayout(size_hint_y=None)
        parent.add_widget(self.extra)
        self.checks = self.grid(self.extra, CONTEXTS, self.context, 2)
        self.context_grid = self.extra.children[0]
        self.spinner = ChoiceSpinner(text=self.state.selected, values=(*PRESETS, CUSTOM),
                                     size_hint_y=None, height=dp(48))
        self.spinner.bind(text=self.change)
        parent.add_widget(self.spinner)
        self.range = column()
        parent.add_widget(self.range)
        self.sync()

    def grid(self, parent, options, action, cols):
        grid = GridLayout(cols=cols, spacing=dp(5), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        parent.add_widget(grid)
        items = {}
        for key, label in options.items():
            item = button(label, lambda key=key: action(key))
            item.font_size = "14sp"
            grid.add_widget(item)
            items[key] = item
        return items

    def toggle(self, name):
        self.select(toggle_metric(self.selected, name, self.limit))

    def select(self, names):
        if len(names) > self.limit:
            raise ValueError("Limite de grandezas excedido.")
        self.selected = list(names)
        self.sync()
        self.changed()

    def context(self, key):
        self.contexts.symmetric_difference_update({key})
        self.sync()
        self.changed()

    def sync(self):
        for key, item in self.metrics.items():
            item.primary = key in self.selected
            item.disabled = not item.primary and len(self.selected) >= self.limit
        for key, item in self.checks.items():
            item.primary = key in self.contexts
        visible = "Glicemia" in self.selected
        if visible and not self.context_grid.parent:
            self.extra.add_widget(self.context_grid)
        elif not visible:
            self.extra.clear_widgets()
        self.extra.height = dp(109) if visible else 0
        self.spinner.text = self.state.selected
        self.range.clear_widgets()
        if self.state.selected == CUSTOM:
            start, end = self.state.custom
            self.range.add_widget(button(f"{format_day(start)} — {format_day(end)}\nAlterar intervalo", self.edit))

    def change(self, _, name):
        if name == self.state.selected:
            return
        if name == CUSTOM:
            self.spinner.text = self.state.selected
            self.edit()
        else:
            self.state.preset(name)
            self.sync()
            self.changed()

    def edit(self):
        if self.editor:
            return
        def applied(start, end):
            self.state.apply(start, end)
            self.sync()
            self.changed()
        self.editor = DateRangeEditor(*self.state.draft(), applied)
        self.editor.popup.bind(on_dismiss=lambda *_: setattr(self, "editor", None))

    def rows(self, repo, newest):
        return filtered(repo.list(*self.state.bounds(), newest_first=newest), self.selected, self.contexts)

    def reset(self):
        self.contexts = set(CONTEXTS)
        self.state.preset("Todos os registros")
        self.selected = list(METRICS)
        self.sync()
