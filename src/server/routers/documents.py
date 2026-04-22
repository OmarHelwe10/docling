"""Document parsing and conversion endpoints."""

import json
from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel, ValidationError, create_model

from server.config import settings
from server.services.docling_service import DoclingService

router = APIRouter(prefix="/documents", tags=["documents"])

_MAX_BYTES = settings.max_file_size_mb * 1024 * 1024


def get_docling_service() -> DoclingService:
    """Dependency provider for DoclingService."""
    return DoclingService()


ServiceDep = Annotated[DoclingService, Depends(get_docling_service)]


class ConvertResponse(BaseModel):
    """Response model for /convert endpoint."""

    markdown: str
    filename: str


@router.post("/convert", response_model=ConvertResponse)
async def convert_document(
    service: ServiceDep,
    file: Annotated[UploadFile, File(description="Document file to convert")],
) -> ConvertResponse:
    """Convert an uploaded document to markdown.

    Accepts PDF or image files. Returns the document content as markdown.
    """
    file_bytes = await file.read()

    if len(file_bytes) > _MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {settings.max_file_size_mb} MB",
        )

    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Uploaded file is empty",
        )

    filename = file.filename or "upload"

    try:
        markdown = service.convert_to_markdown(file_bytes, filename)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Conversion failed: {exc}",
        ) from exc

    return ConvertResponse(markdown=markdown, filename=filename)


@router.post("/parse", response_model=dict[str, Any])
async def parse_document(
    service: ServiceDep,
    file: Annotated[UploadFile, File(description="Document file to parse")],
    schema: Annotated[
        str | None,
        Form(description="JSON schema as a string defining the extraction template"),
    ] = None,
) -> dict[str, Any]:
    """Extract structured data from an uploaded document.

    Accepts PDF or image files plus an optional JSON schema. Returns structured
    JSON matching the provided schema, or raw markdown if no schema is given.
    """
    file_bytes = await file.read()

    if len(file_bytes) > _MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {settings.max_file_size_mb} MB",
        )

    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Uploaded file is empty",
        )

    filename = file.filename or "upload"

    if schema is None:
        markdown = service.convert_to_markdown(file_bytes, filename)
        return {"markdown": markdown}

    try:
        schema_dict: dict[str, Any] = json.loads(schema)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid JSON schema: {exc}",
        ) from exc

    # Build a dynamic Pydantic model from the schema's properties
    properties: dict[str, Any] = schema_dict.get("properties", {})
    if not properties:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Schema must contain a 'properties' object",
        )

    field_definitions: dict[str, Any] = {
        field: (str, ...) for field in properties
    }
    try:
        dynamic_model: type[BaseModel] = create_model(
            "DynamicSchema", **field_definitions
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not build schema model: {exc}",
        ) from exc

    try:
        result = service.extract_structured(file_bytes, filename, dynamic_model)
        if isinstance(result, BaseModel):
            return result.model_dump()
        return {"result": str(result)}
    except (ValidationError, Exception) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Extraction failed: {exc}",
        ) from exc
