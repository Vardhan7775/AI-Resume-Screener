import os
from collections import OrderedDict
from datetime import datetime, timezone

import streamlit as st

from utils.resume_parser import ResumeParser
from utils.resume_editor import ResumeEditor
from utils.resume_sections import split_into_sections, rebuild_text, apply_template
from utils.skills import SkillExtractor
from utils.matcher import ResumeMatcher
from utils.analyzer import ResumeAnalyzer
from utils.section_analyzer import SectionAnalyzer
from utils.optimizer import ResumeOptimizer
from utils.report_generator import ReportGenerator
from utils.job_search import JobSearchClient


st.set_page_config(
    page_title="V IGNITE",
    page_icon="📄",
    layout="wide"
)

# Adzuna credentials are configured once by the site owner in
# .streamlit/secrets.toml, so every visitor automatically gets working
# job listings without needing to enter any API key themselves.
# If secrets.toml doesn't exist at all yet, st.secrets raises rather
# than returning a default, so we fall back to empty strings.
try:
    ADZUNA_APP_ID = st.secrets.get("ADZUNA_APP_ID", "")
    ADZUNA_APP_KEY = st.secrets.get("ADZUNA_APP_KEY", "")
except Exception:
    ADZUNA_APP_ID = ""
    ADZUNA_APP_KEY = ""


