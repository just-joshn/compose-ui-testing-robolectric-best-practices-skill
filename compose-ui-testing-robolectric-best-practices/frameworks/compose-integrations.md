# Compose Integrations

## Table of Contents

1. [Navigation Compose](#navigation-compose)
2. [Hilt](#hilt)
3. [Glance](#glance)
4. [A2UI](#a2ui)
5. [Further integration guidance](#further-integration-guidance)
6. [Related References](#related-references)
7. [Sources](#sources)

## Navigation Compose

Decouple the navigation code from your composable destinations to enable testing each composable in isolation, separate from the `NavHost` composable.

The level of indirection provided by the `composable` lambda is what lets you separate your Navigation code from the composable itself. This works in two directions:

- Pass only parsed arguments into your composable
- Pass lambdas that should be triggered by the composable to navigate, rather than the `NavController` itself.

For example, a `ProfileScreen` composable that takes in a `userId` as input and allows users to navigate to a friend's profile page might have the signature of:

```kotlin
@Composable
fun ProfileScreen(
    userId: String,
    navigateToFriendProfile: (friendUserId: String) -> Unit
) {
 ...
}
```

This way, the `ProfileScreen` composable works independently from Navigation, allowing it to be tested independently. The `composable` lambda would encapsulate the minimal logic needed to bridge the gap between the Navigation APIs and your composable:

```kotlin
@Serializable data class Profile(id: String)

composable<Profile> { backStackEntry ->
    val profile = backStackEntry.toRoute<Profile>()
    ProfileScreen(userId = profile.id) { friendUserId ->
        navController.navigate(route = Profile(id = friendUserId))
    }
}
```

It is recommended to write tests that cover your app navigation requirements by testing the `NavHost`, navigation actions passed to your composables as well as your individual screen composables.

### Testing the `NavHost`

To begin testing your `NavHost` , add the following navigation-testing dependency:

```groovy
dependencies {
// ...
  androidTestImplementation "androidx.navigation:navigation-testing:$navigationVersion"
  // ...
}
```

Wrap your app's `NavHost` in a composable which accepts a `NavHostController` as a parameter.

```kotlin
@Composable
fun AppNavHost(navController: NavHostController){
  NavHost(navController = navController){ ... }
}
```

Now you can test `AppNavHost` and all the navigation logic defined inside `NavHost` by passing an instance of the navigation testing artifact `TestNavHostController`. A UI test that verifies the start destination of your app and `NavHost` would look like this:

```kotlin
class NavigationTest {

    @get:Rule
    val composeTestRule = createComposeRule()
    lateinit var navController: TestNavHostController

    @Before
    fun setupAppNavHost() {
        composeTestRule.setContent {
            navController = TestNavHostController(LocalContext.current)
            navController.navigatorProvider.addNavigator(ComposeNavigator())
            AppNavHost(navController = navController)
        }
    }

    // Unit test
    @Test
    fun appNavHost_verifyStartDestination() {
        composeTestRule
            .onNodeWithContentDescription("Start Screen")
            .assertIsDisplayed()
    }
}
```

### Testing navigation actions

You can test your navigation implementation in multiple ways, by performing clicks on the UI elements and then either verifying the displayed destination or by comparing the expected route against the current route.

As you want to test your concrete app's implementation, clicks on the UI are preferable.

You also can use the `navController` to check your assertions by comparing the current route to the expected one, using `navController`'s `currentBackStackEntry`:

```kotlin
@Test
fun appNavHost_clickAllProfiles_navigateToProfiles() {
    composeTestRule.onNodeWithContentDescription("All Profiles")
        .performScrollTo()
        .performClick()

    assertTrue(navController.currentBackStackEntry?.destination?.hasRoute<Profile>() ?: false)
}
```

## Hilt

To use Hilt in your tests, include the `hilt-android-testing` dependency in your project:

```groovy
// For local unit tests
testImplementation 'com.google.dagger:hilt-android-testing:2.61'
kspTest 'com.google.dagger:hilt-compiler:2.61'
```

Note: If you use Jetpack integrations (like `hilt-navigation-compose` to obtain a ViewModel through `hiltViewModel()`), you must also add their annotation processors to your test dependencies.

### UI Test Setup

You must annotate any UI test that uses Hilt with `@HiltAndroidTest`. This annotation is responsible for generating the Hilt components for each test.

Also, you need to add the `HiltAndroidRule` to the test class.

### Set the Test Application in Robolectric Tests

For Robolectric tests, the application can be set either locally using `@Config` or globally using `robolectric.properties`. For Hilt tests, the application must either be `HiltTestApplication` or one of Hilt’s custom test applications.

#### Using `@Config`

The Hilt application class can be set locally using `@Config`. To set the application, just annotate the test (or test method) with `@Config` and set the value of the annotation to the desired application class.

```java
@HiltAndroidTest
@Config(application = HiltTestApplication.class)
public class FooTest {...}
```

```kotlin
@HiltAndroidTest
@Config(application = HiltTestApplication::class)
class FooTest {...}
```

#### Using `robolectric.properties`

The Hilt application class can be set globally using the `robolectric.properties` file. To set the application, just create the `robolectric.properties` file in the appropriate resources package, and set the Hilt test application class.

```properties
application=dagger.hilt.android.testing.HiltTestApplication
```

This approach can be useful when a test needs to run in both Robolectric and Android instrumentation environments, since the `@Config` annotation cannot be used with Android instrumentation tests.

### Inject Types in Instrumented Tests

To inject types into a test, use `@Inject` for field injection. To tell Hilt to populate the `@Inject` fields, call `hiltRule.inject()`.

To let Hilt inject dependencies, you must create an empty activity named `HiltTestActivity` in your `androidTest` source set and annotate it with `@AndroidEntryPoint`. `createAndroidComposeRule` then uses this activity as the host for your composable content.

See the following example of an instrumented test:

```kotlin
@HiltAndroidTest
class SettingsScreenTest {

    @get:Rule(order = 0)
    val hiltRule = HiltAndroidRule(this)

    @get:Rule(order = 1)
    val composeRule = createAndroidComposeRule<HiltTestActivity>()

    @Inject
    lateinit var analyticsAdapter: AnalyticsAdapter

    @Before
    fun init() {
        hiltRule.inject()
    }

    @Test
    fun settingsScreen_showsTitle() {
        composeRule.setContent {
            SettingsScreen()
        }
        composeRule.onNodeWithText("Settings").assertIsDisplayed()
        // analyticsRepository is available here.
    }
}
```

## Glance

The Glance unit test API lets you test your Glance code without inflating views or needing a UI automator.

The test doesn't render the composables under test, so it doesn't let you perform clicks. Instead, it uses matchers, which let you perform assertions on actions in clickables such as starting a service or activity.

```groovy
// Other Glance and Compose runtime dependencies.
...
testImplementation 'androidx.glance:glance-testing:1.2.0'
testImplementation 'androidx.glance:glance-appwidget-testing:1.2.0'
...
// You may include additional dependencies, such as Robolectric, if your test
// needs to set a LocalContext.
```

You can target a test Composable with `provideComposable` and run your unit tests on one or multiple Glance nodes with `onNode` or `onAllNodes` respectively.

```kotlin
private const val FAKE_HEADLINE = "EXTRA! EXTRA! READ ALL ABOUT IT!"

class MyGlanceComposableTest {
    @Test
    fun myNewsItemComposable_largeSize_hasHeadline() = runGlanceAppWidgetUnitTest {
        // Set the composable to test
        provideComposable {
            MyNewsItemComposable(FAKE_HEADLINE)
        }

        // Perform assertions
        onNode(hasTestTag("headline"))
            .assertHasText(FAKE_HEADLINE)
    }


    @Composable
    fun MyNewsItemComposable(headline: String) {
        Row {
            Text(
                text = headline,
                modifier = GlanceModifier.semantics { testTag = "headline" },
            )
        }
    }
}
```

If your composable function reads context using the `LocalContext.current()` method, you must set a context using `setContext()`. Otherwise, this step is optional.

You can use any JVM-based Android unit testing framework, such as Robolectric, to provide the context.

## A2UI

The `androidx.a2ui.compose:compose-ui-testing` testing library provides testing APIs that use a controller pattern idiomatic to Jetpack testing libraries, such as Navigation's `TestNavHostController`.

The testing APIs simplify test setup while provisioning real `A2uiMessageProcessor` instances, running their coroutines bound to the Compose test environment.

You can verify that an individual component resolves its data, dispatches actions, and renders correctly within your design system theme:

```kotlin
@Test
fun button_resolvesStubChildAndDispatchesAction() = runComposeUiTest {
    // 1. Create the test controller
    val controller = A2uiTestController(
        // Provide a catalog containing the component under test
        catalog = CustomComponentCatalog,
        // Configure the component under test with concrete properties
        initialComponents = listOf(
            A2uiComponentPayload(
                id = "root",
                type = "Button",
                properties = mapOf(
                    "child" to "btn_text",
                    "variant" to "primary",
                    "action" to mapOf(
                        "event" to mapOf(
                            "name" to "submit_form",
                            "context" to mapOf("username" to mapOf("path" to "/user/name")),
                        ),
                    ),
                ),
            ),
            A2uiComponentPayload("btn_text"),
        ),
        // Stub the required child component
        componentStubs = listOf(
            A2uiComponentStub.withId("btn_text") { _, modifier ->
                Text("Submit", modifier = modifier)
            },
        ),
        // Provide initial dynamic data
        initialData = mapOf("user" to mapOf("name" to "Test User")),
    )

    // 2. Start background processing and initialize the surface
    val surface = controller.start()

    // 3. Mount the UI
    setContent {
        A2uiTestSurface(surface)
    }

    // 4. Interact using standard Compose UI semantics
    onNodeWithText("Submit").performClick()

    // 5. Wait for Compose and A2UI background processes to settle
    waitForIdle()
    controller.waitForIdle()

    // 6. Assert outbound actions were correctly evaluated and intercepted
    val action = controller.dispatchedActions.single() as A2uiEventAction
    assertEquals("submit_form", action.eventName)
    assertEquals("Test User", action.context["username"])
}
```

## Further integration guidance

Sources: [Testing Navigation Compose](https://developer.android.com/develop/ui/compose/navigation#testing), [Hilt testing](https://developer.android.com/training/dependency-injection/hilt-testing), [Glance testing](https://developer.android.com/develop/ui/compose/glance/testing)

For graph routes, back stack, deep links and test-layer boundaries, see [Navigation Compose testing](navigation.md). For state, lifecycle, form, overlay and injection cases, see [State and lifecycle in Compose tests](state-lifecycle.md). Glance unit tests inspect the widget representation and declared actions, not actual launcher rendering or click delivery; test those on a device.

## Related References

- [Component Testing](../testing-patterns/component-testing.md)
- [Configuration](../core/configuration.md)
- [Test Doubles: Shadows and Mocks](../architecture/test-doubles.md)
- [Navigation Compose testing](navigation.md)
- [State and lifecycle in Compose tests](state-lifecycle.md)

## Sources

- https://dagger.dev/hilt/gradle-setup.html
- https://dagger.dev/hilt/robolectric-testing.html
- https://developer.android.com/develop/ui/compose/navigation#testing
- https://developer.android.com/training/testing/local-tests
- https://robolectric.org/getting-started
- https://developer.android.com/develop/ui/compose/testing/common-patterns
- https://developer.android.com/training/dependency-injection/hilt-testing
- https://developer.android.com/develop/ui/compose/glance/testing
- https://developer.android.com/develop/ui/compose/agentic/testing
