"""
G(n) - Reasoning Agent

This agent uses minimal, unstructured input and relies on Gemini's
inherent knowledge and reasoning capabilities.

It does NOT use templates or structured training data - only:
- n: Simple description of what needs to be built
- Optional: List of available module IDs
"""
import os
import json
from typing import List, Dict, Any, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate

import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from core.base_agent import BaseAgent
from core.models import (
    AgentRecommendation,
    ModuleRecommendation,
    Module,
    UnstructuredInput
)


class ReasoningAgent(BaseAgent):
    """
    G(n) - Agent that uses pure reasoning without structured training data

    This agent leverages:
    - Gemini's inherent knowledge
    - Creative problem-solving
    - Context understanding
    - Minimal input requirements
    """

    def __init__(self, api_key: str = None, config: Dict[str, Any] = None):
        """
        Initialize the reasoning agent

        Args:
            api_key: Google Gemini API key
            config: Configuration dictionary
        """
        super().__init__(agent_name="reasoning_agent", config=config)

        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY must be provided")

        # Initialize Gemini with HIGH temperature for creative reasoning
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=self.api_key,
            temperature=1.0,  # Maximum creativity
            convert_system_message_to_human=True
        )

    def _format_available_modules(self, modules: Optional[List[Module]], label: str = "modules", description: str = None) -> str:
        """Format available modules minimally (just IDs and names)"""
        if not modules:
            return f"No specific {label.lower()} catalog provided - use your expertise to define {label.lower()}."

        # Only show minimal info to avoid biasing the agent
        module_list = "\n".join([f"- {m.id}: {m.name}" for m in modules])
        context = f"Available {label}:\n"
        if description:
            context += f"{description}\n\n"
        context += module_list
        return context

    async def recommend(
        self,
        unstructured_input: UnstructuredInput,
        available_modules: Optional[List[Module]] = None,
        top_k: int = 5,
        module_label: str = "modules",
        module_description: str = None
    ) -> AgentRecommendation:
        """
        Generate recommendations using pure reasoning

        Args:
            unstructured_input: UnstructuredInput with minimal description
            available_modules: Optional list of available modules
            top_k: Number of top recommendations to return

        Returns:
            AgentRecommendation with scored module recommendations
        """
        description = unstructured_input.description
        constraints = unstructured_input.constraints or {}

        # Create the system prompt - emphasize creative reasoning
        system_template = """You are an expert cross-industry planning agent with deep domain knowledge and creative problem-solving abilities across ALL industries: healthcare, education, logistics, fintech, research, retail, manufacturing, and more.

Your task is to GENERATE exactly {top_k} functional capabilities or modules based PURELY on your expertise and reasoning about what this project needs, adapting to ANY industry context.

## Your Task
1. Carefully analyze the project description and identify the industry/domain
2. Think creatively about what capabilities would TRULY provide the most value for that specific industry
3. Use your cross-domain expertise to understand unique operational needs
4. DO NOT assume business/ERP context - adapt to healthcare, education, logistics, etc.
5. Consider the specific industry context and what would move the needle
6. **GENERATE exactly {top_k} module/capability recommendations** based on what would genuinely help
7. Provide a confidence score (0.0-1.0) for each recommendation
8. Explain your reasoning with industry-specific insights

**IMPORTANT**: Use your AI knowledge to recommend what's needed. You are NOT constrained to any predefined list - generate recommendations from scratch based on project requirements.

## Your Approach
- Think across industries (not just business systems)
- Consider both immediate and long-term operational value
- Prioritize capabilities that address core functional needs
- Be creative but practical for the given industry
- Use your cross-domain expertise fully
- Adapt terminology to match the industry (e.g., "patient care" for healthcare, "learning outcomes" for education)

## Output Format
Respond with a JSON object with this exact structure:
{{
  "recommendations": [
    {{
      "module_id": "string (must match available IDs if provided)",
      "score": float (0.0 to 1.0 - your confidence in this recommendation),
      "reasoning": "detailed explanation based on your cross-industry expert analysis"
    }}
  ],
  "confidence": float (overall confidence in your recommendations 0.0 to 1.0)
}}

IMPORTANT:
- You must generate exactly {top_k} module/capability recommendations
- Use your deep cross-industry expertise and creative reasoning
- Focus on what will ACTUALLY help for THIS specific industry context
- Adapt your language and recommendations to the domain
- Generate from scratch - no constraints"""

        human_template = """{description}

Suggest {top_k} functional capabilities or modules that I might need for this project.

Provide exactly {top_k} module recommendations with confidence scores in JSON format. Generate recommendations based purely on what would help this project succeed. Adapt your recommendations to the specific industry context described above."""

        # Create the prompt
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(system_template),
            HumanMessagePromptTemplate.from_template(human_template)
        ])

        # Format the prompt - G-agent generates from scratch, no module pool constraint
        formatted_prompt = prompt.format_messages(
            description=description,
            top_k=top_k
        )

        # Invoke the LLM
        response = await self.llm.ainvoke(formatted_prompt)
        response_text = response.content

        # Parse JSON response
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        result = json.loads(response_text)

        # Build module recommendations
        recommendations = []

        if available_modules:
            module_dict = {m.id: m for m in available_modules}
            for rec in result["recommendations"]:
                module_id = rec["module_id"]
                if module_id in module_dict:
                    recommendations.append(ModuleRecommendation(
                        module=module_dict[module_id],
                        score=rec["score"],
                        reasoning=rec["reasoning"],
                        source="reasoning_agent_G",
                        metadata={"creative_reasoning": True}
                    ))
        else:
            # If no modules provided, create modules from the recommendations
            for rec in result["recommendations"]:
                module = Module(
                    id=rec["module_id"],
                    name=rec["module_id"].replace("_", " ").title(),
                    description=f"Module recommended by reasoning agent",
                    category="General",
                    complexity="medium"
                )
                recommendations.append(ModuleRecommendation(
                    module=module,
                    score=rec["score"],
                    reasoning=rec["reasoning"],
                    source="reasoning_agent_G",
                    metadata={"creative_reasoning": True, "generated_module": True}
                ))

        # Normalize scores
        recommendations = self.normalize_scores(recommendations)

        return AgentRecommendation(
            agent_name=self.agent_name,
            recommendations=recommendations,
            confidence=result.get("confidence", 0.7),
            metadata={
                "modules_available": len(available_modules) if available_modules else 0,
                "method": "creative_reasoning",
                "temperature": 1.0
            }
        )
