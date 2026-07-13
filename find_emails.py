import json
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor

with open('agency_websites.json') as f:
    agencies = json.load(f)

# email regex
email_regex = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
# filter out common false positives
bad_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg')

def find_email_and_contact(agency):
    website = agency.get("Website")
    agency['Public Business Email'] = ""
    agency['Contact Page URL'] = ""
    agency['City'] = "Canada" # Default to Canada if city can't be scraped from Clutch
    agency['Services'] = "Digital Marketing"

    if not website:
        return agency

    try:
        res = requests.get(website, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        if res.status_code != 200:
            return agency

        soup = BeautifulSoup(res.text, 'html.parser')

        # Look for contact page link
        contact_page = ""
        for a in soup.find_all('a', href=True):
            if 'contact' in a['href'].lower():
                contact_page = urljoin(website, a['href'])
                agency['Contact Page URL'] = contact_page
                break

        # Look for email on homepage
        emails = set(email_regex.findall(res.text))
        valid_emails = [e for e in emails if not e.lower().endswith(bad_extensions) and not e.startswith('u00')]

        if valid_emails:
            agency['Public Business Email'] = valid_emails[0]
            if not agency['Contact Page URL']:
                agency['Contact Page URL'] = website
            return agency

        # If not found, look on contact page
        if contact_page:
            try:
                res2 = requests.get(contact_page, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
                if res2.status_code == 200:
                    emails2 = set(email_regex.findall(res2.text))
                    valid_emails2 = [e for e in emails2 if not e.lower().endswith(bad_extensions) and not e.startswith('u00')]
                    if valid_emails2:
                        agency['Public Business Email'] = valid_emails2[0]
            except:
                pass

    except Exception as e:
        pass

    return agency

print("Scraping emails...")
with ThreadPoolExecutor(max_workers=10) as executor:
    results = list(executor.map(find_email_and_contact, agencies))

# filter those with emails
valid_agencies = [a for a in results if a.get('Public Business Email')]
print(f"Found {len(valid_agencies)} agencies with emails.")

with open('agency_final.json', 'w') as f:
    json.dump(valid_agencies, f, indent=2)
