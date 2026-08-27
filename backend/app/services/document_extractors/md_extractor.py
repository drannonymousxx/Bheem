import re
from app.services.document_extractors.base import DocumentExtractor, ExtractedDocument, TextBlock


class MDExtractor(DocumentExtractor):
    def extract(self, file_bytes: bytes) -> ExtractedDocument:
        try:
            raw_text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            raw_text = file_bytes.decode("latin-1", errors="replace")

        cleaned_text = raw_text.replace("\r\n", "\n").replace("\r", "\n").strip()
        if not cleaned_text:
            return ExtractedDocument()

        lines = cleaned_text.split("\n")
        blocks = []
        current_header = None
        current_paragraph_lines = []
        offset = 0

        def flush_paragraph():
            nonlocal offset, current_paragraph_lines
            if current_paragraph_lines:
                text = " ".join(current_paragraph_lines).strip()
                if text:
                    blocks.append(
                        TextBlock(
                            text=text,
                            page_number=1,
                            section_header=current_header,
                            character_offset=offset
                        )
                    )
                    offset += len(text) + 1
                current_paragraph_lines = []

        header_pattern = re.compile(r"^(#{1,6})\s+(.+)$")

        for line in lines:
            line_str = line.strip()
            match = header_pattern.match(line_str)
            if match:
                flush_paragraph()
                current_header = match.group(2).strip()
                blocks.append(
                    TextBlock(
                        text=line_str,
                        page_number=1,
                        section_header=current_header,
                        character_offset=offset
                    )
                )
                offset += len(line_str) + 1
            elif not line_str:
                flush_paragraph()
            else:
                current_paragraph_lines.append(line_str)

        flush_paragraph()

        full_text = "\n\n".join(b.text for b in blocks)
        word_count = len(full_text.split())

        return ExtractedDocument(
            blocks=blocks,
            full_text=full_text,
            page_count=1,
            character_count=len(full_text),
            word_count=word_count
        )
