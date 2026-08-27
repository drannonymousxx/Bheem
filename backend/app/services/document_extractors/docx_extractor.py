import io
import docx
from app.services.document_extractors.base import DocumentExtractor, ExtractedDocument, TextBlock


class DOCXExtractor(DocumentExtractor):
    def extract(self, file_bytes: bytes) -> ExtractedDocument:
        stream = io.BytesIO(file_bytes)
        try:
            doc = docx.Document(stream)
        except Exception as exc:
            raise ValueError(f"Failed to parse DOCX document: {exc}")

        blocks = []
        offset = 0
        current_section = None

        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if not text:
                continue

            style_name = paragraph.style.name.lower() if paragraph.style else ""
            if "heading" in style_name:
                current_section = text
                blocks.append(
                    TextBlock(
                        text=text,
                        page_number=1,
                        section_header=current_section,
                        character_offset=offset
                    )
                )
            else:
                blocks.append(
                    TextBlock(
                        text=text,
                        page_number=1,
                        section_header=current_section,
                        character_offset=offset
                    )
                )

            offset += len(text) + 1

        full_text = "\n\n".join(b.text for b in blocks)
        word_count = len(full_text.split())

        return ExtractedDocument(
            blocks=blocks,
            full_text=full_text,
            page_count=1,
            character_count=len(full_text),
            word_count=word_count
        )
