import json
import csv
from urllib.parse import urlparse

with open('agency_final.json') as f:
    agencies = json.load(f)

dummy_emails = [
    'user@domain.com', 'email@example.com', 'name@example.com', 'example@example.com',
    'you@example.com', 'you@company.com', 'info@example.com', 'test@test.com', 'test@example.com'
]
bad_domains = [
    'statista.com', 'crunchbase.com', 'bbb.org', 'scribd.com', 'wikipedia.org',
    'clutch.co', 'upcity.com', 'linkedin.com', 'facebook.com', 'instagram.com',
    'twitter.com', 'glassdoor.com', 'yelp.com', 'designrush.com', 'zoominfo.com',
    'trustpilot.com', 'tiktok.com'
]

filtered = []
seen = set()

for a in agencies:
    email = a['Public Business Email'].lower()
    website = a.get('Website', '')
    domain = urlparse(website).netloc.lower()

    # filter bad emails
    if email in dummy_emails or 'sentry.io' in email or 'w3.org' in email or 'example.com' in email:
        continue

    # filter bad domains
    if any(bd in domain for bd in bad_domains):
        continue

    identifier = a['Company Name'].lower()
    if identifier not in seen:
        seen.add(identifier)

        # fix city to be blank since we couldn't scrape it, 'Canada' is country
        a['City'] = ''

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
