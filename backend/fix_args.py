with open("ingestion/pdf_loader.py", "r", encoding="utf-8") as f:
    content = f.read()

old_func = "def load_pdf_as_chunks(filepath):"
new_func = "def load_pdf_as_chunks(filepath, subject=None, book_name=None):"

content = content.replace(old_func, new_func)

with open("ingestion/pdf_loader.py", "w", encoding="utf-8") as f:
    f.write(content)
print("Fixed! subject and book_name arguments added.")
