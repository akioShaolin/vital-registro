"""Additional generator used by smoke_v3; never launches a real browser."""
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch
from kivy.core.window import Window
from kivy.uix.modalview import ModalView
from vitalregistro.models import Measurement
from vitalregistro.periods import CUSTOM, PRESETS
from vitalregistro.ui.wheels import DateWheelPicker


def exercise_complements(app):
    # Existing smoke leaves the repository empty.
    for kind, fields in [("pressao",dict(systolic=120,diastolic=80,pulse=70)),
                         ("peso",dict(weight=Decimal("70.5"))),
                         ("glicemia",dict(glucose=96,context="jejum"))]:
        for moment in [datetime(2024,2,29),datetime(2024,2,29,23,59),datetime(2024,3,1)]:
            app.repo.create(Measurement(moment,kind,**fields))
    app.filters.spinner.text="Todos os registros"
    app.filters.select(["Pressão"])
    app.show_charts()
    yield
    before=list(app.chart.records)
    app.filters.spinner.text=CUSTOM
    yield
    editor=app.filters.editor
    assert editor is not None and app.filters.spinner.text=="Todos os registros"
    Window.screenshot(name="runtime/v3-period-editor.png")
    editor.start=date(2024,2,29); editor.end=date(2024,2,29); editor.refresh()
    # Real date wheel is reused; Back dismisses it before the range dialog.
    editor.pick("start")
    yield
    assert any(isinstance(w,DateWheelPicker) for child in Window.children for w in child.walk())
    Window.dispatch("on_keyboard",27,0,"",[])
    yield
    assert app.filters.editor is editor
    editor.popup.dismiss()
    yield
    assert app.filters.editor is None and app.chart.records==before
    assert app.filters.spinner.text=="Todos os registros"
    app.filters.spinner.text=CUSTOM
    yield
    editor=app.filters.editor
    editor.start=date(2024,3,1); editor.end=date(2024,2,29); editor.apply()
    assert "inicial" in editor.error.text and app.chart.records==before
    editor.start=date(2024,2,29); editor.apply()
    yield
    assert app.filters.spinner.text==CUSTOM and len(app.chart.records)==2
    assert "29/02/2024" in app.filters.range.children[0].text
    yield
    Window.screenshot(name="runtime/v3-period-applied.png")
    saved=app.filters.state.bounds()
    for metric in ("Pressão","Pulso","Peso","Glicemia"):
        app.filters.select([metric])
        yield
        assert app.filters.state.bounds()==saved and app.filters.spinner.text==CUSTOM
        assert len(app.chart.records)==2 and app.chart_count.text.startswith("2 registro")
    app.filters.edit()
    yield
    editor=app.filters.editor
    editor.start=date(2024,3,1);editor.end=date(2024,3,1);editor.apply()
    yield
    assert len(app.chart.records)==1
    app.filters.edit()
    yield
    editor=app.filters.editor
    editor.start=date(2023,1,1);editor.end=date(2023,1,1);editor.apply()
    yield
    assert app.chart.records==[] and app.chart.points==[]
    saved=app.filters.state.custom
    app.filters.edit()
    yield
    Window.dispatch("on_keyboard",27,0,"",[])
    yield
    assert app.filters.state.custom==saved and app.filters.spinner.text==CUSTOM
    for name in PRESETS:
        app.filters.spinner.text=name
        yield
        assert app.filters.state.selected==name and not app.filters.range.children
    assert len(app.chart.records)==3
    # No browser activity during construction/navigation. Only explicit button action.
    with patch("vitalregistro.app.open_gallery") as launch:
        app.navigate("home")
        yield
        app.scrolls["home"].scroll_y = 0
        yield
        Window.screenshot(name="runtime/v3-gallery-link.png")
        launch.assert_not_called()
        app.gallery_link.dispatch("on_release")
        assert app.gallery_busy and app.gallery_link.disabled
        app.open_gallery_link()
        launch.assert_called_once()
        launch.call_args.args[1](False)
        yield
        assert not app.gallery_busy and not app.gallery_link.disabled
        assert any("Não foi possível abrir" in getattr(w,"text","")
                   for child in Window.children for w in child.walk())
        app.go_back()
        yield
        app.gallery_link.dispatch("on_release")
        launch.call_args.args[1](True)
        yield
        assert not app.gallery_busy and not any(isinstance(w,ModalView) for w in Window.children)
    print("COMPLEMENTS SMOKE: PASS (range apply/cancel/wheels/metrics, browser handoff mocks)",flush=True)
