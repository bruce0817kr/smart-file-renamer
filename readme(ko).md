# Contributing to Smart File Renamer

First off, thank you for considering contributing to Smart File Renamer! 🎉

## 🌟 Ways to Contribute

### 1. Report Bugs 🐛

Found a bug? Please create an issue with:
- Clear title and description
- Steps to reproduce
- Expected vs actual behavior
- Screenshots if applicable
- Environment (OS, Python version)

### 2. Suggest Features 💡

Have an idea? Open an issue with:
- Clear use case
- Expected behavior
- Why it would be useful
- Mock-ups if applicable

### 3. Share Presets 📋

Created a useful filename rule? Share it!
```python
# Example: Your custom preset
{
  "name": "Construction Documents",
  "format": "[ProjectCode]_[DocType]_[Date].pdf",
  "guide": """
    - ProjectCode: Construction project identifier
    - DocType: Blueprint, Permit, Invoice, etc.
    - Date: Document date (YYYYMMDD)
  """,
  "examples": [
    "PROJ2024_Blueprint_20240615.pdf",
    "PROJ2024_Permit_20240620.pdf"
  ]
}
```

### 4. Translate 🌍

Help make this tool available in more languages:
- UI translations
- Documentation translations
- README translations

Currently supported: English, Korean (한국어)
Planned: Japanese (日本語), Chinese (中文)

### 5. Code Contributions 💻

#### Development Setup
```bash
# Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/smart-file-renamer.git
cd smart-file-renamer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-dev.txt

# Run tests
pytest

# Run the application
python main.py
```

#### Code Style

- Follow PEP 8
- Use type hints
- Write docstrings
- Add tests for new features
```python
def process_document(file_path: str, rule: Dict[str, Any]) -> str:
    """
    Process a document and generate filename.
    
    Args:
        file_path: Path to the PDF file
        rule: Naming rule configuration
        
    Returns:
        Generated filename
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If rule is invalid
    """
    pass
```

#### Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_file_processor.py::test_pdf_extraction
```

#### Pull Request Process

1. **Create a branch**
```bash
   git checkout -b feature/your-feature-name
```

2. **Make changes**
   - Write clean, readable code
   - Add tests
   - Update documentation

3. **Commit**
```bash
   git commit -m "feat: add support for new document type"
```
   
   Use conventional commits:
   - `feat:` New feature
   - `fix:` Bug fix
   - `docs:` Documentation
   - `style:` Formatting
   - `refactor:` Code restructuring
   - `test:` Adding tests
   - `chore:` Maintenance

4. **Push and create PR**
```bash
   git push origin feature/your-feature-name
```
   
   In your PR description:
   - Describe what you changed
   - Link related issues
   - Add screenshots if UI changes
   - Checklist:
     - [ ] Tests pass
     - [ ] Documentation updated
     - [ ] No breaking changes

### 6. Document Types 📄

Adding a new document type? Follow this structure:
```python
DOCUMENT_TYPES = {
    "your_doc_type": {
        "keywords": ["keyword1", "keyword2"],
        "critical_fields": ["field1", "field2"],
        "naming_format": "[Field1]_[Field2]_[Date].pdf",
        "ocr_priority": "first_page",  # or "full_document"
        "privacy_level": "medium"  # low, medium, high
    }
}
```

Test with real documents and submit examples!

## 🎯 Priority Areas

We especially welcome contributions in:

1. **New Document Types**: Healthcare, legal, education sectors
2. **Language Support**: Non-English document understanding
3. **Performance**: Faster processing, lower memory usage
4. **UI/UX**: Better user experience
5. **Documentation**: Tutorials, examples, guides

## 📋 Development Guidelines

### Project Structure
```
smart-file-renamer/
├── src/
│   ├── core/           # Core logic
│   ├── ai/             # AI integration
│   ├── ui/             # GUI components
│   └── utils/          # Utilities
├── tests/              # Test files
├── docs/               # Documentation
├── presets/            # Community presets
└── examples/           # Example files
```

### Adding Features

1. Discuss in an issue first
2. Keep changes focused
3. Maintain backward compatibility
4. Update relevant documentation
5. Add tests

### Code Review Process

All submissions require review. We aim to:
- Respond within 48 hours
- Provide constructive feedback
- Merge within a week if approved

## 🤝 Community

- **Questions**: Use [GitHub Discussions](https://github.com/yourusername/smart-file-renamer/discussions)
- **Chat**: [Discord Server](#) (coming soon)
- **Email**: dev@smartfilerenamer.com

## 🏆 Recognition

Contributors will be:
- Listed in README.md
- Credited in release notes
- Given contributor badge
- Invited to maintainer team (for significant contributions)

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

## Thank You! 🙏

Every contribution, no matter how small, makes a difference. Thank you for helping make Smart File Renamer better!

Happy coding! 💻✨