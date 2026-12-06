
"""Convert parsed configuration values into XML."""

import xml.etree.ElementTree as ET


class XMLSerializationError(Exception):
    """Raised when a value cannot be converted into XML."""


def append_value(parent, value):
    """Append a Python value as an XML element."""
    if type(value) is int:
        element = ET.SubElement(parent, "number")
        element.text = str(value)
        return

    if isinstance(value, str):
        element = ET.SubElement(parent, "string")
        element.text = value
        return

    if isinstance(value, list):
        array_element = ET.SubElement(parent, "array")

        for item in value:
            item_element = ET.SubElement(
                array_element,
                "item",
            )
            append_value(item_element, item)

        return

    if isinstance(value, dict):
        dictionary_element = ET.SubElement(
            parent,
            "dictionary",
        )

        for key, item in value.items():
            entry_element = ET.SubElement(
                dictionary_element,
                "entry",
                name=key,
            )
            append_value(entry_element, item)

        return

    raise XMLSerializationError(
        f"Unsupported value type: {type(value).__name__}."
    )


def to_xml(value):
    """Convert a Python value into a formatted XML document."""
    root = ET.Element("config")
    append_value(root, value)

    ET.indent(root, space="  ")

    return ET.tostring(
        root,
        encoding="unicode",
        xml_declaration=True,
    )
