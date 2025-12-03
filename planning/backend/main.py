"""
FastAPI backend for Modular ERP Planning Agent
"""
import time
import os
from typing import List
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from models import (
    BusinessProfile,
    ERPModule,
    IndustryTemplate,
    PlanResponse,
    ERPPlan,
    ModuleSuggestionRequest,
    ModuleSuggestionResponse,
    ModuleSuggestion,
    ModuleRefinementRequest,
    PlanRequestWithModules,
    WebsiteAnalysisRequest,
    WebsiteAnalysisResponse
)
from agent import ERPPlannerAgent

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Modular ERP Planning Agent",
    description="AI-powered ERP module selection and implementation planning",
    version="1.0.0"
)

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance
agent: ERPPlannerAgent = None


def get_agent() -> ERPPlannerAgent:
    """Dependency to get or create the agent instance"""
    global agent
    if agent is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise HTTPException(
                status_code=500,
                detail="GEMINI_API_KEY not configured. Please set it in .env file"
            )
        agent = ERPPlannerAgent(api_key=api_key)
    return agent


@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "name": "Modular ERP Planning Agent API",
        "version": "1.0.0",
        "status": "active",
        "endpoints": {
            "generate_plan": "/api/plan",
            "get_modules": "/api/modules",
            "get_industries": "/api/industries",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": time.time()}


@app.get("/api/modules", response_model=List[ERPModule])
async def get_modules(agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Get list of all available ERP modules
    """
    try:
        modules = agent.get_available_modules()
        return modules
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching modules: {str(e)}")


@app.get("/api/industries", response_model=List[IndustryTemplate])
async def get_industries(agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Get list of all industry templates
    """
    try:
        industries = agent.get_industry_templates()
        return industries
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching industries: {str(e)}")


@app.post("/api/analyze-website", response_model=WebsiteAnalysisResponse)
async def analyze_website(request: WebsiteAnalysisRequest, agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Analyze a website to generate a business description
    """
    start_time = time.time()

    try:
        # Analyze the website
        business_description = await agent.analyze_website(
            request.url,
            request.company_name,
            request.industry,
            request.company_size
        )

        processing_time = time.time() - start_time

        return WebsiteAnalysisResponse(
            success=True,
            business_description=business_description,
            processing_time=processing_time
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        processing_time = time.time() - start_time
        return WebsiteAnalysisResponse(
            success=False,
            error=str(e),
            processing_time=processing_time
        )


@app.post("/api/suggest-modules", response_model=ModuleSuggestionResponse)
async def suggest_modules(request: ModuleSuggestionRequest, agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Suggest exactly 5 core modules using GeneralizedPlanningAgent workflow
    Uses trust_factor=1.0 (structured agent only) with Excel sheet and website as parameters
    """
    start_time = time.time()

    try:
        # Validate the business profile
        if not request.business_profile.company_name:
            raise HTTPException(status_code=400, detail="Company name is required")
        if not request.business_profile.industry:
            raise HTTPException(status_code=400, detail="Industry is required")
        if not request.business_profile.business_description:
            raise HTTPException(status_code=400, detail="Business description is required")

        # Get module suggestions using GeneralizedPlanningAgent (trust_factor=1.0)
        # Website URL is extracted from business_profile if it exists
        website_url = getattr(request.business_profile, 'website_url', None)
        suggestions = await agent.suggest_modules_with_generalized_agent(
            request.business_profile,
            website_url=website_url
        )

        # Convert to ModuleSuggestion objects
        module_suggestions = [
            ModuleSuggestion(**suggestion) for suggestion in suggestions
        ]

        processing_time = time.time() - start_time

        return ModuleSuggestionResponse(
            success=True,
            suggested_modules=module_suggestions,
            processing_time=processing_time
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        processing_time = time.time() - start_time
        return ModuleSuggestionResponse(
            success=False,
            error=str(e),
            processing_time=processing_time
        )


@app.post("/api/suggest-modules-gemini", response_model=ModuleSuggestionResponse)
async def suggest_modules_gemini_only(request: ModuleSuggestionRequest, agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Suggest exactly 5 core modules based ONLY on Gemini's knowledge (no training data)
    """
    start_time = time.time()

    try:
        # Validate the business profile
        if not request.business_profile.company_name:
            raise HTTPException(status_code=400, detail="Company name is required")
        if not request.business_profile.industry:
            raise HTTPException(status_code=400, detail="Industry is required")
        if not request.business_profile.business_description:
            raise HTTPException(status_code=400, detail="Business description is required")

        # Get module suggestions from AI agent (Gemini only, no training data)
        suggestions = await agent.suggest_modules_gemini_only(request.business_profile)

        # Convert to ModuleSuggestion objects
        module_suggestions = [
            ModuleSuggestion(**suggestion) for suggestion in suggestions
        ]

        processing_time = time.time() - start_time

        return ModuleSuggestionResponse(
            success=True,
            suggested_modules=module_suggestions,
            processing_time=processing_time
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        processing_time = time.time() - start_time
        return ModuleSuggestionResponse(
            success=False,
            error=str(e),
            processing_time=processing_time
        )


@app.post("/api/suggest-modules-temperature", response_model=ModuleSuggestionResponse)
async def suggest_modules_with_temperature(request: ModuleSuggestionRequest, agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Suggest exactly 5 core modules with a custom temperature (0 = dataset-based, 1 = AI creative)
    Expects a 'temperature' field in the request
    """
    start_time = time.time()

    try:
        # Validate the business profile
        if not request.business_profile.company_name:
            raise HTTPException(status_code=400, detail="Company name is required")
        if not request.business_profile.industry:
            raise HTTPException(status_code=400, detail="Industry is required")
        if not request.business_profile.business_description:
            raise HTTPException(status_code=400, detail="Business description is required")

        # Get temperature from request (default to 0.5 if not provided)
        temperature = request.temperature if request.temperature is not None else 0.5

        # Clamp temperature between 0 and 1
        temperature = max(0.0, min(1.0, float(temperature)))

        # Get module suggestions with custom temperature
        suggestions = await agent.suggest_modules_with_temperature(
            request.business_profile,
            temperature
        )

        # Convert to ModuleSuggestion objects
        module_suggestions = [
            ModuleSuggestion(**suggestion) for suggestion in suggestions
        ]

        processing_time = time.time() - start_time

        return ModuleSuggestionResponse(
            success=True,
            suggested_modules=module_suggestions,
            processing_time=processing_time
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        processing_time = time.time() - start_time
        return ModuleSuggestionResponse(
            success=False,
            error=str(e),
            processing_time=processing_time
        )


@app.post("/api/refine-modules", response_model=ModuleSuggestionResponse)
async def refine_modules(request: ModuleRefinementRequest, agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Refine module suggestions based on user feedback
    """
    start_time = time.time()

    try:
        # Get refined suggestions from AI agent
        suggestions = await agent.refine_module_suggestions(
            request.business_profile,
            request.current_modules,
            request.user_feedback
        )

        # Convert to ModuleSuggestion objects
        module_suggestions = [
            ModuleSuggestion(**suggestion) for suggestion in suggestions
        ]

        processing_time = time.time() - start_time

        return ModuleSuggestionResponse(
            success=True,
            suggested_modules=module_suggestions,
            processing_time=processing_time
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        processing_time = time.time() - start_time
        return ModuleSuggestionResponse(
            success=False,
            error=str(e),
            processing_time=processing_time
        )


@app.post("/api/plan", response_model=PlanResponse)
async def generate_plan(request: PlanRequestWithModules, agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Generate a customized ERP implementation plan based on business profile
    Optionally accepts confirmed modules from the user
    """
    start_time = time.time()

    try:
        # Validate the business profile
        if not request.business_profile.company_name:
            raise HTTPException(status_code=400, detail="Company name is required")
        if not request.business_profile.industry:
            raise HTTPException(status_code=400, detail="Industry is required")
        if not request.business_profile.business_description:
            raise HTTPException(status_code=400, detail="Business description is required")

        # Generate the ERP plan using AI agent
        # Pass confirmed modules if provided by the user
        erp_plan = await agent.generate_erp_plan(
            request.business_profile,
            confirmed_modules=request.confirmed_modules
        )

        processing_time = time.time() - start_time

        return PlanResponse(
            success=True,
            plan=erp_plan,
            processing_time=processing_time
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        processing_time = time.time() - start_time
        return PlanResponse(
            success=False,
            error=str(e),
            processing_time=processing_time
        )


@app.get("/api/industry-list")
async def get_industry_list(agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Get list of industry names for dropdown (normalized_name -> display_name)
    """
    try:
        return agent.industry_display_names
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching industry list: {str(e)}")


@app.get("/api/industries/{industry_name}")
async def get_industry_details(industry_name: str, agent: ERPPlannerAgent = Depends(get_agent)):
    """
    Get details for a specific industry template
    """
    try:
        industries = agent.get_industry_templates()
        industry = next((i for i in industries if i.industry.lower() == industry_name.lower()), None)

        if not industry:
            raise HTTPException(status_code=404, detail=f"Industry '{industry_name}' not found")

        return industry
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching industry: {str(e)}")


# Note: /api/accept-plan endpoint removed - plan acceptance now handled by frontend navigation to CodingAgent


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
