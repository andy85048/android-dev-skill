# XML to Compose: Basic Components

Complete reference for converting Android XML View components to Jetpack Compose.

## View → Composable Mapping

### Text Components

#### TextView → Text

**XML**:
```xml
<TextView
    android:id="@+id/textView"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:text="Hello World"
    android:textSize="16sp"
    android:textColor="@color/black"
    android:textStyle="bold" />
```

**Compose**:
```kotlin
Text(
    text = "Hello World",
    fontSize = 16.sp,
    color = Color.Black,
    fontWeight = FontWeight.Bold
)
```

#### EditText → TextField / OutlinedTextField

**XML**:
```xml
<EditText
    android:id="@+id/editText"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:hint="Enter text" />
```

**Compose**:
```kotlin
var text by remember { mutableStateOf("") }
OutlinedTextField(
    value = text,
    onValueChange = { text = it },
    label = { Text("Enter text") },
    modifier = Modifier.fillMaxWidth()
)
```

### Button Components

#### Button → Button / TextButton / OutlinedButton

**XML**:
```xml
<Button
    android:id="@+id/button"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:text="Click Me" />
```

**Compose**:
```kotlin
Button(onClick = { /* TODO */ }) {
    Text("Click Me")
}

// Variants
TextButton(onClick = { /* TODO */ }) { Text("Text Button") }
OutlinedButton(onClick = { /* TODO */ }) { Text("Outlined") }
```

### Image Components

#### ImageView → Image / AsyncImage

**XML**:
```xml
<ImageView
    android:id="@+id/imageView"
    android:layout_width="100dp"
    android:layout_height="100dp"
    android:src="@drawable/ic_launcher"
    android:scaleType="centerCrop" />
```

**Compose (with Coil)**:
```kotlin
AsyncImage(
    model = "https://example.com/image.jpg",
    contentDescription = "Description",
    contentScale = ContentScale.Crop,
    modifier = Modifier.size(100.dp)
)

// Or for local resources
Image(
    painter = painterResource(R.drawable.ic_launcher),
    contentDescription = "Description",
    contentScale = ContentScale.Crop,
    modifier = Modifier.size(100.dp)
)
```

## Layout Components

### LinearLayout → Column / Row

#### Vertical LinearLayout → Column

**XML**:
```xml
<LinearLayout
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:padding="16dp">
    
    <TextView
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Title" />
    
    <TextView
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Subtitle" />
</LinearLayout>
```

**Compose**:
```kotlin
Column(
    modifier = Modifier
        .fillMaxWidth()
        .padding(16.dp)
) {
    Text("Title")
    Text("Subtitle")
}
```

#### Horizontal LinearLayout → Row

**XML**:
```xml
<LinearLayout
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal"
    android:gravity="center_vertical">
    
    <ImageView ... />
    <TextView ... />
</LinearLayout>
```

**Compose**:
```kotlin
Row(
    modifier = Modifier.fillMaxWidth(),
    verticalAlignment = Alignment.CenterVertically
) {
    Image(...)
    Text(...)
}
```

### FrameLayout → Box

**XML**:
```xml
<FrameLayout
    android:layout_width="match_parent"
    android:layout_height="200dp">
    
    <ImageView ... />
    
    <TextView
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_gravity="center"
        android:text="Overlay Text" />
</FrameLayout>
```

**Compose**:
```kotlin
Box(
    modifier = Modifier
        .fillMaxWidth()
        .height(200.dp)
) {
    Image(...)
    Text(
        text = "Overlay Text",
        modifier = Modifier.align(Alignment.Center)
    )
}
```

### ScrollView → verticalScroll / horizontalScroll

**XML**:
```xml
<ScrollView
    android:layout_width="match_parent"
    android:layout_height="match_parent">
    
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical">
        <!-- Content -->
    </LinearLayout>
</ScrollView>
```

**Compose**:
```kotlin
Column(
    modifier = Modifier
        .fillMaxSize()
        .verticalScroll(rememberScrollState())
) {
    // Content
}
```

## Common Modifiers

### Size Modifiers

| XML | Compose |
|-----|---------|
| `android:layout_width="match_parent"` | `Modifier.fillMaxWidth()` |
| `android:layout_height="match_parent"` | `Modifier.fillMaxHeight()` |
| `android:layout_width="wrap_content"` | `Modifier.wrapContentWidth()` |
| `android:layout_width="100dp"` | `Modifier.width(100.dp)` |
| `android:layout_height="100dp"` | `Modifier.height(100.dp)` |

### Padding & Margin

**XML**:
```xml
<View
    android:padding="16dp"
    android:layout_margin="8dp" />
```

**Compose**:
```kotlin
// Padding - inside the component
Box(
    modifier = Modifier.padding(16.dp)
) { }

// Specific sides
Box(
    modifier = Modifier.padding(
        start = 16.dp,
        top = 8.dp,
        end = 16.dp,
        bottom = 8.dp
    )
) { }

// Note: Compose doesn't have "margin" - use padding on parent
Column {
    Box(modifier = Modifier.padding(8.dp)) { } // Acts like margin
}
```

### Background & Border

