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
    feedback = NumericProperty(0)
    animations_enabled = True  # Set VitalButton.animations_enabled = False globally.

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(state=self._feedback, disabled=self._feedback)

    def _feedback(self, *_):
        Animation.cancel_all(self, "feedback")
        target = 1 if self.state == "down" and not self.disabled else 0
        if self.animations_enabled and not self.disabled:
            Animation(feedback=target, duration=.09 if target else .12, t="out_quad").start(self)
        else:
            self.feedback = target

    def on_touch_move(self, touch):
        result = super().on_touch_move(touch)
        if touch.grab_current is self:
            self.state = "down" if self.collide_point(*touch.pos) and not self.disabled else "normal"
        return result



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
                           foreground_color=(.06, .15, .29, 1),
                           background_normal="", background_active="",
                           background_color=(.94, .97, 1, 1))
        content.add_widget(viewer)
        popup = dialog("Observação completa", content, min(520, Window.height / dp(1) * .85))
        self.full_popup = popup
        popup.bind(on_dismiss=lambda *_: setattr(self, "full_popup", None))
        content.add_widget(button("Fechar", popup.dismiss))



class ChoiceOption(SpinnerOption):
    pass


class ChoiceSpinner(Spinner):
    """Keep the selection on the button; show only alternatives in its menu."""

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
                  background="", background_color=(.94, .97, 1, 1),
                  title_color=(.06, .15, .29, 1), separator_color=(.1, .4, .7, 1))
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
