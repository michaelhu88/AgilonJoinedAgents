# Quick Start - PlanningAgent with Cursor IDE

## The Flow

```
User completes ERP planning → Accepts plan → Plan saved as markdown → Cursor opens automatically
```

## Start the Application

### Option 1: Manual startup (2 terminals)

Terminal 1 - Backend:
```bash
cd ~/Desktop/PlanningAgent/backend
uvicorn main:app --reload --port 8000
```

Terminal 2 - Frontend:
```bash
cd ~/Desktop/PlanningAgent/frontend
npm start  # Runs on port 3000
```

### Option 2: Create startup script

Create `~/Desktop/start-planning-agent.sh`:

```bash
#!/bin/bash

echo "🚀 Starting PlanningAgent..."

# Terminal 1: Backend
osascript -e 'tell app "Terminal" to do script "cd ~/Desktop/PlanningAgent/backend && uvicorn main:app --reload --port 8000"'

# Terminal 2: Frontend
osascript -e 'tell app "Terminal" to do script "cd ~/Desktop/PlanningAgent/frontend && npm start"'

echo "✅ Services starting in new terminal windows!"
echo "📍 PlanningAgent: http://localhost:3000"
```

Make executable:
```bash
chmod +x ~/Desktop/start-planning-agent.sh
~/Desktop/start-planning-agent.sh
```

## Test the Workflow

1. **Open**: http://localhost:3000
2. **Fill** the questionnaire
3. **Confirm** modules
4. **Accept** the plan
5. **Boom!** → Plan saved to `~/Desktop/base-m1-v1/ERP_IMPLEMENTATION_PLAN.md` and Cursor opens automatically

## Requirements

- base-m1-v1 directory must exist at `~/Desktop/base-m1-v1`
- Cursor IDE installed with CLI tool available

---

**Need more details?** See `CLAUDE.md`
