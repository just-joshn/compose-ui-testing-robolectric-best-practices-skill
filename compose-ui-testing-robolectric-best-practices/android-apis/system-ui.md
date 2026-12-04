# Android System UI

## Table of Contents

1. [Device tests](#device-tests)
2. [Predictive back](#predictive-back)
3. [Display cutouts](#display-cutouts)
4. [Related References](#related-references)
5. [Sources](#sources)

## Device tests

In summary, Robolectric provides enough fidelity to run most UI tests but some cases will still require device tests, for example those related to system UI like edge-to-edge or picture-in-picture, or when relying on unsupported features, like `WebView`.

## Predictive back

If you still use Android 13 or Android 14, you can test the back-to-home animation.

To test this animation, follow these steps:

1. On your device, go to **Settings \> System \> Developer options**.
2. Select **Predictive back animations**.
3. Launch your updated app, and use the back gesture to see it in action.

On Android 15 and later, this feature is enabled by default.

## Display cutouts

Be sure to test all of your app's screens and experiences. Test on devices with different types of cutouts, if possible. If you don't have a device with a cutout, you can simulate common cutout configurations on any device or emulator running Android 9 or higher by doing the following:

1. Enable **Developer options**.
2. In the **Developer options** screen, go to the **Drawing** section and select **Simulate a display with a cutout**.
3. Select the cutout type.

## Related References

- [Compose configuration overrides](../advanced/device-configuration.md)
- [Espresso and UiAutomator interoperability](../advanced/interoperability.md)

## Sources

- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/system/predictive-back-test
- https://developer.android.com/develop/ui/compose/system/test-cutouts
