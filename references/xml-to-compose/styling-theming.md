# Styling & Theming: XML to Compose

Guide for converting XML styles, themes, and resources to Jetpack Compose's MaterialTheme system.

## Color Resources

### XML (colors.xml)
```xml
<resources>
    <color name="purple_500">#FF6200EE</color>
    <color name="purple_700">#FF3700B3</color>
    <color name="teal_200">#FF03DAC5</color>
    <color name="black">#FF000000</color>
    <color name="white">#FFFFFFFF</color>
</resources>
```

### Compose (Color.kt)
```kotlin
// In ui/theme/Color.kt
val Purple500 = Color(0xFF6200EE)
val Purple700 = Color(0xFF3700B3)
val Teal200 = Color(0xFF03DAC5)
```

### Using in MaterialTheme
```kotlin
// Theme.kt
private val LightColorScheme = lightColorScheme(
    primary = Purple500,
    onPrimary = Color.White,
    primaryContainer = Purple700,
    secondary = Teal200,
    // ...
)

@Composable
fun AppTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme
    
    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        content = content
    )
}
```

## Typography

### XML (styles.xml)
```xml
<style name="TextAppearance.Headline" parent="TextAppearance.MaterialComponents.Headline1">
    <item name="android:textSize">32sp</item>
    <item name="android:fontFamily">@font/roboto_bold</item>
</style>
```

### Compose (Type.kt)
```kotlin
val Typography = Typography(
    headlineLarge = TextStyle(
        fontFamily = FontFamily.Default,
        fontWeight = FontWeight.Bold,
        fontSize = 32.sp,
        lineHeight = 40.sp,
        letterSpacing = 0.sp
    ),
    bodyLarge = TextStyle(
        fontFamily = FontFamily.Default,
        fontWeight = FontWeight.Normal,
        fontSize = 16.sp,
        lineHeight = 24.sp,
        letterSpacing = 0.5.sp
    )
)

// Usage
Text(
    text = "Hello",
    style = MaterialTheme.typography.headlineLarge
)
```

## Dimensions

### XML (dimens.xml)
```xml
<dimen name="padding_small">8dp</dimen>
<dimen name="padding_medium">16dp</dimen>
<dimen name="padding_large">24dp</dimen>
```

### Compose (Dimensions.kt)
```kotlin
// Create a Dimensions object
object Dimensions {
    val paddingSmall = 8.dp
    val paddingMedium = 16.dp
    val paddingLarge = 24.dp
}

// Or use directly
Modifier.padding(16.dp)
```

## Drawable Resources

### Shape Drawables
XML → Compose:

```kotlin
// XML: <shape android:shape="rectangle">
Modifier.background(
    color = Color.Blue,
    shape = RectangleShape
)

// XML: rounded corners
Modifier.background(
    color = Color.Blue,
    shape = RoundedCornerShape(8.dp)
)

// XML: circle
Modifier
    .size(100.dp)
    .clip(CircleShape)
    .background(Color.Blue)
```

### Selector Drawables
```kotlin
// XML selector with states → Compose clickable
val interactionSource = remember { MutableInteractionSource() }
val isPressed by interactionSource.collectIsPressedAsState()

Box(
    modifier = Modifier
        .background(
            color = if (isPressed) Color.Gray else Color.Blue
        )
        .clickable(interactionSource = interactionSource, indication = null) { }
)
```

##Gradients
```kotlin
// Linear gradient
Box(
    modifier = Modifier
        .fillMaxWidth()
        .height(200.dp)
        .background(
            Brush.verticalGradient(
                colors = listOf(Color.Blue, Color.Green)
            )
        )
)

// Radial gradient
Box(
    modifier = Modifier.background(
        Brush.radialGradient(
            colors = listOf(Color.White, Color.Blue)
        )
    )
)
```

## Custom Fonts

### Setup
```kotlin
val CustomFontFamily = FontFamily(
    Font(R.font.roboto_regular, FontWeight.Normal),
    Font(R.font.roboto_bold, FontWeight.Bold)
)

// Use in Typography
val Typography = Typography(
    bodyLarge = TextStyle(
        fontFamily = CustomFontFamily,
        fontWeight = FontWeight.Normal
    )
)
```
