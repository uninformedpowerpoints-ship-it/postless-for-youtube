# Mozilla submission

Use [Mozilla’s Developer Hub](https://addons.mozilla.org/developers/) with a publisher account and [two-factor authentication](https://blog.mozilla.org/addons/2021/03/11/two-factor-authentication-required-for-extension-developers/). Check for an existing submission with the same extension ID before uploading.

1. Choose **Submit a New Add-on** and distribution **On this site**. Upload the tested ZIP from the [release](https://github.com/uninformedpowerpoints-ship-it/postless-for-youtube/releases/tag/v1.0.0).
2. There is no transformed source. The ZIP contains the readable JavaScript, CSS, HTML, SVG and manifest. The package uses Manifest V3 and declares [no data collection](https://extensionworkshop.com/documentation/develop/firefox-builtin-data-consent/).
3. Review the listing text and reviewer notes in [amo.json](amo.json). The proposed category is Photos, Music & Videos with Appearance. The default rights designation is All Rights Reserved. A [popup screenshot](switch.png) is included separately.
4. Check the public author identity, finish the listing and record the Mozilla review status. A GitHub ZIP alone cannot provide a permanent installation.

Alternatively, when Mozilla credentials have been configured locally as `WEB_EXT_API_KEY` and `WEB_EXT_API_SECRET`, submit the **same source revision** with the command below. Run only one submission method. Keep secrets out of the repository.

```sh
npx --yes web-ext@10.10.0 sign --channel=listed --source-dir extension --amo-metadata=docs/amo.json
```

Follow [Mozilla’s listing guide](https://extensionworkshop.com/documentation/publish/submitting-an-add-on/), [web-ext signing instructions](https://extensionworkshop.com/documentation/develop/getting-started-with-web-ext/) and [add-on policies](https://extensionworkshop.com/documentation/publish/add-on-policies/). After approval, verify the public listing and signed install, then link the listing from the README and release.
