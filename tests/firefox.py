"""Exercise the unmodified release ZIP in a disposable Firefox profile."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import uuid
import zipfile

from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.support.ui import WebDriverWait


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = (ROOT / "tests/feed.html").read_text(encoding="utf-8")
FLAG = "data-postless-enabled"
THREAD = "ytd-backstage-post-thread-renderer,ytm-backstage-post-thread-renderer"
TABS = 'yt-tab-shape[tab-title="Posts"]'


@contextmanager
def firefox(archive, mobile=False):
    with zipfile.ZipFile(archive) as package:
        manifest = json.loads(package.read("manifest.json"))
        for filename in package.namelist():
            assert package.read(filename) == (ROOT / "extension" / filename).read_bytes(), filename
    extension_id = manifest["browser_specific_settings"]["gecko"]["id"]
    origin = str(uuid.uuid4())
    options = webdriver.FirefoxOptions()
    if os.environ.get("FIREFOX_BINARY"):
        options.binary_location = os.environ["FIREFOX_BINARY"]
    for arg in ("-headless", "-no-remote", "-new-instance"):
        options.add_argument(arg)
    options.enable_bidi = True
    options.page_load_strategy = "eager"
    options.set_preference("extensions.webextensions.uuids", json.dumps({extension_id: origin}))
    options.set_preference("media.autoplay.default", 5)
    options.set_preference("intl.accept_languages", "en-US, en")
    if mobile:
        options.set_preference("general.useragent.override",
                               "Mozilla/5.0 (Android 15; Mobile; rv:150.0) Gecko/150.0 Firefox/150.0")
    # Firefox requires this for WebDriver to open the extension's own popup URL.
    service = Service(executable_path=shutil.which("geckodriver"), service_args=["--allow-system-access"])
    with webdriver.Firefox(options=options, service=service) as driver:
        driver.set_page_load_timeout(35)
        driver.set_window_size(460 if mobile else 1400, 940)
        driver.install_web_extension(str(archive.resolve()), permanent=False)
        print("Firefox", driver.capabilities["browserVersion"], "mobile layout" if mobile else "desktop")
        yield driver, f"moz-extension://{origin}/popup.html"


def wait(driver, script, *args):
    return WebDriverWait(driver, 18, poll_frequency=0.15).until(
        lambda d: d.execute_script("return " + script, *args), message=f"{script} {args}")


def open_tab(driver, url):
    driver.switch_to.new_window("tab")
    driver.get(url)
    return driver.current_window_handle


def toggle(driver, popup, enabled, keyboard=False):
    driver.switch_to.window(popup)
    wait(driver, "document.querySelector('button:enabled') !== null")
    button = driver.find_element("css selector", '[role="switch"]')
    assert button.get_attribute("aria-checked") == str(not enabled).lower()
    if keyboard:
        button.send_keys(Keys.SPACE)
    else:
        button.click()
    wait(driver, "document.querySelector('[role=switch]').getAttribute('aria-checked') === arguments[0]",
         str(enabled).lower())
    assert driver.execute_script("return browser.storage.local.get(null)") == {"enabled": enabled}


def verify_feed(driver, enabled):
    wait(driver, "document.title === 'Postless test feed'")
    if enabled:
        wait(driver, "document.documentElement.hasAttribute(arguments[0])", FLAG)
    else:
        wait(driver, "!document.documentElement.hasAttribute(arguments[0])", FLAG)
    problems, count = driver.execute_script("""
        const cards = [...document.querySelectorAll('[data-keep],[data-hide]')];
        const mismatches = cards.filter(el => el.checkVisibility() !==
            (!arguments[0] || el.hasAttribute('data-keep')));
        return [mismatches.map(el => el.dataset.keep || el.dataset.hide), cards.length];
    """, enabled)
    assert count >= 38 and not problems, (driver.current_url, enabled, count, problems)
    return count


def fixtures(driver, popup_url):
    # WebDriver BiDi serves only synthetic pages for these URLs. Neither the
    # manifest nor the installed filter is patched for the test.
    def reply(request):
        request.provide_response(status=200, headers={"Content-Type": "text/html; charset=utf-8"},
                                 body=FIXTURE)

    driver.network.add_request_handler(["**/postless-test"], reply)
    pages = []
    for domain in ("www.youtube.com", "m.youtube.com", "youtube.com"):
        pages.append(open_tab(driver, f"https://{domain}/postless-test"))
        count = verify_feed(driver, True)
    print(f"PASS {count} checks on each of three YouTube hosts")
    driver.execute_script("""
        history.pushState({}, '', '/feed/subscriptions');
        const cell = document.createElement('ytd-rich-item-renderer');
        cell.id = 'recycled';
        cell.innerHTML = '<ytd-post-renderer>New</ytd-post-renderer>';
        document.body.append(cell);
    """)
    wait(driver, "!document.getElementById('recycled').checkVisibility()")
    driver.execute_script("document.getElementById('recycled').textContent = 'A new video'")
    wait(driver, "document.getElementById('recycled').checkVisibility()")
    driver.execute_script("document.getElementById('recycled').toggleAttribute('is-post')")
    wait(driver, "!document.getElementById('recycled').checkVisibility()")
    print("PASS in-page navigation, late insertion, cell reuse and post markers")
    popup = open_tab(driver, popup_url)
    toggle(driver, popup, False, keyboard=True)
    for page in pages:
        driver.switch_to.window(page)
        verify_feed(driver, False)
    driver.get("https://www.youtube.com/postless-test")
    verify_feed(driver, False)
    driver.switch_to.window(popup)
    driver.refresh()
    toggle(driver, popup, True)
    for page in pages:
        driver.switch_to.window(page)
        verify_feed(driver, True)
    print("PASS keyboard, mouse, restoration, cross-tab updates, persistence on reload")
    for scope in ("www.youtube.com/embed", "www.youtube.com/live_chat", "studio.youtube.com",
                  "music.youtube.com", "example.org"):
        driver.get(f"https://{scope}/postless-test")
        verify_feed(driver, False)
    driver.network.clear_request_handlers()
    print("PASS player embeds, live chat, Studio, Music and unrelated sites excluded")


def visible(driver, selector):
    return driver.execute_script("""
        return [...document.querySelectorAll(arguments[0])].filter(e => e.checkVisibility()).length;
    """, selector)


def live(driver, popup_url, mobile):
    host = "https://m.youtube.com" if mobile else "https://www.youtube.com"
    posts = open_tab(driver, host + "/@YouTube/posts")
    wait(driver, "document.querySelector(arguments[0]) !== null", THREAD)
    wait(driver, "document.querySelector(arguments[0]) !== null", TABS)
    wait(driver, "document.documentElement.hasAttribute(arguments[0])", FLAG)
    counts = (visible(driver, THREAD), visible(driver, TABS))
    assert counts == (0, 0), (driver.current_url, counts)
    assert visible(driver, 'yt-tab-shape[tab-title="Videos"]')
    container = ("ytm-item-section-renderer:has(ytm-backstage-post-thread-renderer)"
                 if mobile else "ytd-backstage-items")
    wait(driver, "getComputedStyle(document.querySelector(arguments[0]), '::before').content.includes('Postless')",
         container)
    if mobile:
        assert not visible(driver, container + " ytm-continuation-item-renderer")
    link = driver.execute_script("""return document.querySelector('a[href^="/post/"]').getAttribute('href')""")
    popup = open_tab(driver, popup_url)
    toggle(driver, popup, False)
    driver.switch_to.window(posts)
    wait(driver, "document.querySelector(arguments[0]).checkVisibility()", THREAD)
    assert visible(driver, TABS)
    assert driver.execute_script("""
        return getComputedStyle(document.querySelector(arguments[0]), '::before').content === 'none'
    """, container)
    print("PASS channel Posts tab and threads restored", visible(driver, THREAD))
    toggle(driver, popup, True)
    driver.switch_to.window(posts)
    assert not visible(driver, THREAD)
    driver.get(host + link)
    wait(driver, "document.querySelector(arguments[0]) !== null", THREAD)
    assert not visible(driver, THREAD)
    if mobile:
        wait(driver, "getComputedStyle(document.querySelector('h1.mobile-topbar-title')).visibility === 'hidden'")
        assert visible(driver, "ytm-home-logo")
        toggle(driver, popup, False)
        driver.switch_to.window(posts)
        wait(driver, "getComputedStyle(document.querySelector('h1.mobile-topbar-title')).visibility === 'visible'")
        toggle(driver, popup, True)
        driver.switch_to.window(posts)
    print("PASS direct post hidden")
    if not mobile:
        driver.get(host + "/@YouTube")
        wait(driver, "document.querySelector('ytd-shelf-renderer ytd-post-renderer') !== null")
        assert not visible(driver, "ytd-shelf-renderer:has(ytd-post-renderer)")
        assert visible(driver, "ytd-shelf-renderer yt-lockup-view-model")
        assert visible(driver, "ytd-reel-shelf-renderer")
        print("PASS channel post shelf hidden alongside visible videos and Shorts")
    for path, selector in [
        ("/@YouTube/videos", "ytm-video-with-context-renderer, ytm-compact-video-renderer, yt-lockup-view-model, ytm-video-renderer"),
        ("/results?search_query=how+to+cook+rice", "ytd-video-renderer, ytm-video-with-context-renderer, ytm-video-renderer"),
        ("/watch?v=aqz-KE-bpKQ", "#movie_player, #player-container-id, #player"),
    ]:
        driver.get(host + path)
        wait(driver, "[...document.querySelectorAll(arguments[0])].some(e => e.checkVisibility())", selector)
        print("PASS visible content on", path.split("?")[0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--live", action="store_true", help="Also visit public YouTube pages")
    args = parser.parse_args()
    with firefox(args.archive) as (driver, url):
        fixtures(driver, url)
        if args.live:
            live(driver, url, False)
    if args.live:
        with firefox(args.archive, mobile=True) as (driver, url):
            live(driver, url, True)
