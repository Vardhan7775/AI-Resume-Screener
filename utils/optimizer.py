class ResumeOptimizer:

    def __init__(self):
        pass

    def optimize(self, analysis, missing_skills):
        """
        Generates actionable recommendations based on resume analysis
        and the list of skills missing compared to the job description.
        Returns: {"recommendations": [str, ...]}
        """

        recommendations = []

        if analysis.get("word_count", 0) < 300:
            recommendations.append(
                "Expand your resume content to at least 300 words for better ATS parsing."
            )

        if not analysis.get("email_found"):
            recommendations.append(
                "Add a professional email address near the top of your resume."
            )

        if not analysis.get("phone_found"):
            recommendations.append(
                "Add a phone number so recruiters can reach you directly."
            )

        if not analysis.get("linkedin_found"):
            recommendations.append(
                "Include a link to your LinkedIn profile."
            )

        if not analysis.get("github_found"):
            recommendations.append(
                "Include a link to your GitHub profile to showcase projects."
            )

        if not analysis.get("education_found"):
            recommendations.append(
                "Add a clearly labeled Education section."
            )

        if not analysis.get("experience_found"):
            recommendations.append(
                "Add an Experience or Internship section, even if brief."
            )

        if not analysis.get("projects_found"):
            recommendations.append(
                "Add a Projects section highlighting relevant technical work."
            )

        if not analysis.get("certification_found"):
            recommendations.append(
                "Consider adding relevant certifications to strengthen your profile."
            )

        if missing_skills:
            skills_text = ", ".join(missing_skills[:10])
            recommendations.append(
                f"Add or highlight these job-relevant skills if you have them: {skills_text}."
            )

        if not recommendations:
            recommendations.append(
                "Your resume covers the key sections well. Focus on quantifying "
                "achievements with numbers and metrics."
            )

        return {"recommendations": recommendations}

    def resume_strengths(self, analysis):
        """
        Returns a list of strings describing what the resume already does well.
        """

        strengths = []

        if analysis.get("word_count", 0) >= 300:
            strengths.append("Resume has sufficient content length.")

        if analysis.get("email_found"):
            strengths.append("Contact email is present.")

        if analysis.get("phone_found"):
            strengths.append("Phone number is present.")

        if analysis.get("linkedin_found"):
            strengths.append("LinkedIn profile is linked.")

        if analysis.get("github_found"):
            strengths.append("GitHub profile is linked.")

        if analysis.get("education_found"):
            strengths.append("Education section is present.")

        if analysis.get("experience_found"):
            strengths.append("Experience section is present.")

        if analysis.get("projects_found"):
            strengths.append("Projects section is present.")

        if analysis.get("skills_found"):
            strengths.append("Skills section is present.")

        if analysis.get("certification_found"):
            strengths.append("Certifications are listed.")

        return strengths

    def generate_summary(self, analysis, ats_score, missing_skills):
        """
        Returns a JSON-serializable summary dict for display with st.json().
        """

        return {
            "ats_score": ats_score,
            "quality_score": analysis.get("quality_score", 0),
            "word_count": analysis.get("word_count", 0),
            "missing_skill_count": len(missing_skills),
            "missing_skills": missing_skills,
            "has_email": analysis.get("email_found", False),
            "has_phone": analysis.get("phone_found", False),
            "has_linkedin": analysis.get("linkedin_found", False),
            "has_github": analysis.get("github_found", False),
        }

    def interview_tips(self, ats_score):
        """
        Returns a list of tip strings based on the overall ATS score.
        """

        tips = []

        if ats_score >= 85:
            tips.append("Your resume is strong. Focus interview prep on behavioral questions.")
            tips.append("Prepare specific, quantified stories for each project listed.")
        elif ats_score >= 70:
            tips.append("Review the missing skills section and be ready to discuss related experience.")
            tips.append("Practice explaining your projects clearly and concisely.")
        elif ats_score >= 50:
            tips.append("Tailor your resume further to the job description before applying.")
            tips.append("Fill skill gaps with a short project or certification if possible.")
        else:
            tips.append("Focus on rebuilding resume structure and adding missing sections first.")
            tips.append("Target roles that better match your current skill set while you build up gaps.")

        tips.append("Research the company and role thoroughly before the interview.")

        return tips

    def improvement_score(self, recommendations):
        """
        Returns an integer 0-100 representing how much room for improvement
        remains, based on the number of outstanding recommendations.
        Fewer recommendations -> higher score (closer to fully optimized).
        """

        if not recommendations:
            return 100

        penalty_per_item = 10
        score = 100 - (len(recommendations) * penalty_per_item)

        return max(0, min(100, score))