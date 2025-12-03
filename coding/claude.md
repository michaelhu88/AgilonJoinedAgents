# Project Vision

**Core Agent Flow - AI-Powered Development Workspace**

Build a full-stack Next.js app that helps users bring their app ideas to life with AI assistance and live preview capabilities.

**Integration with PlanningAgent**: This workspace can receive ERP implementation plans from the PlanningAgent application, automatically creating a project workspace pre-configured with the ERP plan details.

## Main Routes

1. **`/` (Landing Page / Workspace)**
   - Auto-creates workspace on page load
   - Checks for ERP plan data from PlanningAgent in localStorage
   - If ERP plan found: Creates project with plan details
   - If no plan: Creates default workspace project
   - Displays split layout: AI chat (left) + sandbox iframe (right)

2. **`/project/[id]` (Workspace)**
   - Split layout: 20% AI chat (left) + 80% sandbox iframe (right)
   - Gemini-based conversational AI with project context
   - Live preview sandbox that can clone and run GitHub repos
   - AI code modification with diff preview and approval workflow

## APIs

* `/api/generateProjectDescription` → Calls Gemini and returns structured project summary
* `/api/createProject` → Creates session/project ID and redirects to workspace
* `/api/chat` → **Gemini router** - decides between chat or code modification API calls
* `/api/project/[id]` → Fetches project data and chat history
* `/api/repo/clone` → Clones GitHub repo, installs dependencies, starts dev server
* `/api/agilon/propose` → Proxies to Agilon Python server for code change proposals
* `/api/agilon/apply` → Applies changes, commits, and pushes to GitHub

## PlanningAgent Integration

**Seamless Handoff from ERP Planning to Development**

CodingAgent integrates with the PlanningAgent application to provide a smooth transition from ERP planning to implementation.

### How It Works

1. **User accepts ERP plan** in PlanningAgent (running on port 3000)
2. **PlanningAgent packages the plan** into ProjectDescription format:
   ```javascript
   {
     title: "ERP Implementation: [Company Name]",
     summary: "[Industry] company implementing [N] modules...",
     stack: ["ERP System", "Module 1", "Module 2", ...],
     features: ["Module 1 (Phase 1, critical)", ...],
     fullPlan: { /* Complete ERP plan details */ }
   }
   ```
3. **Data stored in localStorage** under key `erp_plan_data`
4. **User redirected** to CodingAgent (http://localhost:3001)
5. **CodingAgent reads data** on mount and creates workspace with ERP context
6. **Full plan stored** in sessionStorage as `erp_full_plan` for AI reference

### Implementation

**File: `app/page.tsx` (lines 25-56)**
- Checks localStorage for `erp_plan_data` on mount
- Uses ERP data if available, otherwise uses default project
- Clears localStorage after reading (one-time use)
- Stores full plan in sessionStorage for chat context

**Port Configuration: `package.json`**
- CodingAgent runs on port 3001 (not 3000)
- Allows both apps to run simultaneously

### Benefits

- **Zero manual setup**: Workspace pre-configured with ERP context
- **Full context available**: AI chat can reference complete ERP plan
- **Seamless UX**: One-click transition from planning to development
- **Persistent context**: Full plan stored in sessionStorage for entire session

## Architecture: Gemini as Intelligent Router

**Gemini** analyzes user intent and decides which action to take:
- **Regular chat** → Responds directly with project advice
- **Code changes** → Calls Agilon Python server (RAG-based code editor)
- **Undo** → Reverts last commit and refreshes index

**Agilon Integration** (Python FastAPI server):
- **Hybrid search**: Grep (exact matches) + LlamaIndex (semantic search)
- GPT-4o-mini for intelligent code modifications
- Returns diff previews for user approval
- Auto-commits and pushes to GitHub on approval
- Auto-refreshes LlamaIndex after commits and undos

## Stack

* **Framework**: Next.js 15 (App Router)
* **Language**: TypeScript
* **Styling**: Tailwind CSS
* **AI**:
  - Gemini 2.0 Flash (Experimental) - Chat routing & conversation
  - GPT-4o-mini - Code editing via Agilon
* **Code Editor**: Agilon (Python FastAPI + LlamaIndex + OpenAI)
* **Storage**: In-memory (persists across hot reloads, upgradeable to Prisma/Postgres)
* **Dev Server Management**: Child processes with port allocation

## Features

### Landing Page
- Beautiful gradient UI with dark mode support
- Real-time AI project description generation
- Accept/Regenerate functionality
- Responsive design

### Workspace
- Resizable split layout (10-50% chat, draggable divider)
- **AI Chat with Intelligent Routing**:
  - Gemini decides between conversation or code modification
  - Project context awareness
  - Chat history persistence
- **Code Modification Workflow**:
  - Natural language code requests ("change the title to X")
  - Hybrid search: Grep for exact matches + RAG for semantic search
  - Side-by-side diff viewer (before/after)
  - Approve/Reject buttons
  - Auto-commit & push to GitHub (with authentication)
  - Sandbox auto-refresh after changes
  - **Undo command** to revert last commit
- **GitHub Repository Integration**:
  - Clone any public GitHub repo
  - Automatic npm install
  - Dev server management (auto-port allocation starting at 3001)
  - Live status updates (Cloning → Installing → Running)
  - Live preview in iframe
  - Framework detection (Vite/Next.js/CRA)
- Quick "Use demo repo" button for testing
- Manual refresh capability

### Storage & State Management
- Global storage persistence across dev hot reloads
- Project tracking with dev server status
- Chat history per project
- Port allocation management

## Goal

Let users describe an app idea → approve AI-generated project summary → enter a workspace where they can:
1. Chat with AI about their project
2. Load and preview GitHub repositories live
3. **Ask AI to modify code in natural language**
4. **Review diffs and approve changes**
5. **See changes instantly in live preview**
6. **Undo changes with simple command**
7. Iterate on development with AI-powered code modifications

## How to Run

1. **Setup Git Authentication** (one-time):
   - Create GitHub Personal Access Token with `repo` scope
   - Configure: `git config --global credential.helper osxkeychain`
   - Store credentials: `printf "protocol=https\nhost=github.com\nusername=YOUR_USERNAME\npassword=YOUR_TOKEN\n" | git credential-osxkeychain store`

2. Start Next.js app: `npm run dev` (port 3001)
3. Start Agilon server: `./start-agilon.sh` (port 8002)
4. **Optional**: Start PlanningAgent on port 3000 for full integration flow
5. Create project, load repo, and start coding with AI!

**With PlanningAgent Integration:**
1. Start PlanningAgent backend: `cd ../PlanningAgent/backend && uvicorn main:app --reload`
2. Start PlanningAgent frontend: `cd ../PlanningAgent/frontend && npm start` (port 3000)
3. Start CodingAgent: `npm run dev` (port 3001)
4. Start Agilon: `./start-agilon.sh` (port 8002)
5. Use PlanningAgent to create ERP plan → Accept → Auto-redirect to CodingAgent workspace

## Future Enhancements

- Database integration (Prisma + PostgreSQL)
- User authentication & project persistence
- Multiple sandbox environments
- Collaborative features
- AI-generated tests
- Deployment integration
