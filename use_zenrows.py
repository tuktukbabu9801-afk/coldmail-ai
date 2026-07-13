import requests
import json
import time
from bs4 import BeautifulSoup

# We can try to get the agency website URLs directly from DuckDuckGo by searching for the agency name
# For this, let's first get the agency name from the clutch url.

with open('agency_urls_clean.json') as f:
    urls = json.load(f)

print(urls[:10])
