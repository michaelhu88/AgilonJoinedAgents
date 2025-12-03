# 🏢 Modular ERP Planning Agent

An AI-powered system that analyzes your business and recommends the optimal ERP modules for your specific industry and needs. Built with Google Gemini AI, LangChain, FastAPI, and React.

## 🎯 Overview

This proof-of-concept demonstrates an intelligent ERP planning system that:
- Analyzes business profiles using AI (Google Gemini)
- Selects appropriate ERP modules from a comprehensive catalog
- Creates phased implementation plans with priority-based recommendations
- Provides detailed reasoning for each module recommendation
- Considers industry best practices and dependencies

## ✨ Features

- **AI-Powered Analysis**: Uses Google Gemini to understand business context and requirements
- **Real Training Data**: Powered by Excel-based training set with 25 real-world industries
- **Keyword-Based Matching**: AI uses industry keywords for accurate business-to-industry matching
- **12 ERP Modules**: Core modules covering Finance, Supply Chain, Sales, Manufacturing, HR, and more
- **Smart Recommendations**: Priority-based module selection with dependency management
- **Implementation Roadmap**: Phased rollout plan with timeline estimates
- **Interactive UI**: Modern React interface with expandable module cards
- **Export Functionality**: Download complete plans as JSON
- **Easy Data Updates**: Modify training data via Excel file - no code changes needed

## 🏗️ Architecture

```
┌─────────────────┐
│  React Frontend │ ← User Interface
└────────┬────────┘
         │ HTTP/REST
┌────────▼────────┐
│  FastAPI Backend│ ← API Layer
└────────┬────────┘
         │
┌────────▼────────┐
│ LangChain Agent │ ← AI Logic
└────────┬────────┘
         │
┌────────▼────────┐
│  Gemini AI API  │ ← LLM Analysis
└─────────────────┘
```

## 📋 Prerequisites

