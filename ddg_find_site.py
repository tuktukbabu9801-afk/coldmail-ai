from ddgs import DDGS
import json
import re
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor

with open('agency_urls_clean.json') as f:
    urls = json.load(f)

agency_data = []

def search_agency_site(url):
    name_slug = url.split('/')[-1]
    name = name_slug.replace('-', ' ')
    query = f"{name} digital marketing canada"

    website = ""
    try:
        results = DDGS().text(query, max_results=3)
        for r in results:
            parsed = urlparse(r['href'])
            domain = parsed.netloc.lower()
            if not any(x in domain for x in ['clutch.co', 'upcity.com', 'linkedin.com', 'facebook.com', 'instagram.com', 'twitter.com', 'glassdoor.com', 'yelp.com', 'designrush.com', 'zoominfo.com', 'trustpilot.com']):
                website = f"{parsed.scheme}://{parsed.netloc}"
                break
    except Exception as e:
        pass

    return {
        "Company Name": name.title(),
        "Clutch Profile URL": url,
        "Website": website
    }

print("Fetching websites...")
with ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(search_agency_site, urls))

with open('agency_websites.json', 'w') as f:
    json.dump(results, f, indent=2)

print(f"Processed {len(results)} agencies.")
