# Clean Architecture for Android

Complete guide to implementing Clean Architecture in Android applications with practical examples and best practices.

## Overview

Clean Architecture, introduced by Robert C. Martin (Uncle Bob), separates concerns into distinct layers with clear dependency rules. This creates maintainable, testable, and scalable Android applications.

## Core Principles

### 1. Dependency Rule

**Dependencies point inward only.** Outer layers can depend on inner layers, but never the reverse.

```
┌─────────────────────────────────────┐
│   Presentation Layer (UI)           │ ← Depends on Domain
│   - Activities, Fragments           │
│   - Composables, ViewModels         │
├─────────────────────────────────────┤
│   Domain Layer (Business Logic)     │ ← No dependencies on outer layers
│   - Use Cases (Interactors)         │
│   - Domain Models                   │
│   - Repository Interfaces           │
├─────────────────────────────────────┤
│   Data Layer (Data Sources)         │ ← Depends on Domain (interfaces)
│   - Repository Implementations      │
│   - API, Database, Cache             │
│   - Data Models (DTOs)              │
└─────────────────────────────────────┘
```

### 2. Separation of Concerns

Each layer has a single responsibility:
- **Presentation**: Display data and handle user interaction
- **Domain**: Business logic and rules
- **Data**: Data access and storage

### 3. Independence

- **Framework Independence**: Business logic doesn't depend on Android framework
- **UI Independence**: Business logic can work with any UI
- **Database Independence**: Can swap Room for Realm without affecting business logic
- **Testability**: Business logic can be tested without UI, database, or network

## Layer Structure

### Package Organization

```
com.example.app/
├── presentation/           # UI Layer
│   ├── screens/
│   │   ├── product/
│   │   │   ├── ProductScreen.kt
│   │   │   ├── ProductViewModel.kt
│   │   │   └── ProductUiState.kt
│   │   └── ...
│   ├── navigation/
│   └── theme/
│
├── domain/                 # Business Logic Layer
│   ├── model/             # Domain Models (Entities)
│   │   ├── Product.kt
│   │   └── User.kt
│   ├── repository/        # Repository Interfaces
│   │   ├── ProductRepository.kt
│   │   └── UserRepository.kt
│   └── usecase/          # Use Cases
│       ├── GetProductsUseCase.kt
│       ├── AddToCartUseCase.kt
│       └── ...
│
└── data/                  # Data Layer
    ├── repository/       # Repository Implementations
    │   └── ProductRepositoryImpl.kt
    ├── local/           # Local Data Source
    │   ├── dao/
    │   │   └── ProductDao.kt
    │   └── entity/
    │       └── ProductEntity.kt
    ├── remote/          # Remote Data Source
    │   ├── api/
    │   │   └── ProductApi.kt
    │   └── dto/
    │       └── ProductDto.kt
    └── mapper/          # Data Mappers
        └── ProductMapper.kt
```

## Domain Layer (Core Business Logic)

### Domain Models (Entities)

Pure Kotlin classes representing business objects:

```kotlin
// domain/model/Product.kt
data class Product(
    val id: String,
    val name: String,
    val price: Double,
    val description: String,
    val imageUrl: String,
    val inStock: Boolean
) {
    // Business logic methods
    fun isAvailable(): Boolean = inStock
    
    fun getDisplayPrice(): String = "$${"%.2f".format(price)}"
}
```

**Characteristics:**
- No Android dependencies
- No annotations (Room, Gson, etc.)
- Contains business logic
- Immutable (data classes)

### Repository Interfaces

Define contracts for data access:

```kotlin
// domain/repository/ProductRepository.kt
interface ProductRepository {
    suspend fun getProducts(): Result<List<Product>>
    suspend fun getProductById(id: String): Result<Product>
    suspend fun searchProducts(query: String): Result<List<Product>>
    fun observeProducts(): Flow<List<Product>>
}
```

**Key Points:**
- Defined in domain layer
- Implemented in data layer
- Return domain models (not DTOs or Entities)
- Use `Result` or `Flow` for async operations

### Use Cases (Interactors)

Encapsulate single business operations:

```kotlin
// domain/usecase/GetProductsUseCase.kt
class GetProductsUseCase(
    private val productRepository: ProductRepository
) {
    suspend operator fun invoke(
        category: String? = null,
        sortBy: SortOption = SortOption.NAME
    ): Result<List<Product>> {
        return productRepository.getProducts()
            .map { products ->
                var filtered = products
                
                // Business logic: filtering
                if (category != null) {
                    filtered = filtered.filter { it.category == category }
                }
                
                // Business logic: sorting
                filtered = when (sortBy) {
                    SortOption.NAME -> filtered.sortedBy { it.name }
                    SortOption.PRICE_LOW -> filtered.sortedBy { it.price }
                    SortOption.PRICE_HIGH -> filtered.sortedByDescending { it.price }
                }
                
                filtered
            }
    }
}

enum class SortOption {
    NAME, PRICE_LOW, PRICE_HIGH
}
```

