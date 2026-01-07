# Android Code Review Checklist

Comprehensive checklist for reviewing Android code covering memory leaks, lifecycle issues, performance, and Android-specific best practices.

## Phase 1: Architecture & Design Review

### Architecture Compliance
- [ ] Follows MVVM/MVI/Clean Architecture pattern consistently
- [ ] Clear separation between UI, Business Logic, and Data layers
- [ ] Dependencies flow in correct direction (UI → ViewModel → Repository → DataSource)
- [ ] No business logic in Activities/Fragments/Composables
- [ ] ViewModels don't hold references to UI components

### Data Flow
- [ ] Unidirectional data flow (Events up, State down)
- [ ] Single source of truth for state
- [ ] State properly encapsulated (private mutable, public immutable)
- [ ] Events consumed only once (no duplicate handling)

## Phase 2: Memory & Lifecycle Issues

### Context Leaks
```kotlin
// ❌ CRITICAL: Context leak in ViewModel
class UserViewModel(private val context: Context) : ViewModel() {
    // This will leak the Activity/Fragment
}

// ✅ Good: Use Application Context or avoid Context
class UserViewModel(private val application: Application) : ViewModel() {
    private val appContext = application.applicationContext
}

// ✅ Better: Don't use Context in ViewModel at all
class UserViewModel(private val repository: UserRepository) : ViewModel()
```

**Check**:
- [ ] ViewModels don't hold Activity/Fragment Context references
- [ ] Use Application Context when Context is needed in ViewModel
- [ ] No View references in ViewModel
- [ ] No static references to Activities or Fragments
- [ ] Listeners and callbacks are properly unregistered

### Coroutine Scope Management
```kotlin
// ❌ Bad: Using GlobalScope
GlobalScope.launch {
    // This will continue even after ViewModel is destroyed
}

// ❌ Bad: Creating custom scope without proper cancellation
class MyViewModel : ViewModel() {
    private val scope = CoroutineScope(Dispatchers.Main)
    // scope is never cancelled
}

// ✅ Good: Use viewModelScope
class MyViewModel : ViewModel() {
    init {
        viewModelScope.launch {
            // Automatically cancelled when ViewModel is cleared
        }
    }
}

// ✅ Good: In Composable, use LaunchedEffect
@Composable
fun MyScreen(viewModel: MyViewModel) {
    LaunchedEffect(Unit) {
        // Automatically cancelled when leaving composition
        viewModel.observeSomething()
    }
}
```

**Check**:
- [ ] Using `viewModelScope` in ViewModels
- [ ] Using `lifecycleScope` in Activities/Fragments
- [ ] Using `LaunchedEffect` in Composables
- [ ] No `GlobalScope.launch` usage
- [ ] Custom coroutine scopes are properly cancelled
- [ ] Flow collections use `.flowWithLifecycle()` or `collectAsStateWithLifecycle()`

### LiveData / StateFlow Lifecycle
```kotlin
// ❌ Bad: Observing LiveData without lifecycle awareness
viewModel.data.observe(this) { }

// ✅ Good: Lifecycle-aware observation
viewModel.data.observe(viewLifecycleOwner) { }

// ❌ Bad: Collecting Flow without lifecycle
lifecycleScope.launch {
    viewModel.uiState.collect { }
}

// ✅ Good: Use flowWithLifecycle
lifecycleScope.launch {
    viewModel.uiState.flowWithLifecycle(lifecycle).collect { }
}

// ✅ Good in Compose: collectAsStateWithLifecycle
val uiState by viewModel.uiState.collectAsStateWithLifecycle()
```

**Check**:
- [ ] LiveData observed with `viewLifecycleOwner` (in Fragments)
- [ ] Flow collected with lifecycle awareness
- [ ] No infinite collections without lifecycle scope

## Phase 3: Compose-Specific Reviews

