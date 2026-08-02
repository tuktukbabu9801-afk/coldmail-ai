import csv
import re
import urllib.parse
from bs4 import BeautifulSoup
import requests
from ddgs import DDGS
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed

TARGET = 250
CSV_FILE = 'business_emails.csv'

# Generate Queries
QUERIES = []

CATEGORIES = [
    '"Herbal Shop"',
    '"Natural Wellness"',
    '"Garden Center"',
    '"Seed Store"',
    '"Health Food Store"',
    '"Organic Market"',
    '"Herbal Apothecary"',
    '"Medicinal Herbs"',
    '"Plant Nursery"',
    '"Organic Store"',
    '"Holistic Wellness Store"',
    '"Natural Supplement Store"',
    '"Medicinal Herb Farm"',
    '"Botanical Garden"'
]

STATES = [
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"
]

for state in STATES:
    for cat in CATEGORIES:
        QUERIES.append(f'{cat} "Contact" {state}')


BLOCKLIST = [
    'yellowpages.com', 'yelp.com', 'clutch.co', 'facebook.com', 'instagram.com',
    'twitter.com', 'linkedin.com', 'pinterest.com', 'amazon.com', 'ebay.com',
    'etsy.com', 'bbb.org', 'mapquest.com', 'tripadvisor.com', 'foursquare.com',
    'local.yahoo.com', 'manta.com', 'merchantcircle.com', 'superpages.com',
    'dexknows.com', 'whitepages.com', 'anywho.com', 'citysearch.com',
    'chamberofcommerce.com', 'cylex.us.com', 'justdial.com', 'alignable.com',
    'usda.gov', 'herbfinds.com', 'americanherbalistsguild.com', 'herbsociety.org',
    'wikipedia.org', 'youtube.com', 'tiktok.com', 'apple.com', 'google.com',
    'foxnews.com', 'cnn.com', 'abcnews.go.com', 'cbsnews.com', 'nbcnews.com',
    'news.yahoo.com', 'msn.com', 'fox9.com', 'findhealthclinics.org', 'premium-j.jp',
    'blogspot.com', 'knoji.com', 'topsitessearch.com', 'pdfcoffee.com', 'nytimes.com',
    'csslight.com', 'lehighvalleylive.com', 'companydata.com', 'findhealthstores.com',
    'clickohealth.com', 'davesgarden.com', 'restaurants-world.com', 'worldorgs.com',
    'nurserytrees.com', 'gardencenterguide.com', 'mysite.com', 'medium.com'
]

BAD_EMAILS = ['gmail.com', 'yahoo.com', 'outlook.com', 'aol.com', 'hotmail.com', 'live.com', 'msn.com', 'icloud.com', 'me.com', 'mac.com']

EMAIL_REGEX = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
STATE_REGEX = r'\b(?:AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY)\b'

def is_valid_domain(url):
    try:
        domain = urlparse(url).netloc.lower()
        if domain.startswith('www.'):
            domain = domain[4:]
        for blocked in BLOCKLIST:
            if blocked in domain:
                return False
        return True
    except:
        return False

def is_valid_email(email, domain):
    email = email.lower()
    email_domain = email.split('@')[-1]
    if email_domain in BAD_EMAILS: return False
    if any(email.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.gif', '.webp']): return False
    if len(email) > 60: return False
    if email_domain.endswith('gov') or email_domain.endswith('edu') or email_domain.endswith('tv'): return False
    if 'example.com' in email or 'mysite.com' in email or 'domain.com' in email: return False
    return True

def extract_state(text):
    match = re.search(STATE_REGEX, text)
    return match.group(0) if match else "Unknown"

def process_url(url, title, snippet, seen_domains, seen_emails):
    if not is_valid_domain(url): return None

    domain = urlparse(url).netloc.lower()
    if domain.startswith('www.'): domain = domain[4:]

    if domain in seen_domains: return None

    try:
        response = requests.get(url, timeout=5, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        if response.status_code != 200: return None
        html = response.text
    except:
        return None

    soup = BeautifulSoup(html, 'html.parser')
    text = soup.get_text(separator=' ')

    emails = set()
    for a in soup.find_all('a', href=True):
        if a['href'].startswith('mailto:'):
            email = a['href'].replace('mailto:', '').split('?')[0].strip()
            if '@' in email: emails.add(email)

    found = re.findall(EMAIL_REGEX, text)
    emails.update([e for e in found if not e.startswith('u00')])

    valid_emails = [e for e in emails if is_valid_email(e, domain)]

    best_email = None
    preferred = ['info@', 'contact@', 'sales@', 'support@', 'hello@', 'office@', 'customerservice@']
    for e in valid_emails:
        for p in preferred:
            if e.startswith(p): best_email = e; break
        if best_email: break

    if not best_email:
        for e in valid_emails:
            if e.endswith(domain) or domain in e: best_email = e; break

    if not best_email and valid_emails:
        best_email = valid_emails[0]

    if best_email and best_email.lower() not in seen_emails:
        state = extract_state(text)
        if state == "Unknown": state = extract_state(snippet)

        cat = "Natural Wellness"
        lower_title = title.lower()
        if 'herb' in lower_title: cat = "Herbal Shop"
        elif 'garden' in lower_title: cat = "Garden Center"
        elif 'seed' in lower_title: cat = "Seed Store"
        elif 'health' in lower_title: cat = "Health Food Store"
        elif 'organic' in lower_title: cat = "Organic Store"
        elif 'plant' in lower_title: cat = "Plant Nursery"

        return [title.split('-')[0].split('|')[0].strip(), f"https://{domain}", best_email, cat, "Unknown", state, url], domain, best_email.lower()

    return None

def main():
    collected = []
    seen_domains = set()
    seen_emails = set()

    try:
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                collected.append(row)
                email = row[2]
                url = row[1]
                seen_emails.add(email.lower())
                domain = urlparse(url).netloc.lower()
                if domain.startswith('www.'): domain = domain[4:]
                seen_domains.add(domain)
    except:
        pass

    print(f"Loaded {len(collected)} existing records.")
    ddgs = DDGS()

    for query in QUERIES:
        if len(collected) >= TARGET: break
        print(f"Query: {query}")
        try:
            results = ddgs.text(query, max_results=20)
            if not results: continue

            with ThreadPoolExecutor(max_workers=5) as executor:
                futures = []
                for res in results:
                    url = res.get('href')
                    if url:
                        futures.append(executor.submit(process_url, url, res.get('title',''), res.get('body',''), seen_domains, seen_emails))

                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        row, domain, email = result
                        if domain not in seen_domains and email not in seen_emails:
                            collected.append(row)
                            seen_domains.add(domain)
                            seen_emails.add(email)
                            print(f"  Found: {email} ({len(collected)}/{TARGET})")
                            with open(CSV_FILE, 'a', newline='', encoding='utf-8') as f:
                                csv.writer(f).writerow(row)
                    if len(collected) >= TARGET:
                        break
        except Exception as e:
            pass

if __name__ == '__main__':
    main()
