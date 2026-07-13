import json
import time
from ddgs import DDGS
from concurrent.futures import ThreadPoolExecutor

queries = [
    "site:clutch.co/profile digital marketing canada",
    "site:clutch.co/profile seo canada",
    "site:clutch.co/profile social media marketing canada",
    "site:clutch.co/profile digital strategy canada",
    "site:clutch.co/profile ppc canada",
    "site:clutch.co/profile content marketing canada",
    "site:clutch.co/profile email marketing canada",
    "site:clutch.co/profile marketing strategy canada",
    "site:clutch.co/profile web design canada",
    "site:clutch.co/profile advertising canada",
    "site:clutch.co/profile inbound marketing canada",
    "site:clutch.co/profile public relations canada",
    "site:clutch.co/profile search engine optimization toronto",
    "site:clutch.co/profile digital marketing vancouver",
    "site:clutch.co/profile seo montreal",
    "site:clutch.co/profile digital marketing calgary",
    "site:clutch.co/profile digital marketing ottawa",
    "site:clutch.co/profile digital marketing edmonton"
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

print(f"Found {len(all_urls)} unique agency profiles.")

with open('agency_urls.json', 'w') as f:
    json.dump(list(all_urls), f)

more_queries = [
    "site:clutch.co/profile web development canada",
    "site:clutch.co/profile branding canada",
    "site:clutch.co/profile conversion optimization canada",
    "site:clutch.co/profile ecommerce marketing canada",
    "site:clutch.co/profile affiliate marketing canada",
    "site:clutch.co/profile event marketing canada",
    "site:clutch.co/profile direct marketing canada",
    "site:clutch.co/profile mobile marketing canada",
    "site:clutch.co/profile b2b marketing canada",
    "site:clutch.co/profile lead generation canada",
    "site:clutch.co/profile market research canada",
    "site:clutch.co/profile out of home design canada",
    "site:clutch.co/profile digital marketing halifax",
    "site:clutch.co/profile digital marketing winnipeg",
    "site:clutch.co/profile digital marketing victoria",
    "site:clutch.co/profile seo quebec",
    "site:clutch.co/profile digital marketing ontario",
    "site:clutch.co/profile digital marketing british columbia",
    "site:clutch.co/profile digital marketing alberta",
    "site:clutch.co/profile digital marketing saskatchewan",
    "site:clutch.co/profile digital marketing nova scotia",
]

with ThreadPoolExecutor(max_workers=5) as executor:
    for urls in executor.map(search_ddg, more_queries):
        all_urls.update(urls)

print(f"Found {len(all_urls)} unique agency profiles.")

with open('agency_urls.json', 'w') as f:
    json.dump(list(all_urls), f)

more_queries2 = [
    "site:clutch.co/profile digital marketing agency toronto",
    "site:clutch.co/profile digital marketing agency vancouver",
    "site:clutch.co/profile digital marketing agency montreal",
    "site:clutch.co/profile digital marketing agency calgary",
    "site:clutch.co/profile digital marketing agency edmonton",
    "site:clutch.co/profile digital marketing agency ottawa",
    "site:clutch.co/profile seo agency toronto",
    "site:clutch.co/profile seo agency vancouver",
    "site:clutch.co/profile seo agency montreal",
    "site:clutch.co/profile social media agency canada",
    "site:clutch.co/profile marketing firm canada",
    "site:clutch.co/profile advertising agency toronto",
    "site:clutch.co/profile public relations agency canada",
    "site:clutch.co/profile inbound marketing agency canada",
    "site:clutch.co/profile b2b digital marketing canada",
    "site:clutch.co/profile digital marketing canada 2024",
    "site:clutch.co/profile seo expert canada",
    "site:clutch.co/profile google ads agency canada",
    "site:clutch.co/profile content creation agency canada",
    "site:clutch.co/profile website design agency canada",
]

with ThreadPoolExecutor(max_workers=5) as executor:
    for urls in executor.map(search_ddg, more_queries2):
        all_urls.update(urls)

print(f"Found {len(all_urls)} unique agency profiles.")

with open('agency_urls.json', 'w') as f:
    json.dump(list(all_urls), f)