**Benefits:**
- Single Responsibility: One use case = One operation
- Testable: Easy to test business logic in isolation
- Reusable: Can be used by multiple ViewModels
- Maintainable: Changes to business logic are centralized

#### Use Case Patterns

**Simple Use Case:**
```kotlin
class LogoutUseCase(
    private val authRepository: AuthRepository,
    private val cartRepository: CartRepository
) {
    suspend operator fun invoke() {
        authRepository.logout()
        cartRepository.clearCart()
    }
}
```

**Use Case with Parameters:**
```kotlin
class AddToCartUseCase(
    private val cartRepository: CartRepository,
    private val productRepository: ProductRepository
) {
    suspend operator fun invoke(
        productId: String,
        quantity: Int
    ): Result<Unit> {
        // Validation (business rule)
        if (quantity <= 0) {
            return Result.failure(IllegalArgumentException("Quantity must be positive"))
        }
        
        // Check availability (business rule)
        val product = productRepository.getProductById(productId)
            .getOrNull() ?: return Result.failure(Exception("Product not found"))
        
        if (!product.inStock) {
            return Result.failure(Exception("Product out of stock"))
        }
        
        // Execute
        return cartRepository.addItem(productId, quantity)
    }
}
```

**Use Case with Flow:**
```kotlin
class ObserveCartTotalUseCase(
    private val cartRepository: CartRepository
) {
    operator fun invoke(): Flow<Double> {
        return cartRepository.observeCart()
            .map { items ->
                items.sumOf { it.price * it.quantity }
            }
    }
}
```

## Data Layer

### Repository Implementation

Implements the interface defined in domain:

```kotlin
// data/repository/ProductRepositoryImpl.kt
class ProductRepositoryImpl(
    private val remoteDataSource: ProductRemoteDataSource,
    private val localDataSource: ProductLocalDataSource,
    private val mapper: ProductMapper
) : ProductRepository {
    
    override suspend fun getProducts(): Result<List<Product>> {
        return try {
            // Try remote first
            val dtos = remoteDataSource.fetchProducts()
            val products = dtos.map { mapper.toDomain(it) }
            
            // Cache locally
            localDataSource.saveProducts(products.map { mapper.toEntity(it) })
            
            Result.success(products)
        } catch (e: Exception) {
            // Fallback to cache
            try {
                val entities = localDataSource.getProducts()
                val products = entities.map { mapper.toDomain(it) }
                Result.success(products)
            } catch (cacheError: Exception) {
                Result.failure(e)
            }
        }
    }
    
    override suspend fun getProductById(id: String): Result<Product> {
        return try {
            val entity = localDataSource.getProductById(id)
            Result.success(mapper.toDomain(entity))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    override fun observeProducts(): Flow<List<Product>> {
        return localDataSource.observeProducts()
            .map { entities -> entities.map { mapper.toDomain(it) } }
    }
}
```

### Data Sources

**Remote Data Source:**
```kotlin
// data/remote/ProductRemoteDataSource.kt
class ProductRemoteDataSource(
    private val api: ProductApi
) {
    suspend fun fetchProducts(): List<ProductDto> {
        return api.getProducts()
    }
}

// data/remote/api/ProductApi.kt
interface ProductApi {
    @GET("products")
    suspend fun getProducts(): List<ProductDto>
}
```

**Local Data Source:**
```kotlin
// data/local/ProductLocalDataSource.kt
class ProductLocalDataSource(
    private val dao: ProductDao
) {
    suspend fun getProducts(): List<ProductEntity> {
        return dao.getAllProducts()
    }
    
    suspend fun saveProducts(products: List<ProductEntity>) {
        dao.insertAll(products)
    }
    
    fun observeProducts(): Flow<List<ProductEntity>> {
        return dao.observeProducts()
    }
}

// data/local/dao/ProductDao.kt
@Dao
interface ProductDao {
    @Query("SELECT * FROM products")
    suspend fun getAllProducts(): List<ProductEntity>
    
    @Query("SELECT * FROM products")
    fun observeProducts(): Flow<List<ProductEntity>>
    
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertAll(products: List<ProductEntity>)
}
```

