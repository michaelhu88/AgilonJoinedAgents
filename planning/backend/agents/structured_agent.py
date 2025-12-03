"""
X(i,j,z) - Structured Agent

This agent uses structured inputs like:
- i: Templates/patterns from training data
- j: Module catalog with metadata
- z: Additional structured context (including website scraping)

It performs template matching, keyword analysis, and rule-based recommendations.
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
    Template,
    StructuredInput
)
from utils.website_scraper import scrape_website
from utils.parameter_processor import process_all_parameters


class StructuredAgent(BaseAgent):
    """
    X(i,j,z) - Agent that uses structured training data and templates

    This agent leverages:
    - Templates with keyword matching
    - Module catalog with detailed metadata
    - Training data patterns
    - Rule-based reasoning combined with AI
    """

    def __init__(self, api_key: str = None, config: Dict[str, Any] = None):
        """
        Initialize the structured agent

        Args:
            api_key: Google Gemini API key
            config: Configuration dictionary
        """
        super().__init__(agent_name="structured_agent", config=config)

        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY must be provided")

        # Initialize Gemini with low temperature for deterministic template-based recommendations
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=self.api_key,
            temperature=0.0,  # Deterministic for template matching
            convert_system_message_to_human=True
        )

    def _format_templates_context(self, templates: List[Template], label: str = "Templates", description: str = None) -> str:
        """Format templates for the prompt"""
        if not templates:
            return f"No {label.lower()} available."

        context = f"# {label}\n"
        if description:
            context += f"{description}\n\n"
        else:
            context += "\n"

        for template in templates:
            context += f"## {template.name}\n"
            context += f"{template.description}\n"
            context += f"**Keywords**: {', '.join(template.keywords)}\n"
            context += f"**Required Modules**: {', '.join(template.required_modules)}\n"
            context += f"**Recommended Modules**: {', '.join(template.recommended_modules)}\n"
            if template.optional_modules:
                context += f"**Optional Modules**: {', '.join(template.optional_modules)}\n"
            context += "\n"
        return context

    def _format_modules_context(self, modules: List[Module], label: str = "Available Modules", description: str = None) -> str:
        """Format module catalog for the prompt"""
        if not modules:
            return f"No {label.lower()} available."

        context = f"# {label}\n"
        if description:
            context += f"{description}\n\n"
        else:
            context += "\n"

        for module in modules:
            context += f"- **{module.id}** ({module.name}): {module.description}\n"
            if module.category:
                context += f"  - Category: {module.category}\n"
            if module.complexity:
                context += f"  - Complexity: {module.complexity}\n"
            if module.metadata:
                context += f"  - Metadata: {module.metadata}\n"
            context += "\n"
        return context

    async def recommend(self, structured_input: StructuredInput, top_k: int = 5) -> AgentRecommendation:
        """
        Generate recommendations using structured data and templates

        Args:
            structured_input: StructuredInput with templates, modules, and context
            top_k: Number of top recommendations to return

        Returns:
            AgentRecommendation with scored module recommendations
        """
        templates = structured_input.templates or []
        modules = structured_input.modules or []
        project_context = structured_input.project_context
        dynamic_params = structured_input.dynamic_parameters or []

        # Extract custom parameter labels if provided
        parameter_labels = structured_input.parameter_labels or {}
        i_label = parameter_labels.get('i', {}).get('label', 'Templates')
        i_description = parameter_labels.get('i', {}).get('description', None)
        j_label = parameter_labels.get('j', {}).get('label', 'Available Modules')
        j_description = parameter_labels.get('j', {}).get('description', None)
        z_label = parameter_labels.get('z', {}).get('label', 'Additional Data')

        # Process dynamic parameters (handles text, file, and URL inputs)
        dynamic_context = ""
        if dynamic_params:
            # Convert dynamic_params to list of dicts if needed
            params_list = [p.dict() if hasattr(p, 'dict') else p for p in dynamic_params]
            processed_params = await process_all_parameters(params_list)

            dynamic_context = "\n\n# Additional Context Parameters\n\n"
            for param_id, content in processed_params.items():
                dynamic_context += f"{content}\n\n"

        # Check if website scraping is requested in training data (z)
        website_content = None
        if structured_input.training_data:
            if isinstance(structured_input.training_data, dict):
                if structured_input.training_data.get('scrape_website') and structured_input.training_data.get('website_url'):
                    url = structured_input.training_data['website_url']
                    print(f"Scraping website: {url}")
                    website_content = await scrape_website(url)
                    if website_content:
                        print(f"Successfully scraped website, got {len(website_content)} characters")
                    else:
                        print("Failed to scrape website")

        # Create the system prompt
        system_template = """You are an expert cross-industry planning agent with deep knowledge of structured data analysis and domain pattern matching.

