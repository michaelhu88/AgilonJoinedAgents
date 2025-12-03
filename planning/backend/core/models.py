"""
Generic data models for the Generalized Planning Agent

These models are domain-agnostic and can be used for any planning scenario.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class Module(BaseModel):
    """
    Represents a generic module/component/feature to be built
    This is domain-agnostic - can represent ERP modules, software features, project phases, etc.
    """
    id: str = Field(..., description="Unique module identifier")
    name: str = Field(..., description="Module name")
    description: str = Field(..., description="What this module does")
    category: Optional[str] = Field(None, description="Module category")
    complexity: Optional[str] = Field(None, description="Implementation complexity")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional custom metadata")


class Template(BaseModel):
    """
    Generic template that defines recommended modules for a specific scenario/industry/use-case
    """
    template_id: str = Field(..., description="Unique template identifier")
    name: str = Field(..., description="Template name")
    description: str = Field(..., description="Template description")
    keywords: List[str] = Field(default_factory=list, description="Keywords for matching")
    required_modules: List[str] = Field(default_factory=list, description="Essential module IDs")
    recommended_modules: List[str] = Field(default_factory=list, description="Recommended module IDs")
    optional_modules: List[str] = Field(default_factory=list, description="Optional module IDs")


class ProjectContext(BaseModel):
    """
    Generic context/profile for the project/business/use-case
    This replaces BusinessProfile but is more general
    """
    project_name: str = Field(..., description="Project or company name")
    description: str = Field(..., description="What the project/business does")
    context_data: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional context (industry, size, goals, etc.)"
    )


class ModuleRecommendation(BaseModel):
    """A recommended module with scoring and reasoning"""
    module: Module
    score: float = Field(..., description="Recommendation score (0.0 to 1.0)")
    reasoning: str = Field(..., description="Why this module is recommended")
    source: str = Field(..., description="Which agent recommended it (X, G, or blended)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class AgentRecommendation(BaseModel):
    """
    Output from a single agent (X or G)
    Contains list of recommended modules with scores
    """
    agent_name: str = Field(..., description="Name of the agent (e.g., 'structured_agent', 'reasoning_agent')")
    recommendations: List[ModuleRecommendation] = Field(..., description="List of recommended modules")
    confidence: float = Field(..., description="Overall confidence score (0.0 to 1.0)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional agent-specific data")


class BlendedRecommendation(BaseModel):
    """
    Final output after blending X and G agents
    R = F * X(i,j,z) + (1-F) * G(n)
    """
    project_context: ProjectContext
    recommendations: List[ModuleRecommendation] = Field(..., description="Blended recommendations")
    trust_factor_F: float = Field(..., description="Trust factor used for blending (0-1)")
    x_agent_output: AgentRecommendation = Field(..., description="Output from X(i,j,z) agent")
    g_agent_output: AgentRecommendation = Field(..., description="Output from G(n) agent")
    blending_method: str = Field(..., description="Method used for blending (e.g., 'weighted_average')")
    total_recommendations: int = Field(..., description="Total number of recommendations")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class DynamicParameter(BaseModel):
    """Dynamic parameter that can be added/removed by users"""
    id: str = Field(..., description="Unique parameter ID")
    label: str = Field(..., description="Parameter label")
    inputType: str = Field(..., description="Type of input: 'text', 'file', or 'url'")
    data: str = Field(..., description="Parameter data (comma-separated, base64 file, or URL)")
    fileName: Optional[str] = Field(None, description="File name for file uploads")
    fileType: Optional[str] = Field(None, description="MIME type for file uploads")


class StructuredInput(BaseModel):
    """
    Input structure for X(i,j,z) agent
    i, j, z represent different types of structured data sources
    """
    templates: Optional[List[Template]] = Field(None, description="Available templates (i)")
    modules: Optional[List[Module]] = Field(None, description="Available modules catalog (j)")
    training_data: Optional[Dict[str, Any]] = Field(None, description="Additional training data (z)")
    project_context: ProjectContext = Field(..., description="Project context")
    parameter_labels: Optional[Dict[str, Dict[str, str]]] = Field(None, description="Custom labels for parameters i, j, z")
    dynamic_parameters: Optional[List[DynamicParameter]] = Field(None, description="Dynamic parameters added by user")


class UnstructuredInput(BaseModel):
    """
    Input structure for G(n) agent
    n represents minimal, unstructured input
    """
    description: str = Field(..., description="Simple text description of what needs to be built")
    available_modules: Optional[List[str]] = Field(None, description="List of available module IDs/names")
    constraints: Optional[Dict[str, Any]] = Field(None, description="Optional constraints")


class PlanningRequest(BaseModel):
    """
    Request to the planning agent with blending configuration
    """
    structured_input: StructuredInput = Field(..., description="Input for X(i,j,z) agent")
    unstructured_input: UnstructuredInput = Field(..., description="Input for G(n) agent")
    trust_factor_F: float = Field(
        0.5,
        description="Trust factor (0-1): F→1 trusts X more, F→0 trusts G more",
        ge=0.0,
        le=1.0
    )
    top_k: int = Field(5, description="Number of top recommendations to return")
    blending_method: str = Field("weighted_average", description="Blending algorithm to use")


class PlanningResponse(BaseModel):
    """Response from the planning agent"""
    success: bool
    blended_output: Optional[BlendedRecommendation] = None
    error: Optional[str] = None
    processing_time: Optional[float] = None