### Data Models

**DTO (Data Transfer Object) - from API:**
```kotlin
// data/remote/dto/ProductDto.kt
@Serializable
data class ProductDto(
    @SerialName("id") val id: String,
    @SerialName("name") val name: String,
    @SerialName("price") val price: Double,
    @SerialName("description") val description: String,
    @SerialName("image_url") val imageUrl: String,
    @SerialName("in_stock") val inStock: Boolean
)
```

**Entity - for Database:**
```kotlin
// data/local/entity/ProductEntity.kt
@Entity(tableName = "products")
data class ProductEntity(
    @PrimaryKey val id: String,
    val name: String,
    val price: Double,
    val description: String,
    val imageUrl: String,
    val inStock: Boolean
)
```

### Mappers

Convert between layers:

```kotlin
// data/mapper/ProductMapper.kt
class ProductMapper {
    
    // DTO -> Domain
    fun toDomain(dto: ProductDto): Product {
        return Product(
            id = dto.id,
            name = dto.name,
            price = dto.price,
            description = dto.description,
            imageUrl = dto.imageUrl,
            inStock = dto.inStock
        )
    }
    
    // Entity -> Domain
    fun toDomain(entity: ProductEntity): Product {
        return Product(
            id = entity.id,
            name = entity.name,
            price = entity.price,
            description = entity.description,
            imageUrl = entity.imageUrl,
            inStock = entity.inStock
        )
    }
    
    // Domain -> Entity
    fun toEntity(domain: Product): ProductEntity {
        return ProductEntity(
            id = domain.id,
            name = domain.name,
            price = domain.price,
            description = domain.description,
            imageUrl = domain.imageUrl,
            inStock = domain.inStock
        )
    }
}
```

## Presentation Layer

### ViewModel

Uses use cases, never repositories directly:

```kotlin
// presentation/screens/product/ProductViewModel.kt
class ProductViewModel(
    private val getProductsUseCase: GetProductsUseCase,
    private val addToCartUseCase: AddToCartUseCase,
    private val observeCartTotalUseCase: ObserveCartTotalUseCase
) : ViewModel() {
    
    private val _uiState = MutableStateFlow<ProductUiState>(ProductUiState.Loading)
    val uiState: StateFlow<ProductUiState> = _uiState.asStateFlow()
    
    private val _cartTotal = MutableStateFlow(0.0)
    val cartTotal: StateFlow<Double> = _cartTotal.asStateFlow()
    
    init {
        loadProducts()
        observeCartTotal()
    }
    
    private fun loadProducts() {
        viewModelScope.launch {
            _uiState.value = ProductUiState.Loading
            
            getProductsUseCase(sortBy = SortOption.NAME)
                .onSuccess { products ->
                    _uiState.value = ProductUiState.Success(products)
                }
                .onFailure { error ->
                    _uiState.value = ProductUiState.Error(
                        error.message ?: "Unknown error"
                    )
                }
        }
    }
    
    private fun observeCartTotal() {
        viewModelScope.launch {
            observeCartTotalUseCase()
                .collect { total ->
                    _cartTotal.value = total
                }
        }
    }
    
    fun onAction(action: ProductAction) {
        when (action) {
            is ProductAction.AddToCart -> addToCart(action.productId)
            is ProductAction.Retry -> loadProducts()
        }
    }
    
    private fun addToCart(productId: String) {
        viewModelScope.launch {
            addToCartUseCase(productId, quantity = 1)
                .onFailure { error ->
                    // Handle error (show snackbar, etc.)
                }
        }
    }
}

sealed interface ProductUiState {
    data object Loading : ProductUiState
    data class Success(val products: List<Product>) : ProductUiState
    data class Error(val message: String) : ProductUiState
}

sealed interface ProductAction {
    data class AddToCart(val productId: String) : ProductAction
    data object Retry : ProductAction
}
```

## Dependency Injection

Use Hilt for DI:

### Domain Module
```kotlin
@Module
@InstallIn(SingletonComponent::class)
object DomainModule {
    
    @Provides
    @Singleton
    fun provideGetProductsUseCase(
        repository: ProductRepository
    ): GetProductsUseCase {
        return GetProductsUseCase(repository)
    }
    
    @Provides
    @Singleton
    fun provideAddToCartUseCase(
        cartRepository: CartRepository,
        productRepository: ProductRepository
    ): AddToCartUseCase {
        return AddToCartUseCase(cartRepository, productRepository)
    }
}
```

