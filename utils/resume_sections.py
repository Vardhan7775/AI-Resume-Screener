import re
from collections import OrderedDict

# Canonical section headers we recognize, in the same spirit as
# SectionAnalyzer's required_sections list, so detection stays consistent
# across the app.
SECTION_HEADERS = [
    "professional summary",
    "summary",
    "objective",
    "skills",
    "technical skills",
    "projects",
    "experience",
    "work experience",
    "education",
    "certifications",
    "achievements",
    "internship",
    "languages",
]


def _match_header(line):
    """
    Returns a canonical Title Case header name if this line is (essentially)
    just a section header on its own line, otherwise None.
    """

    stripped = line.strip().strip(":").lower()

    if not stripped:
        return None

    for header in SECTION_HEADERS:
        if stripped == header:
            return header.title()

    return None


def split_into_sections(text):
    """
    Splits resume text into:
      - header_block: everything before the first recognized section
        header (name, contact line, links, etc.)
      - sections: an OrderedDict of {Section Title: content} in the
        order they appeared in the original resume.
    """

    lines = text.splitlines()

    header_block_lines = []
    sections = OrderedDict()

    current_header = None
    current_lines = []

    for line in lines:

        matched = _match_header(line)

        if matched:
            if current_header is not None:
                sections[current_header] = "\n".join(current_lines).strip()

            current_header = matched
            current_lines = []

        else:
            if current_header is None:
                header_block_lines.append(line)
            else:
                current_lines.append(line)

    if current_header is not None:
        sections[current_header] = "\n".join(current_lines).strip()

    header_block = "\n".join(header_block_lines).strip()

    return header_block, sections


# Fixed template layout: this is the standard editable structure shown to
# every user, regardless of how their resume's own headers are worded.
TEMPLATE_ORDER = [
    "Professional Summary",
    "Skills",
    "Projects",
    "Education",
    "Certifications",
]

# Maps each template slot to the header variants that should fill it, so
# e.g. a resume that says "Summary" or "Objective" still lands in the
# "Professional Summary" box instead of creating a separate one.
SLOT_ALIASES = {
    "Professional Summary": ["Professional Summary", "Summary", "Objective"],
    "Skills": ["Skills", "Technical Skills"],
    "Projects": ["Projects"],
    "Education": ["Education"],
    "Certifications": ["Certifications"],
}


def apply_template(detected_sections):
    """
    Takes the sections actually detected in a resume and maps them onto
    the fixed template layout (TEMPLATE_ORDER). Returns:
      - template_sections: OrderedDict with every TEMPLATE_ORDER slot
        present (content is "" if that section wasn't found).
      - other_sections: OrderedDict of anything detected that isn't part
        of the standard template (e.g. Experience, Languages, Internship),
        preserved so no content is lost.
    """

    remaining = OrderedDict(detected_sections)
    template_sections = OrderedDict()

    for slot in TEMPLATE_ORDER:

        content = ""

        for alias in SLOT_ALIASES[slot]:
            if alias in remaining:
                content = remaining.pop(alias)
                break

        template_sections[slot] = content

    other_sections = remaining

    return template_sections, other_sections


def rebuild_text(header_block, sections):
    """
    Reconstructs full resume text from an (edited) header block and an
    (edited) ordered dict of section title -> content.
    """

    parts = []

    if header_block.strip():
        parts.append(header_block.strip())

    for header, content in sections.items():

        content = content.strip()

        if not content:
            continue

        parts.append(header.upper())
        parts.append(content)

    return "\n\n".join(parts)