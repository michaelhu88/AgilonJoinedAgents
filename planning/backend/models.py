"""
Data models for the Modular ERP Planning Agent

This file contains ERP-specific models that interface with the chat UI,
plus imports from the generalized planning agent for backend processing.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# Import generalized agent models for backend processing
from core.models import (
    Module,
    Template,
    ProjectContext,
    ModuleRecommendation as GenericModuleRecommendation,
    AgentRecommendation,
    BlendedRecommendation,
    DynamicParameter,
    StructuredInput,
    UnstructuredInput,
    PlanningRequest,
    PlanningResponse
)


class ERPModule(BaseModel):
    """Represents a single ERP module"""
    id: str = Field(..., description="Unique module identifier")
    name: str = Field(..., description="Module name")
    description: str = Field(..., description="What this module does")
    category: str = Field(..., description="Module category (e.g., Finance, HR, Operations)")
    complexity: str = Field(..., description="Implementation complexity: low, medium, high")
    dependencies: List[str] = Field(default_factory=list, description="IDs of required modules")
    typical_industries: List[str] = Field(default_factory=list, description="Industries that typically use this")


class IndustryTemplate(BaseModel):
    """Industry-specific module recommendations"""
    industry: str = Field(..., description="Industry name")
    description: str = Field(..., description="Industry characteristics")
    required_modules: List[str] = Field(..., description="Essential module IDs")
    recommended_modules: List[str] = Field(..., description="Commonly used module IDs")
    optional_modules: List[str] = Field(..., description="Sometimes useful module IDs")


class BusinessProfile(BaseModel):
    """User's business information for ERP planning"""
    company_name: str = Field(..., description="Company name")
    industry: str = Field(..., description="Primary industry/sector")
    business_description: str = Field(..., description="What the business does")
    company_size: str = Field(..., description="Company size: small, medium, large, enterprise")
    current_systems: Optional[str] = Field(None, description="Current systems/tools in use")
    pain_points: Optional[str] = Field(None, description="Current challenges and pain points")
    goals: Optional[str] = Field(None, description="What they want to achieve with ERP")
    website_url: Optional[str] = Field(None, description="Company website URL for additional context")


class ModuleRecommendation(BaseModel):
    """A recommended module with reasoning"""
    module: ERPModule
    priority: str = Field(..., description="Priority level: critical, high, medium, low")
    reasoning: str = Field(..., description="Why this module is recommended")
    implementation_phase: int = Field(..., description="Suggested implementation phase (1, 2, 3, etc.)")


class ERPPlan(BaseModel):
    """Complete ERP implementation plan"""
    business_profile: BusinessProfile
    recommended_modules: List[ModuleRecommendation]
    implementation_strategy: str = Field(..., description="Overall implementation approach")
    estimated_timeline: str = Field(..., description="Rough timeline estimate")
    key_considerations: List[str] = Field(default_factory=list, description="Important notes and considerations")
    total_modules: int = Field(..., description="Total number of modules recommended")


class PlanRequest(BaseModel):
    """Request to generate an ERP plan"""
    business_profile: BusinessProfile


class PlanResponse(BaseModel):
    """Response containing the generated ERP plan"""
    success: bool
    plan: Optional[ERPPlan] = None
    error: Optional[str] = None
    processing_time: Optional[float] = None


class ModuleSuggestion(BaseModel):
    """A suggested module (simplified version for initial suggestion)"""
    module_id: str = Field(..., description="Module identifier")
    name: str = Field(..., description="Module name")
    description: str = Field(..., description="What this module does")
    reasoning: str = Field(..., description="Why this module is suggested for the business")


class ModuleSuggestionRequest(BaseModel):
    """Request to get module suggestions"""
    business_profile: BusinessProfile
    temperature: Optional[float] = Field(None, description="Temperature for AI generation (0-1)")


class ModuleSuggestionResponse(BaseModel):
    """Response containing suggested modules"""
    success: bool
    suggested_modules: Optional[List[ModuleSuggestion]] = None
    error: Optional[str] = None
    processing_time: Optional[float] = None


class ModuleRefinementRequest(BaseModel):
    """Request to refine module suggestions based on user feedback"""
    business_profile: BusinessProfile
    current_modules: List[str] = Field(..., description="Current list of module IDs")
    user_feedback: str = Field(..., description="User's feedback/changes requested")


class PlanRequestWithModules(BaseModel):
    """Request to generate an ERP plan with confirmed modules"""
    business_profile: BusinessProfile
    confirmed_modules: Optional[List[str]] = Field(None, description="User-confirmed module IDs")


class WebsiteAnalysisRequest(BaseModel):
    """Request to analyze a website"""
    url: str = Field(..., description="Website URL to analyze")
    company_name: str = Field(..., description="Company name")
    industry: str = Field(..., description="Industry")
    company_size: str = Field(..., description="Company size")


class WebsiteAnalysisResponse(BaseModel):
    """Response from website analysis"""
    success: bool
    business_description: Optional[str] = Field(None, description="Generated business description from website")
    error: Optional[str] = None
    processing_time: Optional[float] = None


# Note: AcceptPlanRequest and AcceptPlanResponse removed - plan acceptance now handled by frontend navigation