**XML**:
```xml
<View
    android:background="@color/blue"
    android:backgroundTint="@color/red" />
```

**Compose**:
```kotlin
Box(
    modifier = Modifier
        .background(Color.Blue)
        .border(2.dp, Color.Red, RoundedCornerShape(8.dp))
) { }
```

### Visibility

**XML**:
```xml
<View
    android:visibility="visible" />  <!-- or "gone" or "invisible" -->
```

**Compose**:
```kotlin
// Conditionally show/hide
if (isVisible) {
    Text("Visible")
}

// Or use AnimatedVisibility for animations
AnimatedVisibility(visible = isVisible) {
    Text("Visible")
}
```

### Click Handling

**XML**:
```xml
<Button
    android:id="@+id/button"
    android:onClick="onButtonClick" />
```

**Compose**:
```kotlin
Button(onClick = { 
    // Handle click
}) {
    Text("Click Me")
}

// For any composable
Box(
    modifier = Modifier.clickable { 
        // Handle click
    }
) { }
```

## Special Components

### CheckBox → Checkbox

**XML**:
```xml
<CheckBox
    android:id="@+id/checkbox"
    android:checked="true" />
```

**Compose**:
```kotlin
var checked by remember { mutableStateOf(true) }
Checkbox(
    checked = checked,
    onCheckedChange = { checked = it }
)
```

### RadioButton → RadioButton

**XML**:
```xml
<RadioGroup
    android:orientation="vertical">
    <RadioButton android:text="Option 1" />
    <RadioButton android:text="Option 2" />
</RadioGroup>
```

**Compose**:
```kotlin
var selectedOption by remember { mutableStateOf(0) }
Column {
    Row(verticalAlignment = Alignment.CenterVertically) {
        RadioButton(
            selected = selectedOption == 0,
            onClick = { selectedOption = 0 }
        )
        Text("Option 1")
    }
    Row(verticalAlignment = Alignment.CenterVertically) {
        RadioButton(
            selected = selectedOption == 1,
            onClick = { selectedOption = 1 }
        )
        Text("Option 2")
    }
}
```

### Switch → Switch

**XML**:
```xml
<Switch
    android:id="@+id/switch"
    android:checked="false" />
```

**Compose**:
```kotlin
var checked by remember { mutableStateOf(false) }
Switch(
    checked = checked,
    onCheckedChange = { checked = it }
)
```

### Slider → Slider

**XML**:
```xml
<SeekBar
    android:max="100"
    android:progress="50" />
```

**Compose**:
```kotlin
var sliderPosition by remember { mutableStateOf(50f) }
Slider(
    value = sliderPosition,
    onValueChange = { sliderPosition = it },
    valueRange = 0f..100f
)
```

## State Management in Compose

**Key Principle**: In Compose, UI is a function of state.

```kotlin
// ❌ Bad: Direct mutation won't trigger recomposition
var text = "Hello"
Button(onClick = { text = "World" }) { // Won't update UI
    Text(text)
}

// ✅ Good: Use State
var text by remember { mutableStateOf("Hello") }
Button(onClick = { text = "World" }) { // Will update UI
    Text(text)
}

// Use rememberSaveable for config changes
var text by rememberSaveable { mutableStateOf("Hello") }
```

## Quick Reference Table

| XML Component | Compose Component | Notes |
|--------------|------------------|-------|
| TextView | Text | |
| EditText | TextField / OutlinedTextField | State required |
| Button | Button / TextButton / OutlinedButton | |
| ImageView | Image / AsyncImage | Use Coil for network images |
| LinearLayout (vertical) | Column | |
| LinearLayout (horizontal) | Row | |
| FrameLayout | Box | |
| ScrollView | Column/Row + verticalScroll/horizontalScroll | |
| CheckBox | Checkbox | State required |
| RadioButton | RadioButton | State required |
| Switch | Switch | State required |
| SeekBar | Slider | State required |
| ProgressBar | CircularProgressIndicator / LinearProgressIndicator | |
| CardView | Card | Material 3 |
| FloatingActionButton | FloatingActionButton | Material 3 |

## Common Pitfalls

### 1. Forgetting State
```kotlin
// ❌ This won't work
var text = ""
TextField(
    value = text,
    onValueChange = { text = it } // Won't trigger recomposition
)

// ✅ Use state
var text by remember { mutableStateOf("") }
TextField(
    value = text,
    onValueChange = { text = it }
)
```

### 2. Not Using contentDescription
```kotlin
// ❌ Accessibility issue
Image(painter = painterResource(R.drawable.icon))

// ✅ Always provide contentDescription
Image(
    painter = painterResource(R.drawable.icon),
    contentDescription = "User profile icon"
)
```

### 3. Incorrect Modifier Order
```kotlin
// ❌ Size won't apply correctly
Box(
    modifier = Modifier
        .clickable { }
        .size(100.dp) // Size might not work as expected
)

// ✅ Size modifiers should come first
Box(
    modifier = Modifier
        .size(100.dp)
        .clickable { }
)
```

## Next Steps

- For complex layouts (RecyclerView, ConstraintLayout), see `complex-layouts.md`
- For styling and theming, see `styling-theming.md`
- For animations, see `animations.md`
