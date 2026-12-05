# Device Configuration

## Table of Contents

1. [DeviceConfigurationOverride](#deviceconfigurationoverride)
2. [Available Overrides](#available-overrides)
3. [Override Patterns](#override-patterns)
4. [Robolectric Qualifiers](#robolectric-qualifiers)
5. [Changing device configuration](#changing-device-configuration)
6. [Responsive and gesture scenarios](#responsive-and-gesture-scenarios)
7. [Related References](#related-references)
8. [Sources](#sources)

## DeviceConfigurationOverride

Android apps need to adapt to many changing conditions: window sizes, locales, font sizes, dark and light themes, and more. Most of these conditions are derived from device-level values controlled by the user and exposed with the current `Configuration` instance. Testing different configurations directly in a test is difficult since the test must configure device-level properties.

`DeviceConfigurationOverride` is a test-only API that lets you simulate different device configurations in a localized way for the `@Composable` content under test.

Artifact: `androidx.compose.ui:ui-test`

Applies `DeviceConfigurationOverride` to the content under test to apply some configuration override.

This can be useful to locally test behavior in isolation that depends on properties that are normally device-wide, such as font scale, screen size and layout direction.

To apply a specific override, wrap the content under test in a call to the `DeviceConfigurationOverride()` top-level function, passing the override to apply as a parameter.

For example, the following code applies the `DeviceConfigurationOverride.ForcedSize()` override to change the density locally, forcing the `MyScreen` composable to be rendered in a large landscape window, even if the device the test is running on doesn't support that window size directly:

```kotlin
composeTestRule.setContent {
    DeviceConfigurationOverride(
        DeviceConfigurationOverride.ForcedSize(DpSize(1280.dp, 800.dp))
    ) {
        MyScreen() // Will be rendered in the space for 1280dp by 800dp without clipping.
    }
}
```

## Available Overrides

#### `DeviceConfigurationOverride.Companion.DarkMode`

A `DeviceConfigurationOverride` that overrides the dark mode or light mode theme for the contained content.

#### `DeviceConfigurationOverride.Companion.FontScale`

A `DeviceConfigurationOverride` that overrides the font scale for the contained content.

#### `@RequiresApi(value = 31)` `DeviceConfigurationOverride.Companion.FontWeightAdjustment`

A `DeviceConfigurationOverride` that overrides the font weight adjustment for the contained content.

#### `DeviceConfigurationOverride.Companion.ForcedSize`

A `DeviceConfigurationOverride` that overrides the available size for the contained content.

#### `DeviceConfigurationOverride.Companion.Keyboard`

A `DeviceConfigurationOverride` that overrides the current keyboard type.

#### `DeviceConfigurationOverride.Companion.LayoutDirection`

A `DeviceConfigurationOverride` that overrides the layout direction for the contained content.

#### `DeviceConfigurationOverride.Companion.Locales`

A `DeviceConfigurationOverride` that overrides the locales for the contained content.

#### `DeviceConfigurationOverride.Companion.Navigation`

A `DeviceConfigurationOverride` that overrides the current navigation type and whether it is hidden.

#### `DeviceConfigurationOverride.Companion.RoundScreen`

A `DeviceConfigurationOverride` that overrides whether the screen is round for the contained content.

#### `DeviceConfigurationOverride.Companion.Touchscreen`

A `DeviceConfigurationOverride` that overrides the current touchscreen type.

#### `DeviceConfigurationOverride.Companion.UiMode`

A `DeviceConfigurationOverride` that overrides the current ui mode type.

#### `DeviceConfigurationOverride.Companion.WindowInsets`

A `DeviceConfigurationOverride` that overrides the window insets for the contained content.

#### `DeviceConfigurationOverride.Companion.WindowSize`

A `DeviceConfigurationOverride` that overrides the window size for the contained content.

## Override Patterns

### Font Scale

A `DeviceConfigurationOverride` that overrides the font scale for the contained content.

```kotlin
DeviceConfigurationOverride(DeviceConfigurationOverride.FontScale(1.5f)) {
    MyScreen() // will be rendered with a larger than default font scale
}
```

### DeviceConfigurationOverride.then

To apply multiple overrides together, use `DeviceConfigurationOverride.then()`:

```kotlin
composeTestRule.setContent {
    DeviceConfigurationOverride(
        DeviceConfigurationOverride.FontScale(1.5f) then
            DeviceConfigurationOverride.FontWeightAdjustment(200)
    ) {
        Text(text = "text with increased scale and weight")
    }
}
```

Combines this override with the other override into a single override, by applying this override as the outer override first, then the other override as an inner override, and then the content.

### Locales

This will change resource resolution for the content under test, and also override the layout direction as specified by the locales.

```kotlin
DeviceConfigurationOverride(DeviceConfigurationOverride.Locales(LocaleList("es-ES"))) {
    MyScreen() // will be rendered with overridden locale
}
```

### Layout Direction

A `DeviceConfigurationOverride` that overrides the layout direction for the contained content.

```kotlin
DeviceConfigurationOverride(DeviceConfigurationOverride.LayoutDirection(LayoutDirection.Rtl)) {
    MyComponent() // will be rendered with a right-to-left layout direction
}
```

### Dark Mode

A `DeviceConfigurationOverride` that overrides the dark mode or light mode theme for the contained content. Inside the content under test, `isSystemInDarkTheme()` will return `isDarkMode`.

```kotlin
DeviceConfigurationOverride(DeviceConfigurationOverride.DarkMode(true)) {
    isSystemInDarkTheme() // will be true
}
```

### Forced Size and Window Size

A `DeviceConfigurationOverride` that overrides the available size for the contained content.

This is only suitable for tests, since this will override `LocalDensity` to ensure that the size is met (as opposed to `Modifier.requiredSize` which will result in clipping).

A `DeviceConfigurationOverride` that overrides the window size for the contained content.

Like ForcedSize, this is only suitable for tests, since this will override `LocalDensity` to ensure that the size is met (as opposed to `Modifier.requiredSize` which will result in clipping).

Unlike `ForcedSize`, this override will override `LocalWindowInfo` and `LocalConfiguration` on Android to reflect the requested size.

```kotlin
DeviceConfigurationOverride(DeviceConfigurationOverride.WindowSize(DpSize(1280.dp, 800.dp))) {
    MyScreen() // will be rendered with an apparent window size of 1280dp by 800dp without
    // clipping
}
```

## Robolectric Qualifiers

Robolectric makes it easy to simulate a variety of device configurations.

The Android device configuration can be specified using the qualifiers `@Config` argument:

```kotlin
@Test
@Config(qualifiers = "fr-rFR-w360dp-h640dp-xhdpi")
fun testItOnFrenchNexus5() {
}
```

The system's Configuration, Display and DisplayMetrics objects will all reflect the specified configuration, the locale will be set, and appropriate resources will be selected.

Specifying a resource qualifier is quite simple: simply add the desired qualifiers to the `@Config` annotation on your test case or test class, depending on whether you would like to change the resource qualifiers for the whole file, or simply one test.

### Default Values

For unspecified properties, Robolectric picks consistent values based on the properties that have been specified, or uses default values as follows:

| Property | Calculated value (if unspecified) | Default | Other rules |
| --- | --- | --- | --- |
| MCC and MNC | None | None |  |
| Language, region, and script (locale) | None | en-rUS |  |
| Layout direction | The locale’s layout direction | ldltr |  |
| Smallest width | The smallest of width and height | sw320dp |  |
| Width | If screen size is specified, the corresponding width as declared here | w320dp | If screen orientation is specified, width and height will be swapped as appropriate |
| Height | If screen size is specified, the corresponding height as declared here. If screen aspect is specified as long, the height is increased by 25%. | h470dp | If screen orientation is specified, width and height will be swapped as appropriate |
| Screen size | If height and width are specified, the corresponding screen size as declared here | normal |  |
| Screen aspect | If width and height are specified, long will be used if the ratio of height to width is at least 1.75 | notlong |  |
| Round screen | If UI mode is watch then round | notround |  |
| Wide color gamut | None | nowidecg |  |
| High dynamic range | None | lowdr |  |
| Screen orientation | If width and height are specified, port or land as appropriate | port |  |
| UI mode | None |  | normal, except this property isn't included in the qualifier list |
| Night mode | None | notnight |  |
| Screen pixel density | None | mdpi |  |
| Touchscreen type | None | finger |  |
| Keyboard availability | None | keyssoft |  |
| Primary text input method | None | nokeys |  |
| Navigation key availability | None | navhidden |  |
| Primary non-touch navigation method | None | nonav |  |
| Platform version |  |  | The SDK level currently active. Need not be specified. |

### Cumulative Qualifiers

By default, specifying qualifiers causes any previous specification of qualifiers to be ignored. For example, qualifiers at the test method level occlude qualifiers at the test class level. However, if the qualifiers config property starts with a + (plus sign), it is interpreted as an overlay to any higher-level qualifiers that have been specified:

```kotlin
@Config(qualifiers = "xlarge-port")
class MyTest {
  @Test
  fun testItWithXlargePort() {
    // Config is "xlarge-port"
  }

  @Test
  @Config(qualifiers = "+land")
  fun testItWithXlargeLand() {
    // Config is "xlarge-land"
  }

  @Test
  @Config(qualifiers = "land")
  fun testItWithLand() {
    // Config is "normal-land"
  }
}
```

Values for unspecified properties are calculated, and rules are applied, after all configs have been merged.

## Changing device configuration

The device configuration can be changed within a test using `RuntimeEnvironment.setQualifiers()`:

```kotlin
@Test
@Config(qualifiers = "+port")
fun testOrientationChange() {
  val controller = Robolectric.buildActivity(MyActivity::class)
  controller.setup()
  // assert that activity is in portrait mode
  RuntimeEnvironment.setQualifiers("+land")
  controller.configurationChange()
  // assert that activity is in landscape mode
}
```

The string parameter to `RuntimeEnvironment.setQualifiers()` has the same rules as `Config.qualifiers`.

Note that `RuntimeEnvironment.setQualifiers()` updates the system and application resources with the new configuration, but does not trigger any action on extant activities or other components. `ActivityController.configurationChange()` can be used to simulate the sequence of events that take place on a device when its configuration changes.

If the Activity is configured to handle the configuration changes, `ActivityController.configurationChange()` will call the Activity’s `onConfigurationChanged()` method. If not, `ActivityController` destroys and recreates the Activity.

### Simulating displays

Robolectric allows display properties to be changed during a test using setters on `ShadowDisplay`. Multiple displays can be simulated using APIs on `ShadowDisplayManager`.

## Responsive and gesture scenarios

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric), [Test different screen sizes](https://developer.android.com/training/testing/different-screens)

Choose compact, medium and expanded widths around the app's actual breakpoints, including values immediately either side. Assert navigation drawer versus persistent navigation, sheet selection and confirmation, and portrait and landscape layouts. Test configuration changes separately from initial configuration; screenshot comparisons can supplement semantic assertions but host rendering is not device pixel fidelity.

Use Compose touch input to exercise tap, swipe, long press, pinch and pull-to-refresh where the component supports them. Assert the resulting dialog, slide, zoom state, deletion affordance or refreshed content. Hold a fake response to observe loading before releasing it. Synthetic gestures test the app's handler, not hardware, system gestures or native browser behavior; cover those on devices. An override is not an emulated named phone or browser.

## Related References

- [Configuration](../core/configuration.md)
- [State Restoration Testing](../testing-patterns/state-restoration.md)
- [Visual Regression Testing](../testing-patterns/visual-regression.md)
- [Runtime Modes](../core/runtime-modes.md)

## Sources

- https://developer.android.com/develop/ui/compose/testing/common-patterns
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/DeviceConfigurationOverride
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/DeviceConfigurationOverride.Companion
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/DeviceConfigurationOverride.composable
- https://robolectric.org/device-configuration/
- https://robolectric.org/using-qualifiers/
- https://robolectric.org/androidx_test/
- https://robolectric.org/writing-a-test
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/training/testing/different-screens
