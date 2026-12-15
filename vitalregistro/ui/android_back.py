"""Modern Android Back delivered to the same router as Kivy Escape."""
from android.runnable import run_on_ui_thread
from kivy.clock import Clock
from kivy.logger import Logger
from jnius import autoclass, PythonJavaClass, java_method


class BackBridge:
    listener = None

    def __init__(self, back):
        self.dispatch = Clock.create_trigger(lambda _: back(), 0)

    @run_on_ui_thread
    def register(self):
        try:
            if autoclass("android.os.Build$VERSION").SDK_INT < 33:
                return

            class Listener(PythonJavaClass):
                __javainterfaces__ = ["android/window/OnBackInvokedCallback"]

                @java_method("()V")
                def onBackInvoked(inner):
                    self.dispatch()

            activity = autoclass("org.kivy.android.PythonActivity").mActivity
            self.dispatcher = activity.getOnBackInvokedDispatcher()
            listener = Listener()
            self.dispatcher.registerOnBackInvokedCallback(0, listener)
            self.listener = listener
        except Exception:
            Logger.warning("VitalRegistro: Android Back callback unavailable, using Kivy keyboard")

    @run_on_ui_thread
    def unregister(self):
        if self.listener:
            self.dispatcher.unregisterOnBackInvokedCallback(self.listener)
            self.listener = None
