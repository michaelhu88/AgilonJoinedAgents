# ERP Planning Agent - System Documentation

## 📋 Overview

This is an **AI-powered ERP Planning Agent** that helps businesses select the right ERP modules and generates actionable implementation plans that can be executed by Cursor IDE.

**Core Value Proposition:**
- User describes their business in a chat interface
- AI suggests 5 relevant ERP modules
- User confirms/refines module selection
- System generates a detailed, **Cursor-ready** implementation plan
- Plan is saved to a template repository and opened in Cursor
- Cursor executes the plan to customize the ERP template

---

## 🏗️ System Architecture

### Frontend (React)
- **Location:** `/frontend`
- **Framework:** React with modern UI components
- **Key Components:**
  - `ChatInterface.js` - Main chat UI for business profiling
  - `ERPPlanDisplay.js` - Displays generated implementation plan
  - Module suggestion and refinement flows

### Backend (FastAPI + Python)
- **Location:** `/backend`
- **Framework:** FastAPI with async support
- **Key Files:**
  - `main.py` - API endpoints and plan generation
  - `agent.py` - AI agent using Google Gemini
  - `models.py` - Pydantic data models
  - `data_loader.py` - Loads training data from Excel
  - `planning_agent.py` - Generalized planning logic

### ERP Template
- **Location:** `~/Desktop/base-m1-v1`
- **Framework:** React + TypeScript + Vite
- **Structure:**
  - `src/pages/` - Module pages (Dashboard, HR, Finance, etc.)
  - `src/components/Navbar.tsx` - Navigation with "Placeholder" text
  - `src/App.tsx` - Route configuration

---

## 🎯 What We Built

### 1. Business Profiling Chat Interface
Users provide:
- Company name
- Industry
- Company size
- Business description
- Optional: Website URL for automatic description generation
- Optional: Current systems, pain points, goals

### 2. AI-Powered Module Recommendation
The agent suggests exactly **5 core ERP modules** based on:
- Industry templates from training data (Excel)
- Company size and complexity
- Business description analysis
- Can use website scraping for additional context

**Recommendation Modes:**
- **Template-based** (trust_factor=1.0): Uses training data patterns
- **AI Creative** (temperature=1.0): Uses pure AI reasoning
- **Blended**: Combines both approaches

### 3. Interactive Module Refinement
Users can:
- Accept suggested modules
- Ask to add specific modules ("add CRM")
- Ask to remove modules ("remove HR")
- Request different suggestions
- System adjusts to feedback naturally

### 4. Implementation Plan Generation
Generates a comprehensive, **actionable** plan including:
- Exact file changes with line numbers
- Complete code for new files that need to be created
- Specific instructions for updating existing files
- Clear delete instructions for unused files
- Navigation configuration updates

### 5. Cursor IDE Integration
When user accepts plan:
- Plan saved as `ERP_IMPLEMENTATION_PLAN.md` in base-m1-v1
- Cursor IDE automatically opened with the repository
- Developer can ask Cursor to execute the plan
- Cursor has all context needed to make changes

---

## 🔄 Complete Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                     1. BUSINESS PROFILING                        │
│  User provides company info via chat interface                   │
│  - Company name, industry, size, description                     │
│  - Optional: website URL (auto-scraped for description)         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                  2. AI MODULE RECOMMENDATION                     │
│  Agent analyzes business profile                                 │
│  - Matches to industry templates (Excel data)                   │
│  - Uses Gemini 2.0 Flash for intelligent suggestions           │
│  - Suggests exactly 5 core modules                              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│               3. INTERACTIVE REFINEMENT (Optional)               │
│  User can modify suggestions via natural language                │
│  - "Add CRM and remove IT"                                      │
│  - "I also need analytics"                                      │
│  - Agent adjusts recommendations accordingly                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                   4. DETAILED PLAN GENERATION                    │
│  Agent creates comprehensive implementation plan                 │
│  - Maps modules to pages/routes                                 │
│  - Determines which files to create/delete/modify               │
│  - Generates actionable Cursor instructions                     │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                     5. PLAN ACCEPTANCE                           │
│  User reviews and accepts plan                                   │
│  - Plan saved to ~/Desktop/base-m1-v1/                          │
│  - Cursor IDE automatically opens                                │
│  - Ready for implementation                                      │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                  6. CURSOR EXECUTES PLAN                         │
│  Developer asks Cursor to implement the plan                     │
│  - Creates new module pages (CRM, Sales, etc.)                  │
│  - Updates App.tsx with new routes                              │
│  - Updates Navbar with company name and nav items               │
│  - Deletes unused module files                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Recent Major Improvement: Actionable Plan Generation

