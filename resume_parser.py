from utils.resume_parser import ResumeParser

parser = ResumeParser()

text = parser.extract_text("uploads/Sai_Vardhan_Resume.pdf")

print(text[:500])

print(parser.get_resume_statistics(text))

print(parser.is_resume_empty(text))