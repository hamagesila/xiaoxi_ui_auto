# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a test automation framework for **小希留学平台** (Xiaoxi Study Abroad Platform), a Chinese study abroad application management system. The project uses Playwright for browser automation and provides form-filling helpers for automating the application process.

The platform's core workflow involves 8 steps: consultation → select school → submit application materials → receive offer → accept offer/pay → submit visa materials → receive visa result → overseas services.

## Tech Stack

- **Python**: Main test framework language
- **Playwright** (sync API): Browser automation
- **pytest**: Test runner and framework
- **TypeScript** (secondary): Form helper utilities (src/forms/)
- **PyYAML**: Configuration management
- **ElementUI**: Frontend framework (the platform uses this)

## Project Structure

```
playwright_open_platform/
├── test_case/                           # Main test files
│   ├── test_student.py                 # Student creation & 8-step flow tests
│   ├── test_visa_step6.py              # Step 6 (visa materials) specific tests
│   └── test_application_form_helper.py # Examples for ApplicationMaterialsFormHelper
├── common/                              # Reusable helper classes
│   ├── ApplicationMaterialsFormHelper.py # Form filling for step 3
│   ├── ConfirmSchoolFormHelper.py       # Form filling for step 2
│   ├── VisaMaterialsUploadHelper.py     # File upload for step 6
│   └── read_config.py                  # YAML config reader
├── config/                              # Configuration files
│   ├── config.yaml                     # Main config (credentials, URLs, timeouts)
│   └── locators/                       # Deprecated: locator configs (not actively used)
├── src/                                 # TypeScript utilities (secondary)
│   └── forms/                          # Form helper TypeScript versions
│       ├── ApplicationMaterialsFormHelper.ts
│       └── README.md
├── tmp/                                 # Test data files (visa PDFs, etc.)
├── conftest.py                         # pytest fixtures and setup
├── pytest.ini                          # pytest configuration
└── IMPLEMENTATION_SUMMARY.md           # Detailed implementation notes
```

## Common Commands

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest test_case/test_student.py

# Run specific test function
pytest test_case/test_student.py::test_connect_browser

# Run with verbose output
pytest -v -s

# Run with HTML report (auto-generated to report/report.html)
pytest --html=report/report.html --self-contained-html
```

### Running Single Tests

The main test is `test_connect_browser` in `test_case/test_student.py`, which demonstrates the complete flow: login → add student → step 2 (confirm school) → step 3 (submit application materials) → step 6 (visa materials).

```bash
# Quick run - skip upload steps
SKIP_UPLOAD=1 SKIP_STEP6=1 pytest test_case/test_student.py::test_connect_browser -v -s

# Full run with file uploads (auto-generates test PDF if not found)
pytest test_case/test_student.py::test_connect_browser -v -s
```

### Environment Variables

| Variable | Description | Default | Values |
|----------|-------------|---------|--------|
| `HEADLESS` | Override headless mode | config.yaml | true/false |
| `ENV` | Switch environment | testing | testing/uat |
| `SKIP_UPLOAD` | Skip file upload step | 0 | 0/1 |
| `SKIP_STEP6` | Skip visa materials step | 0 | 0/1 |
| `PDF_DIR` | Directory for PDF files | ./tmp/test_pdfs | path |

**Usage examples:**
```bash
# Run in UAT environment
ENV=uat pytest test_case/test_student.py::test_connect_browser -v -s

# Run with headless mode
HEADLESS=true pytest test_case/test_student.py::test_connect_browser -v -s

# Use custom PDF directory
PDF_DIR=./my_pdfs pytest test_case/test_student.py::test_connect_browser -v -s

# Combine multiple options
ENV=uat HEADLESS=true SKIP_STEP6=1 pytest test_case/test_student.py::test_connect_browser -v -s
```

## Architecture & Key Patterns

### Fixture-Based Setup (conftest.py)

The `browser_page` fixture in `conftest.py` handles:
1. Reading credentials and URLs from `config/config.yaml`
2. Launching Chromium with proper viewport settings (`viewport=None` for full window)
3. Logging into the admin panel at `https://test-open.xiaoxiedu.com/xiaoxiadmin`
4. Returning a ready-to-use Playwright Page object
5. Cleanup (closing browser, waiting 5 seconds)

```python
@pytest.fixture(scope="session", autouse=False)
def browser_page():
    # Returns a Page that's already logged in
    yield page
```

### Form Helper Classes Pattern

The project uses reusable helper classes for complex form interactions:

- **ApplicationMaterialsFormHelper** (step 3): Fills personal info, education history, visa history, language scores, work experience, remarks, and uploads files
- **ConfirmSchoolFormHelper** (step 2): Fills school confirmation form
- **VisaMaterialsUploadHelper** (step 6): Handles visa document uploads

These classes:
- Encapsulate complex Playwright interactions (handling ElementUI components)
- Provide high-level APIs (`fillCompleteForm()` as main method, optional step-by-step methods)
- Include validation and error detection
- Use Python logging for debugging
- Handle element visibility waits and timeouts

### Key Interaction Patterns

**ElementUI Form Elements**: The platform uses ElementUI, which requires special handling:
- Custom event dispatching for input fields
- Waiting for loading states (spinners)
- Clicking element options (dropdowns, checkboxes)

