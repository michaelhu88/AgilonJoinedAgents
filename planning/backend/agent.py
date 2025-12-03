"""
AI Planning Agent using LangChain and Google Gemini

This agent integrates the GeneralizedPlanningAgent workflow with the ERP chat interface.
It uses trust_factor=1.0 (structured agent only) with Excel sheet and website as parameters.
"""
import json
import os
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

from models import (
    BusinessProfile,
    ERPModule,
    IndustryTemplate,
    ModuleRecommendation,
    ERPPlan,
    # Generalized agent models
    Module,
    Template,
    ProjectContext,
    StructuredInput,
    UnstructuredInput,
    DynamicParameter
)
from data_loader import TrainingDataLoader
from planning_agent import GeneralizedPlanningAgent


class ERPPlannerAgent:
    """AI agent that analyzes businesses and recommends ERP modules"""

    def __init__(self, api_key: str = None):
        """Initialize the agent with Gemini API key"""
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY must be provided or set in environment")

        # Initialize Gemini LLM (using Gemini 2.0 Flash)
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=self.api_key,
            temperature=0,  # Deterministic for template-based recommendations
            convert_system_message_to_human=True  # Gemini compatibility
        )

        # Initialize data loader from Excel training data
        self.data_loader = TrainingDataLoader()

        # Load reference data from training set
        self.modules = self.data_loader.get_modules()
        self.industry_templates = self.data_loader.get_industry_templates()
        self.industry_keywords = self.data_loader.get_industry_keywords()
        self.industry_display_names = self.data_loader.get_industry_display_names()

        # Initialize GeneralizedPlanningAgent for new workflow
        self.generalized_agent = GeneralizedPlanningAgent(api_key=self.api_key)

    def _get_modules_context(self) -> str:
        """Format modules data for the prompt"""
        context = "# Available ERP Modules\n\n"
        for module in self.modules:
            context += f"- **{module.id}** ({module.name}): {module.description}\n"
            context += f"  - Category: {module.category}\n"
            context += f"  - Complexity: {module.complexity}\n"
            context += f"  - Dependencies: {', '.join(module.dependencies) if module.dependencies else 'None'}\n"
            context += f"  - Typical Industries: {', '.join(module.typical_industries)}\n\n"
        return context

    def _get_industry_templates_context(self) -> str:
        """Format industry templates for the prompt"""
        context = "# Industry Module Templates (From Training Data)\n\n"
        context += "These templates are based on real-world data. Match the business to the most similar industry using keywords.\n\n"

        for template in self.industry_templates:
            # Get display name and keywords
            display_name = self.industry_display_names.get(template.industry, template.industry)
            keywords = self.industry_keywords.get(template.industry, [])

            context += f"## {display_name}\n"
            context += f"**Keywords**: {', '.join(keywords)}\n"
            context += f"{template.description}\n\n"
            context += f"- **Required Modules**: {', '.join(template.required_modules)}\n"
            context += f"- **Recommended Modules**: {', '.join(template.recommended_modules)}\n"
            if template.optional_modules:
                context += f"- **Optional Modules**: {', '.join(template.optional_modules)}\n"
            context += "\n"
        return context

    async def generate_erp_plan(
        self,
        business_profile: BusinessProfile,
        confirmed_modules: List[str] = None
    ) -> ERPPlan:
        """
        Generate a customized ERP implementation plan for the business
        If confirmed_modules is provided, use those instead of generating new recommendations
        """
        # Create the system prompt with reference data
        if confirmed_modules:
            system_template = """You are an expert ERP consultant with deep knowledge of enterprise systems and business processes.

The client has already selected these specific modules: {confirmed_modules_list}

Your task is to create a detailed implementation plan for ONLY these confirmed modules.

{modules_context}

## Your Task
1. **IMPORTANT**: Use ONLY the confirmed modules provided. Do not add or suggest additional modules.
2. For each confirmed module, provide:
   - Priority level (critical, high, medium, low) - assess which modules should be implemented first
   - Clear reasoning why this module is valuable for their specific business
   - Suggested implementation phase (1=first, 2=second, etc.)
3. Consider module dependencies when determining implementation phases
4. Provide an overall implementation strategy and timeline for these specific modules

## Output Format
Respond with a JSON object with this exact structure:
{{
  "recommended_modules": [
    {{
      "module_id": "string (MUST be from confirmed modules list)",
      "priority": "critical|high|medium|low",
      "reasoning": "string explaining why this module is valuable for this business",
      "implementation_phase": integer
    }}
  ],
  "implementation_strategy": "ONLY describe the phased rollout sequence (which modules in which phases). Do NOT include general considerations like data migration, training, or integration.",
  "estimated_timeline": "string with rough timeline (e.g., '12-18 months')",
  "key_considerations": ["string", "string", ...]
}}

Be thorough but practical. Focus on the value these specific modules will provide."""
        else:
            system_template = """You are an expert ERP consultant with deep knowledge of enterprise systems and business processes.

Your task is to analyze a business and recommend the most appropriate ERP modules from the available catalog.

{modules_context}

{industry_templates_context}

## Your Task
1. **IMPORTANT**: The user's "industry" and "company_size" fields are free-text:
   - Industry: (e.g., "software company", "restaurant", "we sell clothes") - Match to closest industry template using keywords
   - Company size: (e.g., "30 employees", "small team", "200 people") - Interpret as: small (1-50), medium (51-500), large (501-5000), or enterprise (5000+)
2. Analyze the business profile carefully, paying special attention to keywords and business descriptions
3. Match the business to the most similar industry template(s) using keyword matching and business context
4. Use the matched industry template as your starting point for module recommendations
5. Customize the module selection based on:
   - Company size and complexity
   - Specific business description and operations
   - Current pain points and challenges
   - Business goals and objectives
   - Current systems in use
6. For each recommended module, provide:
   - Priority level (critical, high, medium, low)
   - Clear reasoning why it's needed
   - Suggested implementation phase (1=first, 2=second, etc.)
7. Consider module dependencies when determining implementation phases
8. Provide an overall implementation strategy and timeline

## Output Format
Respond with a JSON object with this exact structure:
{{
  "recommended_modules": [
    {{
      "module_id": "string",
      "priority": "critical|high|medium|low",
      "reasoning": "string explaining why this module is recommended",
      "implementation_phase": integer
    }}
  ],
  "implementation_strategy": "ONLY describe the phased rollout sequence (which modules in which phases). Do NOT include general considerations like data migration, training, or integration.",
  "estimated_timeline": "string with rough timeline (e.g., '12-18 months')",
  "key_considerations": ["string", "string", ...]
}}

Be thorough but practical. Focus on what will provide the most value for the specific business."""

        human_template = """Please analyze this business and recommend an ERP implementation plan:

**Company:** {company_name}
**Industry (user's description):** {industry}
**Size (user's description):** {company_size}

**Business Description:**
{business_description}

**Current Systems:**
{current_systems}

**Pain Points:**
{pain_points}

**Goals:**
{goals}

Note: Both "industry" and "size" are user's free-text input.
- Match industry to the most appropriate template using keywords
- Interpret size as: small (1-50), medium (51-500), large (501-5000), or enterprise (5000+)

Please provide your ERP module recommendations and implementation plan in JSON format."""

        # Create the prompt
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(system_template),
            HumanMessagePromptTemplate.from_template(human_template)
        ])

        # Format the prompt with data
        format_args = {
            "modules_context": self._get_modules_context(),
            "company_name": business_profile.company_name,
            "industry": business_profile.industry,
            "company_size": business_profile.company_size,
            "business_description": business_profile.business_description,
            "current_systems": business_profile.current_systems or "None specified",
            "pain_points": business_profile.pain_points or "None specified",
            "goals": business_profile.goals or "None specified"
        }

        # Add confirmed modules list if provided
        if confirmed_modules:
            module_dict = {m.id: m for m in self.modules}
            confirmed_names = [
                f"{mid} ({module_dict[mid].name})"
                for mid in confirmed_modules if mid in module_dict
            ]
            format_args["confirmed_modules_list"] = ", ".join(confirmed_names)
        else:
            # Only add industry templates if not using confirmed modules
            format_args["industry_templates_context"] = self._get_industry_templates_context()

        formatted_prompt = prompt.format_messages(**format_args)

        # Invoke the LLM
        response = await self.llm.ainvoke(formatted_prompt)

        # Parse the JSON response
        response_text = response.content

        # Extract JSON from response (handle potential markdown wrapping)
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        plan_data = json.loads(response_text)

        # Convert to structured format
        module_recommendations = []
        module_dict = {m.id: m for m in self.modules}

        for rec in plan_data["recommended_modules"]:
            module_id = rec["module_id"]

            # If confirmed modules were provided, only include those
            if confirmed_modules and module_id not in confirmed_modules:
                continue

            if module_id in module_dict:
                module_recommendations.append(ModuleRecommendation(
                    module=module_dict[module_id],
                    priority=rec["priority"],
                    reasoning=rec["reasoning"],
                    implementation_phase=rec["implementation_phase"]
                ))

        # If confirmed modules were provided but none matched, add them manually
        if confirmed_modules and len(module_recommendations) == 0:
            for module_id in confirmed_modules:
                if module_id in module_dict:
                    module_recommendations.append(ModuleRecommendation(
                        module=module_dict[module_id],
                        priority="high",
                        reasoning="Selected by the client",
                        implementation_phase=1
                    ))

        # Create the ERP plan
        erp_plan = ERPPlan(
            business_profile=business_profile,
            recommended_modules=module_recommendations,
            implementation_strategy=plan_data["implementation_strategy"],
            estimated_timeline=plan_data["estimated_timeline"],
            key_considerations=plan_data.get("key_considerations", []),
            total_modules=len(module_recommendations)
        )

        return erp_plan

    def get_available_modules(self) -> List[ERPModule]:
        """Return list of all available modules"""
        return self.modules

    def get_industry_templates(self) -> List[IndustryTemplate]:
        """Return list of all industry templates"""
        return self.industry_templates

    def _convert_erp_modules_to_generic(self) -> List[Module]:
        """Convert ERP modules to generic Module format for generalized agent"""
        generic_modules = []
        for erp_module in self.modules:
            generic_modules.append(Module(
                id=erp_module.id,
                name=erp_module.name,
                description=erp_module.description,
                category=erp_module.category,
                complexity=erp_module.complexity,
                metadata={
                    "dependencies": erp_module.dependencies,
                    "typical_industries": erp_module.typical_industries
                }
            ))
        return generic_modules

    def _convert_industry_templates_to_generic(self) -> List[Template]:
        """Convert industry templates to generic Template format"""
        generic_templates = []
        for template in self.industry_templates:
            generic_templates.append(Template(
                template_id=template.industry.lower().replace(" ", "_"),
                name=template.industry,
                description=template.description,
                keywords=self.industry_keywords.get(template.industry, []),
                required_modules=template.required_modules,
                recommended_modules=template.recommended_modules,
                optional_modules=template.optional_modules
            ))
        return generic_templates

    async def suggest_modules_with_generalized_agent(
        self,
        business_profile: BusinessProfile,
        website_url: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """
        Suggest exactly 5 modules using the GeneralizedPlanningAgent workflow.
        Uses trust_factor=1.0 (structured agent only).

        Parameters:
        - Parameter 1: Excel sheet (auto-loaded via templates and modules)
        - Parameter 2: Website URL (if provided)

        Args:
            business_profile: Business information from chat interface
            website_url: Optional website URL for additional context

        Returns:
            List of module suggestions in the format expected by chat interface
        """
        # Convert BusinessProfile to ProjectContext
        project_context = ProjectContext(
            project_name=business_profile.company_name,
            description=business_profile.business_description,
            context_data={
                "industry": business_profile.industry,
                "company_size": business_profile.company_size,
                "current_systems": business_profile.current_systems,
                "pain_points": business_profile.pain_points,
                "goals": business_profile.goals
            }
        )

        # Convert ERP modules and templates to generic format
        generic_modules = self._convert_erp_modules_to_generic()
        generic_templates = self._convert_industry_templates_to_generic()

        # Create dynamic parameters
        dynamic_parameters = []

        # Parameter 1: Industry templates (auto-loaded from Excel)
        templates_data = ", ".join([t.industry for t in self.industry_templates])
        dynamic_parameters.append(DynamicParameter(
            id="param_1",
            label="Industry Templates",
            inputType="text",
            data=templates_data
        ))

        # Parameter 2: Website URL (if provided)
        if website_url:
            dynamic_parameters.append(DynamicParameter(
                id="param_2",
                label="Website URL",
                inputType="url",
                data=website_url
            ))

        # Create StructuredInput for X-agent (Parameter 1 = templates, Parameter 2 = modules)
        structured_input = StructuredInput(
            templates=generic_templates,
            modules=generic_modules,
            project_context=project_context,
            dynamic_parameters=dynamic_parameters
        )

        # Create UnstructuredInput for G-agent (simple description)
        unstructured_input = UnstructuredInput(
            description=f"{business_profile.company_name} is a {business_profile.industry} company. {business_profile.business_description}"
        )

        # Call GeneralizedPlanningAgent with trust_factor=1.0 (structured agent only)
        blended_result = await self.generalized_agent.recommend(
            structured_input=structured_input,
            unstructured_input=unstructured_input,
            trust_factor_F=1.0,  # Trust structured agent completely
            top_k=5,
            blending_method="weighted_average"
        )

        # Convert BlendedRecommendation to the format expected by chat interface
        enhanced_suggestions = []
        for recommendation in blended_result.recommendations:
            enhanced_suggestions.append({
                "module_id": recommendation.module.id,
                "name": recommendation.module.name,
                "description": recommendation.module.description,
                "reasoning": recommendation.reasoning
            })

        return enhanced_suggestions

    async def suggest_modules(self, business_profile: BusinessProfile) -> List[Dict[str, str]]:
        """
        Suggest exactly 5 core modules based on business profile (initial suggestion before full plan)
        Returns a simplified list of module suggestions
        """
        system_template = """You are an expert ERP consultant with deep knowledge of enterprise systems and business processes.

Your task is to suggest EXACTLY 5 CORE ERP modules that would be most valuable for the business based on their profile.

{modules_context}

{industry_templates_context}

## Your Task
1. **IMPORTANT**: The user's "industry" and "company_size" fields are free-text:
   - Industry: (e.g., "software company", "restaurant", "we sell clothes") - Match to closest industry template using keywords
   - Company size: (e.g., "30 employees", "small team", "200 people") - Interpret as: small (1-50), medium (51-500), large (501-5000), or enterprise (5000+)
2. Analyze the business profile carefully
3. Match the business to the most similar industry template(s)
4. Suggest EXACTLY 5 of the MOST IMPORTANT modules that form the core foundation for this business
5. Focus on immediate value and essential operations
6. For each module, explain briefly WHY it's crucial for this specific business

## Output Format
Respond with a JSON object with this exact structure:
{{
  "suggested_modules": [
    {{
      "module_id": "string",
      "reasoning": "brief explanation why this module is essential for this business"
    }}
  ]
}}

IMPORTANT: You must suggest exactly 5 modules, no more and no less."""

        human_template = """Please suggest exactly 5 core ERP modules for this business:

**Company:** {company_name}
**Industry (user's description):** {industry}
**Size (user's description):** {company_size}

**Business Description:**
{business_description}

Note: Both "industry" and "size" are user's free-text input.
- Match industry to the most appropriate template using keywords
- Interpret size as: small (1-50), medium (51-500), large (501-5000), or enterprise (5000+)

Please provide exactly 5 core module suggestions in JSON format."""

        # Create the prompt
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(system_template),
            HumanMessagePromptTemplate.from_template(human_template)
        ])

        # Format the prompt with data
        formatted_prompt = prompt.format_messages(
            modules_context=self._get_modules_context(),
            industry_templates_context=self._get_industry_templates_context(),
            company_name=business_profile.company_name,
            industry=business_profile.industry,
            company_size=business_profile.company_size,
            business_description=business_profile.business_description
        )

        # Invoke the LLM
        response = await self.llm.ainvoke(formatted_prompt)

        # Parse the JSON response
        response_text = response.content

        # Extract JSON from response (handle potential markdown wrapping)
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        suggestion_data = json.loads(response_text)

        # Enhance with module details
        module_dict = {m.id: m for m in self.modules}
        enhanced_suggestions = []

        for suggestion in suggestion_data["suggested_modules"]:
            module_id = suggestion["module_id"]
            if module_id in module_dict:
                module = module_dict[module_id]
                enhanced_suggestions.append({
                    "module_id": module_id,
                    "name": module.name,
                    "description": module.description,
                    "reasoning": suggestion["reasoning"]
                })

        return enhanced_suggestions

    async def suggest_modules_gemini_only(self, business_profile: BusinessProfile) -> List[Dict[str, str]]:
        """
        Suggest exactly 5 core modules based ONLY on Gemini's knowledge, without training data
        Returns a simplified list of module suggestions
        """
        # Create a minimal module list (just IDs and names, no detailed descriptions)
        minimal_modules = "\n".join([f"- {m.id}: {m.name}" for m in self.modules])

        system_template = """You are an expert ERP consultant with deep knowledge of enterprise systems and business processes.

Your task is to suggest EXACTLY 5 CORE ERP modules that would be most valuable for the business based on their profile.

Available module IDs:
{minimal_modules}

## Your Task
1. Analyze the business description carefully using your own expertise
2. Think creatively about what this specific business actually needs
3. Suggest EXACTLY 5 modules that would provide the MOST value for their unique situation
4. Focus on what would truly move the needle for their business
5. DO NOT just pick the most common/obvious modules - think about their specific context
6. Use ONLY the business description provided - no additional company details

## Output Format
Respond with a JSON object with this exact structure:
{{
  "suggested_modules": [
    {{
      "module_id": "string (must be from the available module IDs above)",
      "reasoning": "brief explanation why this module is essential for this business"
    }}
  ]
}}

IMPORTANT: You must suggest exactly 5 modules, no more and no less.

Use your deep expertise to recommend modules that will genuinely help THIS specific business."""

        human_template = """Please suggest exactly 5 core ERP modules for this business based purely on your expertise:

**Business Description:**
{business_description}

Think carefully about what THIS specific business needs based on the description. Provide exactly 5 modules in JSON format."""

        # Create the prompt
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(system_template),
            HumanMessagePromptTemplate.from_template(human_template)
        ])

        # Format the prompt with minimal module context - only business description
        formatted_prompt = prompt.format_messages(
            minimal_modules=minimal_modules,
            business_description=business_profile.business_description
        )

        # Use higher temperature for more creative/varied responses
        creative_llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=self.api_key,
            temperature=1.0,  # Maximum temperature for maximum variety
            convert_system_message_to_human=True
        )

        # Invoke the LLM
        response = await creative_llm.ainvoke(formatted_prompt)

        # Parse the JSON response
        response_text = response.content

        # Extract JSON from response (handle potential markdown wrapping)
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        suggestion_data = json.loads(response_text)

        # Enhance with module details
        module_dict = {m.id: m for m in self.modules}
        enhanced_suggestions = []

        for suggestion in suggestion_data["suggested_modules"]:
            module_id = suggestion["module_id"]
            if module_id in module_dict:
                module = module_dict[module_id]
                enhanced_suggestions.append({
                    "module_id": module_id,
                    "name": module.name,
                    "description": module.description,
                    "reasoning": suggestion["reasoning"]
                })

        return enhanced_suggestions

    async def suggest_modules_with_temperature(
        self,
        business_profile: BusinessProfile,
        temperature: float
    ) -> List[Dict[str, str]]:
        """
        Suggest exactly 5 core modules with a custom temperature setting
        Temperature 0 = template-based, Temperature 1 = AI creative
        """
        # Create a minimal module list for higher temperatures
        minimal_modules = "\n".join([f"- {m.id}: {m.name}" for m in self.modules])

        # Adjust prompt based on temperature
        if temperature < 0.5:
            # Lower temperature: emphasize templates
            system_template = """You are an expert ERP consultant with deep knowledge of enterprise systems and business processes.

Your task is to suggest EXACTLY 5 CORE ERP modules that would be most valuable for the business based on their profile.

{modules_context}

{industry_templates_context}

## Your Task
1. Analyze the business profile carefully
2. Match the business to the most similar industry template(s) using keywords
3. Suggest EXACTLY 5 of the MOST IMPORTANT modules that form the core foundation for this business
4. Use the industry templates as your primary guide
5. Focus on proven, industry-standard recommendations

## Output Format
Respond with a JSON object with this exact structure:
{{
  "suggested_modules": [
    {{
      "module_id": "string",
      "reasoning": "brief explanation why this module is essential for this business"
    }}
  ]
}}

IMPORTANT: You must suggest exactly 5 modules, no more and no less."""

            formatted_prompt = ChatPromptTemplate.from_messages([
                SystemMessagePromptTemplate.from_template(system_template),
                HumanMessagePromptTemplate.from_template("""Please suggest exactly 5 core ERP modules for this business:

**Company:** {company_name}
**Industry:** {industry}
**Size:** {company_size}

**Business Description:**
{business_description}

Please provide exactly 5 core module suggestions in JSON format.""")
            ]).format_messages(
                modules_context=self._get_modules_context(),
                industry_templates_context=self._get_industry_templates_context(),
                company_name=business_profile.company_name,
                industry=business_profile.industry,
                company_size=business_profile.company_size,
                business_description=business_profile.business_description
            )
        else:
            # Higher temperature: emphasize creativity
            system_template = """You are an expert ERP consultant with deep knowledge of enterprise systems and business processes.

Your task is to suggest EXACTLY 5 CORE ERP modules that would be most valuable for the business based on their profile.

Available module IDs:
{minimal_modules}

## Your Task
1. Analyze the business profile carefully using your own expertise
2. Think creatively about what this specific business actually needs
3. Suggest EXACTLY 5 modules that would provide the MOST value for their unique situation
4. Focus on what would truly move the needle for their business
5. Consider their industry, size, and business model to make informed recommendations

## Output Format
Respond with a JSON object with this exact structure:
{{
  "suggested_modules": [
    {{
      "module_id": "string (must be from the available module IDs above)",
      "reasoning": "brief explanation why this module is essential for this business"
    }}
  ]
}}

IMPORTANT: You must suggest exactly 5 modules, no more and no less.

Use your deep expertise to recommend modules that will genuinely help THIS specific business."""

            formatted_prompt = ChatPromptTemplate.from_messages([
                SystemMessagePromptTemplate.from_template(system_template),
                HumanMessagePromptTemplate.from_template("""Please suggest exactly 5 core ERP modules for this business based purely on your expertise:

**Company:** {company_name}
**Industry:** {industry}
**Size:** {company_size}

**Business Description:**
{business_description}

Think carefully about what THIS specific business needs. Provide exactly 5 modules in JSON format.""")
            ]).format_messages(
                minimal_modules=minimal_modules,
                company_name=business_profile.company_name,
                industry=business_profile.industry,
                company_size=business_profile.company_size,
                business_description=business_profile.business_description
            )

        # Create LLM with the specified temperature
        temp_llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=self.api_key,
            temperature=temperature,
            convert_system_message_to_human=True
        )

        # Invoke the LLM
        response = await temp_llm.ainvoke(formatted_prompt)

        # Parse the JSON response
        response_text = response.content

        # Extract JSON from response
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        suggestion_data = json.loads(response_text)

        # Enhance with module details
        module_dict = {m.id: m for m in self.modules}
        enhanced_suggestions = []

        for suggestion in suggestion_data["suggested_modules"]:
            module_id = suggestion["module_id"]
            if module_id in module_dict:
                module = module_dict[module_id]
                enhanced_suggestions.append({
                    "module_id": module_id,
                    "name": module.name,
                    "description": module.description,
                    "reasoning": suggestion["reasoning"]
                })

        return enhanced_suggestions

    async def refine_module_suggestions(
        self,
        business_profile: BusinessProfile,
        current_modules: List[str],
        user_feedback: str
    ) -> List[Dict[str, str]]:
        """
        Refine module suggestions based on user feedback.
        Allows adding or removing modules - the count can change!
        """
        # Analyze feedback to determine intent
        feedback_lower = user_feedback.lower()

        # Detect if user wants to add or remove modules
        is_adding = any(keyword in feedback_lower for keyword in ['add', 'include', 'also need', 'plus'])
        is_removing = any(keyword in feedback_lower for keyword in ['remove', 'delete', 'drop', 'exclude', 'without', "don't need", "don't want"])

        system_template = """You are an expert ERP consultant helping refine module recommendations.

{modules_context}

## Your Task
The user has been shown these modules: {current_module_list}

The user provided this feedback: "{user_feedback}"

IMPORTANT RULES:
- If the user wants to ADD a module, include it along with the current modules (result can be MORE than 5)
- If the user wants to REMOVE a module, remove it (result can be FEWER than 5)
- If the user wants to REPLACE modules, swap them out but maintain a reasonable count
- DO NOT force the list to be exactly 5 modules - the count should match the user's intent
- ONLY include modules that exist in the available modules catalog

## Output Format
Respond with a JSON object with this exact structure:
{{
  "suggested_modules": [
    {{
      "module_id": "string (must be from available modules)",
      "reasoning": "ONE brief sentence explaining why this module is essential"
    }}
  ]
}}"""

        human_template = """Please refine the module suggestions based on user feedback:

**Company:** {company_name}
**Business:** {business_description}

**Current Modules ({current_count} modules):** {current_module_list}
**User Feedback:** {user_feedback}

Provide the refined list based on the user's specific request (add, remove, or replace modules)."""

        # Get current module details
        module_dict = {m.id: m for m in self.modules}
        current_module_names = [
            f"{mid} ({module_dict[mid].name})"
            for mid in current_modules if mid in module_dict
        ]
        current_module_list_str = ", ".join(current_module_names)

        # Create the prompt
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(system_template),
            HumanMessagePromptTemplate.from_template(human_template)
        ])

        # Format the prompt with data
        formatted_prompt = prompt.format_messages(
            modules_context=self._get_modules_context(),
            current_module_list=current_module_list_str,
            current_count=len(current_modules),
            user_feedback=user_feedback,
            company_name=business_profile.company_name,
            business_description=business_profile.business_description
        )

        # Invoke the LLM
        response = await self.llm.ainvoke(formatted_prompt)

        # Parse the JSON response
        response_text = response.content

        # Extract JSON from response
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        suggestion_data = json.loads(response_text)

        # Enhance with module details
        enhanced_suggestions = []
        for suggestion in suggestion_data["suggested_modules"]:
            module_id = suggestion["module_id"]
            if module_id in module_dict:
                module = module_dict[module_id]
                enhanced_suggestions.append({
                    "module_id": module_id,
                    "name": module.name,
                    "description": module.description,
                    "reasoning": suggestion["reasoning"]
                })

        return enhanced_suggestions

    async def analyze_website(
        self,
        url: str,
        company_name: str,
        industry: str,
        company_size: str
    ) -> str:
        """
        Scrape and analyze a website to generate a business description
        """
        try:
            # Fetch the website
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')

            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()

            # Get text content
            text = soup.get_text()

            # Clean up text - remove extra whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)

            # Limit text length (take first 3000 characters to avoid token limits)
            text = text[:3000]

            # Use AI to analyze the website content
            system_template = """You are an expert business analyst. Your task is to analyze website content and create a concise business description.

## Your Task
1. Read the website content carefully
2. Identify what the company does - their products, services, and value proposition
3. Understand their target market and key offerings
4. Create a 2-3 sentence business description that captures the essence of what they do

## Output Format
Respond with ONLY the business description text - no additional formatting or explanations.

Be concise but comprehensive. Focus on what they do, who they serve, and what makes them unique."""

            human_template = """Please analyze this website and create a business description:

**Company Name:** {company_name}
**Industry:** {industry}
**Company Size:** {company_size}
**Website URL:** {url}

**Website Content:**
{content}

Please provide a 2-3 sentence business description."""

            # Create the prompt
            prompt = ChatPromptTemplate.from_messages([
                SystemMessagePromptTemplate.from_template(system_template),
                HumanMessagePromptTemplate.from_template(human_template)
            ])

            # Format the prompt with data
            formatted_prompt = prompt.format_messages(
                company_name=company_name,
                industry=industry,
                company_size=company_size,
                url=url,
                content=text
            )

            # Invoke the LLM
            response = await self.llm.ainvoke(formatted_prompt)

            # Return the business description
            return response.content.strip()

        except requests.RequestException as e:
            raise ValueError(f"Failed to fetch website: {str(e)}")
        except Exception as e:
            raise ValueError(f"Failed to analyze website: {str(e)}")
