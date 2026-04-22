from docling.document_converter import DocumentConverter

source = "C:/Users/Admin/Desktop/omar/claude-code/docling_test/test.jpg"  # file path or URL
converter = DocumentConverter()
doc = converter.convert(source).document

print(doc.export_to_markdown())  # output: "### Docling Technical Report[...]"
