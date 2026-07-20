import re

from models.skills_database import (
    ALL_SKILLS,
    SKILL_CATEGORIES
)


class SkillExtractor:

    def __init__(self):

        self.skills = ALL_SKILLS

        self.categories = SKILL_CATEGORIES

    def extract(self, text):

        text = text.lower()

        detected = []

        for skill in self.skills:

            pattern = r"\b" + re.escape(skill.lower()) + r"\b"

            if re.search(pattern, text):

                detected.append(skill)

        detected = sorted(
            list(set(detected))
        )

        return detected

    def category_wise_skills(
        self,
        detected_skills
    ):

        result = {}

        for category, skills in self.categories.items():

            result[category] = []

            for skill in detected_skills:

                if skill in skills:

                    result[category].append(skill)

        return result

    def missing_skills(
        self,
        resume_skills,
        job_skills
    ):

        missing = []

        resume_lower = [
            skill.lower()
            for skill in resume_skills
        ]

        for skill in job_skills:

            if skill.lower() not in resume_lower:

                missing.append(skill)

        return missing

    def matched_skills(
        self,
        resume_skills,
        job_skills
    ):

        matched = []

        resume_lower = [
            skill.lower()
            for skill in resume_skills
        ]

        for skill in job_skills:

            if skill.lower() in resume_lower:

                matched.append(skill)

        return matched

    def skill_count(
        self,
        detected_skills
    ):

        return len(detected_skills)

    def has_skill(
        self,
        text,
        skill
    ):

        pattern = r"\b" + re.escape(skill.lower()) + r"\b"

        return bool(
            re.search(
                pattern,
                text.lower()
            )
        )