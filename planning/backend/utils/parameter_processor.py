"""
Parameter processing utilities for handling different input types
"""
import base64
import io
from typing import Optional, Dict, Any
import pandas as pd
from utils.website_scraper import scrape_website


async def process_parameter(param: Dict[str, Any]) -> str:
    """
    Process a parameter based on its input type

    Args:
        param: Parameter dictionary with inputType, data, fileName, etc.

    Returns:
        Processed parameter content as string
    """
    input_type = param.get('inputType', 'text')
    data = param.get('data', '')
    label = param.get('label', 'Parameter')

    if input_type == 'text':
        # Return comma-separated text as-is
        return f"{label}: {data}"

    elif input_type == 'url':
        # Scrape the website
        if data.startswith('http://') or data.startswith('https://'):
            scraped_content = await scrape_website(data)
            if scraped_content:
                return f"{label} (from {data}):\n{scraped_content}"
            else:
                return f"{label}: [Failed to scrape URL: {data}]"
        else:
            return f"{label}: {data}"

    elif input_type == 'file':
        # Parse Excel/CSV file
        file_name = param.get('fileName', 'file')
        try:
            # Decode base64 data
            file_bytes = base64.b64decode(data)

            # Determine file type and parse accordingly
            if file_name.endswith('.csv'):
                # Parse CSV
                df = pd.read_csv(io.BytesIO(file_bytes))
            elif file_name.endswith(('.xlsx', '.xls')):
                # Parse Excel
                df = pd.read_excel(io.BytesIO(file_bytes))
            else:
                return f"{label}: [Unsupported file type: {file_name}]"

            # Convert DataFrame to readable text format
            # Option 1: Get all values as comma-separated
            if df.shape[1] == 1:
                # Single column - return as comma-separated list
                values = df.iloc[:, 0].dropna().astype(str).tolist()
                return f"{label} (from {file_name}):\n{', '.join(values)}"
            else:
                # Multiple columns - return as structured text
                text_lines = [f"{label} (from {file_name}):"]

                # Add column headers
                text_lines.append(f"Columns: {', '.join(df.columns.astype(str))}")

                # Add rows (limit to first 50 rows to avoid token limits)
                for idx, row in df.head(50).iterrows():
                    row_text = ' | '.join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                    text_lines.append(f"- {row_text}")

                if len(df) > 50:
                    text_lines.append(f"... ({len(df) - 50} more rows)")

                return '\n'.join(text_lines)

        except Exception as e:
            return f"{label}: [Failed to parse file {file_name}: {str(e)}]"

    else:
        return f"{label}: {data}"


async def process_all_parameters(parameters: list) -> Dict[str, str]:
    """
    Process all parameters and return a dictionary of processed content

    Args:
        parameters: List of parameter dictionaries

    Returns:
        Dictionary mapping parameter IDs to processed content
    """
    processed = {}
    for param in parameters:
        param_id = param.get('id', f'param_{len(processed)}')
        content = await process_parameter(param)
        processed[param_id] = content

    return processed


async def extract_modules_from_excel(param: Dict[str, Any]) -> list:
    """
    Extract module definitions from an Excel file parameter

    Args:
        param: Parameter dictionary with Excel file data

    Returns:
        List of module dictionaries
    """
    if param.get('inputType') != 'file':
        return []

    file_name = param.get('fileName', '')
    data = param.get('data', '')

    if not (file_name.endswith(('.xlsx', '.xls')) or file_name.endswith('.csv')):
        return []

    try:
        # Decode base64 data
        file_bytes = base64.b64decode(data)

        # Parse file
        if file_name.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(file_bytes))
        else:
            df = pd.read_excel(io.BytesIO(file_bytes))

        # Look for module-related columns
        # Common column names: "Recommended Modules", "Modules", "Module IDs", etc.
        module_column = None
        for col in df.columns:
            col_lower = str(col).lower()
            if 'module' in col_lower or 'recommended' in col_lower:
                module_column = col
                break

        if not module_column:
            return []

        # Extract all unique modules from the column
        modules = []
        seen_ids = set()

        for value in df[module_column].dropna():
            # Split by comma if it's a comma-separated list
            module_ids = str(value).split(',')
            for module_id in module_ids:
                module_id = module_id.strip()
                if module_id and module_id not in seen_ids:
                    seen_ids.add(module_id)
                    # Create module object
                    modules.append({
                        'id': module_id,
                        'name': module_id.replace('_', ' ').title(),
                        'description': f'{module_id.replace("_", " ").title()} module',
                        'category': 'General',
                        'complexity': 'medium'
                    })

        return modules

    except Exception as e:
        print(f"Failed to extract modules from Excel: {str(e)}")
        return []
