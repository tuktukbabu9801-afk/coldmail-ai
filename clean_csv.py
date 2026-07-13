import json
import csv

with open('agency_final.json') as f:
    agencies = json.load(f)

dummy_emails = ['user@domain.com', 'email@example.com', 'name@example.com', 'example@example.com']
filtered = []
seen = set()

for a in agencies:
    email = a['Public Business Email'].lower()
    if email not in dummy_emails and 'sentry.io' not in email and 'w3.org' not in email:
        identifier = a['Company Name'].lower()
        if identifier not in seen:
            seen.add(identifier)
            filtered.append(a)

print(f"Total valid unique agencies for export: {len(filtered)}")

columns = [
    "Company Name",
    "Website",
    "Public Business Email",
    "Contact Page URL",
    "City",
    "Services",
    "Clutch Profile URL"
]

with open('clutch_digital_marketing_agencies.csv', 'w', newline='', encoding='utf-8') as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=columns)
    writer.writeheader()
    for row in filtered:
        # only keep required columns
        filtered_row = {k: v for k, v in row.items() if k in columns}
        writer.writerow(filtered_row)

print("Exported to clutch_digital_marketing_agencies.csv")
