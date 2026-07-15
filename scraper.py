import time
import csv
import re
import random
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
import concurrent.futures

AGENCY_TYPES = [
    "B2B Lead Generation Agency",
    "Appointment Setting Agency",
    "Cold Email Agency",
    "Sales Development Agency",
    "Outbound Prospecting Agency"
]

COUNTRIES = [
    "USA", "UK", "Canada",
    "United States", "United Kingdom"
]

BLOCKLIST = [
    'clutch.co', 'upcity.com', 'designrush.com', 'goodfirms.co', 'yelp.com',
    'yellowpages.com', 'trustpilot.com', 'g2.com', 'capterra.com', 'glassdoor.com',
    'linkedin.com', 'facebook.com', 'twitter.com', 'instagram.com', 'youtube.com',
    'sortlist.com', 'themanifest.com', 'expertise.com', 'bbb.org', 'foursquare.com',
    'zoominfo.com', 'apollo.io', 'crunchbase.com', 'medium.com', 'quora.com',
    'reddit.com', 'pinterest.com', 'tiktok.com', 'vimeo.com', 'behance.net',
    'dribbble.com', 'github.com', 'stackoverflow.com', 'angel.co', 'producthunt.com',
    'techcrunch.com', 'forbes.com', 'bloomberg.com', 'wsj.com', 'nytimes.com',
    'wikipedia.org', 'wordpress.com', 'blogspot.com', 'wix.com', 'weebly.com',
    'squarespace.com', 'godaddy.com', 'bluehost.com', 'hostgator.com', 'siteground.com',
    'shopify.com', 'bigcommerce.com', 'woocommerce.com', 'magento.com', 'prestashop.com',
    'opencart.com', 'oscommerce.com', 'zen-cart.com', 'virtuemart.net', 'volusion.com',
    'similarweb.com', 'ahrefs.com', 'semrush.com', 'moz.com', 'alexa.com',
    'majestic.com', 'buzzsumo.com', 'sproutsocial.com', 'hootsuite.com', 'buffer.com',
    'later.com', 'hubspot.com', 'salesforce.com', 'marketo.com', 'pardot.com',
    'mailchimp.com', 'constantcontact.com', 'aweber.com', 'getresponse.com', 'activecampaign.com',
    'infusionsoft.com', 'ontraport.com', 'convertkit.com', 'drip.com', 'mailerlite.com',
    'sendgrid.com', 'mailgun.com', 'postmarkapp.com', 'sparkpost.com', 'mandrill.com',
    'amazon.com', 'ebay.com', 'etsy.com', 'walmart.com', 'target.com',
    'bestbuy.com', 'homedepot.com', 'lowes.com', 'macys.com', 'nordstrom.com',
    'seamless.com', 'grubhub.com', 'doordash.com', 'ubereats.com', 'postmates.com',
    'instacart.com', 'shipt.com', 'freshdirect.com', 'peapod.com', 'amazonfresh.com'
]

def get_base_url(url):
    try:
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}"
    except:
        return ""

def is_valid_agency_domain(url):
    base_url = get_base_url(url)
    if not base_url:
        return False
    domain = urlparse(base_url).netloc.lower()
    if domain.startswith('www.'):
        domain = domain[4:]
    for blocked in BLOCKLIST:
        if blocked in domain:
            return False
    return True

def generate_queries():
    queries = []
    for agency in AGENCY_TYPES:
        for country in COUNTRIES:
            queries.append(f'"{agency}" {country}')
            queries.append(f'{agency} {country} contact')
    return queries

