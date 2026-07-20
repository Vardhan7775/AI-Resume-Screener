import os

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem,
)


class ReportGenerator:

    def __init__(self, output_dir="reports"):
        self.output_dir = output_dir

    def build_report_data(
        self,
        ats_score,
        grade,
        similarity,
        skill_score,
        matched,
        missing,
        analysis,
        section_result,
        recommendations,
    ):
        """
        Assembles all analysis results into a single JSON-serializable dict.
        """

        return {
            "ats_score": ats_score,
            "grade": grade,
            "similarity": similarity,
            "skill_score": skill_score,
            "matched_skills": matched,
            "missing_skills": missing,
            "quality_score": analysis.get("quality_score", 0),
            "word_count": analysis.get("word_count", 0),
            "found_sections": section_result.get("found_sections", []),
            "missing_sections": section_result.get("missing_sections", []),
            "section_score": section_result.get("section_score", 0),
            "recommendations": recommendations.get("recommendations", []),
        }

    def create_report(self, report_data, filename="resume_report.pdf"):
        """
        Renders report_data into a PDF file and returns the file path.
        """

        os.makedirs(self.output_dir, exist_ok=True)

        file_path = os.path.join(self.output_dir, filename)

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

        story.append(Paragraph("AI Resume Screening Report", styles["Title"]))
        story.append(Spacer(1, 12))

        story.append(Paragraph(
            f"ATS Score: {report_data['ats_score']}%  |  Grade: {report_data['grade']}",
            styles["Heading2"]
        ))
        story.append(Spacer(1, 8))

        story.append(Paragraph(
            f"Similarity Score: {report_data['similarity']}%  |  "
            f"Skill Match Score: {report_data['skill_score']}%",
            styles["Normal"]
        ))
        story.append(Paragraph(
            f"Word Count: {report_data['word_count']}  |  "
            f"Quality Score: {report_data['quality_score']}  |  "
            f"Section Score: {report_data['section_score']}%",
            styles["Normal"]
        ))
        story.append(Spacer(1, 16))

        story.append(Paragraph("Matched Skills", styles["Heading2"]))
        if report_data["matched_skills"]:
            story.append(Paragraph(", ".join(report_data["matched_skills"]), styles["Normal"]))
        else:
            story.append(Paragraph("None found.", styles["Normal"]))
        story.append(Spacer(1, 12))

        story.append(Paragraph("Missing Skills", styles["Heading2"]))
        if report_data["missing_skills"]:
            story.append(Paragraph(", ".join(report_data["missing_skills"]), styles["Normal"]))
        else:
            story.append(Paragraph("None missing.", styles["Normal"]))
        story.append(Spacer(1, 12))

        story.append(Paragraph("Resume Sections", styles["Heading2"]))
        story.append(Paragraph(
            "Found: " + (", ".join(report_data["found_sections"]) or "None"),
            styles["Normal"]
        ))
        story.append(Paragraph(
            "Missing: " + (", ".join(report_data["missing_sections"]) or "None"),
            styles["Normal"]
        ))
        story.append(Spacer(1, 12))

        story.append(Paragraph("AI Recommendations", styles["Heading2"]))
        if report_data["recommendations"]:
            story.append(ListFlowable(
                [ListItem(Paragraph(rec, styles["Normal"])) for rec in report_data["recommendations"]],
                bulletType="bullet",
            ))
        else:
            story.append(Paragraph("No recommendations. Resume looks solid.", styles["Normal"]))

        doc.build(story)

        return file_path