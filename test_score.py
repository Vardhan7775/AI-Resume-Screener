from scoring import calculate_match_score


resume = """
Python developer with experience in
Machine Learning, SQL, Flask and Data Analysis.
"""

job = """
Looking for Python developer with
Machine Learning and SQL skills.
"""


score = calculate_match_score(
    resume,
    job
)

print("Resume Match Score:", score,"%")