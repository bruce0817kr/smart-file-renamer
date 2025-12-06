# Technical Requirements Document (TRD)
# Smart File Renamer - AI 기반 파일명 자동화 시스템

## 1. System Overview

### 1.1 Architecture Type
**Desktop Application** with optional cloud learning features
- Primary: Standalone desktop application (Windows/Mac/Linux)
- Secondary: Optional cloud sync for collective learning

### 1.2 Tech Stack

#### Core Application
```
Language: Python 3.10+
GUI Framework: PyQt6 / PySide6
Packaging: PyInstaller / cx_Freeze
```

#### AI/ML Components
```
Primary LLM: Google Gemini 2.0 Flash API
- Free tier: 15 requests/min, 1,500 requests/day
- Vision API for native PDF/image processing
- Fallback: GPT-4o mini, Claude Haiku 4

OCR Engine: 
- Primary: Gemini Vision API (no separate OCR needed)
- Fallback: Tesseract OCR (offline mode)

PDF Processing: PyMuPDF (fitz)
Image Processing: Pillow
```

#### Data & Storage
```
Local Database: SQLite
Configuration: YAML/JSON
Encryption: cryptography library (Fernet)
API Key Storage: Windows Credential Manager / macOS Keychain / Linux Secret Service
```

#### Optional Cloud Components
```
Backend (if enabled): FastAPI
Database: PostgreSQL (for collective learning)
Authentication: OAuth 2.0 / JWT
Deployment: Docker containers
```

## 2. System Architecture

### 2.1 Application Layers

```
┌─────────────────────────────────────────┐
│         Presentation Layer              │
│  (PyQt6 GUI, User Settings, Preview)    │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│         Business Logic Layer            │
│  • File Watcher                         │
│  • Document Type Detector               │
│  • Naming Rule Engine                   │
│  • AI Prompt Generator                  │
│  • Learning Data Collector              │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│         Service Layer                   │
│  • Gemini API Client                    │
│  • OCR Service                          │
│  • PDF Processor                        │
│  • Encryption Service                   │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│         Data Layer                      │
│  • SQLite (Local Learning DB)           │
│  • File System Access                   │
│  • Config Management                    │
└─────────────────────────────────────────┘
```

### 2.2 Core Components

#### A. File Watcher Service
```python
Technologies: watchdog library
Responsibilities:
- Monitor specified directories for new files
- Filter by file extensions (.pdf, .jpg, .png, .tiff)
- Queue files for processing
- Handle file lock/unlock states
```

#### B. Document Analyzer
```python
Technologies: PyMuPDF, Pillow, Gemini Vision API
Responsibilities:
- Extract first 1-2 pages from PDF
- Optimize image quality (resize to 150 DPI)
- Crop to relevant sections (title area detection)
- Pass to AI for analysis
```

#### C. AI Naming Engine
```python
Technologies: Gemini API, JSON parsing
Responsibilities:
- Generate context-aware prompts
- Include few-shot examples from user history
- Parse structured JSON responses
- Validate extracted fields
- Calculate confidence scores
```

#### D. Rule Engine
```python
Technologies: Python dataclasses, YAML
Responsibilities:
- Store document type definitions
- Apply naming format templates
- Validate filename constraints
- Handle special characters and length limits
```

#### E. Learning System
```python
Technologies: SQLite, pandas (for analysis)
Responsibilities:
- Record user corrections
- Anonymize sensitive data
- Analyze correction patterns
- Generate improvement suggestions
- (Optional) Sync with central server
```

## 3. Data Models

### 3.1 Document Type Definition
```python
@dataclass
class DocumentType:
    type_id: str
    name: str
    keywords: List[str]
    critical_fields: List[str]
    naming_format: str
    ocr_priority: str  # 'first_page', 'all_pages', 'title_area'
    privacy_level: str  # 'low', 'medium', 'high'
    validation_rules: Dict[str, Any]
```

### 3.2 Naming Rule
```python
@dataclass
class NamingRule:
    rule_id: str
    format_template: str
    components: List[Component]
    ai_guide: str
    examples: List[Example]
    
@dataclass
class Component:
    name: str
    required: bool
    max_length: int
    allowed_values: Optional[List[str]]
    extraction_hint: str
```

### 3.3 Learning Record
```python
@dataclass
class LearningRecord:
    record_id: str
    timestamp: datetime
    document_type: str
    ai_suggestion: str
    user_correction: str
    correction_type: str  # 'simplified', 'reordered', 'value_corrected'
    is_anonymized: bool
    is_shared: bool
```

### 3.4 Database Schema

