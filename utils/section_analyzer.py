class SectionAnalyzer:

    def __init__(self):

        self.required_sections = [

            "summary",

            "objective",

            "education",

            "skills",

            "projects",

            "experience",

            "certifications",

            "achievements",

            "internship",

            "languages"

        ]

    def analyze(self, resume_text):

        text = resume_text.lower()

        found = []

        missing = []

        for section in self.required_sections:

            if section in text:

                found.append(section.title())

            else:

                missing.append(section.title())

        section_score = round(

            (len(found) / len(self.required_sections)) * 100,

            2

        )

        suggestions = []

        for item in missing:

            suggestions.append(

                f"Consider adding a {item} section."

            )

        return {

            "found_sections": found,

            "missing_sections": missing,

            "section_score": section_score,

            "suggestions": suggestions

        }

    def has_section(

        self,

        resume_text,

        section

    ):

        return section.lower() in resume_text.lower()

    def total_sections(

        self,

        result

    ):

        return len(result["found_sections"])