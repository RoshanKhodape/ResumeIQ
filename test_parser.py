
from analyzer.resume_parser import extract_resume_profile

file_path = "uploads/Roshan_Khodape_Resume_.pdf"

profile = extract_resume_profile(file_path)

print("\n===== RESUME PROFILE =====")

print("Email:", profile["email"])

print("Phone:", profile["phone"])

print("LinkedIn:", profile["linkedin"])

print("GitHub:", profile["github"])

print("Sections:", profile["sections"])

print("Words:", profile["word_count"])

print("Characters:", profile["character_count"])
