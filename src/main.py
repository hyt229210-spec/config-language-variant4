
"""Command-line entry point for the configuration translator."""

import argparse
import sys
from pathlib import Path

from src.parser import (
    ConfigEvaluationError,
    ConfigSyntaxError,
    parse_source,
)
from src.xml_writer import (
    XMLSerializationError,
    to_xml,
)


def create_argument_parser():
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Translate educational configuration language to XML."
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="Path to the input configuration file",
    )
    return parser


def main():
    """Read, parse, evaluate, and print the configuration."""
    parser = create_argument_parser()
    args = parser.parse_args()

    try:
        source = args.input.read_text(encoding="utf-8")
        value = parse_source(source)
        xml_result = to_xml(value)
    except (
        OSError,
        ConfigSyntaxError,
        ConfigEvaluationError,
        XMLSerializationError,
    ) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(xml_result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
