# How Postless identifies posts

Checked December 23, 2026 UTC. The evidence below separates observations on public pages from simulated feeds.

## Where posts appear

[YouTube’s posts guide](https://support.google.com/youtube/answer/9409631?hl=en) describes the channel Posts tab, Home, Subscriptions and image posts in the Shorts feed. [YouTube’s Communities guide](https://support.google.com/youtube/answer/15739414?hl=en) also describes community-only posts in Watch Next. These locations can contain ordinary videos next to posts. A video link, poll, title or word like “Community” is insufficient evidence to remove a card.

Two existing Firefox tools, [Lean YouTube](https://addons.mozilla.org/en-US/firefox/addon/lean-youtube/) and [Simple YouTube](https://addons.mozilla.org/en-GB/firefox/addon/simple-youtube/), bundle post filtering with other controls. Postless confines its switch to community posts. A [reported Home feed filter](https://www.reddit.com/r/uBlockOrigin/comments/1svdr7y/to_block_youtube_community_posts_use_this_filter/) identifies post cells by the `is-post` attribute. Hiding the entire section when a single cell matches can remove neighboring recommendations. The test fixture includes that case.

## Browser observations and decisions

| Surface | Observed structure or source | Behavior |
| --- | --- | --- |
| [Channel home](https://www.youtube.com/@YouTube) | Desktop horizontal list with six compact `ytd-post-renderer` elements during inspection | Hide the matching cards. Collapse the shelf when the list contains only posts and loading controls. |
| [Channel Posts](https://www.youtube.com/@YouTube/posts) | `ytd-backstage-post-thread-renderer` with original and shared renderers | Hide the whole thread including media attachments. Keep the channel header and other tabs. |
| [Mobile Posts](https://m.youtube.com/@YouTube/posts) | `ytm-backstage-post-thread-renderer` followed by a pagination element in a lazy list | Suppress the post-only loading trigger. Otherwise the empty list can repeatedly fetch more hidden posts. In a short observation the count went from 86 before the change to 9 afterward. |
| Direct links from channel posts | A separate section holds comments. The mobile header repeats the text in its title. | Hide the post and mobile post heading, show an explanation, preserve replies and navigation. The browser tab title remains under YouTube’s control. |
| Channel tabs | Some tabs expose a translated `tab-title` without a link. Channel responses in 20 locales provided labels for the Posts destination. | Match known titles only in channel navigation. An unknown translation may leave the tab visible. Post-card filtering works independently of language. |
| Home and Subscriptions | Public reports and representative fixtures with marked and unmarked cells | Hide marked cells or cells containing a post renderer. Preserve mixed shelves, Shorts and feed pagination. |

The [declarative content script](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json/content_scripts) loads at document start. [Firefox storage events](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/storage/onChanged) update one attribute on the document root. [CSS relational selectors](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Selectors/:has) match newly added content without repeatedly scanning the page. No page elements are deleted and no click, scroll, navigation or playback events are intercepted.

## Release checks

- Firefox 162.0.1 on Windows, geckodriver 0.37.1, Selenium 4.55.0. The release ZIP was installed temporarily in fresh profiles. The tests compare the archive contents with the shipping files.
- Mozilla web-ext 10.10.0 lint completed with zero errors, warnings or notices.
- The [fixture suite](../tests/feed.html) checks 38 elements on each supported host. It covers mixed shelves, post notifications, video links mentioning posts, comment pagination, Shorts, ordinary search results and player controls. It checks dynamically appended and recycled cards, keyboard and pointer toggles across tabs, reload persistence, and excluded sites.
- Public desktop and mobile web layouts passed live checks for channel posts, direct links, the Videos page, search results and a watch-page player. The desktop channel shelf disappeared while video and Shorts shelves remained. Turning filtering off restored 10 desktop threads and 9 mobile threads during the run. Counts can change.

These checks used signed-out profiles. Personalized Home, Subscriptions, notification menus, member-only communities, image posts inside the Shorts player, physical Android devices and every YouTube experiment remain unverified. Mobile testing used desktop Firefox with a mobile user agent. Player checks verify the visible player element. They do not assert playback quality or uninterrupted streaming. YouTube may change its markup at any time.
