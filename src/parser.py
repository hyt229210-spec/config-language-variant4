
"""Parser and evaluator for the educational configuration language."""

from pathlib import Path

from lark import Lark, Token, Tree
from lark.exceptions import UnexpectedInput


class ConfigSyntaxError(Exception):
    """Raised when the source has invalid syntax."""


class ConfigEvaluationError(Exception):
    """Raised when a constant expression cannot be evaluated."""


GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")

PARSER = Lark.open(
    str(GRAMMAR_PATH),
    parser="lalr",
)


def resolve_name(name, constants):
    """Return a previously declared constant."""
    if name not in constants:
        raise ConfigEvaluationError(
            f"Undefined constant: '{name}'."
        )

    return constants[name]


def evaluate_expression(node, constants):
    """Evaluate an arithmetic expression."""
    if not isinstance(node, Tree) or node.data != "expr":
        return evaluate_value(node, constants)

    values = [
        evaluate_value(child, constants)
        for child in node.children
    ]

    if not all(type(value) is int for value in values):
        raise ConfigEvaluationError(
            "The '+' operation supports integer values only."
        )

    return sum(values)


def _evaluate_token(node, constants):
    """Evaluate a terminal token."""
    if node.type == "NUMBER":
        return int(str(node))

    if node.type == "NAME":
        return resolve_name(str(node), constants)

    if node.type == "STRING":
        return str(node)[2:-2]

    raise ConfigEvaluationError(
        f"Unsupported token: {node.type}."
    )


def evaluate_value(node, constants):
    """Convert a syntax tree node into a Python value."""
    if isinstance(node, Token):
        return _evaluate_token(node, constants)

    if not isinstance(node, Tree):
        raise ConfigEvaluationError(
            "Unsupported syntax tree element."
        )

    handler = VALUE_HANDLERS.get(str(node.data))

    if handler is None:
        raise ConfigEvaluationError(
            f"Unsupported construction: {node.data}."
        )

    return handler(node, constants)


def _evaluate_number(node, constants):
    """Evaluate a number node."""
    return int(str(node.children[0]))


def _evaluate_string(node, constants):
    """Evaluate a string node."""
    return str(node.children[0])[2:-2]


def _evaluate_reference(node, constants):
    """Evaluate a constant reference."""
    return resolve_name(
        str(node.children[0]),
        constants,
    )


def _evaluate_array(node, constants):
    """Evaluate all elements of an array."""
    return [
        evaluate_value(child, constants)
        for child in node.children
    ]


def _evaluate_pair(node, constants):
    """Evaluate a dictionary key-value pair."""
    key = str(node.children[0])
    value = evaluate_value(
        node.children[1],
        constants,
    )
    return key, value


def _evaluate_dictionary(node, constants):
    """Evaluate a dictionary and check its keys."""
    result = {}

    for child in node.children:
        if not isinstance(child, Tree) or child.data != "pair":
            continue

        key, value = evaluate_value(
            child,
            constants,
        )

        if key in result:
            raise ConfigEvaluationError(
                f"Duplicate dictionary key: '{key}'."
            )

        result[key] = value

    return result


def _evaluate_constant_expression(node, constants):
    """Evaluate a translation-time expression."""
    return evaluate_expression(
        node.children[0],
        constants,
    )


def _evaluate_expression_node(node, constants):
    """Evaluate an expression tree node."""
    return evaluate_expression(node, constants)


def _evaluate_sort_call(node, constants):
    """Sort an array in ascending order."""
    values = evaluate_value(
        node.children[-1],
        constants,
    )

    if not isinstance(values, list):
        raise ConfigEvaluationError(
            "The sort() function requires an array."
        )

    try:
        return sorted(values)
    except TypeError as error:
        raise ConfigEvaluationError(
            "The array contains incompatible values for sorting."
        ) from error


VALUE_HANDLERS = {
    "number": _evaluate_number,
    "string": _evaluate_string,
    "reference": _evaluate_reference,
    "array": _evaluate_array,
    "pair": _evaluate_pair,
    "dictionary": _evaluate_dictionary,
    "const_expr": _evaluate_constant_expression,
    "expr": _evaluate_expression_node,
    "sort_call": _evaluate_sort_call,
}


def _evaluate_declaration(node, constants):
    """Evaluate and register a constant declaration."""
    name = str(node.children[1])

    if name in constants:
        raise ConfigEvaluationError(
            f"Constant '{name}' is already declared."
        )

    constants[name] = evaluate_value(
        node.children[2],
        constants,
    )


def _evaluate_program(syntax_tree):
    """Evaluate declarations and the final configuration value."""
    constants = {}
    result = None

    for child in syntax_tree.children:
        if isinstance(child, Tree) and child.data == "const_decl":
            _evaluate_declaration(child, constants)
        else:
            result = evaluate_value(child, constants)

    return result


def parse_source(source):
    """Parse source text and evaluate its declarations."""
    try:
        syntax_tree = PARSER.parse(source)
    except UnexpectedInput as error:
        context = error.get_context(source, span=40)
        raise ConfigSyntaxError(
            f"Syntax error at line {error.line}, "
            f"column {error.column}:\n{context}"
        ) from error

    return _evaluate_program(syntax_tree)
