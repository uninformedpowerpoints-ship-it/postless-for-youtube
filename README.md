# Postless for YouTube

Hide YouTube community posts with a single Firefox switch. Filtering starts on. Turn **Hide community posts** off to bring the posts back in every open YouTube tab, without refreshing or losing your place.

<img src="docs/switch.png" width="312" alt="Firefox popup with Hide community posts switched on">

## Install in Firefox

Version 1.0.0 was submitted to Mozilla on December 26, 2026 UTC. The [Firefox Add-ons listing](https://addons.mozilla.org/firefox/addon/postless-for-youtube/) becomes available after approval. Choose **Add to Firefox** there for a signed installation and automatic updates.

### Temporary testing

The [1.0.0 preview ZIP](https://github.com/uninformedpowerpoints-ship-it/postless-for-youtube/releases/download/v1.0.0/postless_for_youtube-1.0.0.zip) is unsigned. You can try it in desktop Firefox while Mozilla reviews the submission.

1. Download the ZIP and open `about:debugging#/runtime/this-firefox` in desktop Firefox 140 or later.
2. Click **Load Temporary Add-on** and select the ZIP. If using a checkout, select [extension/manifest.json](extension/manifest.json).
3. Reload any YouTube tabs that were already open. Find **Postless for YouTube** in the Extensions menu. Open its switch with the mouse or press Space with the switch focused.

Firefox removes temporary extensions on restart. See [Mozilla’s temporary installation instructions](https://extensionworkshop.com/documentation/develop/temporary-installation-in-firefox/).

## What changes

- Post cards, poll and image posts, shared posts, and dedicated post shelves disappear. Mixed shelves keep their videos. The filter also hides recognized channel Posts and Community tabs.
- A direct post link shows a short explanation in place of the post. The original link remains usable and switching the filter off reveals the content. Comments remain available.
- Videos, Shorts, live streams, playlists, search results and video comments keep their usual controls. The extension leaves Studio, YouTube Music, embedded players and live chat alone.

Postless filters the page in your browser. It leaves your subscriptions, recommendation settings, notification preferences and the native YouTube app unchanged. YouTube can still load data for hidden posts. New layouts or translated tab labels may need updates. [Report a missed post or hidden video](https://github.com/uninformedpowerpoints-ship-it/postless-for-youtube/issues) with the page type, layout and Firefox version. Please omit private information.

## Privacy

The extension stores one on/off preference in Firefox local storage. It has no analytics, network requests, remote code, advertising, background process or account access. Its content script runs only on HTTPS pages at `www.youtube.com`, `youtube.com` and `m.youtube.com`, with embed and live chat paths excluded. The source in [extension](extension/) is exactly what ships in the archive.

## Verify the build

From the project root, use Node.js 24 with npm and Python 3.12 with a recent Firefox and geckodriver on PATH. The extension itself has no dependencies. The tools below are for packaging and testing.

```sh
npx --yes web-ext@10.10.0 lint --source-dir extension --warnings-as-errors
npx --yes web-ext@10.10.0 build --source-dir extension --artifacts-dir dist --overwrite-dest
python -m pip install selenium==4.55.0
python tests/firefox.py dist/postless_for_youtube-1.0.0.zip
python tests/firefox.py dist/postless_for_youtube-1.0.0.zip --live
```

The default tests serve local fixtures through WebDriver in an isolated Firefox profile. The optional live checks visit public YouTube pages and use a mobile user agent to check the mobile site. Set `FIREFOX_BINARY` if Firefox is outside its default location.

See [research and test results](docs/verification.md) and [Mozilla submission instructions](docs/publishing.md).

Independent extension. No affiliation with YouTube, Google or Mozilla.
