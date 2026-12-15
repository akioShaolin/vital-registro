"""UI regressions with real Kivy widgets, fictional data and temporary storage."""
import os
os.environ["KIVY_NO_FILELOG"] = "1"
os.environ["KIVY_NO_ARGS"] = "1"
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from datetime import datetime
from dataclasses import replace
from uuid import uuid4
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.animation import Animation
from kivy.base import EventLoop
from kivy.input.motionevent import MotionEvent
from kivy.uix.modalview import ModalView
from vitalregistro.app import VitalRegistroApp
from vitalregistro.models import Measurement
from vitalregistro.ui.widgets import NotePreview, NoteField, NumericField, VitalButton


class Touch(MotionEvent):
    def __init__(self, x, y):
        super().__init__("v3-smoke", 1, (x/(Window.width-1), y/(Window.height-1)),
                         is_touch=True, type_id="touch")
        self.profile = ["pos"]

    def depack(self, args):
        self.sx, self.sy = args
        super().depack(args)


def tap(widget):
    x, y = widget.to_window(widget.center_x, widget.center_y)
    touch = Touch(x, y)
    EventLoop.post_dispatch_input("begin", touch)
    EventLoop.post_dispatch_input("end", touch)


def popup():
    return next(w for w in Window.children if isinstance(w, ModalView))


def click(text):
    next(w for w in popup().walk() if isinstance(w, VitalButton) and w.text == text).dispatch("on_release")


