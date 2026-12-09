"""Voluntary handoff of a fixed public URL. No records or identifiers accepted."""
GALLERY_URL = "https://www.galeria-2048.com.br/projetos/vital-registro/"


def open_gallery(platform, completed):
    """Report browser launch, not page loading. Android callback runs on UI thread."""
    if platform != "android":
        import webbrowser
        try:
            opened = bool(webbrowser.open(GALLERY_URL, new=2))
        except Exception:
            opened = False
        completed(opened)
        return
    try:
        from android.runnable import run_on_ui_thread

        @run_on_ui_thread
        def launch():
            try:
                from jnius import autoclass
                Intent = autoclass("android.content.Intent")
                Uri = autoclass("android.net.Uri")
                activity = autoclass("org.kivy.android.PythonActivity").mActivity
                intent = Intent(Intent.ACTION_VIEW, Uri.parse(GALLERY_URL))
                intent.addCategory(Intent.CATEGORY_BROWSABLE)
                activity.startActivity(intent)
            except Exception:
                completed(False)
            else:
                completed(True)
        launch()
    except Exception:
        completed(False)
