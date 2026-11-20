"""Metadata-only plugin descriptor; no dependency on the database host."""
from . import __version__
from .record import assess_record

plugin = {"name": "hallcheck", "version": __version__,
          "schema_version": "0.2.0",
          "techniques": ("hall",), "assess": assess_record}