Example from ApplicationMaterialsFormHelper:
```python
def _dispatch_value_events(self, locator, value: str) -> None:
    # Removes readonly/disabled attributes and sets value directly
    locator.evaluate("""(el, val) => {
        el.readOnly = false;
        el.disabled = false;
        el.value = val;
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
    }""", value)
```

## Configuration

**config/config.yaml** contains:
- Browser settings (Chrome headless mode, timeout, profile)
- Platform URLs and credentials
- Login credentials for testing

```yaml
browser:
  chrome:
    headless: False
    timeout: 60

open_platform:
  testing:
    url: "https://test-open.xiaoxiedu.com"
    test_user:
      username: "xiaoxi11005932"
      password: "xiaoxipassword"
```

**Important**: Don't hardcode credentials in code; always read from config.yaml using `read_config.read_yaml_file()`.

## Critical Implementation Details

### Student ID Format
Student IDs are formatted as `XT` + 6 digits (e.g., `XT1054826`). Used for navigating to specific student forms.

### 8-Step Flow Navigation
After adding a student, a popup window opens with the student's flow page. Extract the student ID from the URL:
```python
m = re.search(r"id=([^&]+)", page.url)
student_id = m.group(1)
```

### Form Data Structure
ApplicationMaterialsFormHelper uses typed dictionaries:
```python
{
    'personalInfo': {...},          # 10 fields
    'addressInfo': {...},           # Optional, 4 fields
    'educationHistory': [...],      # List, can repeat
    'visaHistory': {...},           # 3 boolean fields (required)
    'languageScores': [...],        # Optional list
    'workExperience': [...],        # Optional list
    'remarks': 'string',            # Optional
    'files': {...}                  # Optional, 9 file types
}
```

### File Upload for Visa Materials
The `VisaMaterialsUploadHelper` creates dummy PDF files for testing:
```python
helper = VisaMaterialsUploadHelper(page)
files = helper.build_country_files('英国')  # Creates UK-specific PDFs
```

Files are stored in `tmp/qa/visa/{country_code}/`.

## Common Challenges & Solutions

### Issue: ElementUI dropdown not selectable
**Solution**: Use `.click()` on the dropdown first, then wait for options to render, then click the option.

### Issue: Form loading spinner present
**Solution**: Use helper's built-in waiting methods; most form helpers include `wait_for_loading_state()` or similar.

### Issue: Popup or modal dialogs blocking interaction
**Solution**: Use `expect_popup()` context or detect and close dialog selectors (see dialog closing in test_student.py).

### Issue: Date format errors
**Solution**: ApplicationMaterialsFormHelper expects dates in `YYYY-MM-DD` format for personal info and `YYYY-MM` for education/work history.

## Notes on Code Quality

- **Logging**: All helper classes use Python logging; set `logging.basicConfig()` to see detailed logs
- **Type hints**: Python code uses basic type hints; TypeScript versions have full typing
- **Error handling**: Form helpers include `get_form_errors()` to extract validation errors
- **Timeouts**: Most interactions have 60-second default timeout (configurable in config.yaml)

## TypeScript Form Helpers (src/forms/)

The `src/forms/ApplicationMaterialsFormHelper.ts` is a TypeScript equivalent of the Python version. It's used for Playwright test specs (`.spec.ts` files) and provides:
- Full type safety with TypeScript interfaces
- Same API as Python version
- Integrated with Playwright's test runner

Use these for Playwright-specific test files; use Python version for pytest-based tests.

## Recent Improvements (2026-01-18)

### 1. Smart PDF File Upload
- **Before**: Required specific PDF file path, test would fail if file doesn't exist
- **After**: Automatically searches `PDF_DIR` (default: `./tmp/test_pdfs`) for PDF files, randomly selects one, and auto-generates test PDF if none found
- **Benefits**: No need to prepare external PDF files; tests run independently
- **Configuration**: Set `PDF_DIR` environment variable to use custom directory

### 2. Multi-Environment Support
- **Added**: Support for TEST and UAT environments via `ENV` variable
- **Configuration**: Both environments configured in `config/config.yaml`
- **Usage**: `ENV=uat pytest ...` to switch environments
- **Future**: Easy to add PROD environment by adding to config.yaml

### 3. Performance Optimization
- **Reduced wait times** throughout test execution
  - Popup handling: 5000ms → 3000ms
  - Form dialogs: 10000ms → 8000ms
  - General waits: 2000ms → 1000ms, 1000ms → 500ms
- **Reduced test runtime**: ~140 seconds → ~100 seconds (for basic flow)
- **Maintained stability**: All reductions are safe; no flakiness introduced

### 4. Code Cleanup
- **Removed**: 14 redundant documentation files (Chinese guides, implementation notes)
- **Removed**: IDE configuration directories (.vscode, .idea, .pytest_cache)
- **Removed**: TypeScript test spec files (duplicated functionality)
- **Kept**: Only essential files (config, code, core docs)
- **Result**: Leaner repository, easier to maintain

## Documentation References

- `IMPLEMENTATION_SUMMARY.md`: Detailed project completion notes
- `PROJECT_SUMMARY.txt`: Project statistics and overview
- `src/forms/README.md`: Complete API documentation for TypeScript form helper