```sql
-- Document Types
CREATE TABLE document_types (
    type_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    keywords JSON,
    critical_fields JSON,
    naming_format TEXT,
    ocr_priority TEXT,
    privacy_level TEXT,
    validation_rules JSON,
    usage_count INTEGER DEFAULT 0,
    last_updated TIMESTAMP
);

-- User Rules
CREATE TABLE naming_rules (
    rule_id TEXT PRIMARY KEY,
    rule_name TEXT,
    format_template TEXT,
    components JSON,
    ai_guide TEXT,
    examples JSON,
    is_active BOOLEAN,
    created_at TIMESTAMP
);

-- Learning Data
CREATE TABLE learning_records (
    record_id TEXT PRIMARY KEY,
    timestamp TIMESTAMP,
    document_type TEXT,
    ai_suggestion TEXT,
    user_correction TEXT,
    correction_type TEXT,
    confidence_before REAL,
    confidence_after REAL,
    is_shared BOOLEAN
);

-- Processing History
CREATE TABLE processing_history (
    history_id TEXT PRIMARY KEY,
    file_path TEXT,
    original_filename TEXT,
    new_filename TEXT,
    document_type TEXT,
    extracted_fields JSON,
    confidence_score REAL,
    user_approved BOOLEAN,
    processed_at TIMESTAMP
);

-- API Usage Stats
CREATE TABLE api_usage (
    usage_id TEXT PRIMARY KEY,
    api_key_hash TEXT,
    request_count INTEGER,
    date DATE,
    model_used TEXT
);
```

## 4. API Integration

### 4.1 Gemini API Integration

```python
API Endpoint: https://generativelanguage.googleapis.com/v1/models/gemini-2.0-flash:generateContent

Request Format:
{
    "contents": [{
        "parts": [
            {"text": "prompt"},
            {"inline_data": {
                "mime_type": "application/pdf",
                "data": "base64_encoded_pdf"
            }}
        ]
    }]
}

Rate Limiting:
- Implement exponential backoff
- Queue management for batch processing
- Track daily/monthly usage per API key
```

### 4.2 Multi-API Key Management

```python
class APIKeyManager:
    """
    Manages multiple API keys with automatic failover
    """
    def get_active_key(self) -> str:
        # Priority: Personal key > Shared key
        # Check quota before returning
        # Rotate if quota exceeded
        
    def validate_key(self, key: str) -> ValidationResult:
        # Test API key
        # Return quota information
        
    def track_usage(self, key: str, tokens: int):
        # Update local usage counter
        # Warn if approaching limits
```

## 5. Security & Privacy

### 5.1 API Key Security
```
Storage: OS-level secure storage
- Windows: Credential Manager
- macOS: Keychain
- Linux: Secret Service API

Encryption: AES-256 for local data
Never log API keys
```

### 5.2 Document Privacy
```
Privacy Levels:
- LOW: Business documents (company name visible)
- MEDIUM: Financial docs (amounts anonymized)
- HIGH: Personal docs (all PII masked)

Processing:
- High privacy docs: 1st page only
- Sensitive fields: Auto-masked before LLM
- Option: Local OCR only (no cloud API)
```

### 5.3 Data Anonymization
```python
def anonymize_for_learning(text: str) -> str:
    """
    Remove PII before uploading to collective learning
    """
    # Replace: 회사명 → COMPANY_A
    # Replace: 인명 → PERSON_1  
    # Replace: 사업자번호 → BRN_XXX
    # Preserve: 날짜 패턴, 문서 구조
```

## 6. Performance Requirements

### 6.1 Processing Speed
```
Single Document: < 5 seconds (including API call)
Batch Processing: 10 documents/minute
Large PDFs (50+ pages): Extract first 2 pages only
Image Optimization: Resize to max 2048px width
```

### 6.2 Resource Usage
```
Memory: < 500MB for typical usage
Disk Space: < 100MB installation
CPU: Minimal (I/O and network bound)
```

### 6.3 Optimization Strategies
```
1. Parallel Processing
   - ThreadPoolExecutor for multiple files
   - Max 3-5 concurrent API calls
   
2. Caching
   - Cache document type detection results
   - Cache frequently used prompts
   
3. Smart Extraction
   - Page detection: Only extract relevant pages
   - Region detection: Crop to title/header areas
   - Resolution adjustment: 600dpi → 150dpi for API
```

## 7. Error Handling

### 7.1 API Errors
```python
Error Types:
- Quota Exceeded: Switch to fallback API key
- Network Error: Retry with exponential backoff
- Invalid Response: Log and request user review
- Timeout: Reduce image size, retry

Retry Logic:
- Max 3 retries
- Delays: 1s, 2s, 4s
- Fallback to manual mode after failures
```

### 7.2 File Processing Errors
```python
Error Types:
- Locked File: Wait and retry (max 3 attempts)
- Corrupted PDF: Skip, log error
- Unsupported Format: Skip with warning
- Insufficient Permissions: Alert user

Recovery:
- Move failed files to review folder
- Generate error report
- Allow manual retry
```

## 8. Testing Strategy

### 8.1 Unit Tests
```
Framework: pytest
Coverage Target: > 80%

Test Cases:
- Document type detection (30+ document types)
- Filename validation (special chars, length limits)
- API key management (rotation, validation)
- Anonymization (PII removal verification)
```

### 8.2 Integration Tests
```
Test Scenarios:
- End-to-end file processing
- Multi-API key failover
- Batch processing with mixed document types
- Learning data collection and replay
```

### 8.3 Performance Tests
```
Tools: pytest-benchmark
Metrics:
- Processing time per document type
- Memory usage during batch operations
- API quota consumption rate
```

## 9. Deployment

