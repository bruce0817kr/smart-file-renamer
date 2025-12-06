# Smart File Renamer - Code Guideline

## 1. Project Overview
- **Name**: Smart File Renamer
- **Description**: AI-powered desktop application to automatically rename scanned documents.
- **Stack**: Python 3.10+, PyQt6, Google Gemini 2.0 Flash, SQLite.

## 2. Tech Stack & Libraries
- **Language**: Python 3.10+
- **GUI Framework**: PyQt6 (use `PyQt6.QtWidgets`, `PyQt6.QtCore`)
- **AI Integration**: `google-generativeai` (Google Gen AI SDK for Python)
- **PDF Processing**: `PyMuPDF` (fitz)
- **File Monitoring**: `watchdog`
- **Testing**: `pytest`, `pytest-qt`, `pytest-asyncio`
- **Linting/Formatting**: `ruff`, `black`

## 3. Architecture & Patterns
- **Pattern**: MVC (Model-View-Controller) or MVVM adapted for Qt (Signals & Slots).
  - **View**: `.ui` files or Python classes in `src/gui/`
  - **Controller/Logic**: `src/core/` (Watcher, Processor)
- **Asynchronous Operations**: Use `QThread` or `QRunnable` for long-running tasks (AI calls, File I/O) to keep the GUI responsive. Avoid blocking the main thread.
- **Dependency Injection**: Pass dependencies (like `GeminiClient`, `Database`) to classes rather than hardcoding.

## 4. Coding Standards
- **Type Hinting**: Rigidly enforced. Use `typing` module (`List`, `Optional`, `Dict`, `Callable`).
  ```python
  def process_file(path: str) -> Optional[str]:
      ...
  ```
- **Docstrings**: Google Style Docstrings for all classes and functions.
- **Naming**: 
  - Classes: `PascalCase`
  - Functions/Variables: `snake_case`
  - Constants: `SCREAMING_SNAKE_CASE`
- **Error Handling**: Use explicit `try-except` blocks. Log errors using `logging` module (configure in `src/utils/logger.py`).

## 5. Development Workflow (Vooster specific)
- **TDD**: Write strictly failing tests first.
  - Locate tests in `tests/`.
  - Use `pytest` fixtures for setup.
- **Pre-commit**: Run `ruff check .` before committing.

## 6. Directory Structure
```
smart-file-renamer/
├── src/
│   ├── core/           # Business logic (Watcher, RenameEngine)
│   ├── gui/            # PyQt6 Widgets and Windows
│   ├── utils/          # Helper functions (Logging, Config)
│   └── main.py         # Entry point
├── tests/              # Pytest tests
├── .env                # API Keys (GEMINI_API_KEY)
└── poetry.lock / pyproject.toml
```

## 7. AI & Prompt Engineering
- Use `google-generativeai` client.
- Prompts should be stored in `src/core/prompts.py` or a config file, not hardcoded in logic.
- Handle API rate limits and errors gracefully.
