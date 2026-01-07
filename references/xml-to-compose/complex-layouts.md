# XML to Compose: Complex Layouts

Advanced conversions for RecyclerView, ConstraintLayout, ViewPager, and other complex components.

## RecyclerView → LazyColumn / LazyRow

### Basic RecyclerView Conversion

**XML (RecyclerView + Adapter Pattern)**:
```xml
<!-- layout.xml -->
<androidx.recyclerview.widget.RecyclerView
    android:id="@+id/recyclerView"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    tools:listitem="@layout/item_product" />
```

```xml
<!-- item_product.xml -->
<LinearLayout
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:padding="16dp">
    <TextView
        android:id="@+id/productName"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content" />
</LinearLayout>
```

```kotlin
// Adapter
class ProductAdapter : RecyclerView.Adapter<ProductViewHolder>() {
    private var products = listOf<Product>()
    
    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ProductViewHolder {
        val view = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_product, parent, false)
        return ProductViewHolder(view)
    }
    
    override fun onBindViewHolder(holder: ProductViewHolder, position: Int) {
        holder.bind(products[position])
    }
}

// Activity
recyclerView.adapter = ProductAdapter()
recyclerView.layoutManager = LinearLayoutManager(this)
```

**Compose (LazyColumn)**:
```kotlin
@Composable
fun ProductList(
    products: List<Product>,
    modifier: Modifier = Modifier
) {
    LazyColumn(modifier = modifier) {
        items(
            items = products,
            key = { product -> product.id } // ⚠️ CRITICAL for performance
        ) { product ->
            ProductItem(product)
        }
    }
}

@Composable
fun ProductItem(product: Product) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(16.dp)
    ) {
        Text(text = product.name)
    }
}
```

### LazyColumn with Different Item Types

**XML (ViewType in Adapter)**:
```kotlin
// Adapter with multiple view types
override fun getItemViewType(position: Int): Int {
    return when (items[position]) {
        is Header -> TYPE_HEADER
        is Item -> TYPE_ITEM
    }
}
```

**Compose**:
```kotlin
@Composable
fun MixedContentList(items: List<ListItem>) {
    LazyColumn {
        items(items, key = { it.id }) { item ->
            when (item) {
                is ListItem.Header -> HeaderItem(item)
                is ListItem.Content -> ContentItem(item)
                is ListItem.Footer -> FooterItem(item)
            }
        }
    }
}
```

### LazyColumn with Sticky Headers

**Compose**:
```kotlin
@Composable
fun ListWithStickyHeaders(groupedItems: Map<String, List<Item>>) {
    LazyColumn {
        groupedItems.forEach { (header, items) ->
            stickyHeader {
                Text(
                    text = header,
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(MaterialTheme.colorScheme.primaryContainer)
                        .padding(16.dp),
                    style = MaterialTheme.typography.titleMedium
                )
            }
            
            items(items, key = { it.id }) { item ->
                ItemRow(item)
            }
        }
    }
}
```

### Horizontal RecyclerView → LazyRow

**XML**:
```xml
<androidx.recyclerview.widget.RecyclerView
    android:orientation="horizontal" />
```

**Compose**:
```kotlin
@Composable
fun HorizontalList(items: List<Item>) {
    LazyRow(
        contentPadding = PaddingValues(horizontal = 16.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        items(items, key = { it.id }) { item ->
            ItemCard(item)
        }
    }
}
```

### Grid Layout (RecyclerView with GridLayoutManager)

**XML**:
```kotlin
recyclerView.layoutManager = GridLayoutManager(context, 2) // 2 columns
```

**Compose**:
```kotlin
@Composable
fun GridList(items: List<Item>) {
    LazyVerticalGrid(
        columns = GridCells.Fixed(2), // Or GridCells.Adaptive(minSize = 128.dp)
        contentPadding = PaddingValues(16.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        items(items, key = { it.id }) { item ->
            ItemCard(item)
        }
    }
}
```

