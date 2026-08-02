import csv
import re
import time
import urllib.parse
from bs4 import BeautifulSoup
import requests
from ddgs import DDGS
from urllib.parse import urlparse
import sys
import argparse

# Constants
TARGET = 250
CSV_FILE = 'business_emails.csv'
MAX_RESULTS_PER_QUERY = 20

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

for cat in CATEGORIES:
    for state in STATES:
        QUERIES.append(f'{cat} "Contact" {state}')

# Directories memory mentions:
QUERIES.insert(0, '"Herb Society of America Business Directory"')
QUERIES.insert(1, '"American Herbalists Guild Directory"')
QUERIES.insert(2, '"USDA Local Food Directories"')
QUERIES.insert(3, '"HerbFinds USA Herbal Directory"')
QUERIES.insert(4, '"Health Food Stores Directory"')
QUERIES.insert(5, '"USA Garden Centers Directory"')


# Blocklist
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
    'nurserytrees.com', 'gardencenterguide.com', 'mysite.com'
]

BAD_EMAILS = ['gmail.com', 'yahoo.com', 'outlook.com', 'aol.com', 'hotmail.com', 'live.com', 'msn.com', 'icloud.com', 'me.com', 'mac.com']

# Email Regex
EMAIL_REGEX = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
# State extraction regex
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

    if email_domain in BAD_EMAILS:
        return False

    # Check if image extension
    if any(email.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.gif', '.webp']):
        return False

    # Filter common garbage matches
    if len(email) > 60:
        return False

    # Exclude basic dev/news stuff
    if email_domain.endswith('gov') or email_domain.endswith('edu') or email_domain.endswith('tv'):
        return False

    # Exclude common fake/example emails
    if 'example.com' in email or 'mysite.com' in email or 'domain.com' in email:
        return False

    return True

def extract_state(text):
    match = re.search(STATE_REGEX, text)
    if match:
        return match.group(0)
    return "Unknown"

def extract_city(text, state):
    return "Unknown"

def get_page_content(url):
    try:
        response = requests.get(url, timeout=5, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        if response.status_code == 200:
            return response.text
    except:
        pass
    return ""

def find_emails(html, domain):
    soup = BeautifulSoup(html, 'html.parser')
    text = soup.get_text(separator=' ')

    emails = set()
    for a in soup.find_all('a', href=True):
        if a['href'].startswith('mailto:'):
            email = a['href'].replace('mailto:', '').split('?')[0].strip()
            if '@' in email:
                emails.add(email)

    found = re.findall(EMAIL_REGEX, text)
    emails.update([e for e in found if not e.startswith('u00')])

    valid_emails = []
    for e in emails:
        if is_valid_email(e, domain):
            valid_emails.append(e)

    preferred = ['info@', 'contact@', 'sales@', 'support@', 'hello@', 'office@', 'customerservice@']
    for e in valid_emails:
        for p in preferred:
            if e.startswith(p):
                return e, text

    for e in valid_emails:
        if e.endswith(domain) or domain in e:
            return e, text

    if valid_emails:
        return valid_emails[0], text
    return None, text

def main(start_idx=0):
    collected = []
    seen_domains = set()
    seen_emails = set()

    # Reload existing
    try:
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader) # skip header
            for row in reader:
                collected.append(row)
                email = row[2]
                url = row[1]
                seen_emails.add(email.lower())
                domain = urlparse(url).netloc.lower()
                if domain.startswith('www.'):
                    domain = domain[4:]
                seen_domains.add(domain)
        print(f"Loaded {len(collected)} existing records.")
    except:
        with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Business Name', 'Website', 'Email Address', 'Business Category', 'City', 'State', 'Contact Page URL'])

    ddgs = DDGS()

    for i, query in enumerate(QUERIES[start_idx:]):
        if len(collected) >= TARGET:
            break

        print(f"Searching [{i+start_idx}/{len(QUERIES)}]: {query}")
        try:
            results = ddgs.text(query, max_results=MAX_RESULTS_PER_QUERY)
            if not results:
                continue

            for res in results:
                if len(collected) >= TARGET:
                    break

                url = res.get('href')
                title = res.get('title', '')
                snippet = res.get('body', '')

                if not url or not is_valid_domain(url):
                    continue

                domain = urlparse(url).netloc.lower()
                if domain.startswith('www.'):
                    domain = domain[4:]

                if domain in seen_domains:
                    continue

                html = get_page_content(url)
                if not html:
                    continue

                email, full_text = find_emails(html, domain)

                if email and email.lower() not in seen_emails:
                    state = extract_state(full_text)
                    if state == "Unknown":
                        state = extract_state(snippet)

                    cat = "Natural Wellness"
                    lower_title = title.lower()
                    if 'herb' in lower_title: cat = "Herbal Shop"
                    elif 'garden' in lower_title: cat = "Garden Center"
                    elif 'seed' in lower_title: cat = "Seed Store"
                    elif 'health' in lower_title: cat = "Health Food Store"
                    elif 'organic' in lower_title: cat = "Organic Store"
                    elif 'plant' in lower_title: cat = "Plant Nursery"

                    row = [
                        title.split('-')[0].split('|')[0].strip(),
                        f"https://{domain}",
                        email,
                        cat,
                        "Unknown",
                        state,
                        url
                    ]

                    collected.append(row)
                    seen_domains.add(domain)
                    seen_emails.add(email.lower())
                    print(f"    Found: {email} ({len(collected)}/{TARGET})")

                    with open(CSV_FILE, 'a', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        writer.writerow(row)

                time.sleep(0.5)

        except Exception as e:
            print(f"Error on query {query}: {e}")
            time.sleep(2)

    print(f"Finished collecting {len(collected)} emails.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=0)
    args = parser.parse_args()
    main(args.start)
