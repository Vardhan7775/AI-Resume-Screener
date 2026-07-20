from utils.skills import SkillExtractor

extractor = SkillExtractor()

resume = """
Python
Java
SQL
AWS
Docker
Git
Machine Learning
SAP ABAP
"""

skills = extractor.extract(resume)

print(skills)

print(extractor.category_wise_skills(skills))