def exercise(app):
    # Modal Back, cancellation, keyboard priority, and completed navigation.
    app.new_record(); app.start_record("pressao")
    yield
    assert app.navigation.stack == ["home", "type", "form"]
    note = app.fields["note"]
    assert isinstance(note, NoteField) and note.multiline and note.input_type == "text"
    assert note.keyboard_suggestions and note.input_filter is None and not note.readonly
    for key in ("systolic", "diastolic", "pulse"):
        field = app.fields[key]
        assert isinstance(field, NumericField) and field.input_type == "number"
        assert not field.keyboard_suggestions and not field.multiline
    note.text = 'Ação, "aspas"\nsegunda linha'
    note.focus = True
    yield
    app.go_back()
    assert not note.focus and app.manager.current == "form"
    app.go_back()
    yield
    click("Cancelar")
    yield
    assert app.manager.current == "form" and note.text.endswith("segunda linha")
    app.pick_day()
    yield
    Window.dispatch("on_keyboard", 27, 0, "", [])
    yield
    assert app.manager.current == "form" and not any(isinstance(w, ModalView) for w in Window.children)
    app.go_back()
    yield
    click("Confirmar")
    yield
    assert app.manager.current == "type"
    app.go_back()
    assert app.manager.current == "home"
    app.go_back()
    yield
    assert any(getattr(w, "text", "") == "Sair" for w in popup().walk())
    click("Cancelar")
    yield
    record = Measurement(datetime(2026, 9, 15, 20, 27), "pressao", systolic=144,
                         diastolic=89, pulse=82, note='FICTÍCIO: ação, "aspas".\nÀ noite.')
    app.repo.create(record)
    app.show_history(); app.edit_record(record)
    yield
    app.go_back()
    assert app.manager.current == "history"
    app.edit_record(record)
    app.fields["pulse"].text = "83"
    app.save_record()
    yield
    assert app.navigation.stack == ["home", "history"]
    app.go_back()  # Saved message first.
    yield
    assert app.manager.current == "history"
    app.details(record.id)
    yield
    app.go_back()
    yield
    assert app.manager.current == "history"
    app.filters.spinner.text = "Todos os registros"
    app.filters.toggle("Pulso")
    app.show_charts()
    yield
    assert len(app.chart.points) == 3 and set(app.chart.scales) == {"left", "right"}
    app.filters.spinner.is_open = True
    yield
    Window.dispatch("on_keyboard", 27, 0, "", [])
    yield
    assert not app.filters.spinner.is_open and app.manager.current == "charts"
    for point in app.chart.points:
        app.chart.select_at(point.x, point.y)
        assert len(app.chart.selected_points) == 3
    yield
    panel = app.chart.tooltip
    assert panel.x >= app.chart.x and panel.right <= app.chart.right + 1
    assert panel.y >= app.chart.y and panel.top <= app.chart.top + 1
    preview = next(w for w in panel.walk() if isinstance(w, NotePreview))
    assert not preview.overflow and preview.note == record.note
    assert preview.label.text == "Observação: " + record.note
    assert preview.height > 0, (preview.height, preview.minimum_height)
    Path("runtime").mkdir(exist_ok=True)
    Window.screenshot(name="runtime/v3-short.png")
    app.chart.hide_tooltip()
    long = replace(record, note=('Observação longa: ação, "aspas" e pontuação.\n' * 80))
    app.repo.update(long); app.refresh_chart()
    app.chart.show_point(app.chart.points[0])
    yield
    preview = next(w for w in app.chart.tooltip.walk() if isinstance(w, NotePreview))
    assert preview.overflow and preview.more in preview.children
    assert app.repo.get(record.id).note == long.note
    tap(preview.more)
    yield
    assert preview.full_popup is popup()
    assert any(getattr(w, "text", None) == long.note for w in popup().walk())
    app.go_back()
    yield
    assert preview.full_popup is None
    # A closed full-text dialog leaves the preview usable.
    tap(preview.more)
    yield
    assert preview.full_popup is not None
    app.go_back()
    yield
    app.chart.hide_tooltip()
    duplicate = replace(long, id=str(uuid4()))
    app.repo.create(duplicate); app.refresh_chart()
    point = app.chart.points[0]
    hits = app.chart.select_at(point.x, point.y)
    assert len(hits) == 2
    yield
    assert len({p.record.id for p in app.chart.selected_points}) == 2
    assert len(app.chart.selected_points) == 6
    app.chart.hide_tooltip()
    # Small-screen layout with three differing timestamps and independent pulse scale.
    app.repo.create(replace(record, id=str(uuid4()), measured_at=record.measured_at.replace(hour=21),
                            systolic=125, diastolic=75, pulse=100))
    Window.size = (360, 740)
    app.refresh_chart()
    yield
    Window.screenshot(name="runtime/v3-dual-axis.png")
    app.filters.select(["Pulso"])
    yield
    assert set(app.chart.scales) == {"left"}
    app.chart.show_point(app.chart.points[0])
    assert len(app.chart.selected_points) == 2
    app.chart.hide_tooltip()
    for r in app.repo.list():
        app.repo.delete(r.id)
    app.refresh_chart()
    assert not app.chart.points
    extreme = NotePreview("\n" * 5000)
    extreme.refresh()
    assert extreme.overflow
    extreme.open_full()
    yield
    assert any(getattr(w, "text", None) == extreme.note for w in popup().walk())
    app.go_back()
    yield
    empty = NotePreview("")
    empty.refresh()
    assert not empty.children and empty.height == 0
    # Native animation is bounded, interruptible, does not dispatch actions itself.
    btn = VitalButton(size_hint=(None, None), size=(100, 52), pos=(10, 10))
    Window.add_widget(btn)
    count = []
    btn.bind(on_release=lambda *_: count.append(1))
    original_size = tuple(btn.size)
    btn.state = "down"
    yield
    assert btn.feedback > .9
    btn.state = "normal"
    yield
    assert btn.feedback == 0 and tuple(btn.size) == original_size and not count
    for _ in range(50):
        btn.state = "down"; btn.state = "normal"
    yield
    assert btn.feedback == 0 and not count
    btn.state = "down"; btn.disabled = True
    assert btn.feedback == 0
    btn.disabled = False
    VitalButton.animations_enabled = False
    btn.state = "normal"; btn.state = "down"
    assert btn.feedback == 1
    btn.state = "normal"
    assert btn.feedback == 0
    VitalButton.animations_enabled = True
    # Real touch dispatch: release exactly once, disabled and cancelled never fire.
    tap(btn)
    yield
    assert len(count) == 1
    btn.disabled = True
    tap(btn)
    yield
    assert len(count) == 1
    btn.disabled = False
    touch = Touch(btn.center_x, btn.center_y)
    EventLoop.post_dispatch_input("begin", touch)
    touch.move((300/(Window.width-1), 300/(Window.height-1)))
    EventLoop.post_dispatch_input("update", touch)
    EventLoop.post_dispatch_input("end", touch)
    yield
    assert len(count) == 1 and btn.feedback == 0
    Window.remove_widget(btn)
    # IME composition is the stock Kivy path; this is not a real Android IME test.
    field = NoteField()
    field.text = ""
    field.window_on_textedit(Window, "a")
    field.window_on_textedit(Window, "á")
    field.window_on_textedit(Window, "")
    field.insert_text("á")
    yield
    assert field.text == "á", field.text
    field.select_all(); field.delete_selection(); field.insert_text("ação\nnoite")
    yield
    assert field.text == "ação\nnoite"
    from smoke_complements import exercise_complements
    yield from exercise_complements(app)
    from types import SimpleNamespace
    from vitalregistro.ui.style import style
    from unittest.mock import Mock
    import json
    app.start_record("saturacao")
    app.fields["spo2"].text = "97"
    app.fields["pulse"].text = "76"
    app.day_button.text = "01/01/2019"
    app.save_record()
    yield
    app.go_back()
    yield
    app.history_filters.select(["Pulso"])
    assert any(r.spo2 == 97 for r in app.history_filters.rows(app.repo, True))
    app.show_charts()
    app.filters.spinner.text = "Todos os registros"
    app.filters.select(["Saturação", "Pulso"])
    app.filters.toggle("Peso")
    assert app.filters.selected == ["Saturação", "Pulso"]
    app.scrolls["charts"].scroll_y = 0
    yield
    app.preference("dark")
    app.preference("sound")
    yield
    assert app.chart_count.color == style.fg and style.dark
    assert json.loads(style.path.read_text()) == {"dark":True, "sound":False}
    clip = style.clip
    style.clip = Mock()
    style.click()
    style.clip.play.assert_not_called()
    app.preference("sound")
    style.last = 0
    style.click()
    style.click()
    style.clip.play.assert_called_once()
    style.clip = clip
    chart = app.chart
    def finger(uid, dx):
        x,y = chart.to_window(chart.center_x+dx,chart.center_y)
        return SimpleNamespace(uid=uid, pos=(x,y), x=x, y=y)
    a,b = finger(1,-25),finger(2,25)
    assert chart.begin(a) and chart.begin(b)
    chart.move(finger(2,75),app.scrolls["charts"])
    chart.end(a)
    chart.end(b)
    assert chart.timeline.zoom > 1
    chart.reset()
    for _ in range(2):
        assert chart.begin(a) and chart.end(a)
    assert chart.timeline.zoom > 1
    chart.begin(a)
    chart.move(finger(1,-55),app.scrolls["charts"])
    chart.end(finger(1,-55))
    assert chart.timeline.offset > 0 and not chart.tooltip
    chart.reset()
    assert chart.timeline.zoom == 1 and not chart.timeline.offset
    print("V4 SMOKE: PASS", flush=True)
    print("V3 UI SMOKE: PASS (navigation, modals, fields/IME simulation, panels, UUID, axes, animation)", flush=True)


with tempfile.TemporaryDirectory() as folder:
    app = VitalRegistroApp(data_dir=folder)
    failures = []
    steps = exercise(app)
    def advance(_):
        try:
            next(steps)
            Clock.schedule_once(advance, .3)
        except StopIteration:
            app.stop()
        except Exception as exc:
            failures.append(exc)
            import traceback
            traceback.print_exc()
            app.stop()
    Clock.schedule_once(advance, 1)
    app.run()
    if failures:
        raise SystemExit(1)
