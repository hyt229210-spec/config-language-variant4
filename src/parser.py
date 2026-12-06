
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
    if isinstance(node, Tree) and node.data == "expr":
        values = [
            evaluate_value(child, constants)
            for child in node.children
        ]

        if not all(type(value) is int for value in values):
            raise ConfigEvaluationError(
                "The '+' operation supports integer values only."
            )

        return sum(values)

    return evaluate_value(node, constants)



def evaluate_value(node, constants):
    """Convert a syntax tree node into a Python value."""
    if isinstance(node, Token):
        if node.type == "NUMBER":
            return int(str(node))

        if node.type == "NAME":
            return resolve_name(str(node), constants)

        if node.type == "STRING":
            return str(node)[2:-2]

        raise ConfigEvaluationError(
            f"Unsupported token: {node.type}."
        )

    if not isinstance(node, Tree):
        raise ConfigEvaluationError(
            "Unsupported syntax tree element."
        )

    node_type = str(node.data)

    if node_type == "number":
        return int(str(node.children[0]))

    if node_type == "string":
        return str(node.children[0])[2:-2]

    if node_type == "reference":
        return resolve_name(
            str(node.children[0]),
            constants,
        )

    if node_type == "array":
        return [
            evaluate_value(child, constants)
            for child in node.children
        ]

    if node_type == "pair":
        key = str(node.children[0])
        value = evaluate_value(
            node.children[1],
            constants,
        )
        return key, value

    if node_type == "dictionary":
        result = {}

        for child in node.children:
            if not isinstance(child, Tree):
                continue

            if child.data != "pair":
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

    if node_type == "const_expr":
        return evaluate_expression(
            node.children[0],
            constants,
        )

    if node_type == "expr":
        return evaluate_expression(
            node,
            constants,
        )

    if node_type == "sort_call":
        argument = node.children[-1]
        values = evaluate_value(
            argument,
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

    raise ConfigEvaluationError(
        f"Unsupported construction: {node_type}."
    )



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

    constants = {}
    result = None

    for child in syntax_tree.children:
        if isinstance(child, Tree) and child.data == "const_decl":
            name = str(child.children[1])

            if name in constants:
                raise ConfigEvaluationError(
                    f"Constant '{name}' is already declared."
                )

            constants[name] = evaluate_value(
                child.children[2],
                constants,
            )
        else:
            result = evaluate_value(child, constants)

    return result
