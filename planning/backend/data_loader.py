"""
Data loader for reading training data from Excel file
"""
import pandas as pd
import os
from typing import List, Dict, Set
from models import ERPModule, IndustryTemplate


class TrainingDataLoader:
    """Loads and processes training data from Excel file"""

    def __init__(self, xlsx_path: str = None):
        """Initialize with path to Excel file"""
        if xlsx_path is None:
            xlsx_path = os.path.join(
                os.path.dirname(__file__),
                "..",
                "Agilon - Industries and Modules training set.xlsx"
            )
        self.xlsx_path = xlsx_path
        self.df = None
        self._load_data()

    def _load_data(self):
        """Load the Excel file"""
        self.df = pd.read_excel(self.xlsx_path)

    def _generate_module_definition(self, module_id: str) -> Dict:
        """Auto-generate module definition from module ID"""

        # Module definitions based on common ERP patterns
        module_definitions = {
            "accounting_core": {
                "name": "Core Accounting",
                "description": "General ledger, chart of accounts, journal entries, and financial reporting",
                "category": "Finance",
                "complexity": "medium"
            },
            "inventory": {
                "name": "Inventory Management",
                "description": "Stock tracking, locations, movements, reorder points, and inventory valuation",
                "category": "Supply Chain",
                "complexity": "medium"
            },
            "pos": {
                "name": "Point of Sale (POS)",
                "description": "Sales transactions, cashier operations, receipts, and payment processing",
                "category": "Sales",
                "complexity": "low"
            },
            "crm": {
                "name": "Customer Relationship Management",
                "description": "Customer data, contacts, opportunities, sales pipeline, and interaction tracking",
                "category": "Sales",
                "complexity": "medium"
            },
            "analytics": {
                "name": "Business Analytics & Reporting",
                "description": "Dashboards, KPIs, custom reports, data visualization, and business intelligence",
                "category": "Analytics",
                "complexity": "medium"
            },
            "ecommerce": {
                "name": "E-commerce Integration",
                "description": "Online store connectivity, order sync, multi-channel sales, and web integration",
                "category": "E-commerce",
                "complexity": "medium"
            },
            "hr_payroll": {
                "name": "HR & Payroll",
                "description": "Employee records, payroll processing, time tracking, benefits, and compliance",
                "category": "Human Resources",
                "complexity": "high"
            },
            "production": {
                "name": "Production Planning & Control",
                "description": "Manufacturing orders, BOM, work orders, scheduling, and shop floor management",
                "category": "Manufacturing",
                "complexity": "high"
            },
            "procurement": {
                "name": "Procurement & Purchasing",
                "description": "Purchase orders, supplier management, RFQs, receiving, and vendor contracts",
                "category": "Supply Chain",
                "complexity": "medium"
            },
            "rnd": {
                "name": "Research & Development",
                "description": "R&D projects, innovation tracking, product development, and prototyping management",
                "category": "Operations",
                "complexity": "high"
            },
            "project_mgmt": {
                "name": "Project Management",
                "description": "Project planning, tasks, milestones, resource allocation, and time tracking",
                "category": "Project Management",
                "complexity": "medium"
            },
            "it": {
                "name": "IT Management",
                "description": "Asset management, helpdesk, ticketing, infrastructure tracking, and IT operations",
                "category": "IT",
                "complexity": "medium"
            }
        }

        # Return predefined or generate generic one
        if module_id in module_definitions:
            definition = module_definitions[module_id]
        else:
            # Generate from ID
            name = module_id.replace("_", " ").title()
            definition = {
                "name": name,
                "description": f"{name} module for business operations",
                "category": "Operations",
                "complexity": "medium"
            }

        definition["id"] = module_id
        definition["dependencies"] = []
        definition["typical_industries"] = []

        return definition

    def get_all_module_ids(self) -> Set[str]:
        """Extract all unique module IDs from the training data"""
        all_modules = set()
        for modules_str in self.df['Recommended Modules (IDs)']:
            if pd.notna(modules_str):
                modules = [m.strip() for m in str(modules_str).split(',')]
                all_modules.update(modules)
        return all_modules

    def get_modules(self) -> List[ERPModule]:
        """Get all ERP modules with auto-generated definitions"""
        module_ids = self.get_all_module_ids()
        modules = []

        for module_id in sorted(module_ids):
            definition = self._generate_module_definition(module_id)

            # Find which industries use this module
            typical_industries = []
            for _, row in self.df.iterrows():
                modules_str = str(row['Recommended Modules (IDs)'])
                if module_id in [m.strip() for m in modules_str.split(',')]:
                    industry = self._normalize_industry_name(row['Industry'])
                    typical_industries.append(industry)

            definition["typical_industries"] = typical_industries
            modules.append(ERPModule(**definition))

        return modules

    def _normalize_industry_name(self, industry: str) -> str:
        """Normalize industry name to a clean identifier"""
        # Convert to lowercase, replace spaces/special chars with underscores
        normalized = industry.lower()
        normalized = normalized.replace(' / ', '_')
        normalized = normalized.replace('/', '_')
        normalized = normalized.replace(' (', '_')
        normalized = normalized.replace('(', '_')
        normalized = normalized.replace(')', '')
        normalized = normalized.replace(' ', '_')
        normalized = normalized.replace('&', 'and')
        return normalized

    def get_industry_templates(self) -> List[IndustryTemplate]:
        """Get industry templates from training data"""
        templates = []

        for _, row in self.df.iterrows():
            industry_raw = row['Industry']
            industry_normalized = self._normalize_industry_name(industry_raw)
            modules_str = str(row['Recommended Modules (IDs)'])
            keywords = str(row['Keywords']) if pd.notna(row['Keywords']) else ""

            # Parse modules
            module_list = [m.strip() for m in modules_str.split(',') if m.strip()]

            # Create description from keywords
            description = f"{industry_raw} - Key characteristics: {keywords}"

            # Split modules into required (first 60%) and recommended (rest)
            split_point = max(1, int(len(module_list) * 0.6))
            required = module_list[:split_point]
            recommended = module_list[split_point:]

            template = IndustryTemplate(
                industry=industry_normalized,
                description=description,
                required_modules=required,
                recommended_modules=recommended,
                optional_modules=[]  # Can be expanded later
            )
            templates.append(template)

        return templates

    def get_industry_keywords(self) -> Dict[str, List[str]]:
        """Get keywords mapping for industries"""
        keywords_map = {}

        for _, row in self.df.iterrows():
            industry = self._normalize_industry_name(row['Industry'])
            keywords_str = str(row['Keywords']) if pd.notna(row['Keywords']) else ""
            keywords = [k.strip() for k in keywords_str.split(',') if k.strip()]
            keywords_map[industry] = keywords

        return keywords_map

    def get_all_industries(self) -> List[str]:
        """Get list of all industry names (normalized)"""
        return [self._normalize_industry_name(ind) for ind in self.df['Industry']]

    def get_industry_display_names(self) -> Dict[str, str]:
        """Get mapping of normalized names to display names"""
        return {
            self._normalize_industry_name(row['Industry']): row['Industry']
            for _, row in self.df.iterrows()
        }
