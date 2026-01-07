@Composable
fun MyScreen(
    viewModel: MyViewModel = hiltViewModel(),
    modifier: Modifier = Modifier
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    
    MyScreenContent(
        uiState = uiState,
        onEvent = viewModel::onEvent,
        modifier = modifier
    )
}

@Composable
private fun MyScreenContent(
    uiState: MyUiState,
    onEvent: (MyEvent) -> Unit,
    modifier: Modifier = Modifier
) {
    Scaffold(
        topBar = {
            TopAppBar(title = { Text("My Screen") })
        }
    ) { padding ->
        when (uiState) {
            is MyUiState.Loading -> LoadingState()
            is MyUiState.Success -> SuccessState(uiState.data)
            is MyUiState.Error -> ErrorState(uiState.message)
        }
    }
}
