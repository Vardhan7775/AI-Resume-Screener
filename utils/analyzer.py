import re


class ResumeAnalyzer:

    def __init__(self):
        pass

    def analyze(self, resume_text):

        text = resume_text.lower()

        analysis = {}

        # -----------------------------
        # Word Count
        # -----------------------------
        analysis["word_count"] = len(
            resume_text.split()
        )

        # -----------------------------
        # Email
        # -----------------------------
        analysis["email_found"] = bool(
            re.search(
                r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
                resume_text
            )
        )

        # -----------------------------
        # Phone Number
        # -----------------------------
        analysis["phone_found"] = bool(
            re.search(
                r"(\+91[\-\s]?)?[6-9]\d{9}",
                resume_text
            )
        )

        # -----------------------------
        # LinkedIn
        # -----------------------------
        analysis["linkedin_found"] = (
            "linkedin.com" in text
        )

        # -----------------------------
        # GitHub
        # -----------------------------
        analysis["github_found"] = (
            "github.com" in text
        )

        # -----------------------------
        # Sections
        # -----------------------------
        analysis["education_found"] = (
            "education" in text
        )

        analysis["experience_found"] = (
            "experience" in text
        )

        analysis["projects_found"] = (
            "project" in text
        )

        analysis["skills_found"] = (
            "skill" in text
        )

        analysis["certification_found"] = (
            "certification" in text
            or
            "certifications" in text
        )

        # -----------------------------
        # Quality Score
        # -----------------------------
        score = 0

        if analysis["word_count"] >= 300:
            score += 20

        if analysis["email_found"]:
            score += 10

        if analysis["phone_found"]:
            score += 10

        if analysis["linkedin_found"]:
            score += 10

        if analysis["github_found"]:
            score += 10

        if analysis["education_found"]:
            score += 10

        if analysis["experience_found"]:
            score += 10

        if analysis["projects_found"]:
            score += 10

        if analysis["skills_found"]:
            score += 5

        if analysis["certification_found"]:
            score += 5

        analysis["quality_score"] = score

        return analysis

    def suggestions(self, analysis):

        tips = []

        if not analysis["email_found"]:
            tips.append(
                "Add an email address."
            )

        if not analysis["phone_found"]:
            tips.append(
                "Add a phone number."
            )

        if not analysis["linkedin_found"]:
            tips.append(
                "Add your LinkedIn profile."
            )

        if not analysis["github_found"]:
            tips.append(
                "Add your GitHub profile."
            )

        if analysis["word_count"] < 300:
            tips.append(
                "Increase resume content to at least 300 words."
            )

        if not analysis["experience_found"]:
            tips.append(
                "Add an Experience section."
            )

        if not analysis["projects_found"]:
            tips.append(
                "Add a Projects section."
            )

        return tips