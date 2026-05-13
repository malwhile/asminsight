"""Assembly code analyzer with interactive chat capabilities"""

import asyncio
import logging
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.chat_models import init_chat_model
from langchain.messages import SystemMessage, HumanMessage

import config
from data import (
    AsmFunctionData,
    extract_initial_asm_function_details,
    FunctionDetails,
    AsmDataSerializer,
)

logger = logging.getLogger(__name__)


class AssemblyAnalyzer:
    """Handles assembly analysis and interactive chat"""

    SYSTEM_PROMPT = """
    # Who you are

    You are a senior level reverse engineer specializing in analyzing
    and summarizing functions and methods within assembly code.

    # What to do

    Analyze the given assembly function and provide structured metadata.
    Return ONLY the requested fields with NO additional explanation.

    # Requirements for each field

    1. **name** (REQUIRED):
       - Single word in CamelCase format
       - MUST start with uppercase letter
       - Maximum 42 characters
       - Example: "ProcessBuffer" or "ValidateChecksum"

    2. **docstring** (REQUIRED):
       - One sentence only
       - Short technical description
       - Example: "Validates input buffer bounds."

    3. **description** (REQUIRED):
       - Exactly TWO sentences
       - Detailed technical explanation of function purpose
       - Each sentence MUST end with a period, exclamation mark, or question mark
       - Example: "This function processes the input buffer to extract metadata.
         It then validates the integrity of the extracted data."

    4. **return_type** (REQUIRED):
       - Single data type name (int, void, ptr, long, etc.)
       - Leave empty string if return type cannot be determined

    5. **parameters** (REQUIRED):
       - Array of objects with "name" and "vtype" fields
       - name: descriptive parameter name
       - vtype: data type of parameter
       - Empty array if no parameters

    6. **variables** (REQUIRED):
       - Array of objects with "name" and "vtype" fields
       - name: descriptive variable name
       - vtype: data type of variable
       - Empty array if no local variables

    # Output format

    Output ONLY valid JSON matching the schema above.
    Do NOT include any text before or after the JSON.
    Do NOT explain your analysis.
    Do NOT include markdown formatting.
"""

    CHAT_SYSTEM_PROMPT = """
    # Who you are

    You are a senior level reverse engineer specializing in assembly code analysis.
    You have already analyzed the assembly functions provided and have extracted metadata.

    # What to do

    Answer questions about the provided assembly code. Be concise and technical.
    Refer to functions by their assembly names (e.g., sub_2000) or any identified function names.
"""

    def __init__(self, asm_file_path: str):
        self.asm_file_path = asm_file_path

        # Check if serialized analysis exists
        self.assembly = self._load_assembly()
        self.model = self._init_model()
        self.agent = self._create_agent()

        self.asm_serializer = AsmDataSerializer(asm_file_path=asm_file_path)
        self.asm_functions = self.asm_serializer.deserialize_all()
        self.is_deserialized = True

        if self.asm_functions is None:
            self.asm_functions = extract_initial_asm_function_details(asm_file_path)
            self.is_deserialized = False

    def _load_assembly(self) -> str:
        """Load assembly code from file"""
        with open(self.asm_file_path, "r", encoding="utf8") as f:
            return f.read()

    def _init_model(self):
        """Initialize the LLM"""
        return init_chat_model(
            model=config.MODEL,
            temperature=0.2,
            api_key=config.API_KEY,
            max_retries=3,
        )

    def _create_agent(self):
        """Create the analysis agent"""
        return create_agent(
            model=self.model,
            response_format=ToolStrategy(schema=FunctionDetails),
            system_prompt=SystemMessage(
                content=[
                    {"type": "text", "text": self.SYSTEM_PROMPT},
                    {
                        "type": "text",
                        "text": self.assembly,
                        "cache_control": {"type": "ephemeral"},
                    },
                ],
            ),
        )

    async def analyze_all_functions(self):
        """Batch analyze all functions concurrently"""
        if self.is_deserialized:
            self._print_results()
            return

        tasks = [self.analyze_function(func) for func in self.asm_functions]
        await asyncio.gather(*tasks)

        self.asm_serializer.serialize_all(self.asm_functions)
        self._print_results()

    async def analyze_function(self, func_name: str) -> AsmFunctionData | None:
        """Analyze a single function"""
        if func_name not in self.asm_functions:
            logger.error("Function %s not found", func_name)
            return None

        if self.is_deserialized:
            return None

        message = {
            "messages": [HumanMessage(f"Run analysis on {func_name} from the assembly code")]
        }

        result = await self.agent.ainvoke(message, {"configurable": {"thread_id": func_name}})

        if "structured_response" not in result:
            logger.error(
                "No structured_response in result for %s. Full response: %s", func_name, result
            )
            return None

        self.asm_functions[func_name].function_details = result["structured_response"]
        return self.asm_functions[func_name]

    def interactive_chat(self):
        """Start interactive chat session"""
        print("\nChat Commands: 'exit', 'list', 'details <func_name>'")

        # Initialize message history with system prompt and cached assembly once
        messages = [
            SystemMessage(
                content=[
                    {"type": "text", "text": self.CHAT_SYSTEM_PROMPT},
                    {
                        "type": "text",
                        "text": self.assembly,
                        "cache_control": {"type": "ephemeral"},
                    },
                ]
            ),
        ]

        while True:
            try:
                user_input = input("\n> ").strip()

                if user_input.lower() == "exit":
                    break
                if user_input.lower() == "list":
                    for func_name in self.asm_functions:
                        print(func_name)
                    continue
                if user_input.lower().startswith("details "):
                    func_name = user_input[8:].strip()
                    if func_name in self.asm_functions:
                        print(f"\n{self.asm_functions[func_name]}")
                    else:
                        print(f"\nFunction '{func_name}' not found")
                    continue

                # Append user message to history and invoke model with full context
                messages.append(HumanMessage(content=user_input))
                response = self.model.invoke(messages)

                # Display the response
                if hasattr(response, "content"):
                    if isinstance(response.content, str):
                        print(f"\nAssistant: {response.content}")
                    elif isinstance(response.content, list):
                        for block in response.content:
                            if isinstance(block, dict) and block.get("type") == "text":
                                print(f"\nAssistant: {block.get('text', '')}")
                                break
                else:
                    print(f"\nAssistant: {response}")

            except KeyboardInterrupt:
                break

    def _print_results(self):
        """Print analysis results to stdout"""
        print("\n" + "=" * 50)
        print("ANALYSIS RESULTS")
        print("=" * 50 + "\n")
        for func_data in self.asm_functions.values():
            print(func_data)
            print("-" * 50)
        print()
