from .style import style
from kivy.utils import platform
from kivy.properties import BooleanProperty, NumericProperty
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.text import Label as CoreLabel
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.metrics import dp


class VitalButton(Button):
    primary = BooleanProperty(False)
    hovered = BooleanProperty(False)
    feedback = NumericProperty(0)
    animations_enabled = True  # Set VitalButton.animations_enabled = False globally.

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if platform != "android":
            Window.bind(mouse_pos=self.hover)
        self.bind(state=self._feedback, disabled=self._feedback)

    def hover(self, window, pos):
        self.hovered = bool(self.parent and not self.disabled and self.collide_point(*self.to_widget(*pos)))

    def on_press(self):
        if not self.disabled:
            style.click()

    def _feedback(self, *_):
        Animation.cancel_all(self, "feedback")
        target = 1 if self.state == "down" and not self.disabled else 0
        if self.animations_enabled and not self.disabled and not target:
            Animation(feedback=target, duration=.12, t="out_quad").start(self)
        else:
            self.feedback = target

    def on_touch_move(self, touch):
        result = super().on_touch_move(touch)
        if touch.grab_current is self:
            self.state = "down" if self.collide_point(*touch.pos) and not self.disabled else "normal"
        return result



class IconButton(VitalButton):
    def __init__(self, kind, callback):
        super().__init__(size_hint_x=None, width=dp(44), height=dp(44))
        self.kind = kind
        self.bind(pos=self.paint, size=self.paint, on_release=lambda *_: callback())
        style.bind(sound=self.paint, fg=self.paint)
        self.paint()

    def paint(self, *_):
        from kivy.graphics import Color, Line, Ellipse
        canvas = self.canvas.after
        canvas.clear()
        x,y = self.center
        def stroke(*coords):
            Line(points=[(x if i%2==0 else y)+dp(v) for i,v in enumerate(coords)], width=dp(1.15))
        with canvas:
            Color(*style.fg)
            if self.kind == "home":
                stroke(-11,0,0,10,11,0)
                stroke(-8,1,-8,-9,-2,-9,-2,-3,2,-3,2,-9,8,-9,8,1)
            elif self.kind == "sound":
                stroke(-10,4,-6,4,0,9,0,-9,-6,-4,-10,-4,-10,4)
                if style.sound:
                    for r in (5,9):
                        Line(circle=(x,y,dp(r),35,145),width=dp(1))
                else:
                    stroke(-10,10,10,-10)
            elif style.dark:
                import math
                Line(circle=(x,y,dp(5)),width=dp(1))
                for i in range(8):
                    a = i*math.pi/4
                    stroke(*(v*r for r in (8,11) for v in (math.cos(a),math.sin(a))))
            else:
                stroke(3,10,-3,9,-8,5,-10,0,-8,-6,-3,-9,4,-9,9,-4,10,0,
                       6,-2,1,-1,-2,3,-1,7,3,10)


class ExternalLinkButton(VitalButton):
    """External-link arrow is drawn in KV, independent of font glyph coverage."""
    pass


class BodyLabel(Label):
    pass


class Field(TextInput):
    pass


class NoteField(Field):
    def __init__(self, **kwargs):
        kwargs.update(input_type="text", keyboard_suggestions=True, input_filter=None,
                      multiline=True, readonly=False, write_tab=False)
        super().__init__(**kwargs)


class NumericField(Field):
    def __init__(self, decimal=False, **kwargs):
        kwargs.update(input_type="number", keyboard_suggestions=False, multiline=False,
                      input_filter=None if decimal else "int")
        super().__init__(**kwargs)


class ManagedPopup(Popup):
    """Delegate Escape/Android Back to the same router as the visual button."""
    def _handle_keyboard(self, *_):
        return False


