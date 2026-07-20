from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ResumeMatcher:

    def __init__(self):

        self.vectorizer = TfidfVectorizer()

    def calculate_similarity(
        self,
        resume_text,
        job_description
    ):

        documents = [
            resume_text,
            job_description
        ]

        matrix = self.vectorizer.fit_transform(
            documents
        )

        similarity = cosine_similarity(
            matrix[0],
            matrix[1]
        )

        return round(
            similarity[0][0] * 100,
            2
        )

    def compare_skills(
        self,
        resume_skills,
        job_skills
    ):

        resume_lower = [
            skill.lower()
            for skill in resume_skills
        ]

        matched = []
        missing = []

        for skill in job_skills:

            if skill.lower() in resume_lower:

                matched.append(skill)

            else:

                missing.append(skill)

        return {
            "matched": matched,
            "missing": missing
        }

    def calculate_skill_score(
        self,
        matched,
        total_skills
    ):

        if total_skills == 0:

            return 100

        return round(
            (len(matched) / total_skills) * 100,
            2
        )

    def calculate_ats_score(
        self,
        similarity_score,
        skill_score
    ):

        ats = (
            similarity_score * 0.50
            +
            skill_score * 0.50
        )

        return round(
            ats,
            2
        )

    def resume_grade(
        self,
        score
    ):

        if score >= 90:
            return "A+"

        elif score >= 80:
            return "A"

        elif score >= 70:
            return "B"

        elif score >= 60:
            return "C"

        elif score >= 50:
            return "D"

        return "F"

    def interview_readiness(
        self,
        ats_score
    ):

        if ats_score >= 85:
            return "Ready"

        elif ats_score >= 70:
            return "Almost Ready"

        elif ats_score >= 50:
            return "Needs Improvement"

        return "Not Ready"

    def overall_result(
        self,
        resume_text,
        job_description,
        resume_skills,
        job_skills
    ):

        similarity = self.calculate_similarity(
            resume_text,
            job_description
        )

        skill_result = self.compare_skills(
            resume_skills,
            job_skills
        )

        skill_score = self.calculate_skill_score(
            skill_result["matched"],
            len(job_skills)
        )

        ats_score = self.calculate_ats_score(
            similarity,
            skill_score
        )

        grade = self.resume_grade(
            ats_score
        )

        interview = self.interview_readiness(
            ats_score
        )

        return {

            "similarity": similarity,

            "matched": skill_result["matched"],

            "missing": skill_result["missing"],

            "skill_score": skill_score,

            "ats_score": ats_score,

            "grade": grade,

            "interview": interview

        }