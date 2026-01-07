#!/usr/bin/env python3
"""Generate complete Screen + ViewModel + Preview structure for Android Compose"""
import sys, os
from pathlib import Path

def to_camel_case(name): return ''.join(word.capitalize() for word in name.replace('-', '_').split('_'))

def generate_screen(screen_name, package_name, output_dir="."):
    camel_name = to_camel_case(screen_name)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    viewmodel = f'''package {package_name}.viewmodel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class {camel_name}ViewModel @Inject constructor() : ViewModel() {{
    private val _uiState = MutableStateFlow<{camel_name}UiState>({camel_name}UiState.Loading)
    val uiState: StateFlow<{camel_name}UiState> = _uiState.asStateFlow()
    
    init {{ loadData() }}
    
    fun loadData() {{
        viewModelScope.launch {{
            _uiState.value = {camel_name}UiState.Loading
            try {{
                _uiState.value = {camel_name}UiState.Success("Data")
            }} catch (e: Exception) {{
                _uiState.value = {camel_name}UiState.Error(e.message ?: "Error")
            }}
        }}
    }}
}}

sealed class {camel_name}UiState {{
    data object Loading : {camel_name}UiState()
    data class Success(val data: String) : {camel_name}UiState()
    data class Error(val message: String) : {camel_name}UiState()
}}'''
    
    screen = f'''package {package_name}.ui.screen
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle

@Composable
fun {camel_name}Screen(viewModel: {camel_name}ViewModel = hiltViewModel()) {{
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    
    Scaffold(topBar = {{ TopAppBar(title = {{ Text("{camel_name}") }}) }}) {{ padding ->
        Box(Modifier.fillMaxSize().padding(padding)) {{
            when (uiState) {{
                is {camel_name}UiState.Loading -> CircularProgressIndicator(Modifier.align(Alignment.Center))
                is {camel_name}UiState.Success -> Text((uiState as {camel_name}UiState.Success).data)
                is {camel_name}UiState.Error -> Text((uiState as {camel_name}UiState.Error).message)
            }}
        }}
    }}
}}'''
    
    (output_path / f"{camel_name}ViewModel.kt").write_text(viewmodel)
    (output_path / f"{camel_name}Screen.kt").write_text(screen)
    print(f"✅ Generated {camel_name}ViewModel.kt and {camel_name}Screen.kt")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: generate_screen.py <name> <package> [output_dir]")
        sys.exit(1)
    generate_screen(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ".")