### State Management
```kotlin
// ❌ Bad: Not using state
var count = 0 // Won't trigger recomposition
Button(onClick = { count++ }) {
    Text("Count: $count")
}

// ✅ Good: Using state
var count by remember { mutableStateOf(0) }
Button(onClick = { count++ }) {
    Text("Count: $count")
}

// ✅ Better: Use rememberSaveable for config changes
var count by rememberSaveable { mutableStateOf(0) }
```

**Check**:
- [ ] UI state uses `remember { mutableStateOf() }`
- [ ] Config-change-resistant state uses `rememberSaveable`
- [ ] ViewModel state uses `StateFlow` or `MutableStateFlow`
- [ ] State hoisting applied correctly
- [ ] No mutable state in Composable parameters

### Side Effects
```kotlin
// ❌ Bad: Side effect in composition
@Composable
fun MyScreen() {
    apiCall() // Called on every recomposition!
}

// ✅ Good: Use LaunchedEffect
@Composable
fun MyScreen() {
    LaunchedEffect(Unit) {
        apiCall() // Called once
    }
}

// ✅ Good: DisposableEffect for cleanup
@Composable
fun MyScreen() {
    DisposableEffect(Unit) {
        val listener = registerListener()
        onDispose {
            unregisterListener(listener)
        }
    }
}
```

**Check**:
- [ ] No side effects in Composable body
- [ ] `LaunchedEffect` used for one-time operations
- [ ] `DisposableEffect` used when cleanup is needed
- [ ] `SideEffect` used for non-Compose state synchronization
- [ ] Effect keys are correct (dependencies)

### Recomposition Performance
```kotlin
// ❌ Bad: Unstable parameters cause unnecessary recomposition
@Composable
fun ItemList(items: List<Item>) { // List is unstable
    LazyColumn {
        items(items) { item ->
            ItemRow(item)
        }
    }
}

// ✅ Good: Use ImmutableList or @Stable
@Composable
fun ItemList(items: ImmutableList<Item>) {
    LazyColumn {
        items(items) { item ->
            ItemRow(item)
        }
    }
}

// ❌ Bad: No key in LazyColumn
LazyColumn {
    items(products) { product ->
        ProductCard(product)
    }
}

// ✅ Good: Provide key
LazyColumn {
    items(products, key = { it.id }) { product ->
        ProductCard(product)
    }
}
```

**Check**:
- [ ] LazyList items have keys
- [ ] Stable types used for state (`data class`, `@Stable`)
- [ ] `derivedStateOf` used for computed values
- [ ] Expensive operations wrapped in `remember`
- [ ] No lambda allocations in frequently recomposed code

### Modifier Order
```kotlin
// ❌ Bad: Incorrect order
Box(
    modifier = Modifier
        .clickable { } // Click area is only 100.dp
        .size(100.dp)
)

// ✅ Good: Size first, then interactions
Box(
    modifier = Modifier
        .size(100.dp)
        .clickable { } // Full 100.dp is clickable
)

// General rule: Size → Padding → Border → Background → Interaction
```

**Check**:
- [ ] Modifier order follows logical sequence
- [ ] Size modifiers come before padding
- [ ] Interaction modifiers (clickable) come after layout modifiers

## Phase 4: Threading & Concurrency

### Main Thread Rules
```kotlin
// ❌ CRITICAL: Database on main thread
fun getUser(id: Int): User {
    return database.userDao().getUser(id) // Blocks main thread
}

// ✅ Good: Use suspend function with IO dispatcher
suspend fun getUser(id: Int): User = withContext(Dispatchers.IO) {
    database.userDao().getUser(id)
}

// ❌ CRITICAL: Network call on main thread
fun fetchData() {
    val response = api.getData() // Blocks main thread
}

// ✅ Good: Use coroutines
suspend fun fetchData() = withContext(Dispatchers.IO) {
    api.getData()
}
```

**Check**:
- [ ] No database operations on main thread
- [ ] No network calls on main thread
- [ ] No file I/O on main thread
- [ ] Heavy computations use `Dispatchers.Default`
- [ ] IO operations use `Dispatchers.IO`

