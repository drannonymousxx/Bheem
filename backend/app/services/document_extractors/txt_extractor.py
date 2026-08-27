from app.services.document_extractors.base import DocumentExtractor, ExtractedDocument, TextBlock


class TXTExtractor(DocumentExtractor):
    def extract(self, file_bytes: bytes) -> ExtractedDocument:
        try:
            raw_text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            raw_text = file_bytes.decode("latin-1", errors="replace")

        # Normalize line endings
        cleaned_text = raw_text.replace("\r\n", "\n").replace("\r", "\n").strip()
        if not cleaned_text:
            return ExtractedDocument()

        paragraphs = [p.strip() for p in cleaned_text.split("\n\n") if p.strip()]
        blocks = []
        offset = 0
        for p in paragraphs:
            blocks.append(
                TextBlock(
                    text=p,
                    page_number=1,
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
            page_count=1,
            character_count=len(full_text),
            word_count=word_count
        )
