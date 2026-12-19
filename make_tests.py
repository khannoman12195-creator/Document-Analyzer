import os, shutil

os.makedirs("uploads", exist_ok=True)

open("uploads/test.txt", "w", encoding="utf-8").write("This is a plain text test file.")
open("uploads/test.csv", "w", encoding="utf-8").write("a,b")

pdf_source = r"C:\Users\hp\Downloads\college_rules_test.pdf"
if os.path.exists(pdf_source):
    shutil.copy(pdf_source, "uploads/test.pdf")
else:
    print("PDF Downloads me nahi mili, abhi skip")

print("uploads me hai:", os.listdir("uploads"))