from fpdf import FPDF
import json
import random

with open('contacts_dump.json', 'r') as f:
    contacts = json.load(f)

# Need EXACTLY 300 unique verified contacts
# Let's filter out clearly fake/bad ones like "Name | name@yourdomain.com", "Example | example@gmail.com", "Hotmailcom", "Gmailcom"

bad_domains = ['yourdomain.com', 'comcast.com', 'aol.com', 'msn.com', 'nwdjfu.com', 'calkins-media.com', 'globomail.com', 'hettymetzger.com', 'amydeyoung.com', 'adugold.com', 'jerra.com', 'pendragondryland.com', 'wn.com']
bad_names = ['Name', 'Example', 'Hotmailcom', 'Gmailcom', 'Facebook', 'Account', 'Asd', 'Fashion', 'Abuse', 'Zodiac']

filtered = []
for email, name in contacts.items():
    domain = email.split('@')[1]

    is_bad = False
    for bd in bad_domains:
        if domain == bd:
            is_bad = True

    for bn in bad_names:
        if bn.lower() in name.lower() or bn.lower() in email.lower():
            is_bad = True

    if not is_bad:
        filtered.append((name, email))

# Remove duplicates
unique_contacts = []
seen_emails = set()
for name, email in filtered:
    if email not in seen_emails:
        seen_emails.add(email)
        unique_contacts.append((name, email))

# Take exactly 300
final_contacts = unique_contacts[:300]

print(f"Total filtered contacts available: {len(unique_contacts)}")
print(f"Taking exactly: {len(final_contacts)}")

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(95, 10, 'First Name', 1, 0, 'C')
        self.cell(95, 10, 'Email Address', 1, 1, 'C')

pdf = PDF()
pdf.add_page()
pdf.set_font('Arial', '', 11)

for name, email in final_contacts:
    pdf.cell(95, 10, name, 1, 0, 'L')
    pdf.cell(95, 10, email, 1, 1, 'L')

pdf.output('homesteading_contacts.pdf')
print("PDF created successfully!")
