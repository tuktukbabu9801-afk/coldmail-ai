from curl_cffi import requests
from bs4 import BeautifulSoup
import re

url = "https://clutch.co/profile/victoria-digital-marketing"
r = requests.get(url, impersonate="chrome124")

if r.status_code == 200:
    soup = BeautifulSoup(r.text, 'html.parser')

    # name
    title = soup.find('h1')
    name = title.text.strip() if title else ""

    # website
    website = ""
    website_link = soup.select_one('a.website-link__item')
    if website_link:
        website = website_link.get('href')

    # city
    city = ""
    city_elem = soup.select_one('div.location-name')
    if not city_elem:
        city_elem = soup.select_one('div.profile-summary__location')
    if city_elem:
        city = city_elem.text.strip()

    # services
    services = []
    service_items = soup.select('.chart-label')
    for item in service_items:
        services.append(item.text.strip())
    services_str = ", ".join(services)

    print(f"Name: {name}")
    print(f"Website: {website}")
    print(f"City: {city}")
    print(f"Services: {services_str}")
else:
    print(f"Failed with status: {r.status_code}")
