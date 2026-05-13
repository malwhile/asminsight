"""
For analyzing and chatting about assembly
"""

import asyncio
import logging
import os
import sys

from argparse import ArgumentParser
from config import ENV_KEY_NAME, API_KEY

from analyzer import AssemblyAnalyzer

logger = logging.getLogger(__name__)


def setup_logging():
    """Configure logging for the application - errors and warnings only"""
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s: %(message)s"
    )


def setup_env_api_key():
    """Ensure API key is available from environment variable"""
    if not os.environ.get(ENV_KEY_NAME):
        if API_KEY:
            os.environ[ENV_KEY_NAME] = API_KEY
        else:
            logger.error(
                "API key not found. Please set the %s environment variable.",
                ENV_KEY_NAME
            )
            sys.exit(1)


async def main():
    """Analyze and run the chat about the assembly code"""

    parser = ArgumentParser(
        description="Analyze assembly (.s) files and provide structured metadata."
    )
    parser.add_argument("filepath", type=str, help="Path to the .s assembly file to analyze")
    args = parser.parse_args()

    analyzer = AssemblyAnalyzer(args.filepath)
    await analyzer.analyze_all_functions()
    analyzer.interactive_chat()


if __name__ == "__main__":
    try:
        setup_logging()
        setup_env_api_key()
        asyncio.run(main())
    except FileNotFoundError as e:
        logger.error("File not found: %s", e)
        sys.exit(1)
    except Exception as err:  # pylint: disable=broad-except
        logger.error("Error: %s", err)
        sys.exit(1)
