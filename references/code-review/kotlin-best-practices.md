# Kotlin Best Practices for Android

## Coroutines & Async

### Always Use Structured Concurrency
```kotlin
// ❌ Bad
GlobalScope.launch { }

// ✅ Good
viewModelScope.launch { }
lifecycleScope.launch { }
```

### Proper Dispatcher Usage
```kotlin
// IO operations
withContext(Dispatchers.IO) { database.query() }

// CPU-intensive work
withContext(Dispatchers.Default) { complexCalculation() }

// UI updates (usually not needed with viewModelScope)
withContext(Dispatchers.Main) { updateUI() }
```

### Flow Over LiveData
```kotlin
// ✅ Preferred: Flow
val userFlow: Flow<User> = repository.getUserFlow()

// Legacy: LiveData (still okay)
val userLiveData: LiveData<User> = repository.getUserLiveData()
```

## Sealed Classes for State

```kotlin
// ✅ Excellent pattern
sealed class UiState<out T> {
    data object Loading : UiState<Nothing>()
    data class Success<T>(val data: T) : UiState<T>()
    data class Error(val message: String) : UiState<Nothing>()
}

// Usage in ViewModel
private val _uiState = MutableStateFlow<UiState<List<Product>>>(UiState.Loading)
val uiState: StateFlow<UiState<List<Product>>> = _uiState.asStateFlow()
```

## Data Classes

```kotlin
// ✅ Use data classes for models
data class User(
    val id: Int,
    val name: String,
    val email: String
)

// Automatic equals(), hashCode(), copy(), toString()
val updatedUser = user.copy(name = "New Name")
```

## Extension Functions

```kotlin
// ✅ Great for utilities
fun String.isValidEmail(): Boolean {
    return android.util.Patterns.EMAIL_ADDRESS.matcher(this).matches()
}

// Usage
if (email.isValidEmail()) { }

// ✅ Context extensions
fun Context.showToast(message: String) {
    Toast.makeText(this, message, Toast.LENGTH_SHORT).show()
}
```

## Scope Functions

```kotlin
// let - transform and use result
val length = user?.let { it.name.length }

// also - perform side effects
val user = User(...).also { userRepository.save(it) }

// apply - configure objects
val intent = Intent().apply {
    action = Intent.ACTION_VIEW
    data = uri
}

// run - execute block and return result
val result = myObject.run {
    doSomething()
    doSomethingElse()
    getResult()
}
```

## Null Safety

```kotlin
// ✅ Safe calls
user?.name

// ✅ Elvis operator
val name = user?.name ?: "Unknown"

// ✅ let for null checks
user?.let { processUser(it) }

// ❌ Avoid !!
val name = user!!.name // Only if you're 100% sure
```

## Collections & Sequences

```kotlin
// For small collections
val filtered = list.filter { it.isActive }
val mapped = list.map { it.name }

// For large collections, use sequences
val result = list.asSequence()
    .filter { it.isActive }
    .map { it.name }
    .toList()
```

## Delegation

```kotlin
// Property delegation
class MyViewModel : ViewModel() {
    var userName by Delegates.observable("") { _, old, new ->
        println("Changed from $old to $new")
    }
}

// Lazy initialization
val database: AppDatabase by lazy {
    Room.databaseBuilder(context, AppDatabase::class.java, "db").build()
}
```

## Common Pitfalls

### 1. Mutable Collections
```kotlin
// ❌ Bad: Exposing mutable list
val items = mutableListOf<String>()

// ✅ Good: Immutable external interface
private val _items = mutableListOf<String>()
val items: List<String> get() = _items
```

### 2. Type Inference Abuse
```kotlin
// ❌ Hard to read
val x = if (a) if (b) c else d else e

// ✅ Clear types
val result: String = if (condition) "Yes" else "No"
```

### 3. Excessive Nesting
```kotlin
// ❌ Bad
user?.address?.city?.name?.let { cityName ->
    // Do something
}

// ✅ Better
val cityName = user?.address?.city?.name
if (cityName != null) {
    // Do something
}
```
