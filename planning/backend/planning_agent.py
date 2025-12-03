"""
Generalized Planning Agent

Main orchestrator that combines X(i,j,z) and G(n) agents using the blending formula:
R = F * X(i,j,z) + (1-F) * G(n)

This is the single function call interface for getting module recommendations.
"""
import os
import asyncio
from typing import Optional, Dict, Any
from core.models import (
    PlanningRequest,
    BlendedRecommendation,
    StructuredInput,
    UnstructuredInput,
    Module
)
from core.blending import BlendingEngine
from agents.structured_agent import StructuredAgent
from agents.reasoning_agent import ReasoningAgent
from utils.parameter_processor import extract_modules_from_excel


class GeneralizedPlanningAgent:
    """
    Main planning agent that orchestrates X and G agents with blending

    This provides a single, simple interface:
    recommend(structured_input, unstructured_input, trust_factor_F) -> BlendedRecommendation
    """

    def __init__(self, api_key: str = None, config: Dict[str, Any] = None):
        """
        Initialize the planning agent

        Args:
            api_key: Google Gemini API key
            config: Configuration dictionary
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY must be provided or set in environment")

        self.config = config or {}

        # Initialize both agents
        self.x_agent = StructuredAgent(api_key=self.api_key, config=config)
        self.g_agent = ReasoningAgent(api_key=self.api_key, config=config)

        # Initialize blending engine
        self.blending_engine = BlendingEngine()

    async def recommend(
        self,
        structured_input: StructuredInput,
        unstructured_input: UnstructuredInput,
        trust_factor_F: float = 0.5,
        top_k: int = 5,
        blending_method: str = "weighted_average"
    ) -> BlendedRecommendation:
        """
        Generate blended module recommendations

        This is the SINGLE FUNCTION CALL that implements:
        R = F * X(i,j,z) + (1-F) * G(n)

        Args:
            structured_input: Input for X(i,j,z) agent (templates, modules, training data)
            unstructured_input: Input for G(n) agent (simple description)
            trust_factor_F: Trust factor (0-1)
                          - F → 1: Trust X more (template-based)
                          - F → 0: Trust G more (creative reasoning)
            top_k: Number of top recommendations to return
            blending_method: "weighted_average" or "rank_fusion"

        Returns:
            BlendedRecommendation with combined results from both agents
        """
        # Validate trust factor
        if not 0.0 <= trust_factor_F <= 1.0:
            raise ValueError("trust_factor_F must be between 0.0 and 1.0")

        # Extract custom parameter labels for G agent
        parameter_labels = structured_input.parameter_labels or {}
        j_label = parameter_labels.get('j', {}).get('label', 'modules')
        j_description = parameter_labels.get('j', {}).get('description', None)

        # Run both agents in parallel for efficiency
        x_task = self.x_agent.recommend(structured_input, top_k=top_k)
        # G-agent should NOT receive any module list - it generates from scratch
        g_task = self.g_agent.recommend(
            unstructured_input,
            available_modules=None,  # G-agent generates without constraints
            top_k=top_k,
            module_label=j_label,
            module_description=j_description
        )

        # Wait for both agents to complete
        x_output, g_output = await asyncio.gather(x_task, g_task)

        # Blend the results using the formula R = F * X + (1-F) * G
        blended_result = self.blending_engine.blend(
            x_output=x_output,
            g_output=g_output,
            trust_factor_F=trust_factor_F,
            project_context=structured_input.project_context,
            top_k=top_k,
            method=blending_method
        )

        return blended_result

    async def recommend_from_request(self, request: PlanningRequest) -> BlendedRecommendation:
        """
        Convenience method that takes a PlanningRequest object

        Args:
            request: PlanningRequest with all parameters

        Returns:
            BlendedRecommendation with results
        """
        # Extract modules from Excel files in dynamic parameters
        structured_input = request.structured_input
        if structured_input.dynamic_parameters:
            excel_modules = []
            for param in structured_input.dynamic_parameters:
                # Convert to dict if it's a Pydantic model
                param_dict = param.dict() if hasattr(param, 'dict') else param
                modules_from_excel = await extract_modules_from_excel(param_dict)
                excel_modules.extend(modules_from_excel)

            # If we found modules in Excel files, use them (they override text-based modules)
            if excel_modules:
                print(f"Extracted {len(excel_modules)} modules from Excel files")
                # Convert dict modules to Module objects
                module_objects = [Module(**mod) for mod in excel_modules]
                # Replace the modules list with Excel-extracted modules
                structured_input.modules = module_objects

        return await self.recommend(
            structured_input=structured_input,
            unstructured_input=request.unstructured_input,
            trust_factor_F=request.trust_factor_F,
            top_k=request.top_k,
            blending_method=request.blending_method
        )

    def get_agent_info(self) -> Dict[str, Any]:
        """Get information about the agents"""
        return {
            "x_agent": {
                "name": self.x_agent.get_name(),
                "description": "Structured agent using templates and training data",
                "config": self.x_agent.get_config()
            },
            "g_agent": {
                "name": self.g_agent.get_name(),
                "description": "Reasoning agent using pure Gemini knowledge",
                "config": self.g_agent.get_config()
            },
            "blending_formula": "R = F * X(i,j,z) + (1-F) * G(n)",
            "blending_methods": ["weighted_average", "rank_fusion"]
        }


# Convenience function for single-call usage
async def get_recommendations(
    structured_input: StructuredInput,
    unstructured_input: UnstructuredInput,
    trust_factor_F: float = 0.5,
    top_k: int = 5,
    blending_method: str = "weighted_average",
    api_key: str = None
) -> BlendedRecommendation:
    """
    Single function call to get blended recommendations

    Usage:
        result = await get_recommendations(
            structured_input=StructuredInput(...),
            unstructured_input=UnstructuredInput(...),
            trust_factor_F=0.7  # Trust structured agent more
        )

    Args:
        structured_input: Input for X(i,j,z) agent
        unstructured_input: Input for G(n) agent
        trust_factor_F: Trust factor (0-1)
        top_k: Number of recommendations
        blending_method: Blending algorithm
        api_key: Optional Gemini API key

    Returns:
        BlendedRecommendation with results
    """
    agent = GeneralizedPlanningAgent(api_key=api_key)
    return await agent.recommend(
        structured_input=structured_input,
        unstructured_input=unstructured_input,
        trust_factor_F=trust_factor_F,
        top_k=top_k,
        blending_method=blending_method
    )
