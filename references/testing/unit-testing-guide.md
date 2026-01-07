# Android Unit Testing Guide

## ViewModel Testing

### Setup
```kotlin
class ProductViewModelTest {
    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()
    
    private lateinit var viewModel: ProductViewModel
    private val mockRepository = mockk<ProductRepository>()
    
    @Before
    fun setup() {
        viewModel = ProductViewModel(mockRepository)
    }
}
```

### Testing State Changes
```kotlin
@Test
fun `when loadProducts succeeds, state is Success`() = runTest {
    // Arrange
    val products = listOf(Product(1, "Test"))
    coEvery { mockRepository.getProducts() } returns products
    
    // Act
    viewModel.loadProducts()
    
    // Assert
    val state = viewModel.uiState.value
    assertTrue(state is UiState.Success)
    assertEquals(products, (state as UiState.Success).data)
}

@Test
fun `when loadProducts fails, state is Error`() = runTest {
    // Arrange
    coEvery { mockRepository.getProducts() } throws IOException()
    
    // Act
    viewModel.loadProducts()
    
    // Assert
    assertTrue(viewModel.uiState.value is UiState.Error)
}
```

### Testing Coroutines
```kotlin
@Test
fun `verify coroutine is launched`() = runTest {
    val testScheduler = testScheduler
    
    viewModel.startPeriodicUpdate()
    
    advanceTimeBy(1000)
    verify { mockRepository.update() }
}
```

## Repository Testing

```kotlin
class UserRepositoryTest {
    private lateinit var repository: UserRepository
    private val mockApi = mockk<UserApi>()
    private val mockDao = mockk<UserDao>()
    
    @Test
    fun `getUser returns cached data when available`() = runTest {
        val cachedUser = User(1, "Cached")
        coEvery { mockDao.getUser(1) } returns cachedUser
        
        val result = repository.getUser(1)
        
        assertEquals(cachedUser, result)
        coVerify(exactly = 0) { mockApi.getUser(1) }
    }
}
```

## Compose UI Testing

```kotlin
class LoginScreenTest {
    @get:Rule
    val composeTestRule = createComposeRule()
    
    @Test
    fun `when login button clicked, shows loading`() {
        var loginClicked = false
        
        composeTestRule.setContent {
            LoginScreen(onLoginClick = { loginClicked = true })
        }
        
        composeTestRule
            .onNodeWithText("Login")
            .performClick()
        
        assertTrue(loginClicked)
    }
    
    @Test
    fun `empty email shows error`() {
        composeTestRule.setContent {
            LoginScreen()
        }
        
        composeTestRule
            .onNodeWithText("Login")
            .performClick()
        
        composeTestRule
            .onNodeWithText("Email is required")
            .assertIsDisplayed()
    }
}
```

## Test Doubles

```kotlin
// Fake Repository for testing
class FakeProductRepository : ProductRepository {
    private val products = mutableListOf<Product>()
    
    override suspend fun getProducts() = products.toList()
    
    override suspend fun addProduct(product: Product) {
        products.add(product)
    }
    
    // Helper for tests
    fun setProducts(newProducts: List<Product>) {
        products.clear()
        products.addAll(newProducts)
    }
}
```

## MainDispatcherRule
```kotlin
// Required for ViewModel tests
class MainDispatcherRule(
    private val testDispatcher: TestDispatcher = UnconfinedTestDispatcher()
) : TestWatcher() {
    override fun starting(description: Description) {
        Dispatchers.setMain(testDispatcher)
    }
    
    override fun finished(description: Description) {
        Dispatchers.resetMain()
    }
}
```
