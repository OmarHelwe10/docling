"""Unit tests for DoclingService."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from pydantic import BaseModel

from server.services.docling_service import DoclingService


class _SampleSchema(BaseModel):
    title: str
    author: str


@pytest.fixture()
def service() -> DoclingService:
    return DoclingService()


def test_convert_to_markdown_returns_string(service: DoclingService) -> None:
    """convert_to_markdown should return the markdown from the converter."""
    mock_result = MagicMock()
    mock_result.document.export_to_markdown.return_value = "# Hello"

    with patch.object(service._converter, "convert", return_value=mock_result):
        output = service.convert_to_markdown(b"%PDF-fake", "doc.pdf")

    assert output == "# Hello"


def test_convert_to_markdown_cleans_up_temp_file(service: DoclingService) -> None:
    """Temporary file must be deleted after conversion."""
    created_paths: list[Path] = []

    original_convert = service._converter.convert

    def capturing_convert(path: str) -> MagicMock:
        created_paths.append(Path(path))
        mock = MagicMock()
        mock.document.export_to_markdown.return_value = "md"
        return mock

    with patch.object(service._converter, "convert", side_effect=capturing_convert):
        service.convert_to_markdown(b"data", "test.pdf")

    assert created_paths, "converter was never called"
    assert not created_paths[0].exists(), "temp file was not cleaned up"


def test_convert_to_markdown_cleans_up_on_error(service: DoclingService) -> None:
    """Temporary file must be deleted even when conversion raises."""
    created_paths: list[Path] = []

    def failing_convert(path: str) -> None:
        created_paths.append(Path(path))
        raise RuntimeError("conversion error")

    with patch.object(service._converter, "convert", side_effect=failing_convert):
        with pytest.raises(RuntimeError, match="conversion error"):
            service.convert_to_markdown(b"data", "test.pdf")

    assert not created_paths[0].exists(), "temp file was not cleaned up on error"


def test_extract_structured_returns_model(service: DoclingService) -> None:
    """extract_structured should call DocumentExtractor and return its result."""
    fake_result = _SampleSchema(title="Doc", author="Alice")

    with patch("server.services.docling_service.DocumentExtractor") as MockExtractor:
        instance = MockExtractor.return_value
        instance.extract.return_value = fake_result

        result = service.extract_structured(b"data", "test.jpg", _SampleSchema)

    assert result == fake_result
    instance.extract.assert_called_once()


def test_extract_structured_cleans_up_temp_file(service: DoclingService) -> None:
    """Temporary file must be deleted after extraction."""
    created_paths: list[Path] = []

    def capturing_extract(**kwargs: object) -> _SampleSchema:
        source = str(kwargs.get("source", ""))
        created_paths.append(Path(source))
        return _SampleSchema(title="t", author="a")

    with patch("server.services.docling_service.DocumentExtractor") as MockExtractor:
        instance = MockExtractor.return_value
        instance.extract.side_effect = capturing_extract

        service.extract_structured(b"data", "img.jpg", _SampleSchema)

    assert created_paths
    assert not created_paths[0].exists()
