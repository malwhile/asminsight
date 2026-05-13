"""
Objects to hold what analysis has already been completed
"""

import json
import logging
import os
import re
from typing import List
from pydantic import BaseModel, Field, field_validator

logger = logging.getLogger(__name__)


class NameTypePair(BaseModel):
    """Holds information about parameters"""

    name: str = Field(description="Variable or parameter name")
    vtype: str = Field(description="Variable type")


class FunctionDetails(BaseModel):
    """Holds analyzed function metadata extracted by AI."""

    name: str = Field(
        default="",
        max_length=42,
        description="Function name in CamelCase (max 42 characters)"
    )
    docstring: str = Field(
        default="",
        description="Short docstring description (one sentence)"
    )
    description: str = Field(
        default="",
        description="Detailed description of function purpose (exactly 2 sentences)"
    )
    return_type: str = Field(
        default="",
        description="The return type of the function"
    )
    parameters: List[NameTypePair] = Field(
        default_factory=list,
        description="Parameters with their types"
    )
    variables: List[NameTypePair] = Field(
        default_factory=list,
        description="Internal variables with their types"
    )

    @field_validator('name')
    @classmethod
    def validate_name_format(cls, v: str) -> str:
        """Validate function name is CamelCase and within 42 chars"""
        if not v:  # Allow empty default
            return v

        if len(v) > 42:
            raise ValueError(f"Function name exceeds 42 characters: {len(v)} chars")

        if not v[0].isupper():
            raise ValueError("Function name must start with uppercase letter (CamelCase)")

        if not all(c.isalnum() for c in v):
            raise ValueError("Function name must contain only alphanumeric characters")

        return v

    @field_validator('description')
    @classmethod
    def validate_description_sentences(cls, v: str) -> str:
        """Validate description is exactly 2 sentences"""
        if not v:  # Allow empty default
            return v

        # Count sentences (periods, exclamation marks, question marks)
        sentence_count = v.count('.') + v.count('!') + v.count('?')

        if sentence_count != 2:
            raise ValueError(
                f"Description must be exactly 2 sentences. Found {sentence_count}. "
                f"Each sentence must end with '.', '!', or '?'"
            )

        return v


class AsmFunctionData:
    """
    To hold and update values about individual functions of an analyzed assembly file
    """

    def __init__(self, assembly_name: str, function_details: FunctionDetails | None = None):
        if function_details is None:
            self.function_details = FunctionDetails()
        else:
            self.function_details = function_details
        self.assembly_name = assembly_name
        self.is_global = False

    def __str__(self) -> str:
        """
        String representation of the function
        """
        is_global = "Global" if self.is_global else "Private"
        output = []
        output.append(f"  Assembly Name: {self.assembly_name} is {is_global}")
        if self.function_details.name:
            output.append(f"Function: {self.function_details.name} is {is_global}")
        if self.function_details.docstring:
            output.append(f"  Docstring: {self.function_details.docstring}")
        if self.function_details.description:
            output.append(f"  Description: {self.function_details.description}")
        if self.function_details.return_type:
            output.append(f"  Return Type: {self.function_details.return_type}")
        if self.function_details.parameters:
            output.append("  Parameters:")
            for parameter in self.function_details.parameters:
                output.append(f"    {parameter.name}: {parameter.vtype}")
        if self.function_details.variables:
            output.append("  Variables: ")
            for variable in self.function_details.variables:
                output.append(f"    {variable.name}: {variable.vtype}")
        return "\n".join(output)


def extract_global_symbol(asm_line: str) -> str | None:
    """
    Pull out a global symbol from .globl line
    """
    global_pattern = r"\.globl\s+(\S+)"
    global_name = re.findall(global_pattern, asm_line)
    if len(global_name) > 0:
        return global_name[0]
    return None


def extract_function_name(asm_line: str) -> str | None:
    """
    Pull out the function name from .type line
    """
    function_pattern = r"\.type\s+(\S+)\s*,\s*@function"
    func_name = re.findall(function_pattern, asm_line)
    if len(func_name) > 0:
        return func_name[0]
    return None


def extract_initial_asm_function_details(asm_file_path) -> dict[str, AsmFunctionData]:
    """
    Parse the asm to build out the initial set of functions
    """
    global_symbols = set()
    asm_functions = {}

    with open(file=asm_file_path, mode="r", encoding="utf8") as asm_file:
        for asm_line in asm_file:
            if "@function" in asm_line:
                func_name = extract_function_name(asm_line)
                if func_name is not None:
                    asm_functions[func_name] = AsmFunctionData(func_name)
                else:
                    logger.warning(
                        "Failed to extract function name from line: %s", asm_line.strip()
                    )
            elif ".globl" in asm_line:
                global_symbol = extract_global_symbol(asm_line)
                if global_symbol is not None:
                    global_symbols.add(global_symbol)
                else:
                    logger.warning(
                        "Failed to extract global symbol from line: %s", asm_line.strip()
                    )

    for global_symbol in global_symbols:
        if global_symbol in asm_functions:
            asm_functions[global_symbol].is_global = True

    return asm_functions


class AsmDataSerializer:
    """To keep a memory of the analysis, so it doesn't need to be rerun"""

    def __init__(self, asm_file_path: str):
        self.memory_dir = "memory"
        self._ensure_memory_dir()
        self.asm_serialize_path = os.path.join(
            self.memory_dir,
            os.path.basename(asm_file_path) + ".json"
        )

    def _ensure_memory_dir(self) -> None:
        """Create memory directory if it doesn't exist"""
        if not os.path.exists(self.memory_dir):
            os.makedirs(self.memory_dir, exist_ok=True)

    def deserialize_all(self) -> dict[str, AsmFunctionData] | None:
        """Get data from previous analysis"""

        if not os.path.exists(self.asm_serialize_path):
            return None

        with open(self.asm_serialize_path, "r", encoding="utf8") as f:
            data = json.load(f)

        asm_functions = {}
        for func_name, func_data in data.items():
            func_obj = AsmFunctionData(func_data["assembly_name"])
            func_obj.is_global = func_data["is_global"]
            func_obj.function_details = FunctionDetails(**func_data["function_details"])
            asm_functions[func_name] = func_obj

        return asm_functions

    def serialize_all(self, asm_data: dict[str, AsmFunctionData]) -> None:
        """Serialize analyzed functions to JSON"""

        data = {}
        for func_name, func_data in asm_data.items():
            data[func_name] = {
                "assembly_name": func_data.assembly_name,
                "is_global": func_data.is_global,
                "function_details": func_data.function_details.model_dump(),
            }

        with open(self.asm_serialize_path, "w", encoding="utf8") as f:
            json.dump(data, f, indent=2)
