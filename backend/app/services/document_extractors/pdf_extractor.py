import io
import pypdf
from app.services.document_extractors.base import DocumentExtractor, ExtractedDocument, TextBlock


class PDFExtractor(DocumentExtractor):
    def extract(self, file_bytes: bytes) -> ExtractedDocument:
        stream = io.BytesIO(file_bytes)
        try:
            reader = pypdf.PdfReader(stream)
        except Exception as exc:
            raise ValueError(f"Failed to parse PDF document: {exc}")

        page_count = len(reader.pages)
        if page_count == 0:
            return ExtractedDocument()

        blocks = []
        offset = 0

        for page_idx, page in enumerate(reader.pages):
            page_num = page_idx + 1
            try:
                page_text = page.extract_text() or ""
            except Exception:
                page_text = ""

            cleaned_page = page_text.replace("\r\n", "\n").replace("\r", "\n").strip()
            if not cleaned_page:
                continue

            paragraphs = [p.strip() for p in cleaned_page.split("\n\n") if p.strip()]
            if not paragraphs:
                paragraphs = [cleaned_page]

            for p in paragraphs:
                blocks.append(
                    TextBlock(
                        text=p,
                        page_number=page_num,
                        section_header=None,
                        character_offset=offset
                    )
                )
                offset += len(p) + 1

        full_text = "\n\n".join(b.text for b in blocks)
        word_count = len(full_text.split())

        return ExtractedDocument(
            blocks=blocks,
            full_text=full_text,
            page_count=page_count,
            character_count=len(full_text),
            word_count=word_count
        )
