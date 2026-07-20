import os
import pdfplumber
from docx import Document


class ResumeParser:

    def __init__(self):
        self.supported_extensions = [
            ".pdf",
            ".docx",
            ".txt"
        ]

    def validate_file(self, file_path):
        extension = os.path.splitext(file_path)[1].lower()
        return extension in self.supported_extensions

    def extract_text(self, file_path):

        if not self.validate_file(file_path):
            raise Exception("Unsupported file format.")

        extension = os.path.splitext(file_path)[1].lower()

        if extension == ".pdf":
            return self.extract_pdf(file_path)

        elif extension == ".docx":
            return self.extract_docx(file_path)

        elif extension == ".txt":
            return self.extract_txt(file_path)

        return ""

    def extract_pdf(self, file_path):
        """
        Extracts visible text AND hyperlink URIs (e.g. LinkedIn/GitHub links
        that are shown as plain words like "LinkedIn" but link out to a URL).
        Without this, checks for "linkedin.com" / "github.com" in the text
        would fail even when the resume clearly has those links, because
        extract_text() alone only returns what's visibly printed on the page,
        not the destination of a hyperlink.
        """

        text, links_text = self._extract_pdf_parts(file_path)

        combined_text = (text + "\n" + links_text).strip()

        return combined_text

    def _extract_pdf_parts(self, file_path):

        text = ""
        links_text = ""

        with pdfplumber.open(file_path) as pdf:

            for page in pdf.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

                # Pull hyperlink destinations (annotations) so links that
                # are displayed as plain words (e.g. "LinkedIn", "GitHub")
                # still get detected by keyword/URL based checks downstream.
                for link in page.hyperlinks:

                    uri = link.get("uri")

                    if uri:
                        links_text += uri + "\n"

        return text.strip(), links_text.strip()

    def extract_parts(self, file_path):
        """
        Returns (visible_text, links_text) separately. visible_text is what
        a person would actually read/edit (no raw URLs mixed in); links_text
        holds hyperlink destinations so link-detection checks can still see
        them even though they're hidden from the editable view.
        """

        if not self.validate_file(file_path):
            raise Exception("Unsupported file format.")

        extension = os.path.splitext(file_path)[1].lower()

        if extension == ".pdf":
            return self._extract_pdf_parts(file_path)

        elif extension == ".docx":
            return self._extract_docx_parts(file_path)

        elif extension == ".txt":
            return self.extract_txt(file_path), ""

        return "", ""

    def extract_docx(self, file_path):

        text, links_text = self._extract_docx_parts(file_path)

        return (text + "\n" + links_text).strip()

    def _extract_docx_parts(self, file_path):

        document = Document(file_path)

        text = ""

        for paragraph in document.paragraphs:

            if paragraph.text.strip():
                text += paragraph.text + "\n"

        # DOCX hyperlinks are stored as relationships, not inline text.
        # Pull them the same way so LinkedIn/GitHub links displayed as
        # plain words (e.g. "LinkedIn") still get detected.
        links_text = ""

        try:
            rels = document.part.rels

            for rel in rels.values():
                if "hyperlink" in rel.reltype and rel.target_ref:
                    links_text += rel.target_ref + "\n"
        except Exception:
            pass

        return text.strip(), links_text.strip()

    def extract_txt(self, file_path):

        with open(
            file_path,
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as file:

            return file.read().strip()

    def is_resume_empty(self, text):

        return len(text.strip()) == 0

    def get_resume_statistics(self, text):

        return {
            "words": len(text.split()),
            "lines": len(text.splitlines()),
            "characters": len(text)
        }

    def get_file_size(self, file_path):

        return round(
            os.path.getsize(file_path) / 1024,
            2
        )

    def get_extension(self, file_path):

        return os.path.splitext(file_path)[1].lower()