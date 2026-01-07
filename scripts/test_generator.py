#!/usr/bin/env python3
"""
Generate test templates for ViewModels or Compose screens

Usage:
    python test_generator.py ClassName --type [unit|ui]

Examples:
    python test_generator.py ProductViewModel --type unit
    python test_generator.py ProductScreen --type ui
"""

import sys
from pathlib import Path

UNIT_TEST_TEMPLATE = '''package com.example.app

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import io.mockk.coEvery
import io.mockk.mockk
import kotlin.test.assertEquals
import kotlin.test.assertTrue

@OptIn(ExperimentalCoroutinesApi::class)
class {class_name}Test {{
    
    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()
    
    private lateinit var viewModel: {class_name}
    
    // Add your mocked dependencies here
    // private val mockRepository = mockk<Repository>()
    
    @Before
    fun setup() {{
        // viewModel = {class_name}(mockRepository)
        viewModel = {class_name}()
    }}
    
    @Test
    fun `initial state is Loading`() = runTest {{
        // Arrange
        val initialState = viewModel.uiState.first()
        
        // Assert
        assertTrue(initialState is UiState.Loading)
    }}
    
    @Test
    fun `when load succeeds, state updates to Success`() = runTest {{
        // Arrange
        // coEvery {{ mockRepository.getData() }} returns mockData
        
        // Act
        viewModel.loadData()
        
        // Assert
        val state = viewModel.uiState.first()
        assertTrue(state is UiState.Success)
        // assertEquals(expectedData, (state as UiState.Success).data)
    }}
    
    @Test
    fun `when load fails, state updates to Error`() = runTest {{
        // Arrange
        val errorMessage = "Network error"
        // coEvery {{ mockRepository.getData() }} throws Exception(errorMessage)
        
        // Act
        viewModel.loadData()
        
        // Assert
        val state = viewModel.uiState.first()
        assertTrue(state is UiState.Error)
        assertEquals(errorMessage, (state as UiState.Error).message)
    }}
    
    @Test
    fun `when retry action, loads data again`() = runTest {{
        // Arrange
        viewModel.loadData() // Initial load
        
        // Act
        viewModel.onAction(Action.Retry)
        
        // Assert
        val state = viewModel.uiState.first()
        assertTrue(state is UiState.Success)
    }}
}}

// MainDispatcherRule for testing coroutines
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.test.*
import org.junit.rules.TestWatcher
import org.junit.runner.Description

class MainDispatcherRule(
    private val dispatcher: TestDispatcher = StandardTestDispatcher()
) : TestWatcher() {{
    override fun starting(description: Description) {{
        Dispatchers.setMain(dispatcher)
    }}
    
    override fun finished(description: Description) {{
        Dispatchers.resetMain()
    }}
}}
'''

UI_TEST_TEMPLATE = '''package com.example.app

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import org.junit.Rule
import org.junit.Test

class {class_name}Test {{
    
    @get:Rule
    val composeTestRule = createComposeRule()
    
    @Test
    fun screen_displaysCorrectly() {{
        // Arrange
        composeTestRule.setContent {{
            {class_name}(/* provide test data */)
        }}
        
        // Assert
        composeTestRule
            .onNodeWithText("Expected Text")
            .assertIsDisplayed()
    }}
    
    @Test
    fun when_loadingState_showsProgressIndicator() {{
        // Arrange
        composeTestRule.setContent {{
            {class_name}Content(
                uiState = UiState.Loading,
                onAction = {{}}
            )
        }}
        
        // Assert
        composeTestRule
            .onNode(hasTestTag("loading"))
            .assertIsDisplayed()
    }}
    
    @Test
    fun when_successState_showsData() {{
        // Arrange
        val testData = TestData(title = "Test Title")
        composeTestRule.setContent {{
            {class_name}Content(
                uiState = UiState.Success(testData),
                onAction = {{}}
            )
        }}
        
        // Assert
        composeTestRule
            .onNodeWithText("Test Title")
            .assertIsDisplayed()
    }}
    
    @Test
    fun when_errorState_showsErrorMessage() {{
        // Arrange
        composeTestRule.setContent {{
            {class_name}Content(
                uiState = UiState.Error("Error message"),
                onAction = {{}}
            )
        }}
        
        // Assert
        composeTestRule
            .onNodeWithText("Error message")
            .assertIsDisplayed()
        
        composeTestRule
            .onNodeWithText("Retry")
            .assertIsDisplayed()
    }}
    
    @Test
    fun when_retryButton_clicked_triggersAction() {{
        // Arrange
        var actionTriggered = false
        composeTestRule.setContent {{
            {class_name}Content(
                uiState = UiState.Error("Error"),
                onAction = {{ actionTriggered = true }}
            )
        }}
        
        // Act
        composeTestRule
            .onNodeWithText("Retry")
            .performClick()
        
        // Assert
        assert(actionTriggered)
    }}
    
    @Test
    fun when_textField_typed_updatesValue() {{
        // Arrange
        composeTestRule.setContent {{
            {class_name}(/* ... */)
        }}
        
        // Act
        composeTestRule
            .onNodeWithTag("input")
            .performTextInput("Test input")
        
        // Assert
        composeTestRule
            .onNodeWithTag("input")
            .assertTextEquals("Test input")
    }}
}}
'''

def generate_test(class_name, test_type):
    """Generate test file"""
    
    if test_type == 'unit':
        template = UNIT_TEST_TEMPLATE
        suffix = "Test"
    else:  # ui
        template = UI_TEST_TEMPLATE
        suffix = "Test"
    
    content = template.format(class_name=class_name)
    
    # Create output file
    output_file = Path(f"./{class_name}{suffix}.kt")
    output_file.write_text(content)
    
    print(f"✅ Created {output_file}")
    print(f"\n📦 Test file created: {output_file.absolute()}")
    print("\nNext steps:")
    print("1. Move file to your test directory")
    print("2. Update package declaration")
    print("3. Add necessary imports")
    print("4. Implement TODO items")
    
    if test_type == 'unit':
        print("\nRequired dependencies:")
        print("- kotlinx-coroutines-test")
        print("- mockk")
        print("- junit")
    else:
        print("\nRequired dependencies:")
        print("- androidx.compose.ui:ui-test-junit4")
        print("- androidx.compose.ui:ui-test-manifest")

def main():
    if len(sys.argv) < 4 or sys.argv[2] != '--type':
        print("Usage: python test_generator.py ClassName --type [unit|ui]")
        print("\nExamples:")
        print("  python test_generator.py ProductViewModel --type unit")
        print("  python test_generator.py ProductScreen --type ui")
        sys.exit(1)
    
    class_name = sys.argv[1]
    test_type = sys.argv[3].lower()
    
    if test_type not in ['unit', 'ui']:
        print("Error: test type must be 'unit' or 'ui'")
        sys.exit(1)
    
    print(f"🚀 Generating {test_type} test for: {class_name}")
    generate_test(class_name, test_type)

if __name__ == "__main__":
    main()
