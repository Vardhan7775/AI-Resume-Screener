import os
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    ListFlowable,
    ListItem,
)


class ResumeEditor:

    def __init__(self, output_dir="uploads"):
        self.output_dir = output_dir

    def sections_to_pdf(
        self,
        header_block,
        sections,
        file_path=None,
        filename="edited_resume.pdf"
    ):
        """
        Renders a properly formatted resume PDF from structured data:
        a header_block (name + contact line) and an ordered dict of
        {section_title: content}. Produces a real resume look — bold
        name, centered contact line, section headers with a rule under
        them, and bullet points for lines starting with "•" or "-".
        Returns the path to the generated PDF.
        """

        if file_path is None:
            os.makedirs(self.output_dir, exist_ok=True)
            file_path = os.path.join(self.output_dir, filename)
        else:
            os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)

        doc = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            topMargin=18 * mm,
            bottomMargin=18 * mm,
            leftMargin=18 * mm,
            rightMargin=18 * mm,
        )

        base_styles = getSampleStyleSheet()

        name_style = ParagraphStyle(
            "NameStyle",
            parent=base_styles["Title"],
            fontSize=18,
            alignment=1,
            spaceAfter=2,
        )

        contact_style = ParagraphStyle(
            "ContactStyle",
            parent=base_styles["Normal"],
            fontSize=10,
            alignment=1,
            textColor=colors.HexColor("#444444"),
            spaceAfter=8,
        )

        section_header_style = ParagraphStyle(
            "SectionHeader",
            parent=base_styles["Heading2"],
            fontSize=12,
            spaceBefore=10,
            spaceAfter=4,
            textColor=colors.HexColor("#1a1a1a"),
        )

        body_style = ParagraphStyle(
            "Body",
            parent=base_styles["Normal"],
            fontSize=10,
            leading=14,
            spaceAfter=2,
        )

        story = []

        header_lines = [
            line.strip()
            for line in header_block.splitlines()
            if line.strip()
        ]

        if header_lines:

            story.append(Paragraph(escape(header_lines[0]), name_style))

            if len(header_lines) > 1:
                contact_line = " | ".join(header_lines[1:])
                story.append(Paragraph(escape(contact_line), contact_style))

            story.append(HRFlowable(
                width="100%",
                thickness=1,
                color=colors.HexColor("#888888"),
                spaceAfter=8,
            ))

        for title, content in sections.items():

            content = content.strip()

            if not content:
                continue

            story.append(Paragraph(escape(title.upper()), section_header_style))
            story.append(HRFlowable(
                width="100%",
                thickness=0.5,
                color=colors.HexColor("#cccccc"),
                spaceAfter=4,
            ))

            bullet_items = []

            for line in content.splitlines():

                stripped = line.strip()

                if not stripped:
                    continue

                if stripped.startswith("•") or stripped.startswith("-"):

                    bullet_text = stripped.lstrip("•-").strip()
                    bullet_items.append(
                        ListItem(Paragraph(escape(bullet_text), body_style))
                    )

                else:

                    if bullet_items:
                        story.append(ListFlowable(bullet_items, bulletType="bullet"))
                        bullet_items = []

                    story.append(Paragraph(escape(stripped), body_style))

            if bullet_items:
                story.append(ListFlowable(bullet_items, bulletType="bullet"))

            story.append(Spacer(1, 6))

        if not story:
            story.append(Paragraph("(Empty resume)", body_style))

        doc.build(story)

        return file_path

    def text_to_pdf(self, text, file_path=None, filename="edited_resume.pdf"):
        """
        Converts plain resume text into a simple PDF (no section styling).
        Kept for cases where only flat text is available. Prefer
        sections_to_pdf() when structured header/section data is on hand,
        since it produces a properly formatted resume layout.
        """

        if file_path is None:
            os.makedirs(self.output_dir, exist_ok=True)
            file_path = os.path.join(self.output_dir, filename)
        else:
            os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)

        doc = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
            leftMargin=20 * mm,
            rightMargin=20 * mm,
        )

        styles = getSampleStyleSheet()
        story = []

        for line in text.splitlines():

            stripped = line.strip()

            if not stripped:
                story.append(Spacer(1, 10))
                continue

            # Escape special characters so ReportLab doesn't try to
            # interpret stray "<", ">", or "&" as markup.
            story.append(Paragraph(escape(stripped), styles["Normal"]))
            story.append(Spacer(1, 4))

        if not story:
            story.append(Paragraph("(Empty resume)", styles["Normal"]))

        doc.build(story)

        return file_path