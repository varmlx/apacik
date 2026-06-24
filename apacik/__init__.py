"""
Apaçık — offline, multilingual assistant for understanding official documents.

The reasoning core is fully open source (Apache-2.0). Everything here runs
locally: no network calls, no document ever leaves the device. A small local
language model (via Ollama) can be plugged in for natural-language answers, but
the engine degrades gracefully to a transparent, source-cited explanation when
no model is available — so the demo works with the standard library alone.
"""

from .engine import Engine, Answer
from .numbers import parse_number
from .parser import (
    extract_table_blocks,
    find_value_in_text,
    find_all_values_in_row,
)

__version__ = "0.1.0"

__all__ = [
    "Engine",
    "Answer",
    "parse_number",
    "extract_table_blocks",
    "find_value_in_text",
    "find_all_values_in_row",
]
