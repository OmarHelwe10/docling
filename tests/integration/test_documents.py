"""Integration tests for document endpoints."""

import json
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from server.config import settings


def test_convert_returns_markdown(
    app_client: TestClient,
    mock_docling_service: MagicMock,
    sample_pdf_bytes: bytes,
) -> None:
    """POST /documents/convert should return markdown for a valid file."""
    mock_docling_service.convert_to_markdown.return_value = "# Title\n\nContent."

    response = app_client.post(
        "/documents/convert",
        files={"file": ("doc.pdf", sample_pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["markdown"] == "# Title\n\nContent."
    assert body["filename"] == "doc.pdf"


def test_convert_empty_file_returns_422(app_client: TestClient) -> None:
    """POST /documents/convert with empty file should return 422."""
    response = app_client.post(
        "/documents/convert",
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert response.status_code == 422


def test_convert_oversized_file_returns_413(app_client: TestClient) -> None:
    """POST /documents/convert with file exceeding max size should return 413."""
    oversized = b"x" * (settings.max_file_size_mb * 1024 * 1024 + 1)
    response = app_client.post(
        "/documents/convert",
        files={"file": ("big.pdf", oversized, "application/pdf")},
    )
    assert response.status_code == 413


def test_convert_no_file_returns_422(app_client: TestClient) -> None:
    """POST /documents/convert with no file field should return 422."""
    response = app_client.post("/documents/convert")
    assert response.status_code == 422


def test_parse_without_schema_returns_markdown(
    app_client: TestClient,
    mock_docling_service: MagicMock,
    sample_pdf_bytes: bytes,
) -> None:
    """POST /documents/parse with no schema should return markdown dict."""
    mock_docling_service.convert_to_markdown.return_value = "# Doc"

    response = app_client.post(
        "/documents/parse",
        files={"file": ("doc.pdf", sample_pdf_bytes, "application/pdf")},
    )

    assert response.status_code == 200
    assert response.json() == {"markdown": "# Doc"}


def test_parse_with_valid_schema_returns_structured(
    app_client: TestClient,
    mock_docling_service: MagicMock,
    sample_pdf_bytes: bytes,
) -> None:
    """POST /documents/parse with valid schema should return structured data."""
    from pydantic import BaseModel

    class _FakeModel(BaseModel):
        name: str

    fake_instance = _FakeModel(name="Alice")
    mock_docling_service.extract_structured.return_value = fake_instance

    schema = json.dumps({"properties": {"name": {"type": "string"}}})
    response = app_client.post(
        "/documents/parse",
        files={"file": ("doc.pdf", sample_pdf_bytes, "application/pdf")},
        data={"schema": schema},
    )

    assert response.status_code == 200
    assert response.json() == {"name": "Alice"}


def test_parse_with_invalid_json_schema_returns_422(
    app_client: TestClient,
    sample_pdf_bytes: bytes,
) -> None:
    """POST /documents/parse with malformed JSON schema should return 422."""
    response = app_client.post(
        "/documents/parse",
        files={"file": ("doc.pdf", sample_pdf_bytes, "application/pdf")},
        data={"schema": "not valid json"},
    )
    assert response.status_code == 422


def test_parse_schema_without_properties_returns_422(
    app_client: TestClient,
    sample_pdf_bytes: bytes,
) -> None:
    """POST /documents/parse with schema missing 'properties' should return 422."""
    schema = json.dumps({"type": "object"})
    response = app_client.post(
        "/documents/parse",
        files={"file": ("doc.pdf", sample_pdf_bytes, "application/pdf")},
        data={"schema": schema},
    )
    assert response.status_code == 422


def test_parse_empty_file_returns_422(app_client: TestClient) -> None:
    """POST /documents/parse with empty file should return 422."""
    response = app_client.post(
        "/documents/parse",
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert response.status_code == 422
