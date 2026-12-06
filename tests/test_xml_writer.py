
"""Tests for XML serialization."""

import unittest
import xml.etree.ElementTree as ET

from src.xml_writer import (
    XMLSerializationError,
    to_xml,
)


class XMLWriterTests(unittest.TestCase):
    """Check conversion of Python values into XML."""

    def test_number(self):
        root = ET.fromstring(to_xml(42))
        self.assertEqual(root.findtext("number"), "42")

    def test_string(self):
        root = ET.fromstring(
            to_xml("Hello world")
        )
        self.assertEqual(
            root.findtext("string"),
            "Hello world",
        )

    def test_string_with_xml_symbols(self):
        root = ET.fromstring(
            to_xml("A < B & C")
        )
        self.assertEqual(
            root.findtext("string"),
            "A < B & C",
        )

    def test_array(self):
        root = ET.fromstring(
            to_xml([10, 20, 30])
        )
        values = [
            item.findtext("number")
            for item in root.findall(".//array/item")
        ]
        self.assertEqual(values, ["10", "20", "30"])

    def test_dictionary(self):
        root = ET.fromstring(
            to_xml({"name": "Server", "port": 8080})
        )
        entries = root.findall(".//entry")
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0].get("name"), "name")
        self.assertEqual(
            entries[0].findtext("string"),
            "Server",
        )
        self.assertEqual(entries[1].get("name"), "port")
        self.assertEqual(
            entries[1].findtext("number"),
            "8080",
        )

    def test_nested_values(self):
        value = {
            "server": {
                "ports": [80, 443],
            },
        }
        root = ET.fromstring(to_xml(value))
        self.assertEqual(
            root.findtext(
                ".//entry[@name='server']"
                "/dictionary/entry[@name='ports']"
                "/array/item[2]/number"
            ),
            "443",
        )

    def test_unsupported_type(self):
        with self.assertRaises(XMLSerializationError):
            to_xml({1, 2, 3})


if __name__ == "__main__":
    unittest.main()
