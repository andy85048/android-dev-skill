# Compose Performance & Patterns

## Key Performance Principles

### 1. Provide Keys for LazyLists
```kotlin
// ❌ Will cause issues on reordering/updates
LazyColumn {
    items(products) { product ->
        ProductCard(product)
    }
}

// ✅ Stable identity for items
LazyColumn {
    items(products, key = { it.id }) { product ->
        ProductCard(product)
    }
}
```

### 2. Stable Parameters
```kotlin
// ❌ Unstable - will recompose unnecessarily
@Composable
fun ProductList(products: List<Product>) { }

// ✅ Stable with @Stable annotation
@Stable
data class Products(val items: List<Product>)

@Composable
fun ProductList(products: Products) { }
```

### 3. derivedStateOf for Computed Values
```kotlin
// ❌ Recomputes on every recomposition
val firstVisibleItem = listState.firstVisibleItemIndex > 0

// ✅ Only recomputes when dependency changes
val firstVisibleItem by remember {
    derivedStateOf { listState.firstVisibleItemIndex > 0 }
}
```

### 4. Remember Expensive Operations
```kotlin
// ❌ Executes on every recomposition
@Composable
fun ExpensiveComposable(data: Data) {
    val result = expensiveCalculation(data)
}

// ✅ Caches result
@Composable
fun ExpensiveComposable(data: Data) {
    val result = remember(data) { expensiveCalculation(data) }
}
```

## State Hoisting Patterns

```kotlin
// Stateless composable (reusable)
@Composable
fun SearchBar(
    query: String,
    onQueryChange: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    TextField(
        value = query,
        onValueChange = onQueryChange,
        modifier = modifier
    )
}

// Stateful wrapper (convenience)
@Composable
fun SearchBar(modifier: Modifier = Modifier) {
    var query by rememberSaveable { mutableStateOf("") }
    SearchBar(
        query = query,
        onQueryChange = { query = it },
        modifier = modifier
    )
}
```

## Side Effects Best Practices

```kotlin
// Use LaunchedEffect for one-time operations
@Composable
fun MyScreen(userId: String) {
    LaunchedEffect(userId) { // Restarts when userId changes
        loadUserData(userId)
    }
}

// Use DisposableEffect for cleanup
@Composable
fun LocationScreen() {
    DisposableEffect(Unit) {
        val locationListener = startLocationUpdates()
        onDispose {
            stopLocationUpdates(locationListener)
        }
    }
}

// Use SideEffect for non-Compose state sync
@Composable
fun MyScreen() {
    val count by remember { mutableStateOf(0) }
    SideEffect {
        analytics.logCount(count) // Sync to external system
    }
}
```
