# Agilon ERP Platform

A combined monorepo containing the **PlanningAgent** and **CodingAgent** for end-to-end ERP implementation workflow.

## Architecture

```
AgilonJoinedAgents/
├── planning/               # PlanningAgent - ERP planning questionnaire
│   ├── frontend/          # React 18 frontend (port 3000)
│   └── backend/           # FastAPI Python backend (port 8000)
├── coding/                # CodingAgent - AI-powered code editor
│                          # Next.js 15 full-stack app (port 3001)
├── package.json           # Root scripts
├── start.sh               # Combined startup script
└── README.md              # This file
```

## Quick Start

### Prerequisites
- Node.js 18+
- Python 3.9+
- npm

### Installation

```bash
# Install frontend dependencies
npm run install:all

# Install Python dependencies
cd planning/backend
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Add your GEMINI_API_KEY to .env
```

### Running the Platform

**Option 1: Using the startup script (recommended)**
```bash
./start.sh
```

**Option 2: Running services individually**

Terminal 1 - Planning Backend:
```bash
cd planning/backend
python main.py
```

Terminal 2 - Planning Frontend:
```bash
cd planning/frontend
npm start
```

Terminal 3 - Coding Agent:
```bash
cd coding
npm run dev
```

### Access URLs
- **Planning UI**: http://localhost:3000
- **Coding UI**: http://localhost:3001
- **Planning API**: http://localhost:8000

## Workflow

1. **Planning Phase** (http://localhost:3000)
   - Complete the ERP planning questionnaire
   - Provide company details, industry, and business description
   - Review AI-suggested ERP modules
   - Accept the generated implementation plan

2. **Transition**
   - Click "Accept Plan" to be automatically redirected to the coding workspace
   - Plan data is encoded and passed via URL parameters

3. **Coding Phase** (http://localhost:3001)
   - The coding agent automatically:
     - Creates a project with your ERP plan details
     - Clones the base ERP template repository
     - Starts the dev server
   - Use the AI chat to make code modifications
   - See live preview in the iframe

## Data Flow

```
User accepts plan in PlanningAgent (port 3000)
    ↓
Plan data encoded as base64 in URL query param
    ↓
Navigate to CodingAgent (port 3001?planData=...)
    ↓
CodingAgent parses URL, cleans it, creates project
    ↓
Auto-clones base-m1-v1 repo and starts dev server
    ↓
User sees coding UI with chat + iframe
```

## Technology Stack

### PlanningAgent
- **Frontend**: React 18.2, CSS
- **Backend**: FastAPI, Python 3.9+
- **AI**: Google Gemini 2.0 Flash (via LangChain)

### CodingAgent
- **Framework**: Next.js 15.1.4, React 19
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **AI**: Google Gemini 2.0 Flash
- **Code Editor**: Agilon (external Python service)

## Environment Variables

### Planning Backend (.env)
```
GEMINI_API_KEY=your_gemini_api_key_here
```

### Coding Agent (.env.local)
```
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here  # For Agilon code editing
```