### Flow & LiveData Thread Safety
```kotlin
// ❌ Bad: Emitting on wrong dispatcher
private val _state = MutableStateFlow<UiState>(UiState.Loading)

fun loadData() {
    viewModelScope.launch {
        _state.value = repository.getData() // May be on IO thread
    }
}

// ✅ Good: Ensure main dispatcher for UI state
private val _state = MutableStateFlow<UiState>(UiState.Loading)

fun loadData() {
    viewModelScope.launch {
        val data = withContext(Dispatchers.IO) {
            repository.getData()
        }
        _state.value = UiState.Success(data) // On main thread
    }
}
```

**Check**:
- [ ] StateFlow emissions are main-thread safe
- [ ] Flow operators use appropriate dispatchers
- [ ] Shared mutable state is properly synchronized

## Phase 5: Performance & Optimization

### Image Loading
```kotlin
// ❌ Bad: Loading large images synchronously
Image(
    painter = painterResource(R.drawable.large_image),
    contentDescription = null
)

// ✅ Good: Use Coil for async loading
AsyncImage(
    model = imageUrl,
    contentDescription = null,
    placeholder = painterResource(R.drawable.placeholder),
    error = painterResource(R.drawable.error)
)
```

**Check**:
- [ ] Images loaded asynchronously (Coil/Glide)
- [ ] Placeholders provided for loading states
- [ ] Error states handled
- [ ] Image caching configured
- [ ] Appropriate image sizes used (no loading 4K for thumbnails)

### List Performance
```kotlin
// ❌ Bad: No pagination, loading all items
LazyColumn {
    items(allItems) { item -> // Could be thousands
        ItemRow(item)
    }
}

// ✅ Good: Implement pagination
LazyColumn {
    items(currentPageItems, key = { it.id }) { item ->
        ItemRow(item)
    }
    
    if (hasMorePages) {
        item {
            LoadingIndicator()
        }
    }
}
```

**Check**:
- [ ] Large lists use pagination
- [ ] Appropriate prefetch distance for LazyLists
- [ ] Keys provided for list items
- [ ] ViewHolder pattern properly implemented (if using RecyclerView)

### Memory Usage
**Check**:
- [ ] Bitmaps properly recycled
- [ ] Large data structures not held in memory unnecessarily
- [ ] Caches have size limits
- [ ] WeakReference used where appropriate
- [ ] Listeners and observers unregistered

## Phase 6: Error Handling

### Network Errors
```kotlin
// ❌ Bad: No error handling
fun loadData() {
    viewModelScope.launch {
        val data = repository.getData()
        _state.value = UiState.Success(data)
    }
}

// ✅ Good: Proper error handling
fun loadData() {
    viewModelScope.launch {
        _state.value = UiState.Loading
        try {
            val data = repository.getData()
            _state.value = UiState.Success(data)
        } catch (e: IOException) {
            _state.value = UiState.Error("Network error: ${e.message}")
        } catch (e: Exception) {
            _state.value = UiState.Error("Unknown error occurred")
        }
    }
}
```

**Check**:
- [ ] Network calls have try-catch blocks
- [ ] Appropriate error types caught
- [ ] Error messages user-friendly
- [ ] Error states displayed in UI
- [ ] Retry mechanisms where appropriate

### Null Safety
```kotlin
// ❌ Bad: Force unwrapping
val name = user!!.name // Crashes if user is null

// ✅ Good: Safe calls
val name = user?.name ?: "Unknown"

// ✅ Good: Let expression
user?.let { user ->
    processUser(user)
}
```

**Check**:
- [ ] No `!!` (force unwrap) unless absolutely necessary
- [ ] Safe calls (`?.`) used appropriately
- [ ] Elvis operator (`?:`) for default values
- [ ] `let`, `also`, `run` used for null checks

## Phase 7: Security