# ----------------------------------------------------------------------
# Visual polish: custom CSS on top of the theme in .streamlit/config.toml
# ----------------------------------------------------------------------
st.markdown(
    """
    <style>
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1100px;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        h1, h2, h3 {
            font-weight: 700;
            letter-spacing: -0.01em;
            color: #E2E8F0;
        }

        div.stButton > button {
            border-radius: 8px;
            font-weight: 600;
            padding: 0.5rem 1.2rem;
            transition: all 0.15s ease;
            border: 1px solid #334155;
        }

        div.stButton > button:hover {
            transform: translateY(-1px);
            border-color: #38BDF8;
            color: #38BDF8;
        }

        div[data-testid="stMetric"] {
            background-color: #1E293B;
            border-radius: 10px;
            padding: 14px 16px;
            border: 1px solid #334155;
        }

        div[data-testid="stExpander"] {
            border-radius: 10px;
            border: 1px solid #334155;
            background-color: #1E293B;
        }

        div[data-testid="stFileUploader"] {
            border-radius: 10px;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 8px 8px 0 0;
            padding: 10px 22px;
            font-weight: 600;
            color: #94A3B8;
        }

        .stTabs [aria-selected="true"] {
            background-color: rgba(56, 189, 248, 0.12);
            color: #38BDF8 !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 12px;
            border-color: #334155;
        }

        hr {
            margin: 1.5rem 0;
            border-color: #334155;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# ----------------------------------------------------------------------
# Hero section
# ----------------------------------------------------------------------
st.markdown(
    "<h1 style='text-align:center; margin-bottom:0.2rem;'>📄 V IGNITE</h1>"
    "<p style='text-align:center; color:#94A3B8; font-size:1.05rem; margin-top:0;'>"
    "Upload your resume, get instant ATS insights, and discover jobs posted "
    "in the last 24 hours."
    "</p>",
    unsafe_allow_html=True
)

st.write("")

with st.container(border=True):
    uploaded_file = st.file_uploader(
        "📤 Upload your resume",
        type=["pdf", "docx", "txt"],
        help="PDF, DOCX, or TXT"
    )


if uploaded_file:

    os.makedirs("uploads", exist_ok=True)

    file_path = os.path.join("uploads", uploaded_file.name)

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    parser = ResumeParser()
    visible_text, links_text = parser.extract_parts(file_path)
    resume_text = (visible_text + "\n" + links_text).strip()

    if parser.is_resume_empty(resume_text):
        st.error("Unable to extract resume text.")
        st.stop()

    st.success("Resume uploaded successfully.")

    header_block, detected_sections = split_into_sections(visible_text)
    template_sections, other_sections = apply_template(detected_sections)

    extractor = SkillExtractor()
    analyzer = ResumeAnalyzer()

    tab_edit, tab_analysis, tab_jobs = st.tabs([
        "✏️  Edit Resume",
        "📊  ATS Analysis",
        "🇮🇳  Job Applications",
    ])

    # ====================================================================
    # TAB 1 — EDIT RESUME
    # ====================================================================
    with tab_edit:

        st.caption(
            "Each section below is editable on its own — change only what "
            "you want. Everything else stays exactly as extracted. The "
            "analysis and job matching automatically reflect your edits."
        )

        edited_header = st.text_area(
            "Name & Contact Line",
            value=header_block,
            height=80,
            key="edit_header_block"
        )

        edited_sections = OrderedDict()

        # Always show these 5 sections, in this order, for every resume —
        # empty ones just get a placeholder hint instead of disappearing.
        PLACEHOLDER_HINTS = {
            "Professional Summary": "e.g. A short 2-3 line summary of who you are and what you're looking for.",
            "Skills": "e.g. Programming Languages: Python, SQL",
            "Projects": "e.g. Project Name | Tech Used | Report link\n• What you built and the impact.",
            "Education": "e.g. 2021 - 2025  B.Tech, Computer Science — Your University",
            "Certifications": "e.g. Certification Name — Issuing Platform",
        }

        for section_title in template_sections:
            with st.expander(section_title, expanded=True):
                edited_sections[section_title] = st.text_area(
                    section_title,
                    value=template_sections[section_title],
                    height=150,
                    key=f"edit_template_{section_title}",
                    placeholder=PLACEHOLDER_HINTS.get(section_title, ""),
                    label_visibility="collapsed"
                )

        with st.expander("➕ Additional Section (optional)", expanded=False):
            extra_section_title = st.text_input(
                "Section title (e.g. Achievements, Languages)",
                key="edit_extra_title"
            )
            extra_section_content = st.text_area(
                "Content",
                height=100,
                key="edit_extra_content"
            )

        if extra_section_title.strip() and extra_section_content.strip():
            edited_sections[extra_section_title.strip()] = extra_section_content

        resume_text = rebuild_text(edited_header, edited_sections)
        resume_text = (resume_text + "\n" + links_text).strip()

        edit_col1, edit_col2, edit_col3 = st.columns(3)

        with edit_col1:
            if st.button("🔄 Apply Edits & Re-analyze", use_container_width=True):
                st.success("Edited version applied — check the ATS Analysis tab.")

        with edit_col2:
            if st.button("✨ AI Rewrite Entire Resume", use_container_width=True):

                if not ANTHROPIC_API_KEY:
                    st.warning(
                        "AI rewriting isn't configured for this site yet. "
                        "(Site owner: add ANTHROPIC_API_KEY to "
                        ".streamlit/secrets.toml.)"
                    )
                else:
                    try:
                        with st.spinner("Rewriting your resume with AI..."):
                            ai_editor = AIResumeEditor(ANTHROPIC_API_KEY)
                            new_header, new_sections = ai_editor.rewrite_resume(
                                edited_header,
                                edited_sections
                            )

                        st.session_state["edit_header_block"] = new_header

                        for title in template_sections:
                            if title in new_sections:
                                st.session_state[f"edit_template_{title}"] = new_sections[title]

                        st.success(
                            "Resume rewritten by AI — review the updated "
                            "sections above before continuing."
                        )
                        st.rerun()

                    except Exception:
                        st.error(
                            "AI rewrite failed. Check your Anthropic API "
                            "key, or try again in a moment."
                        )

        with edit_col3:
            if st.button("📥 Export Edited Resume as PDF", use_container_width=True):
                editor = ResumeEditor()
                edited_pdf_path = editor.sections_to_pdf(
                    edited_header,
                    edited_sections,
                    os.path.join("uploads", "edited_resume.pdf")
                )

                with open(edited_pdf_path, "rb") as f:
                    st.download_button(
                        label="Download Edited Resume PDF",
                        data=f,
                        file_name="edited_resume.pdf",
                        mime="application/pdf"
                    )

        if parser.is_resume_empty(resume_text):
            st.error("Resume text is empty. Add some content before continuing.")
            st.stop()

        st.divider()

        stats = parser.get_resume_statistics(resume_text)

        col1, col2, col3 = st.columns(3)
        col1.metric("Words", stats["words"])
        col2.metric("Lines", stats["lines"])
        col3.metric("Characters", stats["characters"])

        resume_skills = extractor.extract(resume_text)
        categories = extractor.category_wise_skills(resume_skills)

        st.subheader("Skill Categories")

        for category, values in categories.items():
            if values:
                st.write(f"**{category}:** {', '.join(values)}")

    analysis = analyzer.analyze(resume_text)

    # ====================================================================
    # TAB 2 — ATS ANALYSIS
    # ====================================================================
    with tab_analysis:

        job_description = st.text_area(
            "Paste Job Description",
            height=200
        )

        if not job_description.strip():
            st.info("Paste a job description above to see your ATS match analysis.")
        else:

            matcher = ResumeMatcher()
            job_skills = extractor.extract(job_description)

            result = matcher.overall_result(
                resume_text,
                job_description,
                resume_skills,
                job_skills
            )

            st.header("ATS Analysis")

            c1, c2, c3 = st.columns(3)
            c1.metric("ATS Score", f"{result['ats_score']}%")
            c2.metric("Resume Grade", result["grade"])
            c3.metric("Interview Readiness", result["interview"])

            st.progress(int(result["ats_score"]))

            st.subheader("Similarity Score")
            st.info(f"{result['similarity']}%")

            st.subheader("Skill Match Score")
            st.info(f"{result['skill_score']}%")

            st.subheader("Matched Skills")

            if result["matched"]:
                st.success(", ".join(result["matched"]))
            else:
                st.warning("No matching skills found.")

            st.subheader("Missing Skills")

            if result["missing"]:
                st.error(", ".join(result["missing"]))
            else:
                st.success("No missing skills.")

            section = SectionAnalyzer()
            section_result = section.analyze(resume_text)

            st.header("Resume Sections")

            left, right = st.columns(2)

            with left:
                st.success("Found Sections")
                for sec in section_result["found_sections"]:
                    st.markdown(f"✅ {sec}")

            with right:
                st.error("Missing Sections")
                if section_result["missing_sections"]:
                    for sec in section_result["missing_sections"]:
                        st.markdown(f"❌ {sec}")
                else:
                    st.markdown("None — all key sections present.")

            st.metric("Section Score", f"{section_result['section_score']}%")

            if section_result["suggestions"]:
                st.subheader("Section Suggestions")
                for suggestion in section_result["suggestions"]:
                    st.info(suggestion)

            optimizer = ResumeOptimizer()

            recommendations = optimizer.optimize(analysis, result["missing"])
            strengths = optimizer.resume_strengths(analysis)
            summary = optimizer.generate_summary(
                analysis,
                result["ats_score"],
                result["missing"]
            )
            interview_tips = optimizer.interview_tips(result["ats_score"])

            st.header("Resume Summary")

            s1, s2, s3 = st.columns(3)
            s1.metric("ATS Score", f"{summary['ats_score']}%")
            s2.metric("Quality Score", summary["quality_score"])
            s3.metric("Word Count", summary["word_count"])

            contact_flags = {
                "Email": summary["has_email"],
                "Phone": summary["has_phone"],
                "LinkedIn": summary["has_linkedin"],
                "GitHub": summary["has_github"],
            }

            contact_cols = st.columns(4)
            for col, (label, found) in zip(contact_cols, contact_flags.items()):
                col.markdown(f"{'✅' if found else '❌'} {label}")

            if summary["missing_skills"]:
                st.markdown(
                    f"**Missing skills ({summary['missing_skill_count']}):** "
                    + ", ".join(summary["missing_skills"])
                )
            else:
                st.markdown("**Missing skills:** None")

            st.header("Resume Strengths")

            if strengths:
                for item in strengths:
                    st.success(item)

            st.header("AI Recommendations")

            for item in recommendations["recommendations"]:
                st.warning(item)

            st.header("Interview Tips")

            for tip in interview_tips:
                st.info(tip)

            st.header("Generated Report")
            st.write("Your full PDF report is ready below.")

            generator = ReportGenerator()

            report_data = generator.build_report_data(
                result["ats_score"],
                result["grade"],
                result["similarity"],
                result["skill_score"],
                result["matched"],
                result["missing"],
                analysis,
                section_result,
                recommendations
            )

            report_path = generator.create_report(report_data, "resume_report.pdf")

            with open(report_path, "rb") as pdf:
                st.download_button(
                    label="Download PDF Report",
                    data=pdf,
                    file_name="resume_report.pdf",
                    mime="application/pdf"
                )

            improvement = optimizer.improvement_score(recommendations["recommendations"])

            st.header("Improvement Score")
            st.metric("Improvement Score", f"{improvement}%")
            st.progress(improvement)

            st.header("Resume Statistics")

            stat_col1, stat_col2 = st.columns(2)

            with stat_col1:
                st.metric("Detected Skills", len(resume_skills))
                st.metric("Matched Skills", len(result["matched"]))
                st.metric("Missing Skills", len(result["missing"]))

            with stat_col2:
                st.metric("Resume Words", analysis["word_count"])
                st.metric("Quality Score", analysis["quality_score"])
                st.metric("Section Score", section_result["section_score"])

            st.success(f"Final Resume Grade: {result['grade']}")

            st.balloons()

    # ====================================================================
    # TAB 3 — JOB APPLICATIONS
    # ====================================================================
    with tab_jobs:

        st.header("🇮🇳 Job Applications (Posted in Last 24 Hours)")
        st.caption(
            "Leave keywords blank to see every job posted in the last 24 "
            "hours, regardless of how well it matches your resume — the "
            "match score below is just a guide, not a filter."
        )

        job_col1, job_col2 = st.columns(2)

        with job_col1:
            job_keywords = st.text_input(
                "Job title / keywords (optional — narrows the search)",
                value="",
                key="job_keywords"
            )

        with job_col2:
            job_location = st.text_input(
                "City in India (optional)",
                key="job_location"
            )

        if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
            st.info(
                "Job listings aren't configured for this site yet. "
                "(Site owner: add ADZUNA_APP_ID / ADZUNA_APP_KEY to "
                ".streamlit/secrets.toml.)"
            )
        else:
            try:
                job_client = JobSearchClient(ADZUNA_APP_ID, ADZUNA_APP_KEY, country="in")

                upload_time = datetime.now(timezone.utc)

                raw_jobs = job_client.search_recent_jobs(
                    keywords=job_keywords,
                    location=job_location,
                    max_days_old=1
                )

                recent_jobs = job_client.filter_within_last_24_hours(
                    raw_jobs,
                    reference_time=upload_time
                )

                if not recent_jobs:
                    st.info("No jobs found posted in the last 24 hours for this search.")
                else:
                    job_matcher = ResumeMatcher()

                    scored_jobs = []

                    for raw_job in recent_jobs:

                        job = job_client.format_job(raw_job)

                        job_text = f"{job['title']} {job['description']}".strip()

                        if not job_text:
                            job["match_score"] = 0
                        else:
                            try:
                                job_skills_for_match = extractor.extract(job_text)
                                match_result = job_matcher.overall_result(
                                    resume_text,
                                    job_text,
                                    resume_skills,
                                    job_skills_for_match
                                )
                                job["match_score"] = match_result["ats_score"]
                            except Exception:
                                job["match_score"] = 0

                        scored_jobs.append(job)

                    scored_jobs.sort(key=lambda j: j["match_score"], reverse=True)

                    st.success(
                        f"Found {len(scored_jobs)} job(s) posted in the last 24 hours, "
                        "ranked by match to your resume."
                    )

                    for job in scored_jobs:

                        with st.container(border=True):

                            info_col, score_col = st.columns([4, 1])

                            with info_col:
                                st.markdown(f"**[{job['title']}]({job['url']})**")
                                st.caption(f"{job['company']} — {job['location']}")

                                if job["salary_min"] or job["salary_max"]:
                                    st.caption(
                                        f"₹{job['salary_min'] or '?'} - ₹{job['salary_max'] or '?'}"
                                    )

                            with score_col:
                                score = job["match_score"]

                                if score >= 70:
                                    st.success(f"{score}% match")
                                elif score >= 40:
                                    st.warning(f"{score}% match")
                                else:
                                    st.error(f"{score}% match")

            except Exception:
                st.error(
                    "Couldn't fetch job listings. Check your Adzuna "
                    "credentials, or try again in a moment."
                )

else:
    st.info("👆 Upload a resume above to get started.")


st.markdown("---")

st.markdown(
    "<center><h5 style='color:#9CA3AF;'>V IGNITE</h5></center>",
    unsafe_allow_html=True
)