class NotePreview(BoxLayout):
    """Three rendered lines; full unchanged text in a bounded scrollable dialog."""
    def __init__(self, note, **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None, spacing=dp(4), **kwargs)
        self.note = note
        self.overflow = False
        self.full_popup = None
        self.label = BodyLabel(font_size="14sp")
        self.more = button("Ver mais", self.open_full)
        self._trigger = Clock.create_trigger(self.refresh)
        self.bind(width=self._trigger, minimum_height=self.setter("height"))
        self._trigger()

    def refresh(self, *_):
        self.clear_widgets()
        if not self.note:
            self.height = 0
            return
        text = "Observação: " + self.note
        width = max(dp(20), self.width - dp(8))
        def measure(value):
            core = CoreLabel(text=value, font_size=self.label.font_size, text_size=(width, None))
            # Measure without allocating a potentially enormous GPU texture.
            return core.render()[1]
        line_height = measure("Ag")
        limit = 3 * line_height
        self.overflow = measure(text) > limit
        if self.overflow:
            low, high = 0, len(text)
            while low < high:
                mid = (low + high + 1) // 2
                if measure(text[:mid] + "…") <= limit:
                    low = mid
                else:
                    high = mid - 1
            text = text[:low] + "…"
        self.label.text = text
        self.label.text_size = (width, None)
        self.label.texture_update()
        self.label.height = max(dp(24), self.label.texture_size[1] + dp(12))
        self.add_widget(self.label)
        if self.overflow:
            self.add_widget(self.more)
        self.height = self.minimum_height

    def open_full(self):
        if self.full_popup is not None:
            return
        content = BoxLayout(orientation="vertical", spacing=dp(8))
        # TextInput renders visible lines separately, including 5000 newline notes.
        # Read-only managed keyboard keeps this a scroll/select/copy viewer.
        viewer = TextInput(text=self.note, readonly=True, multiline=True,
                           keyboard_mode="managed", font_size="16sp",
                           foreground_color=style.fg,
                           background_normal="", background_active="",
                           background_color=style.panel)
        content.add_widget(viewer)
        popup = dialog("Observação completa", content, min(520, Window.height / dp(1) * .85))
        self.full_popup = popup
        popup.bind(on_dismiss=lambda *_: setattr(self, "full_popup", None))
        content.add_widget(button("Fechar", popup.dismiss))



class ChoiceOption(SpinnerOption):
    def on_press(self):
        style.click()


class ChoiceSpinner(Spinner):
    """Keep the selection on the button and show alternatives in its menu."""

    def on_press(self):
        style.click()

    def __init__(self, **kwargs):
        kwargs.setdefault("option_cls", ChoiceOption)
        super().__init__(**kwargs)
        self.bind(text=self._update_dropdown)

    def _update_dropdown(self, *_):
        super()._update_dropdown()
        if self._dropdown:
            for option in list(self._dropdown.container.children):
                if option.text == self.text:
                    self._dropdown.container.remove_widget(option)


def button(text, callback, primary=False):
    item = VitalButton(text=text, primary=primary)
    item.bind(on_release=lambda *_: callback())
    return item


def column():
    layout = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    layout.bind(minimum_height=layout.setter("height"))
    return layout


def dialog(title, content, height=340):
    popup = ManagedPopup(title=title, content=content, size_hint=(.94, None), height=dp(height),
                  background="", background_color=style.panel,
                  title_color=style.fg, separator_color=style.accent)
    popup.open()
    return popup


def _wheel_dialog(title, wheel, callback):
    from kivy.core.window import Window
    content = BoxLayout(orientation="vertical", spacing=dp(8))
    content.add_widget(BodyLabel(text="Role as colunas. O valor central fica destacado.", font_size="14sp"))
    content.add_widget(wheel)
    popup = dialog(title, content, min(460, Window.height / dp(1) * .88))

    def confirm():
        callback(wheel.value())
        popup.dismiss()
    content.add_widget(button("Confirmar", confirm, True))
    content.add_widget(button("Cancelar", popup.dismiss))
    return popup


def date_picker(value, callback):
    from .wheels import DateWheelPicker
    return _wheel_dialog("Data da medição", DateWheelPicker(value), callback)


def time_picker(value, callback):
    from .wheels import TimeWheelPicker
    return _wheel_dialog("Horário da medição", TimeWheelPicker(value), callback)
