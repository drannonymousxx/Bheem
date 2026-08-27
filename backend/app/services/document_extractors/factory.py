from typing import Optional
from app.services.document_extractors.base import DocumentExtractor
from app.services.document_extractors.pdf_extractor import PDFExtractor
from app.services.document_extractors.docx_extractor import DOCXExtractor
from app.services.document_extractors.txt_extractor import TXTExtractor
from app.services.document_extractors.md_extractor import MDExtractor


class ExtractorFactory:
    @staticmethod
    def get_extractor(filename: str, file_bytes: bytes, mime_type: Optional[str] = None) -> DocumentExtractor:
        ext = filename.split(".")[-1].lower() if "." in filename else ""

        # Validate magic numbers / content characteristics
        if file_bytes.startswith(b"%PDF"):
            return PDFExtractor()

        if file_bytes.startswith(b"PK\x03\x04") and (ext == "docx" or "wordprocessingml" in (mime_type or "")):
            return DOCXExtractor()

        if ext == "pdf":
            return PDFExtractor()
        elif ext == "docx":
            return DOCXExtractor()
        elif ext in ["md", "markdown"]:
            return MDExtractor()
        elif ext in ["txt", "text", "log", "csv"]:
            return TXTExtractor()
        
        # Binary / executable rejection
        if any(file_bytes.startswith(sig) for sig in [b"MZ", b"\x7fELF", b"\xca\xfe\xba\xbe", b"\xfe\xed\xfa\xce"]):
            raise ValueError("Executable and binary file formats are strictly rejected.")

        # Fallback for plain text readable files
        try:
            file_bytes.decode("utf-8")
            return TXTExtractor()
        except UnicodeDecodeError:
            raise ValueError(f"Unsupported or unrecognized document format: '{ext or 'unknown'}'. Supported: PDF, DOCX, TXT, MD.")