### Important LazyList Considerations

#### 1. Always Provide Keys
```kotlin
// ❌ Bad: No key
LazyColumn {
    items(products) { product ->
        ProductItem(product)
    }
}

// ✅ Good: With key
LazyColumn {
    items(products, key = { it.id }) { product ->
        ProductItem(product)
    }
}
```

#### 2. Handle Loading States
```kotlin
@Composable
fun ProductList(uiState: ProductUiState) {
    when (uiState) {
        is ProductUiState.Loading -> {
            Box(Modifier.fillMaxSize()) {
                CircularProgressIndicator(Modifier.align(Alignment.Center))
            }
        }
        is ProductUiState.Success -> {
            LazyColumn {
                items(uiState.products, key = { it.id }) { product ->
                    ProductItem(product)
                }
            }
        }
        is ProductUiState.Error -> {
            ErrorScreen(uiState.message)
        }
    }
}
```

#### 3. Scroll State Management
```kotlin
@Composable
fun RememberScrollPosition() {
    val scrollState = rememberLazyListState()
    
    LazyColumn(state = scrollState) {
        // ...
    }
    
    // Access scroll position
    val isScrolled = scrollState.firstVisibleItemIndex > 0
}
```

## ConstraintLayout → Box + Modifiers or ConstraintLayout (Compose)

### Option 1: Convert to Box with Modifiers (Simpler)

**XML**:
```xml
<androidx.constraintlayout.widget.ConstraintLayout
    android:layout_width="match_parent"
    android:layout_height="wrap_content">
    
    <ImageView
        android:id="@+id/avatar"
        app:layout_constraintStart_toStartOf="parent"
        app:layout_constraintTop_toTopOf="parent" />
    
    <TextView
        android:id="@+id/name"
        app:layout_constraintStart_toEndOf="@id/avatar"
        app:layout_constraintTop_toTopOf="@id/avatar" />
    
    <TextView
        android:id="@+id/subtitle"
        app:layout_constraintStart_toEndOf="@id/avatar"
        app:layout_constraintTop_toBottomOf="@id/name" />
</androidx.constraintlayout.widget.ConstraintLayout>
```

**Compose (with Row)**:
```kotlin
@Composable
fun UserProfile(user: User) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(16.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        AsyncImage(
            model = user.avatarUrl,
            contentDescription = null,
            modifier = Modifier.size(48.dp)
        )
        
        Column {
            Text(
                text = user.name,
                style = MaterialTheme.typography.titleMedium
            )
            Text(
                text = user.subtitle,
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}
```

### Option 2: Use ConstraintLayout (Compose version)

**Compose (with ConstraintLayout)**:
```kotlin
@Composable
fun UserProfileConstraint(user: User) {
    ConstraintLayout(
        modifier = Modifier.fillMaxWidth()
    ) {
        val (avatar, name, subtitle) = createRefs()
        
        AsyncImage(
            model = user.avatarUrl,
            contentDescription = null,
            modifier = Modifier
                .size(48.dp)
                .constrainAs(avatar) {
                    start.linkTo(parent.start)
                    top.linkTo(parent.top)
                }
        )
        
        Text(
            text = user.name,
            modifier = Modifier.constrainAs(name) {
                start.linkTo(avatar.end, margin = 12.dp)
                top.linkTo(avatar.top)
            }
        )
        
        Text(
            text = user.subtitle,
            modifier = Modifier.constrainAs(subtitle) {
                start.linkTo(avatar.end, margin = 12.dp)
                top.linkTo(name.bottom)
            }
        )
    }
}
```

**When to use ConstraintLayout in Compose**:
- Complex positioning that's hard to achieve with Row/Column/Box
- Need percentage-based positioning
- Circular positioning or chains
- Otherwise, prefer Row/Column/Box for simplicity

## ViewPager → HorizontalPager