### The Problem We Solved

**Before:** Plans were informational but not actionable
```markdown
## Business Profile
- **Company Name:** MetaMask
- **Industry:** Crypto
```
❌ Cursor doesn't know what to do with this!

**After:** Plans are step-by-step instructions
```markdown
## Step 1: Update Branding
### 1.1 Update Company Name in Navbar
**File:** `src/components/Navbar.tsx`
**Instructions:**
- Line 30: Change `Placeholder` to `MetaMask`
```
✅ Cursor knows exactly what to do!

### Key Changes in Plan Generation

#### 1. **Replace "Placeholder" with Company Name**
```markdown
**File:** `src/components/Navbar.tsx`
**Action:** Replace "Placeholder" text with company name
**Instructions:**
- Line 30: Change `<span className="text-xl font-semibold">Placeholder</span>`
- Replace with: `<span className="text-xl font-semibold">MetaMask</span>`
```

#### 2. **Create New Module Pages with Full Code**
If selected modules don't exist in template (like CRM, Sales, Analytics):
```markdown
#### Create: `src/pages/CRM.tsx`
**File to Create:** `src/pages/CRM.tsx`
**Full Code:**
```tsx
const CRM = () => {
  return (
    <div className="min-h-screen bg-black text-white flex items-center justify-center">
      <h1 className="text-4xl font-semibold">CRM Module</h1>
    </div>
  );
};
export default CRM;
```
```

#### 3. **Update App.tsx Systematically**
```markdown
### 2.2 Update App.tsx

**A. Add new imports at the top of the file:**
```tsx
import CRM from './pages/CRM';
import Sales from './pages/Sales';
```

**B. Remove unused imports:**
- Remove: `import HR from './pages/HR';`
- Remove: `import IT from './pages/IT';`

**C. Add new Route components:**
```tsx
<Route path="/crm" element={<CRM />} />
<Route path="/sales" element={<Sales />} />
```

**D. Remove unused Route components:**
- Remove: `<Route path="/hr" element={<HR />} />`
- Remove: `<Route path="/it" element={<IT />} />`
```

#### 4. **Update Navbar Navigation Array**
```markdown
### 2.3 Update Navbar Navigation Items
**File:** `src/components/Navbar.tsx`
**Action:** Update the `navItems` array (lines 5-12)
**Replace the entire navItems array with:**
```tsx
const navItems = [
  { name: 'Dashboard', path: '/' },
  { name: 'CRM', path: '/crm' },
  { name: 'Sales', path: '/sales' },
  { name: 'Finance', path: '/finance' },
];
```
```

#### 5. **Delete Unused Files**
```markdown
### 2.4 Delete Unused Module Files
The following module pages are not needed and should be deleted:
- **Delete file:** `src/pages/HR.tsx`
- **Delete file:** `src/pages/IT.tsx`
- **Delete file:** `src/pages/RandD.tsx`
```

