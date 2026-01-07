---
name: android-dev
description: "Comprehensive Android development assistant for Kotlin and Jetpack Compose. Use when: (1) Converting XML layouts to Compose, (2) Reviewing Android code for best practices, (3) Creating ViewModels and Screens, (4) Writing Android tests, (5) Implementing MVVM/MVI architecture, (6) Optimizing Compose performance, (7) Analyzing memory leaks and lifecycle issues. Covers XML-to-Compose migration, code quality review, testing patterns, and modern Android development workflows."
---

# Android Development Assistant

Modern Android development guide covering Jetpack Compose, Kotlin best practices, architecture patterns, and comprehensive testing strategies.

## When to Use This Skill

- Converting XML layouts to Jetpack Compose
- Reviewing Android/Kotlin code for quality and performance
- Creating Screen, ViewModel, and repository patterns
- Writing unit and UI tests for Android components
- Implementing MVVM, MVI, or Clean Architecture
- Optimizing Compose recomposition and performance
- Analyzing memory leaks and Context lifecycle issues
- Generating boilerplate code for screens and ViewModels
- Setting up testing infrastructure

## Core Workflows

### 1. XML to Compose Migration

**When to use**: Converting existing XML layouts to Jetpack Compose.

**Process**:
1. Analyze XML complexity using `scripts/xml_analyzer.py`
2. Consult `references/xml-to-compose/basic-components.md` for simple components
3. For complex layouts, refer to `references/xml-to-compose/complex-layouts.md`
4. Apply styling guidance from `references/xml-to-compose/styling-theming.md`
5. Convert animations using `references/xml-to-compose/animations.md`

**Quick reference**:
- LinearLayout → Column/Row
- TextView → Text
- EditText → TextField/OutlinedTextField
- RecyclerView → LazyColumn/LazyRow
- ConstraintLayout → Box with Modifier or ConstraintLayout (Compose)

### 2. Code Review

**When to use**: Reviewing Android code for quality, performance, and best practices.

**Process**:
1. Start with `references/code-review/android-checklist.md` for Android-specific checks
2. Review Kotlin code using `references/code-review/kotlin-best-practices.md`
3. For Compose code, apply `references/code-review/compose-patterns.md`
4. Check against `references/code-review/common-antipatterns.md`

**Key areas**:
- Memory leaks (Context references in ViewModel)
- Lifecycle issues (coroutine scoping)
- Compose recomposition performance
- Thread safety and concurrency
- Testing coverage

### 3. Code Generation

**When to use**: Creating new screens, ViewModels, or test files.

**Available generators**:
- `scripts/generate_screen.py` - Generate complete Screen + ViewModel + Preview
- `scripts/generate_viewmodel.py` - Generate ViewModel boilerplate
- `scripts/test_generator.py` - Generate test templates

**Templates available** in `assets/templates/`:
- Basic Screen with state management
- List Screen with LazyColumn
- Form Screen with validation
- ViewModel with StateFlow

### 4. Testing

**When to use**: Writing or reviewing Android tests.

**Resources**:
- `references/testing/unit-testing-guide.md` - ViewModel and Repository tests
- `references/testing/ui-testing-guide.md` - Compose UI testing
- `references/testing/test-templates.md` - Ready-to-use templates

**Test types covered**:
- Unit tests (ViewModel, UseCase, Repository)
- UI tests (Compose testing)
- Integration tests
- Test doubles (Mock, Fake, Stub)

### 5. Architecture Implementation

**When to use**: Structuring app architecture or refactoring.

**Patterns**:
- MVVM: `references/architecture/mvvm-patterns.md`
- MVI: `references/architecture/mvi-patterns.md`
- Clean Architecture: `references/architecture/clean-architecture.md`

## Quick Start Examples

### Example 1: Convert XML to Compose
```
User: "Convert this RecyclerView XML layout to Compose"

Process:
1. Analyze the XML structure
2. Identify adapter pattern and item layout
3. Convert to LazyColumn with proper key
4. Apply state hoisting principles
```

### Example 2: Review ViewModel
```
User: "Review this ViewModel for memory leaks"

Process:
1. Check for Context references
2. Verify coroutine scope usage (viewModelScope)
3. Ensure no Activity/Fragment references
4. Check StateFlow/LiveData usage
5. Validate error handling
```

### Example 3: Generate Test
```
User: "Generate unit tests for this ViewModel"

Process:
1. Run scripts/test_generator.py
2. Apply template from references/testing/
3. Include test cases for success, error, and edge cases
```

## Best Practices

### Compose Development
1. **State Management**: Use `remember` for composition-scoped state, `rememberSaveable` for config changes
2. **Side Effects**: Use appropriate effect handlers (LaunchedEffect, DisposableEffect)
3. **Performance**: Provide keys for LazyList items, use `derivedStateOf` for computed values
4. **Stability**: Mark state classes with `@Stable`, use `data class` for state

### Kotlin Conventions
1. **Coroutines**: Always scope to lifecycle (viewModelScope, lifecycleScope)
2. **Flow**: Prefer Flow over LiveData for reactive streams
3. **Sealed Classes**: Use for state and event representation
4. **Extension Functions**: For clarity and reusability

### Architecture
1. **Single Source of Truth**: State should have one source
2. **Unidirectional Data Flow**: Events up, state down
3. **Separation of Concerns**: Clear layer boundaries
4. **Dependency Injection**: Use Hilt/Koin for DI

## Common Issues and Solutions

### Memory Leaks
- **Problem**: ViewModel holds Activity reference
- **Solution**: Use Application Context or avoid Context in ViewModel
- **Reference**: `references/code-review/android-checklist.md`

### Compose Recomposition
- **Problem**: Unnecessary recompositions causing performance issues
- **Solution**: Use `remember`, provide stable keys, mark data classes as `@Stable`
- **Reference**: `references/code-review/compose-patterns.md`

### Threading Issues
- **Problem**: Database or network calls on main thread
- **Solution**: Use coroutines with Dispatchers.IO
- **Reference**: `references/code-review/kotlin-best-practices.md`

## Integration with Development Tools

### Android Studio
- Use with code review features
- Generate files directly in project structure
- Integrate with existing testing framework

### CI/CD
- Use scripts for automated checks
- Generate test reports
- Validate architecture compliance

## Notes

- All code examples use Jetpack Compose and Material 3
- Kotlin Coroutines and Flow are preferred over RxJava
- Testing uses MockK, JUnit 5, and Compose Test
- Architecture patterns follow Google's official recommendations
- For specific libraries (Hilt, Room, Retrofit), refer to individual references