**XML + Adapter**:
```kotlin
viewPager.adapter = object : FragmentPagerAdapter(supportFragmentManager) {
    override fun getItem(position: Int) = fragments[position]
    override fun getCount() = fragments.size
}
```

**Compose**:
```kotlin
@Composable
fun ImageCarousel(images: List<String>) {
    val pagerState = rememberPagerState(pageCount = { images.size })
    
    Column {
        HorizontalPager(
            state = pagerState,
            modifier = Modifier
                .fillMaxWidth()
                .height(200.dp)
        ) { page ->
            AsyncImage(
                model = images[page],
                contentDescription = null,
                modifier = Modifier.fillMaxSize()
            )
        }
        
        // Page indicator
        Row(
            Modifier
                .fillMaxWidth()
                .padding(16.dp),
            horizontalArrangement = Arrangement.Center
        ) {
            repeat(images.size) { index ->
                val color = if (pagerState.currentPage == index) 
                    MaterialTheme.colorScheme.primary 
                else 
                    MaterialTheme.colorScheme.outline
                
                Box(
                    modifier = Modifier
                        .padding(4.dp)
                        .size(8.dp)
                        .background(color, CircleShape)
                )
            }
        }
    }
}
```

## SwipeRefreshLayout → PullRefresh

**XML**:
```xml
<androidx.swiperefreshlayout.widget.SwipeRefreshLayout
    android:id="@+id/swipeRefresh">
    <RecyclerView ... />
</androidx.swiperefreshlayout.widget.SwipeRefreshLayout>
```

**Compose**:
```kotlin
@Composable
fun RefreshableList(
    isRefreshing: Boolean,
    onRefresh: () -> Unit,
    items: List<Item>
) {
    val pullRefreshState = rememberPullRefreshState(
        refreshing = isRefreshing,
        onRefresh = onRefresh
    )
    
    Box(Modifier.pullRefresh(pullRefreshState)) {
        LazyColumn {
            items(items, key = { it.id }) { item ->
                ItemRow(item)
            }
        }
        
        PullRefreshIndicator(
            refreshing = isRefreshing,
            state = pullRefreshState,
            modifier = Modifier.align(Alignment.TopCenter)
        )
    }
}
```

## TabLayout → TabRow

**XML**:
```xml
<com.google.android.material.tabs.TabLayout
    android:id="@+id/tabs" />
```

**Compose**:
```kotlin
@Composable
fun TabScreen() {
    var selectedTab by remember { mutableStateOf(0) }
    val tabs = listOf("Tab 1", "Tab 2", "Tab 3")
    
    Column {
        TabRow(selectedTabIndex = selectedTab) {
            tabs.forEachIndexed { index, title ->
                Tab(
                    selected = selectedTab == index,
                    onClick = { selectedTab = index },
                    text = { Text(title) }
                )
            }
        }
        
        // Content for selected tab
        when (selectedTab) {
            0 -> Tab1Content()
            1 -> Tab2Content()
            2 -> Tab3Content()
        }
    }
}
```

## BottomNavigationView → NavigationBar

**XML**:
```xml
<com.google.android.material.bottomnavigation.BottomNavigationView
    android:id="@+id/bottom_nav" />
```

**Compose**:
```kotlin
@Composable
fun AppBottomBar(
    currentRoute: String,
    onNavigate: (String) -> Unit
) {
    NavigationBar {
        NavigationBarItem(
            selected = currentRoute == "home",
            onClick = { onNavigate("home") },
            icon = { Icon(Icons.Default.Home, "Home") },
            label = { Text("Home") }
        )
        NavigationBarItem(
            selected = currentRoute == "search",
            onClick = { onNavigate("search") },
            icon = { Icon(Icons.Default.Search, "Search") },
            label = { Text("Search") }
        )
        NavigationBarItem(
            selected = currentRoute == "profile",
            onClick = { onNavigate("profile") },
            icon = { Icon(Icons.Default.Person, "Profile") },
            label = { Text("Profile") }
        )
    }
}
```

