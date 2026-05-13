# Assembly Analyzer

A Python terminal application that analyzes x86-64 assembly code and provides structured metadata about functions using Claude AI. The application extracts function names, parameters, variables, return types, and enables interactive queries about the analyzed assembly.

## Requirements

- Python >= 3.11
- Anthropic API key (Claude Haiku 4.5)

## Installation

1. **Clone or navigate to the project directory**

2. **Create a virtual environment** (optional but recommended)
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

### API Key Setup

The application uses the Anthropic Claude API. Set your API key via environment variable.

**Option 1: Export (persistent for session)**
```bash
export ANTHROPIC_API_KEY=your_anthropic_api_key_here
python main.py <path/to/program.s>
```

**Option 2: Inline (single command)**
```bash
ANTHROPIC_API_KEY=your_anthropic_api_key_here python main.py <path/to/program.s>
```

**Environment Variable Name**: `ANTHROPIC_API_KEY` (configured in `config.py` as `ENV_KEY_NAME`)

To get your API key:
- Visit [Anthropic Console](https://console.anthropic.com/)
- Create or use an existing account
- Navigate to API Keys section
- Copy your key and set the environment variable using one of the options above

### Model Configuration

The default model is configured in `config.py`:
```python
MODEL = "anthropic:claude-haiku-4-5-20251001"
```

You can modify this to use different Claude models or other LLM providers supported by LangChain (e.g., OpenAI, HuggingFace, Ollama).

## Usage

### Running Analysis

```bash
python main.py <path/to/assembly_file.s>
```

**Example**:
```bash
python main.py program.s
```

### Output

The application performs the following steps:

1. **Parses the assembly file** and identifies functions
2. **Analyzes each function** using Claude AI to extract:
   - Suggested function name (CamelCase, max 42 characters)
   - Function description (technical explanation)
   - Return type
   - Parameters (with names and types)
   - Local variables (with names and types)
3. **Displays analysis results** to the terminal
4. **Caches analysis** in a `.json` file to avoid re-analyzing

### Interactive Chat

After analysis completes, you can query the analyzed functions:

```
> list
```
Lists all identified functions in the assembly file.

```
> details <function_name>
```
Shows detailed analysis for a specific function.

Example:
```
> details sub_2000
```

```
> <any question about the assembly>
```
Ask freeform questions about the analyzed code.

Examples:
- `What does sub_2000 do?`
- `Can you explain the function parameters?`
- `Which function uses the most variables?`
- `What are the return types of all functions?`
- `Translate sub_2000 into C code`

```
> exit
```
Exits the interactive chat.

## Project Structure

```
.
├── main.py              # Entry point
├── config.py            # Configuration (model, API key env var)
├── analyzer.py          # AssemblyAnalyzer class - core analysis logic
├── data.py              # Data models (AsmFunctionData, FunctionDetails, parsers)
├── requirements.txt     # Python dependencies
├── README.md            # This file
├── assembly/            # Assembly program files (.s files) go here
├── memory/              # Cached analysis results (auto-created)
├── tests/
│   ├── conftest.py      # pytest configuration
│   └── test_data.py     # Unit tests for data extraction
└── .gitignore           # Git ignore rules
```

### Assembly Directory
Place your x86-64 assembly files (`.s` or `.asm`) in the `assembly/` directory, or specify any path when running:
```bash
python main.py assembly/program.s
python main.py /path/to/your/assembly.s
```

### Memory Directory
The `memory/` directory is automatically created to store cached analysis results. This avoids re-analyzing the same files:
- Format: `memory/<filename>.json`
- Contains: Function names, descriptions, parameters, variables, return types
- Delete cache files to force re-analysis

## Architecture

### AssemblyAnalyzer
- Initializes the LLM model
- Loads and parses assembly code
- Coordinates function analysis
- Manages interactive chat session

### AsmFunctionData
- Holds metadata for individual functions
- Supports serialization/deserialization

### FunctionDetails
- Pydantic model for structured analysis output
- Validates function metadata

### AsmDataSerializer
- Persists analyzed function data to JSON
- Avoids re-analysis on subsequent runs

## Testing

Run the test suite:

```bash
pytest tests/
```

Tests cover:
- Assembly line parsing (function names, global symbols)
- Function metadata extraction and formatting
- Data serialization

## Example Workflow

```bash
# Set API key
export ANTHROPIC_API_KEY=sk-ant-...

# Analyze assembly file
python main.py program.s

# [Analysis output displays]

# Interactive queries
> list
sub_1000
sub_2000
sub_3000

> details sub_1000
  Assembly Name: sub_1000
  Function: ParseHeader
  Docstring: Parses ELF header from buffer
  ...

> What does sub_2000 do?
Assistant: sub_2000 validates checksums...

> exit
```

## Troubleshooting

**"API key not found" error**
- Ensure `ANTHROPIC_API_KEY` environment variable is set
- Verify the key is valid in [Anthropic Console](https://console.anthropic.com/)

**"No functions found" warning**
- Check assembly file format - should contain `.type <func_name>, @function` directives
- Ensure the file is valid x86-64 assembly

**"AttributeError" during chat**
- Restart the application - the model may need to be reinitialized

## Dependencies

See `requirements.txt` for full list. Key packages:
- `langchain` - LLM integration and orchestration
- `anthropic` - Anthropic API client
- `pydantic` - Data validation
- `pytest` - Testing framework