- Python 3.9+
- Node.js 16+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd PlanningAgent
```

### 2. Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

### 4. Run the Application

**Terminal 1 - Backend:**
```bash
# From project root
cd backend
python main.py
# Backend runs on http://localhost:8000
```

**Terminal 2 - Frontend:**
```bash
# From project root
cd frontend
npm start
# Frontend opens on http://localhost:3000
```

## 💻 Usage

1. **Open the web app** at http://localhost:3000

2. **Fill in your business information:**
   - Company name
   - Industry (manufacturing, retail, healthcare, etc.)
   - Company size
   - Business description
   - Current systems (optional)
   - Pain points (optional)
   - Goals (optional)

3. **Click "Generate ERP Plan"** - The AI will analyze your business and create a customized plan

4. **Review the recommendations:**
   - View modules organized by implementation phase
   - See priority levels (Critical, High, Medium, Low)
   - Click modules to expand and see detailed reasoning
   - Check dependencies and complexity

5. **Export your plan** as JSON for further analysis or sharing

## 📊 Industries from Training Data

The system uses real-world training data from `Agilon - Industries and Modules training set.xlsx` with **25 industries**:

**Retail & E-commerce**: Retail (Brick & Mortar), E-commerce Store, Food Truck
**Food & Beverage**: Restaurant/Cafe, Pharmacy, Beauty Salon/Spa
**Manufacturing**: Light Manufacturing, Heavy Manufacturing, Agriculture/Farming
**Business Services**: IT Services/Consulting, Digital Marketing Agency, Law Firm, Real Estate Agency, Event Planning
**Healthcare**: Medical Clinic, Pharmacy, Gym/Fitness Center
**Construction & Logistics**: Construction Firm, Logistics/Transport, Auto Repair Shop
**Technology**: Software Startup (SaaS), Educational Institute
**Other**: Wholesale Distribution, Non-Profit, Freelancer/Solo Consultant, Import/Export Trading

Each industry includes:
- Recommended module IDs
- Industry-specific keywords for AI matching
- Proven module combinations from real businesses

## 🔧 Project Structure

```
PlanningAgent/
├── Agilon - Industries and Modules training set.xlsx  # ⭐ Your training data
├── backend/
│   ├── main.py              # FastAPI application
│   ├── agent.py             # LangChain + Gemini agent
│   ├── models.py            # Pydantic data models
│   ├── data_loader.py       # ⭐ Excel data loader
│   └── data/
│       ├── modules.json     # (Legacy - now using Excel)
│       └── industry_templates.json  # (Legacy - now using Excel)
├── frontend/
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── App.js           # Main React component (with dynamic industry loading)
│       ├── App.css
│       └── components/
│           ├── ERPPlanDisplay.js    # Plan visualization
│           └── ERPPlanDisplay.css
├── requirements.txt
├── .env.example
└── README.md
```

## 🔑 API Endpoints

### `POST /api/plan`
Generate ERP implementation plan
```json
{
  "business_profile": {
    "company_name": "Acme Manufacturing",
    "industry": "manufacturing",
    "business_description": "...",
    "company_size": "medium",
    "current_systems": "...",
    "pain_points": "...",
    "goals": "..."
  }
}
```

### `GET /api/modules`
Get all available ERP modules

### `GET /api/industries`
Get all industry templates

### `GET /health`
Health check endpoint

## 🎨 Customization

### Updating Training Data (Recommended Method)

The easiest way to customize industries and modules is by editing the Excel file:

**Edit**: `Agilon - Industries and Modules training set.xlsx`

**Format**:
- **Column A (Industry)**: Display name (e.g., "Software Startup (SaaS)")
- **Column B (Recommended Modules)**: Comma-separated module IDs (e.g., "accounting_core,crm,rnd")
- **Column C (Keywords)**: Comma-separated keywords (e.g., "MRR, roadmap, devops")

**Steps**:
1. Open the Excel file
2. Add/edit rows for industries
3. Save the file
4. Restart the backend server
5. Done! No code changes needed

### Adding New Modules

If you need a new module that doesn't exist:
1. Add it to Column B in Excel (e.g., "new_module_id")
2. The system will auto-generate a definition
3. Optionally: Edit `backend/data_loader.py` module_definitions dict for custom descriptions

## 🔬 Technology Stack

**Backend:**
- FastAPI - Modern Python web framework
- LangChain - LLM application framework
- Google Gemini AI - Large language model
- Pydantic - Data validation
- Uvicorn - ASGI server

**Frontend:**
- React 18 - UI framework
- Axios - HTTP client
- Modern CSS with Flexbox/Grid

## 🐛 Troubleshooting

### Backend Issues

**Error: GEMINI_API_KEY not configured**
- Make sure you created `.env` file in project root
- Add your Gemini API key: `GEMINI_API_KEY=your_key_here`

**Error: Module not found**
- Install dependencies: `pip install -r requirements.txt`

**Port 8000 already in use**
- Change port in `backend/main.py`: `uvicorn.run(app, port=8001)`

### Frontend Issues

**Cannot connect to backend**
- Ensure backend is running on http://localhost:8000
- Check CORS settings in `backend/main.py`

**npm install fails**
- Try: `rm -rf node_modules package-lock.json && npm install`

## 🔐 Security Notes

- This is a POC - not production-ready
- In production:
  - Restrict CORS to specific origins
  - Add authentication/authorization
  - Validate and sanitize all inputs
  - Use environment-specific configurations
  - Add rate limiting
  - Secure API keys properly

## 📝 Future Enhancements

- [ ] User authentication and saved plans
- [ ] Multi-language support
- [ ] Cost estimation for modules
- [ ] Integration with actual ERP vendors
- [ ] Advanced filtering and search
- [ ] Comparison of multiple plans
- [ ] Implementation progress tracking
- [ ] PDF export of plans
- [ ] Collaborative planning features

## 📄 License

This is a proof-of-concept project for demonstration purposes.

## 🤝 Contributing

This is a POC, but suggestions are welcome! Feel free to fork and experiment.

## 📧 Support

For issues or questions, please check:
1. This README
2. Code comments in source files
3. Google Gemini API documentation
4. LangChain documentation

---

**Built with ❤️ using AI-powered development**