## CoordinatorLayout → Custom Scroll Behavior

**XML (Collapsing Toolbar)**:
```xml
<androidx.coordinatorlayout.widget.CoordinatorLayout>
    <com.google.android.material.appbar.AppBarLayout>
        <com.google.android.material.appbar.CollapsingToolbarLayout>
            <ImageView />
            <Toolbar />
        </com.google.android.material.appbar.CollapsingToolbarLayout>
    </com.google.android.material.appbar.AppBarLayout>
    <RecyclerView />
</androidx.coordinatorlayout.widget.CoordinatorLayout>
```

**Compose**:
```kotlin
@Composable
fun CollapsingToolbarScreen() {
    val scrollBehavior = TopAppBarDefaults.exitUntilCollapsedScrollBehavior()
    
    Scaffold(
        modifier = Modifier.nestedScroll(scrollBehavior.nestedScrollConnection),
        topBar = {
            LargeTopAppBar(
                title = { Text("Title") },
                scrollBehavior = scrollBehavior
            )
        }
    ) { padding ->
        LazyColumn(
            contentPadding = padding
        ) {
            // Content
        }
    }
}
```

## Performance Tips

### 1. Use Keys in LazyLists
```kotlin
// ✅ Good
LazyColumn {
    items(items, key = { it.id }) { ... }
}
```

### 2. Avoid Heavy Computations in Item Composables
```kotlin
// ❌ Bad
@Composable
fun ItemRow(item: Item) {
    val expensiveResult = calculateSomething(item) // Recomputes on every scroll
    Text(expensiveResult)
}

// ✅ Good
@Composable
fun ItemRow(item: Item) {
    val expensiveResult = remember(item) {
        calculateSomething(item) // Only recomputes when item changes
    }
    Text(expensiveResult)
}
```

### 3. Use ContentType for Different Item Types
```kotlin
LazyColumn {
    items(
        items = items,
        key = { it.id },
        contentType = { it::class } // Helps Compose reuse compositions
    ) { item ->
        when (item) {
            is Header -> HeaderItem(item)
            is Content -> ContentItem(item)
        }
    }
}
```

## Common Migration Patterns

### Pattern 1: Item Click Handling
```kotlin
// In ViewModel or state holder
@Composable
fun ProductList(
    products: List<Product>,
    onProductClick: (Product) -> Unit
) {
    LazyColumn {
        items(products, key = { it.id }) { product ->
            ProductItem(
                product = product,
                onClick = { onProductClick(product) }
            )
        }
    }
}

@Composable
fun ProductItem(
    product: Product,
    onClick: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick)
    ) {
        // Content
    }
}
```

### Pattern 2: Loading More Items (Pagination)
```kotlin
@Composable
fun PaginatedList(
    items: List<Item>,
    isLoading: Boolean,
    onLoadMore: () -> Unit
) {
    val listState = rememberLazyListState()
    
    LazyColumn(state = listState) {
        items(items, key = { it.id }) { item ->
            ItemRow(item)
        }
        
        if (isLoading) {
            item {
                Box(
                    modifier = Modifier.fillMaxWidth(),
                    contentAlignment = Alignment.Center
                ) {
                    CircularProgressIndicator()
                }
            }
        }
    }
    
    // Detect when reaching the end
    LaunchedEffect(listState) {
        snapshotFlow { listState.layoutInfo.visibleItemsInfo.lastOrNull()?.index }
            .collect { lastIndex ->
                if (lastIndex != null && lastIndex >= items.size - 3 && !isLoading) {
                    onLoadMore()
                }
            }
    }
}
```

## Next Steps

- For styling and theming conversions, see `styling-theming.md`
- For animation conversions, see `animations.md`
- For state management patterns, see `../architecture/mvvm-patterns.md`
