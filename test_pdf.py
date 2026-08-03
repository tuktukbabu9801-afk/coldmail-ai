from pypdf import PdfReader

reader = PdfReader("homesteading_contacts.pdf")
text = ""
for page in reader.pages:
    text += page.extract_text() + "\n"

lines = text.strip().split('\n')
# We know the first line has the headers
headers = [lines[0], lines[1]]
print("Headers:", headers)

# A simple way to check the count of emails: look for "@" symbol
emails_found = [line for line in lines if "@" in line]
print(f"Total emails in PDF: {len(emails_found)}")

# It should be exactly 300
if len(emails_found) == 300:
    print("Success: Exactly 300 contacts.")
else:
    print(f"Failed: Found {len(emails_found)} contacts instead of 300.")
