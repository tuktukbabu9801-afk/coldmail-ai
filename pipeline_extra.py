import json
import re
from urllib.parse import urlparse, urljoin
import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from concurrent.futures import ThreadPoolExecutor

email_regex = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
bad_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg')

with open('agency_urls_extra.json') as f:
    urls = json.load(f)

# Load existing to avoid dupes
with open('agency_urls_clean.json') as f:
    existing_urls = set(json.load(f))

new_urls = [u for u in urls if u.split('?')[0].rstrip('/') not in existing_urls]
print(f"Processing {len(new_urls)} new URLs")

def process_agency(url):
    name_slug = url.split('/')[-1].split('?')[0].rstrip('/')
    name = name_slug.replace('-', ' ')
    query = f"{name} digital marketing canada"

    website = ""
    try:
        results = DDGS().text(query, max_results=3)
        for r in results:
            parsed = urlparse(r['href'])
            domain = parsed.netloc.lower()
            if not any(x in domain for x in ['clutch.co', 'upcity.com', 'linkedin.com', 'facebook.com', 'instagram.com', 'twitter.com', 'glassdoor.com', 'yelp.com', 'designrush.com', 'zoominfo.com', 'trustpilot.com', 'bbb.org', 'tiktok.com', 'statista.com', 'crunchbase.com']):
                website = f"{parsed.scheme}://{parsed.netloc}"
                break
    except:
        pass

    agency = {
        "Company Name": name.title(),
        "Clutch Profile URL": url.split('?')[0].rstrip('/'),
        "Website": website,
        "Public Business Email": "",
        "Contact Page URL": "",
        "City": "",
        "Services": "Digital Marketing"
    }

    if not website:
        return agency

    try:
        res = requests.get(website, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        if res.status_code == 200:
            soup = BeautifulSoup(res.text, 'html.parser')
            contact_page = ""
            for a in soup.find_all('a', href=True):
                if 'contact' in a['href'].lower():
                    contact_page = urljoin(website, a['href'])
                    agency['Contact Page URL'] = contact_page
                    break

            emails = set(email_regex.findall(res.text))
            valid_emails = [e for e in emails if not e.lower().endswith(bad_extensions) and not e.startswith('u00')]

            if valid_emails:
                agency['Public Business Email'] = valid_emails[0]
                if not agency['Contact Page URL']:
                    agency['Contact Page URL'] = website
            elif contact_page:
                try:
                    res2 = requests.get(contact_page, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
                    if res2.status_code == 200:
                        emails2 = set(email_regex.findall(res2.text))
                        valid_emails2 = [e for e in emails2 if not e.lower().endswith(bad_extensions) and not e.startswith('u00')]
                        if valid_emails2:
                            agency['Public Business Email'] = valid_emails2[0]
                except:
                    pass
    except:
        pass

    return agency

print("Fetching data for new agencies...")
with ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(process_agency, new_urls))

# load existing final agencies
with open('agency_final.json') as f:
    existing_final = json.load(f)

# append valid new ones
valid_new = [a for a in results if a.get('Public Business Email')]
existing_final.extend(valid_new)

with open('agency_final.json', 'w') as f:
    json.dump(existing_final, f, indent=2)

print(f"Added {len(valid_new)} new valid agencies.")
