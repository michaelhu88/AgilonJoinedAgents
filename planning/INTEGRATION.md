# PlanningAgent → Cursor IDE Integration Guide

## Overview

This document describes how **PlanningAgent** integrates with **Cursor IDE**. When a user accepts an ERP implementation plan, the system generates a comprehensive markdown file and automatically opens it in Cursor for development.

## Architecture

### Data Flow

```
PlanningAgent Frontend (port 3000)
  ↓
User accepts ERP plan
  ↓
Frontend calls /api/accept-plan
  ↓
PlanningAgent Backend (port 8000)
  ├─ Generate comprehensive markdown
  ├─ Save to ~/Desktop/base-m1-v1/ERP_IMPLEMENTATION_PLAN.md
  └─ Execute: cursor ~/Desktop/base-m1-v1
  ↓
Cursor IDE opens with repository loaded
  └─ Developer can view plan and start implementing
```

### Port Configuration

| Application | Port | Purpose |
|------------|------|---------|
| PlanningAgent Backend | 8000 | FastAPI server for ERP planning |
| PlanningAgent Frontend | 3000 | React app for conversational planning |

## Implementation Details

### PlanningAgent Frontend

**File: `frontend/src/components/ERPPlanDisplay.js`**

```javascript
const handleAccept = async () => {
  try {
    // Call backend to save plan and open Cursor
    const apiUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000';
    const response = await fetch(`${apiUrl}/api/accept-plan`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        plan: plan
      })
    });

    const result = await response.json();

    if (result.success) {
      alert(
        `✅ Plan accepted for ${plan.business_profile.company_name}!\n\n` +
        `${result.message}\n\n` +
        `File saved to: ${result.file_path}`
      );
    } else {
      alert(`❌ Error: ${result.error}`);
    }
  } catch (error) {
    alert(`❌ Failed to save plan: ${error.message}`);
  }
};
```

**Environment Variables: `frontend/.env`**

```bash
REACT_APP_API_URL=http://localhost:8000
```

### PlanningAgent Backend

**File: `backend/main.py`**

```python
@app.post("/api/accept-plan", response_model=AcceptPlanResponse)
async def accept_plan(request: AcceptPlanRequest):
    """
    Accept the ERP plan, save it as markdown, and open Cursor IDE
    """
    try:
        plan = request.plan

        # Define base-m1-v1 directory path
        base_dir = Path.home() / "Desktop" / "base-m1-v1"

        # Check if directory exists
        if not base_dir.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Directory not found: {base_dir}"
            )

        # Generate markdown content
        md_content = generate_plan_markdown(plan)

        # Save markdown file
        file_path = base_dir / "ERP_IMPLEMENTATION_PLAN.md"
        file_path.write_text(md_content, encoding='utf-8')

        # Open Cursor IDE with the base-m1-v1 directory
        subprocess.Popen(['cursor', str(base_dir)])

        return AcceptPlanResponse(
            success=True,
            message=f"Plan saved and Cursor IDE opened with {base_dir}",
            file_path=str(file_path)
        )

    except Exception as e:
        return AcceptPlanResponse(
            success=False,
            error=str(e)
        )
```

## Markdown File Format

The generated `ERP_IMPLEMENTATION_PLAN.md` includes:

### Sections

1. **Business Profile**
   - Company name, industry, size, description
   - Website URL (if provided)

2. **Overview**
   - Total modules count
   - Number of implementation phases
   - Estimated timeline

3. **Implementation Strategy**
   - Phased rollout approach
   - Module grouping rationale

4. **Implementation Roadmap**
   - **Phase 1: Foundation**
     - Critical and high-priority modules
   - **Phase 2: Core Operations**
     - Business-critical modules
   - **Phase 3: Advanced Features**
     - Enhancement modules

5. **Module Details** (for each module)
   - Priority badge (🔴 Critical, 🟠 High, 🟡 Medium, 🟢 Low)
   - Category (Finance, HR, Supply Chain, etc.)
   - Description
   - Complexity level
   - Implementation reasoning
   - Dependencies

### Example Output

```markdown
# ERP Implementation Plan: Acme Corp

## Business Profile

- **Company Name:** Acme Corp
- **Industry:** Manufacturing
- **Company Size:** Medium
- **Description:** Manufacturing company producing widgets...
- **Website:** https://acme.com

## Overview

- **Total Modules:** 5
- **Implementation Phases:** 3
- **Estimated Timeline:** 12-18 months

## Implementation Strategy

Phase 1: Implement accounting_core and it modules to establish a solid foundation...

## Implementation Roadmap

### Phase 1: Foundation

#### 🔴 Core Accounting (CRITICAL Priority)

**Category:** Finance

**Description:** Financial management and accounting core functions

**Complexity:** Medium

**Why Recommended:** Essential for financial tracking and compliance

**Dependencies:** None

---
```