### 9.1 Desktop Application
```
Packaging:
- Windows: PyInstaller → .exe installer (NSIS)
- macOS: py2app → .dmg
- Linux: AppImage

Auto-Update:
- Check GitHub releases on startup
- Download and apply updates
- Preserve user settings and learning data
```

### 9.2 Optional Cloud Service
```
If collective learning enabled:

Backend Deployment:
- Docker containers
- API Gateway: FastAPI
- Database: PostgreSQL
- Hosting: Cloud provider or self-hosted

Update Distribution:
- Weekly preset updates
- Document type additions
- Pattern improvements
```

## 10. Development Phases

### Phase 1: MVP (Week 1-2)
```
✓ Basic GUI (PyQt6)
✓ File watcher
✓ Gemini API integration
✓ 5 core document types
✓ Simple naming rules
✓ Local storage only
```

### Phase 2: Enhanced (Week 3-4)
```
✓ 30+ document types
✓ Advanced naming rules UI
✓ Learning system (local)
✓ Multi-API key support
✓ Batch processing
✓ Error handling & logging
```

### Phase 3: Collective Learning (Week 5-6)
```
✓ Anonymization engine
✓ Central learning server (optional)
✓ Preset auto-update
✓ Community contributions
✓ Analytics dashboard
```

### Phase 4: Polish (Week 7-8)
```
✓ Comprehensive testing
✓ Performance optimization
✓ Installer creation
✓ Documentation
✓ Open source release
```

## 11. Monitoring & Analytics

### 11.1 Local Analytics
```
Tracked Metrics:
- Processing success rate
- Average confidence scores
- User correction frequency
- API usage per key
- Document type distribution
```

### 11.2 Optional Cloud Analytics
```
If user opts in:
- Aggregate accuracy improvements
- Common document types
- Naming pattern preferences
- Error patterns
```

## 12. Scalability Considerations

### 12.1 Local Scalability
```
Designed for:
- 100-1000 documents/day per user
- 10-50 concurrent users (different machines)
- Local database: < 1GB for 100K records
```

### 12.2 Cloud Scalability
```
If deployed centrally:
- Horizontal scaling: Multiple API servers
- Database sharding: By organization
- CDN: For preset distribution
- Rate limiting: Per-user quotas
```

## 13. Future Enhancements

### Potential Features
```
1. OCR improvements
   - Handwriting recognition
   - Table extraction
   - Multi-column layout handling

2. Advanced AI
   - Custom fine-tuned models
   - On-device small models (for privacy)
   - Multi-modal analysis (text + layout)

3. Integration
   - Google Drive / Dropbox sync
   - Email attachment processing
   - Scanner direct integration

4. Collaboration
   - Team shared presets
   - Organization-wide rules
   - Role-based access control
```

## 14. Technical Risks & Mitigation

### Risk 1: API Quota Exhaustion
```
Mitigation:
- Multi-key rotation
- Local caching
- Offline OCR fallback
- Usage monitoring & alerts
```

### Risk 2: Poor AI Accuracy
```
Mitigation:
- Few-shot learning with examples
- Iterative prompt engineering
- User feedback loop
- Ensemble with multiple models
```

### Risk 3: Privacy Concerns
```
Mitigation:
- Local-first architecture
- Optional cloud features
- Strong anonymization
- Transparent data usage policy
```

### Risk 4: Cross-Platform Compatibility
```
Mitigation:
- Use cross-platform libraries
- Test on all major OS versions
- Abstract OS-specific code
- Continuous integration testing
```

---

## Appendix A: Technology Justification

### Why Gemini 2.0 Flash?
1. **Native PDF/Image Processing**: No separate OCR needed
2. **Cost**: Free tier sufficient for most users (1,500/day)
3. **Speed**: ~1 second response time
4. **Quality**: Excellent Korean language support
5. **Vision**: Built-in document understanding

### Why PyQt6?
1. **Cross-Platform**: Windows, macOS, Linux
2. **Native Look**: OS-native widgets
3. **Rich Features**: File dialogs, system tray, etc.
4. **Active Development**: Well-maintained
5. **License**: GPL/Commercial available

### Why SQLite?
1. **Zero Configuration**: No separate server
2. **Portable**: Single file database
3. **Reliable**: ACID compliant
4. **Fast**: For local queries
5. **Embedded**: No external dependencies

---

## Appendix B: API Cost Analysis

### Gemini API Pricing (if exceeding free tier)
```
Input: $0.075 per 1M tokens
Output: $0.30 per 1M tokens

Estimated per document:
- Input: ~2,000 tokens (2 pages + prompt)
- Output: ~200 tokens (JSON response)

Cost per 1,000 documents:
- Input: 2M tokens × $0.075 = $0.15
- Output: 0.2M tokens × $0.30 = $0.06
- Total: ~$0.21 per 1,000 docs

Monthly (10,000 docs): ~$2.10
```

### Break-even Analysis
```
Free tier per user: 45,000/month
10 users: 450,000 docs/month free
50 users: 2,250,000 docs/month free

Typical SMB usage: 5,000 docs/month
→ Covered by 1-2 personal API keys
→ Effectively FREE for most organizations
```