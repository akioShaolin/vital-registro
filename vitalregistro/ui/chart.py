"""Time-scaled charts rendered with Kivy, without matplotlib/native dependencies."""

from kivy.graphics import Color, Line, Ellipse, Rectangle, InstructionGroup
from kivy.core.text import Label as CoreLabel
from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivy.core.window import Window
from ..chart_logic import (ChartPoint, project_x, record_hits, record_text,
                           simultaneous, axes, Timeline)
from ..models import TYPES
from .style import style
from kivy.properties import NumericProperty
from kivy.clock import Clock
from math import dist
from time import monotonic
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from .widgets import BodyLabel, NotePreview, button, column, dialog


class HistoryChart(Widget):
    zoom_level = NumericProperty(1)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.points = []
        self.selected_point = None
        self.tooltip = None
        self.bounds = (None, None)
        self.records = []
        self.timeline = Timeline()
        self.fingers = {}
        self.pending = None
        self.last_tap = None
        self.plot_bounds = (0,0,1,1)
        self.scales = {}
        self.series = []
        self.selected_points = []
        self.highlight = InstructionGroup()
        self.canvas.before.add(self.highlight)
        self.bind(pos=self.redraw, size=self.redraw)

    def set_data(self, records, series, bounds=(None, None)):
        self.bounds = bounds
        self.records, self.series = records, series
        self.scales = axes(records, series)
        self.reset()

    def reset(self):
        self.timeline.reset()
        self.zoom_level = 1
        self.redraw()

    def zoom_at(self, factor, fraction=.5):
        if self.records and self.records[0].measured_at != self.records[-1].measured_at:
            self.timeline.magnify(factor, fraction)
            self.zoom_level = self.timeline.zoom
            self.redraw()

    def label(self, text, x, y, anchor="left"):
        label = CoreLabel(text=text, font_size=dp(11), color=style.fg)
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
                message = "Sem registros neste período." if self.series else "Selecione uma grandeza."
                self.label(message, self.x + dp(12), self.center_y)
                return
            ticks = {}
            margins = {"left": dp(12), "right": dp(12)}
            for side, (unit, (low, high), series) in self.scales.items():
                ticks[side] = [f"{low+(high-low)*i/4:.1f}" for i in range(5)] if any(series.values()) else []
                for text in ticks[side]:
                    size = CoreLabel(text=text, font_size=dp(11)).render()[0]
                    margins[side] = max(margins[side], size + dp(14))
            left = self.x + margins["left"]
            right = max(left+1, self.right-margins["right"])
            width = right-left
            bottom, height = self.y+dp(40), max(1,self.height-dp(74))
            self.plot_bounds = left,bottom,width,height
            first,last = self.records[0].measured_at,self.records[-1].measured_at
            if first != last and self.bounds[0] is not None:
                first, last = self.bounds
            start,end = (self.timeline.at(first,last,f) for f in (0,1))
            for i in range(5):
                y = bottom + height*i/4
                Color(*style.line)
                Line(points=[left,y,right,y], dash_length=4, dash_offset=3)
                for side, labels in ticks.items():
                    if labels:
                        if side == "left":
                            self.label(labels[i],left-dp(8),y-dp(5),"right")
                        else:
                            self.label(labels[i],right+dp(8),y-dp(5))
            fmt = "%d/%m/%y" if (end-start).days >= 2 else "%d/%m %H:%M"
            self.label(start.strftime(fmt),left,self.y+dp(11))
            if start != end:
                self.label(end.strftime(fmt),right,self.y+dp(11),"right")
            for side,(unit,(low,high),series) in self.scales.items():
                edge = left if side=="left" else right
                Color(*style.fg)
                Line(points=[edge,bottom,edge,bottom+height])
                self.label(unit,edge,bottom+height+dp(10),side)
                for field, rows in series.items():
                    coords = []
                    for record in rows:
                        if not start <= record.measured_at <= end:
                            continue
                        x = project_x(record.measured_at,start,end,left,width)
                        y = bottom+height*(float(getattr(record,field))-low)/(high-low)
                        coords.extend((x,y))
                        self.points.append(ChartPoint(x,y,record,field))
                    Color(*style.series[field])
                    if len(coords)>2:
                        if field=="pulse":
                            Line(points=coords,width=1,dash_length=dp(5),dash_offset=dp(5))
                        else:
                            Line(points=coords,width=dp(1.4))
                    shape = Rectangle if field=="pulse" else Ellipse
                    for x,y in zip(coords[::2],coords[1::2]):
                        shape(pos=(x-dp(3),y-dp(3)),size=(dp(6),dp(6)))
            if not self.points:
                self.label("Sem registros visíveis",left+dp(6),self.center_y)

    def hide_tooltip(self, *_):
        if self.pending:
            self.pending.cancel()
            self.pending = None
        if self.tooltip:
            self.remove_widget(self.tooltip)
            self.tooltip = None
        self.selected_point = None
        self.selected_points = []
        self.highlight.clear()

    def show_point(self, point):
        self.hide_tooltip()
        self.selected_point = point
        self.selected_points = simultaneous(self.points, point)
        for mark in self.selected_points:
            self.highlight.add(Color(*style.fg))
            self.highlight.add(Line(circle=(mark.x, mark.y, dp(7)), width=dp(1.5)))
        panel = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(4),
                          size_hint=(None, None), width=min(self.width, dp(330)))
        scroll = ScrollView(do_scroll_x=False)
        content = column()
        content.spacing = dp(2)
        group = {point.record.id: point.record}
        group.update((mark.record.id,mark.record) for mark in self.selected_points)
        for i, record in enumerate(group.values(), 1):
            heading = f"{i}. {TYPES[record.kind]}" if len(group)>1 else TYPES[record.kind]
            content.add_widget(BodyLabel(text=heading, bold=True, font_size="14sp"))
            content.add_widget(BodyLabel(text=record_text(record), font_size="14sp"))
            if record.note:
                content.add_widget(NotePreview(record.note))
        scroll.add_widget(content)
        panel.add_widget(scroll)
        def fit(*_):
            if self.tooltip is not panel:
                return
            panel.height = min(self.height, content.height + dp(20))
            panel.pos = (max(self.x, min(point.x, self.right - panel.width)),
                         max(self.y, min(point.y + dp(12), self.top - panel.height)))
        with panel.canvas.before:
            Color(*style.panel)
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
        if hits:
            self.show_point(hits[0])
        return hits

    def begin(self, touch):
        pos = self.to_widget(*touch.pos)
        if not self.collide_point(*pos) or (self.tooltip and self.tooltip.collide_point(*pos)):
            return False
        left,_,width,_ = self.plot_bounds
        if getattr(touch, "is_mouse_scrolling", False):
            self.zoom_at(1.15 if touch.button=="scrollup" else 1/1.15,(pos[0]-left)/width)
            return True
        self.hide_tooltip()
        self.fingers[touch.uid] = touch.pos
        if len(self.fingers)==1:
            self.origin = touch.pos
            self.mode = None
        else:
            self.mode = "pinch"
            self.last_tap = None
        return True

    def move(self, touch, scroll):
        if touch.uid not in self.fingers:
            return False
        left,_,width,_ = self.plot_bounds
        old = self.fingers[touch.uid]
        before = list(self.fingers.values())
        self.fingers[touch.uid] = touch.pos
        if len(before)==2:
            a,b = self.fingers.values()
            distance = dist(*before)
            if distance > 1:
                mid = self.to_widget((a[0]+b[0])/2,(a[1]+b[1])/2)
                previous = self.to_widget(*[sum(pair)/2 for pair in zip(*before)])
                self.zoom_at(dist(a,b)/distance,(previous[0]-left)/width)
                self.timeline.pan((mid[0]-previous[0])/width)
                self.redraw()
        elif len(before)==1:
            if not self.mode and dist(self.origin,touch.pos)>dp(9):
                self.mode = "pan" if abs(touch.x-self.origin[0])>abs(touch.y-self.origin[1]) else "scroll"
                self.last_tap = None
            if self.mode=="pan":
                self.timeline.pan((touch.x-old[0])/width)
                self.redraw()
            elif self.mode=="scroll":
                extent = scroll.children[0].height-scroll.height
                if extent>0:
                    scroll.scroll_y = min(1,max(0,scroll.scroll_y-(touch.y-old[1])/extent))
        return True

    def end(self, touch):
        if self.fingers.pop(touch.uid,None) is None:
            return False
        if self.mode or dist(self.origin,touch.pos)>dp(9):
            return True
        pos = self.to_widget(*touch.pos)
        now = monotonic()
        if self.last_tap and now-self.last_tap[0]<.32 and dist(pos,self.last_tap[1])<dp(25):
            self.last_tap = None
            left,_,width,_ = self.plot_bounds
            self.zoom_at(1.6,(pos[0]-left)/width)
        else:
            self.last_tap = now,pos
            self.pending = Clock.schedule_once(lambda _: self.select_at(*pos),.32)
        return True
