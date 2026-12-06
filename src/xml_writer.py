
"""Convert parsed configuration values into XML."""

import xml.etree.ElementTree as ET


class XMLSerializationError(Exception):
    """Raised when a value cannot be converted into XML."""


def _append_text(parent, tag, value):
    """Append a scalar value as an XML element."""
    element = ET.SubElement(parent, tag)
    element.text = str(value)


def _append_array(parent, values):
    """Append an array and its elements."""
    array_element = ET.SubElement(parent, "array")

    for item in values:
        item_element = ET.SubElement(
            array_element,
            "item",
        )
        append_value(item_element, item)


def _append_dictionary(parent, values):
    """Append dictionary entries to an XML element."""
    dictionary_element = ET.SubElement(
        parent,
        "dictionary",
    )

    for key, value in values.items():
        entry_element = ET.SubElement(
            dictionary_element,
            "entry",
            name=key,
        )
        append_value(entry_element, value)


def append_value(parent, value):
    """Append a Python value as an XML element."""
    if type(value) is int:
        _append_text(parent, "number", value)
    elif isinstance(value, str):
        _append_text(parent, "string", value)
    elif isinstance(value, list):
        _append_array(parent, value)
    elif isinstance(value, dict):
        _append_dictionary(parent, value)
    else:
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
