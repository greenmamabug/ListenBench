"""User-controlled Listen Notes browser session; no account API or cookie export."""
import os
import threading
from pathlib import Path
from urllib.parse import urlparse

from utils.paths import resolve_data_dir

_lock = threading.Lock()
_state = {'status': 'closed', 'selection': None, 'error': None}
_active = False


def status():
    with _lock:
        return dict(_state)


def _set(**values):
    with _lock:
        _state.update(values)


# Runs only in the user's Listen Notes tab. It sends selected public page/feed
# links, never form fields, cookies, passwords or browser storage.
SELECTOR_SCRIPT = r"""
(() => {
  if (!/(^|\.)listennotes\.com$/.test(location.hostname)) return;
  if (document.getElementById('listenbench-import')) return;
  const button = document.createElement('button');
  button.id = 'listenbench-import';
  button.textContent = '＋ Send podcast to ListenBench';
  Object.assign(button.style, {position:'fixed',bottom:'24px',right:'24px',zIndex:'2147483647',background:'#0d766b',color:'white',border:'0',borderRadius:'16px',padding:'16px 22px',font:'bold 15px system-ui',cursor:'pointer',boxShadow:'0 6px 24px #0003'});
  button.onclick = async () => {
    const feeds = new Set();
    document.querySelectorAll('a[href],link[href]').forEach(el => {
      const href = el.href || '';
      const label = ((el.textContent || '') + ' ' + (el.getAttribute('title') || '')).trim();
      if (/^https?:/.test(href) && (/rss|feed|xml/i.test(el.getAttribute('type') || '') || /\brss\b/i.test(label) || /(?:\/rss(?:\/|\?|$)|\.rss(?:\?|$)|\.xml(?:\?|$))/i.test(href))) feeds.add(href);
    });
    // Public structured page data sometimes contains RSS without a visible link.
    document.querySelectorAll('script[type="application/ld+json"],script#__NEXT_DATA__').forEach(el => {
      try {
        const walk = (value) => {
          if (!value || typeof value !== 'object') return;
          Object.entries(value).forEach(([key, item]) => {
            if (/^(rss|rssUrl|rss_url|feedUrl|feed_url)$/i.test(key) && typeof item === 'string' && /^https?:/.test(item)) feeds.add(item);
            else if (item && typeof item === 'object') walk(item);
          });
        };
        walk(JSON.parse(el.textContent));
      } catch (_) {}
    });
    await window.listenbenchSelect({url:location.href,title:document.title,feeds:[...feeds].slice(0,30)});
    button.textContent = feeds.size ? '✓ Sent — return to ListenBench' : 'No RSS link found — open the podcast page';
  };
  document.body.append(button);
})();
"""


def start():
    global _active
    with _lock:
        if _active:
            return dict(_state)
        _active = True
        _state.update(status='opening', selection=None, error=None)
    threading.Thread(target=_run, daemon=True, name='listennotes-browser').start()
    return status()


def _run():
    global _active
    try:
        from playwright.sync_api import sync_playwright
        profile = Path(resolve_data_dir()) / 'listennotes-browser-profile'
        profile.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as pw:
            options = {'user_data_dir': str(profile), 'headless': False, 'viewport': None}
            if os.name == 'nt':
                try:
                    context = pw.chromium.launch_persistent_context(channel='msedge', **options)
                except Exception:
                    context = pw.chromium.launch_persistent_context(channel='chrome', **options)
            else:
                context = pw.chromium.launch_persistent_context(executable_path='/usr/bin/chromium', **options)

            def selected(_source, value):
                if not isinstance(value, dict):
                    return
                host = urlparse(str(value.get('url', ''))).hostname or ''
                if host != 'listennotes.com' and not host.endswith('.listennotes.com'):
                    return
                feeds = [u for u in value.get('feeds', []) if isinstance(u, str) and urlparse(u).scheme in ('http', 'https')][:30]
                _set(selection={'title': str(value.get('title', 'Podcast'))[:500], 'url': value['url'], 'feeds': feeds}, error=None)

            context.expose_binding('listenbenchSelect', selected)
            context.add_init_script("window.addEventListener('DOMContentLoaded', () => {" + SELECTOR_SCRIPT + "});")
            page = context.pages[0] if context.pages else context.new_page()
            page.goto('https://www.listennotes.com/', wait_until='domcontentloaded', timeout=60000)
            _set(status='open')
            while context.pages:
                for tab in context.pages:
                    if 'listennotes.com' in tab.url:
                        try:
                            tab.evaluate(SELECTOR_SCRIPT)
                        except Exception:
                            pass
                try:
                    context.pages[0].wait_for_timeout(1000)
                except Exception:
                    break
            context.close()
        _set(status='closed')
    except Exception as exc:
        _set(status='error', error='Could not open the browser. Install Microsoft Edge or Google Chrome. ' + str(exc).splitlines()[0][:250])
    finally:
        with _lock:
            _active = False