### Data Storage
**Check**:
- [ ] Sensitive data encrypted at rest
- [ ] No hardcoded secrets or API keys
- [ ] Shared Preferences not used for sensitive data
- [ ] ProGuard/R8 rules properly configured
- [ ] SSL pinning for critical API calls

### Input Validation
**Check**:
- [ ] User input validated before use
- [ ] SQL injection prevented (use Room)
- [ ] XSS prevented in WebViews
- [ ] File paths validated
- [ ] Intent data validated

## Phase 8: Testing

### Test Coverage
**Check**:
- [ ] ViewModels have unit tests
- [ ] Repositories have unit tests
- [ ] UI has Compose tests
- [ ] Edge cases tested
- [ ] Error cases tested
- [ ] Loading states tested

### Test Quality
```kotlin
// ❌ Bad: Testing implementation details
@Test
fun `test internal state`() {
    val viewModel = MyViewModel()
    assertEquals(0, viewModel.internalCounter) // Testing private state
}

// ✅ Good: Testing behavior
@Test
fun `when load data called, state changes to success`() {
    val viewModel = MyViewModel(fakeRepository)
    viewModel.loadData()
    val state = viewModel.uiState.value
    assertTrue(state is UiState.Success)
}
```

**Check**:
- [ ] Tests verify behavior, not implementation
- [ ] Tests use TestDispatchers for coroutines
- [ ] Tests use fake data sources
- [ ] Tests are deterministic
- [ ] Tests have clear names

## Common Anti-Patterns to Flag

### 1. God ViewModel
```kotlin
// ❌ Bad: One ViewModel for entire app
class AppViewModel : ViewModel() {
    val user: StateFlow<User>
    val products: StateFlow<List<Product>>
    val orders: StateFlow<List<Order>>
    // ... 50 more properties
}

// ✅ Good: Separate ViewModels per screen
class UserProfileViewModel : ViewModel()
class ProductListViewModel : ViewModel()
class OrderHistoryViewModel : ViewModel()
```

### 2. Massive Composable Functions
```kotlin
// ❌ Bad: 500 line Composable
@Composable
fun ProductScreen() {
    // 500 lines of UI code
}

// ✅ Good: Break into smaller composables
@Composable
fun ProductScreen() {
    Column {
        ProductHeader()
        ProductImage()
        ProductDetails()
        ProductActions()
    }
}
```

### 3. No State Hoisting
```kotlin
// ❌ Bad: State in low-level component
@Composable
fun SearchBar() {
    var query by remember { mutableStateOf("") }
    TextField(query, { query = it })
}

// ✅ Good: Hoist state to parent
@Composable
fun SearchBar(
    query: String,
    onQueryChange: (String) -> Unit
) {
    TextField(query, onQueryChange)
}
```

## Review Severity Levels

**🔴 CRITICAL (Blocking)**:
- Memory leaks
- Context leaks in ViewModel
- Main thread blocking
- Security vulnerabilities
- Crashes

**🟡 IMPORTANT (Should Fix)**:
- Missing error handling
- Poor performance patterns
- Missing tests for core features
- Incorrect lifecycle usage
- Missing accessibility support

**🟢 MINOR (Nice to Have)**:
- Code style inconsistencies
- Missing comments on complex logic
- Opportunity for refactoring
- Additional test coverage

## Quick Reference Commands

```bash
# Find potential memory leaks
./gradlew :app:leakCanary

# Run static analysis
./gradlew lint
./gradlew detekt

# Check code coverage
./gradlew jacocoTestReport

# Profile performance
adb shell am profile start <package>
adb shell am profile stop <package>
```

## Final Checklist Summary

- [ ] No Context/View leaks in ViewModel
- [ ] Proper coroutine scope management
- [ ] LazyList items have keys
- [ ] No blocking operations on main thread
- [ ] Error handling implemented
- [ ] State properly managed with StateFlow/remember
- [ ] Tests cover critical paths
- [ ] No hardcoded secrets
- [ ] Accessibility support
- [ ] Performance acceptable (check with profiler)