#### 6. **Visual Quick Reference**
```markdown
## Quick Reference: Active Modules
- **Dashboard** → `src/pages/Dashboard.tsx` (✅ Exists)
- **CRM** → `src/pages/CRM.tsx` (🆕 Create)
- **Sales** → `src/pages/Sales.tsx` (🆕 Create)
- **Finance** → `src/pages/Finance.tsx` (✅ Exists)
- **HR** → `src/pages/HR.tsx` (❌ Delete)
```

### Smart Module Mapping System

The system includes comprehensive mapping of ERP modules to page configurations:

```python
module_to_route_map = {
    # Existing in template
    'HR Management': ('hr', 'HR', 'HR'),
    'Financial Management': ('finance', 'Finance', 'Finance'),
    'Core Accounting': ('accounting', 'Accounting', 'Accounting'),
    'IT Management': ('it', 'IT', 'IT'),
    'Research & Development': ('rd', 'RandD', 'R&D'),

    # Can be created
    'CRM': ('crm', 'CRM', 'CRM'),
    'Sales Management': ('sales', 'Sales', 'Sales'),
    'Inventory Management': ('inventory', 'Inventory', 'Inventory'),
    'Warehouse Management': ('warehouse', 'Warehouse', 'Warehouse'),
    'Manufacturing': ('manufacturing', 'Manufacturing', 'Manufacturing'),
    'Analytics': ('analytics', 'Analytics', 'Analytics'),
    'E-commerce': ('ecommerce', 'Ecommerce', 'E-commerce'),
    # ... and more
}
```

Format: `'Module Name': ('route_path', 'ComponentName', 'Display Name')`

### Intelligent Page Detection

