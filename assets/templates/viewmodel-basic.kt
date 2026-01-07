@HiltViewModel
class MyViewModel @Inject constructor(
    private val repository: MyRepository
) : ViewModel() {
    
    private val _uiState = MutableStateFlow<MyUiState>(MyUiState.Loading)
    val uiState: StateFlow<MyUiState> = _uiState.asStateFlow()
    
    init {
        loadData()
    }
    
    fun loadData() {
        viewModelScope.launch {
            _uiState.value = MyUiState.Loading
            try {
                val data = repository.getData()
                _uiState.value = MyUiState.Success(data)
            } catch (e: Exception) {
                _uiState.value = MyUiState.Error(e.message ?: "Unknown error")
            }
        }
    }
    
    fun onEvent(event: MyEvent) {
        when (event) {
            is MyEvent.Refresh -> loadData()
        }
    }
}

sealed class MyUiState {
    data object Loading : MyUiState()
    data class Success(val data: MyData) : MyUiState()
    data class Error(val message: String) : MyUiState()
}

sealed class MyEvent {
    data object Refresh : MyEvent()
}