### Data Module
```kotlin
@Module
@InstallIn(SingletonComponent::class)
object DataModule {
    
    @Provides
    @Singleton
    fun provideProductRepository(
        remoteDataSource: ProductRemoteDataSource,
        localDataSource: ProductLocalDataSource,
        mapper: ProductMapper
    ): ProductRepository {
        return ProductRepositoryImpl(remoteDataSource, localDataSource, mapper)
    }
    
    @Provides
    @Singleton
    fun provideProductMapper(): ProductMapper {
        return ProductMapper()
    }
}
```

## Testing Strategy

### Domain Layer Tests (Pure Kotlin)

```kotlin
class GetProductsUseCaseTest {
    
    private lateinit var useCase: GetProductsUseCase
    private val mockRepository = mockk<ProductRepository>()
    
    @Before
    fun setup() {
        useCase = GetProductsUseCase(mockRepository)
    }
    
    @Test
    fun `when repository returns products, filters by category`() = runTest {
        // Arrange
        val products = listOf(
            Product(id = "1", name = "A", category = "Electronics"),
            Product(id = "2", name = "B", category = "Books")
        )
        coEvery { mockRepository.getProducts() } returns Result.success(products)
        
        // Act
        val result = useCase(category = "Electronics")
        
        // Assert
        assertTrue(result.isSuccess)
        assertEquals(1, result.getOrNull()?.size)
        assertEquals("A", result.getOrNull()?.first()?.name)
    }
}
```

### Data Layer Tests

```kotlin
class ProductRepositoryImplTest {
    
    private lateinit var repository: ProductRepositoryImpl
    private val mockRemote = mockk<ProductRemoteDataSource>()
    private val mockLocal = mockk<ProductLocalDataSource>()
    private val mapper = ProductMapper()
    
    @Before
    fun setup() {
        repository = ProductRepositoryImpl(mockRemote, mockLocal, mapper)
    }
    
    @Test
    fun `when remote succeeds, caches data locally`() = runTest {
        // Arrange
        val dtos = listOf(ProductDto(/* ... */))
        coEvery { mockRemote.fetchProducts() } returns dtos
        coEvery { mockLocal.saveProducts(any()) } just Runs
        
        // Act
        repository.getProducts()
        
        // Assert
        coVerify { mockLocal.saveProducts(any()) }
    }
}
```

### Presentation Layer Tests

```kotlin
class ProductViewModelTest {
    
    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()
    
    private lateinit var viewModel: ProductViewModel
    private val mockGetProductsUseCase = mockk<GetProductsUseCase>()
    
    @Before
    fun setup() {
        viewModel = ProductViewModel(mockGetProductsUseCase, /* ... */)
    }
    
    @Test
    fun `when use case succeeds, state updates to Success`() = runTest {
        // Arrange
        val products = listOf(Product(/* ... */))
        coEvery { mockGetProductsUseCase(any()) } returns Result.success(products)
        
        // Act
        viewModel.loadProducts()
        
        // Assert
        assertTrue(viewModel.uiState.value is ProductUiState.Success)
    }
}
```

## Best Practices

### ✅ Do

1. **Keep domain layer pure Kotlin** - No Android dependencies
2. **Use interfaces in domain layer** - For repositories
3. **Single responsibility use cases** - One operation per use case
4. **Map between layers** - Don't expose DTOs/Entities to UI
5. **Use dependency injection** - Constructor injection preferred
6. **Test each layer independently** - Mock dependencies

### ❌ Don't

1. **Don't put Android code in domain** - No Context, Resources, etc.
2. **Don't skip layers** - ViewModel should use use cases, not repositories
3. **Don't share models across layers** - Use mappers
4. **Don't put business logic in ViewModel** - Belongs in use cases
5. **Don't create "God" use cases** - Keep them focused

## Common Patterns

### Result Wrapper
```kotlin
sealed class Result<out T> {
    data class Success<T>(val data: T) : Result<T>()
    data class Error(val exception: Exception) : Result<Nothing>()
}
```

### Resource for UI States
```kotlin
sealed class Resource<out T> {
    data object Loading : Resource<Nothing>()
    data class Success<T>(val data: T) : Resource<T>()
    data class Error(val message: String) : Resource<Nothing>()
}
```

## Summary

Clean Architecture provides:
- ✅ **Testability**: Each layer tested independently
- ✅ **Maintainability**: Changes isolated to specific layers
- ✅ **Flexibility**: Easy to swap implementations
- ✅ **Scalability**: Clear structure for growing codebase
- ✅ **Team Collaboration**: Clear boundaries and responsibilities

The key is **strict adherence to dependency rules** and **proper separation of concerns**.
