import json

with open('agency_urls.json') as f:
    urls = json.load(f)

clean_urls = set()
for url in urls:
    # Remove query params
    clean_url = url.split('?')[0]
    # Remove trailing slashes
    clean_url = clean_url.rstrip('/')
    clean_urls.add(clean_url)

print(f"Cleaned {len(urls)} urls to {len(clean_urls)} unique urls.")

with open('agency_urls_clean.json', 'w') as f:
    json.dump(list(clean_urls), f)
