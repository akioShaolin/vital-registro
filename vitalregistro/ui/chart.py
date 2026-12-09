"""Time-scaled charts rendered with Kivy, without matplotlib/native dependencies."""

from kivy.graphics import Color, Line, Ellipse, Rectangle, InstructionGroup
from kivy.core.text import Label as CoreLabel
from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivy.core.window import Window
from ..chart_logic import (ChartPoint, project_x, record_hits, record_text,
                           selected_points, axis_scales)
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from .widgets import BodyLabel, NotePreview, button, column, dialog


class HistoryChart(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.points = []
        self.selected_point = None
        self.tooltip = None
        self.records = []
        self._touch_down = None
        self.series = []
        self.selected_points = []
        self.highlight = InstructionGroup()
        self.canvas.before.add(self.highlight)
        self.bind(pos=self.redraw, size=self.redraw)

    def set_data(self, records, series):
        self.records, self.series = records, series
        self.redraw()

    def label(self, text, x, y, anchor="left"):
        label = CoreLabel(text=text, font_size=dp(11), color=(.12, .2, .3, 1))
        label.refresh()
        texture = label.texture
        if anchor == "right":
            x -= texture.width
        Color(1, 1, 1, 1)
        Rectangle(texture=texture, pos=(x, y), size=texture.size)

    def redraw(self, *_):
        self.hide_tooltip()
        self.points = []
        self.canvas.clear()
        with self.canvas:
            if not self.records:
                self.label("Sem registros neste período.", self.x + dp(12), self.center_y)
                return
            self.scales = axis_scales(self.records, [f for f, _ in self.series])
            dual = "right" in self.scales
            low, high = self.scales["left"]
            ticks = [f"{low + (high - low) * i / 4:.1f}" for i in range(5)]
            right_ticks = []
            if dual:
                rlow, rhigh = self.scales["right"]
                right_ticks = [f"{rlow + (rhigh - rlow) * i / 4:.1f}" for i in range(5)]
            def label_width(texts):
                widths = []
                for text in texts:
                    label = CoreLabel(text=text, font_size=dp(11))
                    label.refresh()
                    widths.append(label.texture.width)
                return max(widths, default=0)
            left, bottom = self.x + label_width(ticks) + dp(16), self.y + dp(40)
            right_gutter = label_width(right_ticks) + dp(20) if dual else dp(16)
            width, height = max(1, self.right - left - right_gutter), max(1, self.height - dp(76))
            self.plot_bounds = (left, bottom, width, height)
            if dual:
                self.label("mmHg", left, bottom + height + dp(12))
                self.label("bpm", left + width, bottom + height + dp(12), "right")
            first, last = self.records[0].measured_at, self.records[-1].measured_at
            seconds = (last - first).total_seconds()
            for i in range(5):
                y = bottom + height * i / 4
                Color(.82, .87, .92, 1)
                Line(points=[left, y, left + width, y], width=1)
                self.label(ticks[i], left - dp(8), y - dp(5), "right")
                if dual:
                    self.label(right_ticks[i], left + width + dp(8), y - dp(5))
            self.label(first.strftime("%d/%m/%y"), left, self.y + dp(12))
            if seconds:
                self.label(last.strftime("%d/%m/%y"), left + width, self.y + dp(12), "right")
            for field, color in self.series:
                points = []
                series_low, series_high = self.scales["right" if dual and field == "pulse" else "left"]
                for record in self.records:
                    x = project_x(record.measured_at, first, last, left, width)
                    y = bottom + height * (float(getattr(record, field)) - series_low) / (series_high - series_low)
                    points.extend((x, y))
                    self.points.append(ChartPoint(x, y, record, field))
                Color(*color)
                if len(points) > 2:
                    if dual and field == "pulse":
                        Line(points=points, width=1, dash_length=dp(4), dash_offset=dp(4))
                    else:
                        Line(points=points, width=dp(1.5))
                for x, y in zip(points[::2], points[1::2]):
                    if dual and field == "pulse":
                        Rectangle(pos=(x - dp(3), y - dp(3)), size=(dp(6), dp(6)))
                    else:
                        Ellipse(pos=(x - dp(3), y - dp(3)), size=(dp(6), dp(6)))

    def hide_tooltip(self, *_):
        if self.tooltip:
            self.remove_widget(self.tooltip)
            self.tooltip = None
        self.selected_point = None
        self.selected_points = []
        self.highlight.clear()

    def show_point(self, point):
        self.hide_tooltip()
        self.selected_point = point
        self.selected_points = selected_points(self.points, point.record.id)
        for mark in self.selected_points:
            self.highlight.add(Color(.06, .15, .29, 1))
            self.highlight.add(Line(circle=(mark.x, mark.y, dp(7)), width=dp(1.5)))
        panel = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(4),
                          size_hint=(None, None), width=min(self.width, dp(330)))
        scroll = ScrollView(do_scroll_x=False)
        content = column()
        content.spacing = dp(2)
        content.add_widget(BodyLabel(text=record_text(point.record), font_size="14sp"))
        if point.record.note:
            content.add_widget(NotePreview(point.record.note))
        scroll.add_widget(content)
        panel.add_widget(scroll)
        panel.add_widget(button("Fechar", self.hide_tooltip))
        def fit(*_):
            if self.tooltip is not panel:
                return
            panel.height = min(self.height, content.height + dp(76))
            panel.pos = (max(self.x, min(point.x, self.right - panel.width)),
                         max(self.y, min(point.y + dp(12), self.top - panel.height)))
        with panel.canvas.before:
            Color(.87, .93, .98, 1)
            background = Rectangle(pos=panel.pos, size=panel.size)
        def background_size(*_):
            background.pos, background.size = panel.pos, panel.size
        panel.bind(pos=background_size, size=background_size)
        content.bind(height=fit)
        self.tooltip = panel
        self.add_widget(panel)
        fit()

    def select_at(self, x, y):
        self.hide_tooltip()
        hits = record_hits(self.points, x, y, dp(24))
        if len(hits) == 1:
            self.show_point(hits[0])
        elif hits:
            content = column()
            scroll = ScrollView()
            scroll.add_widget(content)
            popup = dialog("Medições sobrepostas: escolha", scroll, min(420, Window.height / dp(1)*.85))
            for point in hits:
                def choose(point=point):
                    popup.dismiss()
                    self.show_point(point)
                item = button(record_text(point.record) + "\nID: " + point.record.id, choose)
                item.height = dp(190)
                content.add_widget(item)
            content.add_widget(button("Cancelar", popup.dismiss))
        return hits

    def on_touch_down(self, touch):
        if self.tooltip and self.tooltip.collide_point(*touch.pos):
            super().on_touch_down(touch)
            return True
        self.hide_tooltip()
        if self.collide_point(*touch.pos) and not getattr(touch, "is_mouse_scrolling", False):
            self._touch_down = touch.pos
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if self.tooltip and self.tooltip.collide_point(*touch.pos) and not self._touch_down:
            super().on_touch_up(touch)
            return True
        if self._touch_down and self.collide_point(*touch.pos):
            x, y = self._touch_down
            self._touch_down = None
            if (touch.x-x)**2 + (touch.y-y)**2 <= dp(12)**2:
                self.select_at(*touch.pos)
                return True
        self._touch_down = None
        return super().on_touch_up(touch)
