"""Docling document conversion and extraction service."""

import tempfile
from pathlib import Path
from typing import Any, Type

from docling.document_converter import DocumentConverter
from pydantic import BaseModel


class DoclingService:
    """Wraps DocumentConverter for document parsing and OCR."""

    def __init__(self) -> None:
        self._converter = DocumentConverter()

    def convert_to_markdown(self, file_bytes: bytes, filename: str) -> str:
        """Convert document bytes to markdown string.

        Args:
            file_bytes: Raw file content.
            filename: Original filename (used to infer format).

        Returns:
            Markdown representation of the document.
        """
        with tempfile.NamedTemporaryFile(
            suffix=Path(filename).suffix, delete=False
        ) as tmp:
            tmp.write(file_bytes)
            tmp_path = Path(tmp.name)

        try:
            result = self._converter.convert(str(tmp_path))
            return result.document.export_to_markdown()
        finally:
            tmp_path.unlink(missing_ok=True)

    def extract_structured(
        self,
        file_bytes: bytes,
        filename: str,
        template: Type[BaseModel],
    ) -> Any:
        """Extract structured data from a document using a Pydantic template.

        Args:
            file_bytes: Raw file content.
            filename: Original filename (used to infer format).
            template: Pydantic model class defining the expected structure.

        Returns:
            Populated Pydantic model instance.
        """
        from docling.datamodel.base_models import InputFormat
        from docling.document_extractor import DocumentExtractor

        extractor = DocumentExtractor(
            allowed_formats=[InputFormat.IMAGE, InputFormat.PDF]
        )

        with tempfile.NamedTemporaryFile(
            suffix=Path(filename).suffix, delete=False
        ) as tmp:
            tmp.write(file_bytes)
            tmp_path = Path(tmp.name)

        try:
            result = extractor.extract(source=str(tmp_path), template=template)
            return result
        finally:
            tmp_path.unlink(missing_ok=True)
