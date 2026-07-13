import json
import csv

with open('agency_final.json') as f:
    agencies = json.load(f)

# filter dummy emails
dummy_emails = ['user@domain.com', 'email@example.com', 'name@example.com']
filtered = []
seen = set()

for a in agencies:
    if a['Public Business Email'].lower() not in dummy_emails:
        # unique by company name or website
        identifier = a['Company Name'].lower()
        if identifier not in seen:
            seen.add(identifier)
            filtered.append(a)

print(f"Total valid unique agencies: {len(filtered)}")

# Ensure we have at least 200... wait, we only have 156 total. We need more!