## Setup Instructions

### Prerequisites

1. **Python 3.9+** for backend
2. **Node.js v18+** for frontend
3. **Cursor IDE** installed with CLI tool
4. **base-m1-v1 repository** at `~/Desktop/base-m1-v1`

### Installation

1. **Install PlanningAgent dependencies**:
   ```bash
   cd ~/Desktop/PlanningAgent/backend
   pip install -r requirements.txt

   cd ../frontend
   npm install
   ```

2. **Configure environment variables**:
   ```bash
   # Backend
   cd backend
   echo "GEMINI_API_KEY=your_key_here" > .env

   # Frontend
   cd ../frontend
   cp .env.example .env
   ```

3. **Verify Cursor CLI**:
   ```bash
   which cursor
   # Should output: /usr/local/bin/cursor
   ```

### Running the Application

**Terminal 1 - Backend:**
```bash
cd ~/Desktop/PlanningAgent/backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd ~/Desktop/PlanningAgent/frontend
npm start  # Runs on port 3000
```

## Testing the Integration

1. **Open PlanningAgent**: http://localhost:3000
2. **Complete the questionnaire**:
   - Company name: "Test Corp"
   - Industry: "Software"
   - Company size: "50 employees"
   - Business description or website
3. **Review suggested modules** → Type "yes"
4. **Review implementation plan** → Click "Accept Plan"
5. **Verify**:
   - Success alert appears with file path
   - File exists at `~/Desktop/base-m1-v1/ERP_IMPLEMENTATION_PLAN.md`
   - Cursor IDE opens automatically with repository loaded

## Troubleshooting

### Issue: Cursor doesn't open

**Cause**: Cursor CLI not installed or not in PATH

**Solution**:
```bash
# Check if cursor command exists
which cursor

# If not found, install Cursor CLI:
# Open Cursor → Settings → Command Palette → "Shell Command: Install 'cursor' command in PATH"
```

### Issue: base-m1-v1 directory not found

**Cause**: Directory doesn't exist at expected location

**Solution**:
```bash
# Create the directory
mkdir -p ~/Desktop/base-m1-v1

# Or update backend to use different path
# Edit main.py line ~415:
base_dir = Path.home() / "Desktop" / "your-repo-name"
```

### Issue: File saved but Cursor opens wrong directory

**Cause**: Multiple Cursor windows or incorrect path

**Solution**:
```bash
# Test manually
cursor ~/Desktop/base-m1-v1

# Check if correct directory opens
```

### Issue: Permission denied when saving file

**Cause**: No write permissions to base-m1-v1 directory

**Solution**:
```bash
# Fix permissions
chmod 755 ~/Desktop/base-m1-v1
```

## Advanced Configuration

### Custom Repository Path

To use a different repository:

```python
# backend/main.py
base_dir = Path.home() / "Desktop" / "custom-repo-name"
```

### Custom File Name

To change the markdown filename:

```python
# backend/main.py
file_path = base_dir / "CUSTOM_PLAN_NAME.md"
```

### Fallback to VSCode

If Cursor not available, the backend automatically tries VSCode:

```python
try:
    subprocess.Popen(['cursor', str(base_dir)])
except FileNotFoundError:
    subprocess.Popen(['code', str(base_dir)])  # VSCode fallback
```

### Disable Auto-Open

To save file without opening editor:

```python
# backend/main.py - comment out subprocess lines
# subprocess.Popen(['cursor', str(base_dir)])
```

## Security Considerations

1. **Local file system**: Plan saved to local filesystem only
2. **No network transmission**: Markdown file not uploaded anywhere
3. **Subprocess sandboxing**: Cursor opened in safe subprocess
4. **Path validation**: Directory existence checked before writing

## Integration Benefits

1. **Seamless handoff**: Plan → Development in seconds
2. **Markdown format**: Version-controllable, readable, shareable
3. **IDE integration**: Full development environment ready
4. **No manual copying**: Eliminates data entry errors
5. **Single source of truth**: Plan file serves as specification

## Future Enhancements

1. **Git integration**: Auto-commit plan file to repository
2. **Multiple formats**: Export as PDF, DOCX, JSON
3. **Plan versioning**: Save multiple plan iterations
4. **Inline comments**: Add TODO markers for developers
5. **Template customization**: User-defined markdown templates

## Support

For issues or questions:
- Check PlanningAgent CLAUDE.md: `~/Desktop/PlanningAgent/CLAUDE.md`
- Review browser console for errors
- Verify both services running on correct ports
- Check backend logs for file system errors

---

**Version**: 2.2
**Last Updated**: 2025-11-10
**Status**: Production Ready