The system automatically:
1. **Detects existing pages** in template (hr, accounting, finance, it, rd)
2. **Identifies pages to create** (if module selected but page doesn't exist)
3. **Identifies pages to delete** (if page exists but module not selected)
4. **Generates appropriate instructions** for each scenario

---

## 💡 Example Scenarios

### Scenario 1: Traditional Manufacturing Company
**Selected Modules:** Inventory, Manufacturing, Accounting, HR, Supply Chain

**What Happens:**
- ✅ Keep: Accounting.tsx, HR.tsx (exist)
- 🆕 Create: Inventory.tsx, Manufacturing.tsx, SupplyChain.tsx (don't exist)
- ❌ Delete: Finance.tsx, IT.tsx, RandD.tsx (not selected)
- 📝 Update: App.tsx imports/routes, Navbar navItems
- 🏷️ Brand: Replace "Placeholder" with company name

### Scenario 2: Tech Startup
**Selected Modules:** CRM, R&D, IT, Analytics, Finance

**What Happens:**
- ✅ Keep: RandD.tsx, IT.tsx, Finance.tsx (exist)
- 🆕 Create: CRM.tsx, Analytics.tsx (don't exist)
- ❌ Delete: HR.tsx, Accounting.tsx (not selected)
- 📝 Update: App.tsx imports/routes, Navbar navItems
- 🏷️ Brand: Replace "Placeholder" with company name

### Scenario 3: E-commerce Business
**Selected Modules:** E-commerce, CRM, Inventory, Accounting, Customer Service

**What Happens:**
- ✅ Keep: Accounting.tsx (exists)
- 🆕 Create: Ecommerce.tsx, CRM.tsx, Inventory.tsx, CustomerService.tsx (don't exist)
- ❌ Delete: HR.tsx, Finance.tsx, IT.tsx, RandD.tsx (not selected)
- 📝 Update: App.tsx imports/routes, Navbar navItems
- 🏷️ Brand: Replace "Placeholder" with company name

---

## 🛠️ Technical Implementation Details

### Backend API Endpoints

```python
POST /api/suggest-modules
# Suggests 5 modules using GeneralizedPlanningAgent (trust_factor=1.0)
# Input: BusinessProfile
# Output: List of 5 ModuleSuggestions

POST /api/refine-modules
# Refines suggestions based on user feedback
# Input: BusinessProfile, current_modules, user_feedback
# Output: Updated list of ModuleSuggestions

POST /api/plan
# Generates full implementation plan
# Input: BusinessProfile, confirmed_modules
# Output: Complete ERPPlan with actionable instructions

POST /api/accept-plan
# Saves plan to base-m1-v1 and opens Cursor
# Input: ERPPlan
# Output: Success message, file path

POST /api/analyze-website
# Scrapes and analyzes website for business description
# Input: URL, company info
# Output: Generated business description
```

### Plan Generation Logic (main.py:464)

```python
def generate_plan_markdown(plan: ERPPlan) -> str:
    """Generate markdown content from ERP plan with actionable instructions for Cursor"""

    # 1. Map selected modules to routes
    routes_needed = {}
    for module_name in selected_module_names:
        route, page_name, display_name = module_to_route_map[module_name]
        routes_needed[route] = (page_name, display_name)

    # 2. Determine which pages to create vs delete
    pages_to_create = [route for route in routes_needed if route not in existing_pages]
    pages_to_delete = [route for route in existing_pages if route not in routes_needed]

    # 3. Generate step-by-step instructions
    # - Step 1: Update branding (Navbar, page title)
    # - Step 2: Configure modules (create pages, update routes, delete unused)
    # - Step 3: Implementation roadmap (phased rollout)
    # - Summary: Quick reference checklist

    return md
```

### AI Agent Configuration (agent.py)

```python
# Using Google Gemini 2.0 Flash
self.llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-exp",
    google_api_key=self.api_key,
    temperature=0,  # Deterministic for template-based
    convert_system_message_to_human=True
)

# For creative suggestions
creative_llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-exp",
    temperature=1.0,  # Maximum creativity
)
```

---

## 📊 Data Flow

```
User Input (Chat)
    ↓
BusinessProfile Model
    ↓
ERPPlannerAgent.suggest_modules()
    ↓
Gemini AI Analysis
    │
    ├─→ Industry Templates (Excel)
    ├─→ Module Catalog
    └─→ Business Context
    ↓
5 Module Suggestions
    ↓
User Refinement (Optional)
    ↓
Confirmed Modules
    ↓
ERPPlannerAgent.generate_erp_plan()
    ↓
Plan Generation Logic
    │
    ├─→ Module-to-Route Mapping
    ├─→ Page Detection (exists/create/delete)
    ├─→ Instruction Generation
    └─→ Markdown Formatting
    ↓
ERP_IMPLEMENTATION_PLAN.md
    ↓
Saved to base-m1-v1
    ↓
Cursor IDE Opens
    ↓
Developer Executes Plan
    ↓
Customized ERP System
```

---

## 🎨 UI/UX Flow

### Chat Interface States

1. **Initial State** - Welcome screen
2. **Business Profiling** - Collecting company information
3. **Module Suggestion** - Showing 5 AI-suggested modules
4. **Refinement Loop** - User can modify suggestions
5. **Plan Generation** - Creating detailed plan
6. **Plan Display** - Showing implementation plan with Accept/Decline
7. **Success** - Plan saved, Cursor opened

### ERPPlanDisplay Component

```jsx
<ERPPlanDisplay>
  ├─ Plan Header (Company name, industry, size)
  ├─ Plan Summary (Total modules, phases)
  ├─ Implementation Strategy
  ├─ Modules by Phase
  │  └─ Expandable cards with priority, description, reasoning
  └─ Action Buttons (Accept Plan, Decline Plan)
</ERPPlanDisplay>
```

---

## 🔧 Configuration Files

### Training Data
- **Location:** `backend/training_data.xlsx`
- **Contains:** Industry templates, module definitions, typical configurations
- **Used by:** `data_loader.py` to provide context to AI

### Environment Variables
```bash
GEMINI_API_KEY=your_api_key_here
```

### Template Structure
```
base-m1-v1/
├── src/
│   ├── pages/
│   │   ├── Dashboard.tsx    ✅ Always kept
│   │   ├── HR.tsx          ⚠️  Conditional
│   │   ├── Accounting.tsx  ⚠️  Conditional
│   │   ├── Finance.tsx     ⚠️  Conditional
│   │   ├── IT.tsx          ⚠️  Conditional
│   │   └── RandD.tsx       ⚠️  Conditional
│   ├── components/
│   │   └── Navbar.tsx      📝 "Placeholder" → Company Name
│   └── App.tsx             📝 Route configuration
├── index.html              📝 Page title
├── package.json            📦 Project metadata
└── ERP_IMPLEMENTATION_PLAN.md  📋 Generated plan
```

---

## 🚀 Running the System

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY=your_key
python main.py
# Server runs on http://localhost:8000
```

### Frontend
```bash
cd frontend
npm install
npm start
# App runs on http://localhost:3000
```

### Template Setup
- ERP template should exist at `~/Desktop/base-m1-v1`
- Should be a React + TypeScript + Vite project
- Must have the expected page structure

---

## 🎯 Key Design Decisions

### 1. Why Exactly 5 Modules?
- Not overwhelming for initial implementation
- Covers core business needs
- Can expand later based on implementation phases
- Easier for AI to make focused recommendations

### 2. Why Gemini 2.0 Flash?
- Fast response times for chat interface
- Strong reasoning capabilities
- Cost-effective for production use
- Good at following structured prompts

### 3. Why Step-by-Step Instructions?
- Cursor needs explicit guidance
- Reduces ambiguity
- Makes plan verifiable
- Easier to debug if something fails

### 4. Why Include Full Code for New Files?
- Cursor can copy-paste directly
- Ensures consistent styling
- Maintains template structure
- No guesswork needed

### 5. Why Map Modules to Routes?
- Keeps template clean and organized
- Prevents route conflicts
- Makes navigation predictable
- Easy to add new modules later

---

## 🔮 Future Enhancements

### Potential Improvements
1. **Multi-step wizard** for more detailed business profiling
2. **Visual preview** of customized ERP before accepting
3. **Git integration** to commit changes automatically
4. **Module dependencies** validation before plan generation
5. **Custom page templates** for different module types
6. **Database schema generation** based on modules
7. **API endpoint suggestions** for each module
8. **Testing recommendations** for implemented modules

---

## 📈 Success Metrics

The system is successful when:
- ✅ User can describe business in natural language
- ✅ AI suggests relevant modules (>80% acceptance rate)
- ✅ Generated plan is executable by Cursor without errors
- ✅ Customized ERP template runs correctly
- ✅ Company branding (name) is correctly applied
- ✅ Only selected modules appear in final app
- ✅ Navigation matches selected modules

---

## 🤝 Developer Handoff

### What Cursor Receives
1. **Clear file paths** - Exact location of every file to modify
2. **Line numbers** - Where possible, specific lines to change
3. **Complete code** - Full code for new files to create
4. **Delete instructions** - Explicit list of files to remove
5. **Visual summary** - Quick reference of all changes

### What Cursor Does
1. Reads `ERP_IMPLEMENTATION_PLAN.md`
2. Creates new module pages with provided code
3. Updates `App.tsx` with new imports and routes
4. Updates `Navbar.tsx` with company name and nav items
5. Deletes unused module files
6. Verifies all changes compile correctly

---

## 📝 Summary

This ERP Planning Agent transforms a business conversation into a production-ready ERP customization:

**Input:** "We're a 50-person e-commerce company selling electronics..."

**Output:** Step-by-step plan that creates:
- Custom-branded ERP system
- E-commerce module page
- CRM module page
- Inventory module page
- Updated navigation
- Clean codebase with only needed modules

**Key Innovation:** The plan is not just documentation—it's **executable instructions** that Cursor can follow to make the changes autonomously.

---

*Last Updated: 2025-11-10*
*System Status: Production Ready*
