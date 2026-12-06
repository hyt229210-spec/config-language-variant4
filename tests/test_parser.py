
"""Tests for the educational configuration language parser."""

import unittest

from src.parser import (
    ConfigEvaluationError,
    ConfigSyntaxError,
    parse_source,
)


class ParserTests(unittest.TestCase):
    """Check parsing and evaluation of language constructions."""

    def test_positive_number(self):
        self.assertEqual(parse_source("123"), 123)

    def test_negative_number(self):
        self.assertEqual(parse_source("-25"), -25)

    def test_zero_number(self):
        self.assertEqual(parse_source("0"), 0)

    def test_explicit_positive_number(self):
        self.assertEqual(parse_source("+42"), 42)

    def test_string(self):
        self.assertEqual(
            parse_source("[[Hello world]]"),
            "Hello world",
        )

    def test_string_constant_reference(self):
        source = "const greeting = [[Hello]] $greeting$"
        self.assertEqual(
            parse_source(source),
            "Hello",
        )

    def test_array(self):
        self.assertEqual(
            parse_source("({3, 1, 2})"),
            [3, 1, 2],
        )

    def test_dictionary(self):
        self.assertEqual(
            parse_source(
                "table(name => [[Server]], port => 8080)"
            ),
            {"name": "Server", "port": 8080},
        )

    def test_constant(self):
        self.assertEqual(
            parse_source("const port = 8080 $port$"),
            8080,
        )

    def test_addition(self):
        self.assertEqual(
            parse_source("const port = 8080 $port + 1$"),
            8081,
        )

    def test_multiple_additions(self):
        source = "const base = 10 $base + 2 + 3$"
        self.assertEqual(parse_source(source), 15)

    def test_multiple_constants(self):
        source = (
            "const first = 10 "
            "const second = 20 "
            "$first + second$"
        )
        self.assertEqual(parse_source(source), 30)

    def test_sort(self):
        source = (
            "const numbers = ({3, 1, 2}) "
            "$sort(numbers)$"
        )
        self.assertEqual(
            parse_source(source),
            [1, 2, 3],
        )

    def test_sort_array_literal(self):
        self.assertEqual(
            parse_source("$sort(({3, 1, 2}))$"),
            [1, 2, 3],
        )

    def test_sort_string_array(self):
        source = (
            "const groups = ({[[ПИ-25]], [[БИВТ-25]]}) "
            "$sort(groups)$"
        )
        self.assertEqual(
            parse_source(source),
            ["БИВТ-25", "ПИ-25"],
        )

    def test_nested_array(self):
        self.assertEqual(
            parse_source("({1, ({2, 3}), 4})"),
            [1, [2, 3], 4],
        )

    def test_nested_dictionary(self):
        source = (
            "table(server => table(host => [[localhost]], "
            "port => 8080), flags => ({1, 0}))"
        )
        self.assertEqual(
            parse_source(source),
            {
                "server": {
                    "host": "localhost",
                    "port": 8080,
                },
                "flags": [1, 0],
            },
        )

    def test_array_with_dictionary(self):
        source = (
            "({1, table(name => [[web]], "
            "ports => ({80, 443}))})"
        )
        self.assertEqual(
            parse_source(source),
            [
                1,
                {
                    "name": "web",
                    "ports": [80, 443],
                },
            ],
        )

    def test_dictionary_with_array_of_dictionaries(self):
        source = (
            "table(services => ({"
            "table(name => [[web]]), "
            "table(name => [[ssh]])"
            "}))"
        )
        self.assertEqual(
            parse_source(source),
            {
                "services": [
                    {"name": "web"},
                    {"name": "ssh"},
                ]
            },
        )

    def test_constant_references_in_nested_values(self):
        source = (
            "const port = 8080 "
            "table(server => table(port => $port$), "
            "ports => ({$port$, $port + 1$}))"
        )
        self.assertEqual(
            parse_source(source),
            {
                "server": {"port": 8080},
                "ports": [8080, 8081],
            },
        )

    def test_duplicate_dictionary_key(self):
        with self.assertRaises(ConfigEvaluationError):
            parse_source(
                "table(port => 80, port => 443)"
            )

    def test_duplicate_constant(self):
        source = "const port = 80 const port = 443 1"
        with self.assertRaises(ConfigEvaluationError):
            parse_source(source)

    def test_undefined_constant(self):
        with self.assertRaises(ConfigEvaluationError):
            parse_source("$unknown + 1$")

    def test_sort_non_array(self):
        with self.assertRaises(ConfigEvaluationError):
            parse_source("const value = 5 $sort(value)$")

    def test_invalid_syntax(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_source("table(name [[Server]])")

    def test_addition_of_string(self):
        source = "const text = [[Hello]] $text + 1$"
        with self.assertRaises(ConfigEvaluationError):
            parse_source(source)

    def test_sort_incompatible_values(self):
        source = (
            "const values = ({1, [[Hello]]}) "
            "$sort(values)$"
        )
        with self.assertRaises(ConfigEvaluationError):
            parse_source(source)

    def test_empty_array_is_invalid(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_source("({})")

    def test_empty_dictionary_is_invalid(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_source("table()")

    def test_name_with_digits_is_invalid(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_source("table(server1 => 80)")

    def test_array_trailing_comma_is_invalid(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_source("({1,})")

    def test_dictionary_trailing_comma_is_invalid(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_source("table(port => 80,)")

    def test_missing_expression_delimiter(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_source("$1 + 2")


if __name__ == "__main__":
    unittest.main()
