import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from vitalregistro.external_links import GALLERY_URL, open_gallery


class ExternalLinksTests(unittest.TestCase):
    def test_desktop_fixed_url_only(self):
        result=Mock()
        with patch("webbrowser.open", return_value=True) as opened:
            open_gallery("win",result)
        opened.assert_called_once_with("https://www.galeria-2048.com.br/projetos/vital-registro/",new=2)
        result.assert_called_once_with(True)

    def test_desktop_no_browser_and_exception(self):
        for outcome in (False, OSError("no browser")):
            result=Mock()
            with patch("webbrowser.open", side_effect=outcome if isinstance(outcome,Exception) else None,
                       return_value=False):
                open_gallery("linux",result)
            result.assert_called_once_with(False)

    def android(self, failure=False):
        intent=Mock()
        Intent=Mock(return_value=intent)
        Intent.ACTION_VIEW="VIEW"; Intent.CATEGORY_BROWSABLE="BROWSABLE"
        Uri=Mock(); Uri.parse.return_value="fixed-uri"
        activity=Mock()
        if failure:
            activity.startActivity.side_effect=RuntimeError("ActivityNotFound")
        classes={"android.content.Intent":Intent,"android.net.Uri":Uri,
                 "org.kivy.android.PythonActivity":SimpleNamespace(mActivity=activity)}
        modules={"android":SimpleNamespace(),
                 "android.runnable":SimpleNamespace(run_on_ui_thread=lambda fn:fn),
                 "jnius":SimpleNamespace(autoclass=lambda name:classes[name])}
        result=Mock()
        with patch.dict("sys.modules",modules):
            open_gallery("android",result)
        return result,Intent,Uri,activity,intent

    def test_android_handoff_no_personal_extras(self):
        result,Intent,Uri,activity,intent=self.android()
        result.assert_called_once_with(True)
        Uri.parse.assert_called_once_with(GALLERY_URL)
        Intent.assert_called_once_with("VIEW","fixed-uri")
        intent.addCategory.assert_called_once_with("BROWSABLE")
        intent.putExtra.assert_not_called()
        activity.startActivity.assert_called_once_with(intent)

    def test_android_unavailable_is_reported(self):
        result,*_=self.android(True)
        result.assert_called_once_with(False)
