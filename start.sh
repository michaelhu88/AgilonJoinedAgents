#!/bin/bash

# Start all services for Agilon ERP Platform
# This script starts PlanningAgent (frontend + backend) and CodingAgent

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo -e "${GREEN}Starting Agilon ERP Platform...${NC}"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down services...${NC}"
    kill $(jobs -p) 2>/dev/null
    exit
}

trap cleanup INT TERM

# Check if Python is available
if ! command -v python &> /dev/null && ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python is not installed${NC}"
    exit 1
fi

PYTHON_CMD="python3"
if ! command -v python3 &> /dev/null; then
    PYTHON_CMD="python"
fi

# Check if npm is available
if ! command -v npm &> /dev/null; then
    echo -e "${RED}Error: npm is not installed${NC}"
    exit 1
fi

# Start Planning Backend
echo -e "${GREEN}[1/3] Starting Planning Backend on port 8000...${NC}"
cd "$SCRIPT_DIR/planning/backend"
$PYTHON_CMD main.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start Planning Frontend
echo -e "${GREEN}[2/3] Starting Planning Frontend on port 3000...${NC}"
cd "$SCRIPT_DIR/planning/frontend"
npm start &
FRONTEND_PID=$!

# Start Coding Agent
echo -e "${GREEN}[3/3] Starting Coding Agent on port 3001...${NC}"
cd "$SCRIPT_DIR/coding"
npm run dev &
CODING_PID=$!

echo ""
echo -e "${GREEN}======================================"
echo "Agilon ERP Platform is running!"
echo "======================================"
echo ""
echo -e "Planning UI:    ${YELLOW}http://localhost:3000${NC}"
echo -e "Coding UI:      ${YELLOW}http://localhost:3001${NC}"
echo -e "Planning API:   ${YELLOW}http://localhost:8000${NC}"
echo ""
echo -e "Workflow:"
echo "1. Go to http://localhost:3000 and complete the ERP planning questionnaire"
echo "2. Accept the plan to be automatically redirected to the coding workspace"
echo "3. The coding workspace will auto-clone the base repo and start the dev server"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}"
echo "======================================${NC}"
echo ""

# Wait for all background processes
wait
