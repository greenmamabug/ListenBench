import sys
import types

import listennotes_browser as browser


def test_browser_returns_selected_feed_without_credentials(monkeypatch, tmp_path):
    class Context:
        def __init__(self):
            self.pages = [self]
            self.url = 'https://www.listennotes.com/podcasts/example/'

        def expose_binding(self, name, callback):
            self.callback = callback

        def add_init_script(self, script):
            assert 'listenbenchSelect' in script

        def goto(self, *args, **kwargs):
            self.callback(None, {'url': self.url, 'title': 'Example', 'feeds': ['https://publisher.example/rss', 'javascript:bad']})
            self.pages = []

        def close(self):
            pass

    context = Context()
    launches = []

    def launch(**kwargs):
        launches.append(kwargs)
        return context

    class Playwright:
        def __enter__(self):
            return types.SimpleNamespace(chromium=types.SimpleNamespace(launch_persistent_context=launch))

        def __exit__(self, *args):
            pass

    monkeypatch.setitem(sys.modules, 'playwright', types.ModuleType('playwright'))
    monkeypatch.setitem(sys.modules, 'playwright.sync_api', types.SimpleNamespace(sync_playwright=Playwright))
    monkeypatch.setattr(browser, 'resolve_data_dir', lambda: tmp_path)
    browser._run()
    result = browser.status()
    assert result['status'] == 'closed'
    assert result['selection']['feeds'] == ['https://publisher.example/rss']
    assert launches[0]['user_data_dir'] == str(tmp_path / 'listennotes-browser-profile')
    assert launches[0]['headless'] is False


def test_start_reuses_existing_window(monkeypatch):
    monkeypatch.setattr(browser, '_active', True)
    monkeypatch.setattr(browser, '_state', {'status': 'open', 'selection': None, 'error': None})
    assert browser.start()['status'] == 'open'
