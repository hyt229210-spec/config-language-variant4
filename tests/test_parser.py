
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

    def test_string(self):
        self.assertEqual(
            parse_source("[[Hello world]]"),
            "Hello world",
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

    def test_sort(self):
        self.assertEqual(
            parse_source(
                "const numbers = ({3, 1, 2}) $sort(numbers)$"
            ),
            [1, 2, 3],
        )

    def test_nested_array(self):
        self.assertEqual(
            parse_source("({1, ({2, 3}), 4})"),
            [1, [2, 3], 4],
        )

    def test_nested_dictionary(self):
        self.assertEqual(
            parse_source(
                "table(server => table(host => [[localhost]], "
                "port => 8080), flags => ({1, 0}))"
            ),
            {
                "server": {
                    "host": "localhost",
                    "port": 8080,
                },
                "flags": [1, 0],
            },
        )

    def test_duplicate_dictionary_key(self):
        with self.assertRaises(ConfigEvaluationError):
            parse_source(
                "table(port => 80, port => 443)"
            )

    def test_duplicate_constant(self):
        with self.assertRaises(ConfigEvaluationError):
            parse_source(
                "const port = 80 const port = 443 1"
            )

    def test_undefined_constant(self):
        with self.assertRaises(ConfigEvaluationError):
            parse_source("$unknown + 1$")

    def test_invalid_syntax(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_source("table(name [[Server]])")

    def test_addition_of_string(self):
        with self.assertRaises(ConfigEvaluationError):
            parse_source(
                "const text = [[Hello]] $text + 1$"
            )

    def test_sort_incompatible_values(self):
        with self.assertRaises(ConfigEvaluationError):
            parse_source(
                "const values = ({1, [[Hello]]}) "
                "$sort(values)$"
            )


if __name__ == "__main__":
    unittest.main()
