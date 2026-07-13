import json
import time
from ddgs import DDGS
from concurrent.futures import ThreadPoolExecutor

queries = [
    "site:clutch.co/profile ecommerce agency toronto",
    "site:clutch.co/profile full service digital agency canada",
    "site:clutch.co/profile pay per click canada",
    "site:clutch.co/profile digital PR canada",
    "site:clutch.co/profile marketing consulting canada",
    "site:clutch.co/profile link building canada",
    "site:clutch.co/profile local seo canada",
    "site:clutch.co/profile cro agency canada"
]

all_urls = set()

def search_ddg(query):
    print(f"Searching: {query}")
    try:
        results = DDGS().text(query, max_results=100)
        urls = [r['href'] for r in results if r['href'].startswith('https://clutch.co/profile/')]
        return urls
    except Exception as e:
        print(f"Error searching {query}: {e}")
        return []

with ThreadPoolExecutor(max_workers=5) as executor:
    for urls in executor.map(search_ddg, queries):
        all_urls.update(urls)

print(f"Found {len(all_urls)} additional unique agency profiles.")

with open('agency_urls_extra.json', 'w') as f:
    json.dump(list(all_urls), f)
