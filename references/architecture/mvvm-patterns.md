# MVVM Architecture Pattern

## Layer Structure

```
UI Layer (Composables/Activities)
    ↓
ViewModel Layer
    ↓
Repository Layer
    ↓
Data Source Layer (API/Database)
```

## ViewModel Best Practices

```kotlin
class ProductViewModel(
    private val repository: ProductRepository
) : ViewModel() {
    
    // Private mutable state
    private val _uiState = MutableStateFlow<ProductUiState>(ProductUiState.Loading)
    
    // Public immutable state
    val uiState: StateFlow<ProductUiState> = _uiState.asStateFlow()
    
    init {
        loadProducts()
    }
    
    fun loadProducts() {
        viewModelScope.launch {
            _uiState.value = ProductUiState.Loading
            try {
                val products = repository.getProducts()
                _uiState.value = ProductUiState.Success(products)
            } catch (e: Exception) {
                _uiState.value = ProductUiState.Error(e.message ?: "Error")
            }
        }
    }
    
    fun onProductClick(product: Product) {
        // Handle event
    }
}

sealed class ProductUiState {
    data object Loading : ProductUiState()
    data class Success(val products: List<Product>) : ProductUiState()
    data class Error(val message: String) : ProductUiState()
}
```

## Repository Pattern

```kotlin
class ProductRepository(
    private val api: ProductApi,
    private val dao: ProductDao
) {
    suspend fun getProducts(): List<Product> {
        return try {
            val products = api.getProducts()
            dao.insertAll(products)
            products
        } catch (e: Exception) {
            dao.getAll() // Return cached data on failure
        }
    }
    
    fun observeProducts(): Flow<List<Product>> {
        return dao.observeAll()
    }
}
```

## Screen Composable

```kotlin
@Composable
fun ProductScreen(
    viewModel: ProductViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    
    ProductScreenContent(
        uiState = uiState,
        onProductClick = viewModel::onProductClick
    )
}

@Composable
private fun ProductScreenContent(
    uiState: ProductUiState,
    onProductClick: (Product) -> Unit
) {
    when (uiState) {
        is ProductUiState.Loading -> LoadingScreen()
        is ProductUiState.Success -> ProductList(uiState.products, onProductClick)
        is ProductUiState.Error -> ErrorScreen(uiState.message)
    }
}
```

## Key Principles

1. **Single Responsibility**: Each layer has one job
2. **Unidirectional Data Flow**: Events up, state down
3. **Single Source of Truth**: State lives in one place
4. **Separation of Concerns**: UI doesn't know about data sources
5. **Testability**: Each layer can be tested independently