def fetch_page(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        response = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        if response.status_code == 200:
            return response.text
    except Exception as e:
        print(f"Error fetching {url}: {e}")
    return None

def find_contact_page(html, base_url):
    if not html:
        return None
    soup = BeautifulSoup(html, 'html.parser')
    for a in soup.find_all('a', href=True):
        href = a['href']
        text = a.get_text().lower()
        if 'contact' in text or 'contact' in href.lower() or 'about' in href.lower():
            if href.startswith('http'):
                if base_url in href:
                    return href
            elif href.startswith('/'):
                return f"{base_url}{href}"
            else:
                return f"{base_url}/{href}"
    return None

def extract_emails(html, domain):
    if not html:
        return []
    emails = set()
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    found = re.findall(email_pattern, html)
    domain_suffix = ""
    if domain:
        parsed_domain = urlparse(domain).netloc.lower()
        if parsed_domain.startswith('www.'):
            parsed_domain = parsed_domain[4:]
        domain_suffix = parsed_domain
    for e in found:
        e = e.lower()
        if e.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.js', '.css', '.pdf')):
            continue
        if 'u003e' in e:
            e = e.replace('u003e', '')
        if e.endswith('@gmail.com') or (domain_suffix and e.endswith(f"@{domain_suffix}")):
            emails.add(e)
    return list(emails)

def extract_linkedin(html):
    if not html:
        return ""
    soup = BeautifulSoup(html, 'html.parser')
    for a in soup.find_all('a', href=True):
        href = a['href']
        if 'linkedin.com/company/' in href.lower():
            return href
    return ""

def process_and_save(item):
    base_url, country_match = item
    rows = []
    try:
        print(f"Processing: {base_url}")
        html = fetch_page(base_url)
        if not html:
            return rows
        soup = BeautifulSoup(html, 'html.parser')
        title = soup.title.string if soup.title else ""
        name = title.split('-')[0].split('|')[0].strip() if title else urlparse(base_url).netloc.replace('www.', '')

        linkedin_url = extract_linkedin(html)
        emails = extract_emails(html, base_url)

        contact_url = find_contact_page(html, base_url)
        if contact_url and contact_url != base_url:
            contact_html = fetch_page(contact_url)
            if contact_html:
                emails.extend(extract_emails(contact_html, base_url))
                if not linkedin_url:
                    linkedin_url = extract_linkedin(contact_html)
        emails = list(set(emails))
        for email in emails:
            rows.append([name, base_url, email, contact_url or base_url, country_match, linkedin_url])
    except Exception as e:
        pass
    return rows

def search_agencies():
    queries = generate_queries()
    discovered_urls = set()

    with open('agencies_raw.csv', 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Agency Name', 'Website', 'Contact Email', 'Contact Page URL', 'Country', 'LinkedIn Company URL'])

    expanded_queries = []
    for q in queries:
        expanded_queries.append(q)
        expanded_queries.append(f"{q} top")
        expanded_queries.append(f"{q} best")
        expanded_queries.append(f"{q} list")
        expanded_queries.append(f"{q} services")
        expanded_queries.append(f"{q} companies")
        expanded_queries.append(f"{q} experts")
        expanded_queries.append(f"{q} firms")
        expanded_queries.append(f"{q} agency site:clutch.co/profile")
        expanded_queries.append(f"{q} site:designrush.com/agency/profile")
        expanded_queries.append(f"{q} site:upcity.com/profiles")

    def fetch_search_results(query):
        print(f"Searching for: {query}")
        for attempt in range(2):
            try:
                with DDGS(timeout=10) as ddgs:
                    results = ddgs.text(query, max_results=20)
                    if not results:
                        print(f"No results found for {query}")
                        return []
                    return list(results)
            except Exception as e:
                print(f"Retry {attempt+1} during search for {query}: {e}")
                time.sleep(random.uniform(1, 3))
        return []

    all_results = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        for q_idx, query in enumerate(expanded_queries):
            res = fetch_search_results(query)
            if res:
                time.sleep(2)
            country_match = next((c for c in COUNTRIES if c in query), "Unknown")

            urls_to_process = []
            for r in res:
                url = r.get('href', '')
                if url and is_valid_agency_domain(url):
                    base_url = get_base_url(url)
                    if base_url not in discovered_urls:
                        discovered_urls.add(base_url)
                        urls_to_process.append((base_url, country_match))
                        all_results.append(base_url)

            if urls_to_process:
                for rows in executor.map(process_and_save, urls_to_process):
                    if rows:
                        with open('agencies_raw.csv', 'a', newline='', encoding='utf-8') as f:
                            writer = csv.writer(f)
                            for row in rows:
                                writer.writerow(row)

            time.sleep(random.uniform(2, 5))

            if len(all_results) > 2000 or (len(all_results) > 500 and q_idx > 40):
                print("Collected a large number of URLs to process. Stopping search.")
                break

    print(f"Finished searching and processing.")
    return list(discovered_urls)

if __name__ == "__main__":
    import os
    if os.path.exists('agencies_raw.csv'):
        os.remove('agencies_raw.csv')
    urls = search_agencies()
    print(f"Total processed unique URLs: {len(urls)}")
