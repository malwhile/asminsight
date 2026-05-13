"""
Configuration for chatting with external LLM about assembly files
"""

import os

MODEL = "anthropic:claude-haiku-4-5-20251001"
ENV_KEY_NAME = "ANTHROPIC_API_KEY"

# API key is read from environment variable
# Set via: export ANTHROPIC_API_KEY=your_key_here
API_KEY = os.getenv(ENV_KEY_NAME)
