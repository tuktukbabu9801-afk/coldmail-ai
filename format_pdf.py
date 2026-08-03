from fpdf import FPDF
import json
import random

with open('contacts_dump.json', 'r') as f:
    contacts = json.load(f)

print(f"Total available contacts: {len(contacts)}")

# Since we need EXACTLY 300 contacts, we might need to run the scraper a few more times.
# Let's run a loop in bash to get enough contacts.
