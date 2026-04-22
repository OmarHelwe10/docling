"""Shared test fixtures."""

import io
from collections.abc import Generator
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from server.main import app
from server.routers.documents import get_docling_service
from server.services.docling_service import DoclingService


@pytest.fixture()
def mock_docling_service() -> MagicMock:
    """DoclingService mock with sensible return values."""
    mock = MagicMock(spec=DoclingService)
    mock.convert_to_markdown.return_value = "# Test Document\n\nSome content."
    mock.extract_structured.return_value = MagicMock(
        model_dump=lambda: {"field": "value"}
    )
    return mock


@pytest.fixture()
def app_client(mock_docling_service: MagicMock) -> Generator[TestClient, None, None]:
    """TestClient with DoclingService dependency overridden by mock."""
    app.dependency_overrides[get_docling_service] = lambda: mock_docling_service
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture()
def real_app_client() -> Generator[TestClient, None, None]:
    """TestClient using the real DoclingService (for smoke tests)."""
    with TestClient(app) as client:
        yield client


@pytest.fixture()
def sample_pdf_bytes() -> bytes:
    """Minimal valid PDF bytes (1-page blank PDF)."""
    return (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >>\nendobj\n"
        b"xref\n0 4\n0000000000 65535 f \n"
        b"0000000009 00000 n \n"
        b"0000000058 00000 n \n"
        b"0000000115 00000 n \n"
        b"trailer\n<< /Size 4 /Root 1 0 R >>\n"
        b"startxref\n190\n%%EOF"
    )


@pytest.fixture()
def sample_image_bytes() -> bytes:
    """Minimal 1x1 white PNG image bytes."""
    # Smallest valid PNG: 1x1 white pixel
    return bytes(
        [
            0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,  # PNG signature
            0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,  # IHDR chunk length + type
            0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,  # width=1, height=1
            0x08, 0x02, 0x00, 0x00, 0x00, 0x90, 0x77, 0x53,  # bit depth, color type, etc.
            0xDE, 0x00, 0x00, 0x00, 0x0C, 0x49, 0x44, 0x41,  # IDAT chunk
            0x54, 0x08, 0xD7, 0x63, 0xF8, 0xFF, 0xFF, 0x3F,
            0x00, 0x05, 0xFE, 0x02, 0xFE, 0xDC, 0xCC, 0x59,
            0xE7, 0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4E,  # IEND chunk
            0x44, 0xAE, 0x42, 0x60, 0x82,
        ]
    )
