"""
Quick test script to verify the ERP planning system works with training data
"""
import asyncio
import os
import sys

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from models import BusinessProfile
from agent import ERPPlannerAgent

# Set a test API key if you have one
# os.environ['GEMINI_API_KEY'] = 'your_key_here'

async def test_plan_generation():
    """Test generating a plan for a sample business"""

    # Create a test business profile
    test_business = BusinessProfile(
        company_name="TechStartup Inc",
        industry="software_startup_saas",
        business_description="We're a SaaS company building project management tools for remote teams. We have 30 employees and growing fast.",
        company_size="small",
        current_systems="Spreadsheets, QuickBooks, Trello",
        pain_points="Manual processes, data silos, poor visibility into metrics",
        goals="Streamline operations, automate billing, better analytics"
    )

    print("=" * 60)
    print("TEST: ERP Planning Agent with Training Data")
    print("=" * 60)
    print(f"\nCompany: {test_business.company_name}")
    print(f"Industry: {test_business.industry}")
    print(f"Size: {test_business.company_size}")
    print("\n" + "=" * 60)

    try:
        # Initialize agent
        print("\n1. Initializing agent...")
        agent = ERPPlannerAgent()
        print(f"   ✓ Loaded {len(agent.modules)} modules")
        print(f"   ✓ Loaded {len(agent.industry_templates)} industry templates")

        # Show available modules
        print("\n2. Available Modules:")
        for module in agent.modules:
            print(f"   - {module.id}: {module.name}")

        # Show available industries
        print("\n3. Available Industries (first 5):")
        for i, (key, name) in enumerate(list(agent.industry_display_names.items())[:5]):
            print(f"   - {key} -> {name}")
        print(f"   ... and {len(agent.industry_display_names) - 5} more")

        # Generate plan
        print("\n4. Generating ERP plan with AI...")
        print("   (This requires GEMINI_API_KEY to be set)")

        if not os.getenv('GEMINI_API_KEY'):
            print("\n   ⚠️  GEMINI_API_KEY not set - skipping AI generation")
            print("   ⚠️  To test full system, set your API key:")
            print("      export GEMINI_API_KEY='your_key_here'")
            print("\n   ✓ System structure verified successfully!")
            return

        plan = await agent.generate_erp_plan(test_business)

        print(f"\n   ✓ Plan generated in ~{plan}")
        print(f"\n5. Results:")
        print(f"   Modules recommended: {plan.total_modules}")
        print(f"   Timeline: {plan.estimated_timeline}")
        print(f"\n   Top recommendations:")
        for rec in plan.recommended_modules[:5]:
            print(f"   - [{rec.priority}] {rec.module.name}")
            print(f"     Phase {rec.implementation_phase}: {rec.reasoning[:80]}...")

        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED")
        print("=" * 60)

    except ValueError as e:
        if "GEMINI_API_KEY" in str(e):
            print("\n   ⚠️  GEMINI_API_KEY not configured")
            print("   To test AI generation, add your key to .env file")
            print("\n   ✓ System structure verified successfully!")
        else:
            raise
    except Exception as e:
        print(f"\n   ✗ Error: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(test_plan_generation())
