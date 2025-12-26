import json
from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class Submodules(BaseModel):
    # Using Dict for flexibility as per requirement: "Submodules": { "Name": "Desc" }
    # But Pydantic handles structured objects better. 
    # Requirement says: "Submodules": { "submodule_1": "desc", ... }
    # So we define it as a Dict[str, str] or similar.
    pass 

class ModuleData(BaseModel):
    module: str = Field(..., description="Name of the module")
    Description: str = Field(..., description="Detailed description of the module")
    confidence_score: float = Field(..., ge=0, le=1, description="Confidence score between 0 and 1")
    Submodules: Dict[str, str] = Field(..., description="Dictionary of submodule names and their descriptions")

class ExtractionResult(BaseModel):
    modules: List[ModuleData]

def format_as_json(data: List[Dict]) -> str:
    """
    Formats list of dicts to pretty JSON string.
    """
    try:
        return json.dumps(data, indent=2)
    except Exception:
        return ""

def validate_structure(data: List[Dict]) -> bool:
    """
    Validates the structure of the output against the Pydantic model.
    """
    try:
        ExtractionResult(modules=data)
        return True
    except Exception as e:
        print(f"Validation Error: {e}")
        return False