Your task is to SELECT exactly {top_k} functional capabilities from the available pool based on domain patterns and structured data analysis. You work across ALL industries: healthcare, education, logistics, fintech, research, retail, manufacturing, and more.

{templates_context}

{modules_context}

{dynamic_context}

## Your Task
1. Analyze the project description and context data carefully
2. Match the project to the most similar domain pattern(s) using keyword matching
3. Use the matched pattern as your PRIMARY guide for selection
4. **SELECT exactly {top_k} capabilities from the available modules list** based on:
   - Domain pattern matches (highest priority)
   - Project context and operational needs
   - Capability relevance and fit
   - Industry-specific requirements
5. Provide a confidence score (0.0-1.0) for each selected capability
6. Explain your reasoning based on pattern matches and data analysis

**IMPORTANT**: You must select from the available modules provided. Do not recommend capabilities that are not in the list.

## Output Format
Respond with a JSON object with this exact structure:
{{
  "recommendations": [
    {{
      "module_id": "string (must be from available capabilities/components)",
      "score": float (0.0 to 1.0),
      "reasoning": "ONE brief sentence (max 15 words) explaining why this is essential"
    }}
  ],
  "confidence": float (overall confidence 0.0 to 1.0)
}}

IMPORTANT:
- You must recommend exactly {top_k} capabilities
- Keep reasoning VERY brief - one short sentence only (max 15 words)
- Use domain pattern matching as your primary decision factor
- Adapt terminology to the industry context provided."""

        human_template = """Please SELECT {top_k} functional capabilities for this project using domain pattern matching and structured analysis:

**Project Name:** {project_name}
**Description:** {description}
**Context Data:** {context_data}

Analyze domain patterns, match keywords, and SELECT exactly {top_k} capabilities from the available modules list with scores in JSON format. Only recommend capabilities that exist in the available modules. Adapt your selection to the specific industry context."""

        # Create the prompt
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(system_template),
            HumanMessagePromptTemplate.from_template(human_template)
        ])

        # Add website content to context if available
        enhanced_description = project_context.description
        if website_content:
            enhanced_description = f"{project_context.description}\n\nWebsite Content Analysis:\n{website_content[:1000]}"

        # Format the prompt with custom labels
        formatted_prompt = prompt.format_messages(
            templates_context=self._format_templates_context(templates, label=i_label, description=i_description),
            modules_context=self._format_modules_context(modules, label=j_label, description=j_description),
            dynamic_context=dynamic_context,
            project_name=project_context.project_name,
            description=enhanced_description,
            context_data=json.dumps(project_context.context_data, indent=2),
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
        module_dict = {m.id: m for m in modules}
        recommendations = []

        for rec in result["recommendations"]:
            module_id = rec["module_id"]
            if module_id in module_dict:
                recommendations.append(ModuleRecommendation(
                    module=module_dict[module_id],
                    score=rec["score"],
                    reasoning=rec["reasoning"],
                    source="structured_agent_X",
                    metadata={"template_based": True}
                ))

        # Normalize scores
        recommendations = self.normalize_scores(recommendations)

        return AgentRecommendation(
            agent_name=self.agent_name,
            recommendations=recommendations,
            confidence=result.get("confidence", 0.8),
            metadata={
                "templates_used": len(templates),
                "modules_available": len(modules),
                "method": "template_matching"
            }
        )
