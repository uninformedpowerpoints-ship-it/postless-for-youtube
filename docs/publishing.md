# Mozilla submission

## Version 1.0.0

Mozilla accepted the [tested ZIP](https://github.com/uninformedpowerpoints-ship-it/postless-for-youtube/releases/tag/v1.0.0) for public review on December 26, 2026 UTC. Validation reported zero errors and zero warnings. The initial status was **Awaiting Review**. The [Firefox Add-ons page](https://addons.mozilla.org/firefox/addon/postless-for-youtube/) is the installation link once published.

- The submitted ZIP matches commit [5635713](https://github.com/uninformedpowerpoints-ship-it/postless-for-youtube/tree/563571398a5be3c32ea32bf620944c87d5cf0146/extension). Its SHA-256 is `57c64cfc6805e8cb0d0085f2d70e9a9816e5ad024b922e60f4bb045663950ec8`. Mozilla's signed XPI will have its own checksum.
- All JavaScript, CSS, HTML, SVG and manifest files are readable in the ZIP. There is no code transformation or separate source package. The manifest declares [no data collection](https://extensionworkshop.com/documentation/develop/firefox-builtin-data-consent/).
- The listing uses [the submitted text](amo.json), the [store icon](icon.png) rendered from [the extension icon](../extension/icon.svg) and a [Firefox popup screenshot](switch.png). It is free to use and listed under Appearance and Photos, Music & Videos with All Rights Reserved.

## Future releases

1. Check the [existing submission](https://addons.mozilla.org/en-US/developers/addon/postless-for-youtube/versions) in the Developer Hub before uploading. Use **Upload New Version** on the existing listing. Keep the extension ID unchanged.
2. Increment the manifest version and follow the [packaging and test steps](../README.md#verify-the-build). Submit the verified ZIP to the listed channel once.
3. Verify the published version, signed installation and toolbar switch in a fresh Firefox profile. Update the release notes with the public download link and test results.

See [Mozilla’s listing guide](https://extensionworkshop.com/documentation/publish/submitting-an-add-on/), [web-ext signing instructions](https://extensionworkshop.com/documentation/develop/getting-started-with-web-ext/) and [add-on policies](https://extensionworkshop.com/documentation/publish/add-on-policies/).
