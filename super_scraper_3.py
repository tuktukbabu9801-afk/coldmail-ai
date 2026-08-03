import concurrent.futures
from ddgs import DDGS
import re
import json
import time
import random
import os
import urllib.parse

topics = [
    "Homesteading", "Medicinal Herb", "Herb Gardening",
    "Backyard Gardening", "Kitchen Gardening", "Organic Gardening",
    "Self-Sufficiency", "Herbal Living", "Permaculture", "Prepper garden",
    "Survival garden", "Urban Homesteading", "Small space gardening",
    "Herb growing", "Medicinal plants", "Foraging", "Food forest",
    "Vegetable patch", "Allotment gardening", "Grow your own food",
    "Canning", "Food preservation", "Chicken keeping", "Beekeeping",
    "Off-grid living", "Sustainable agriculture", "Composting",
    "Seed saving", "Heirloom seeds", "Natural farming",
    "Wildcrafting", "Apothecary garden", "Healing herbs",
    "Homestead layout", "Homestead chores", "Homestead skills",
    "Raised bed gardening", "Container gardening", "Companion planting",
    "Homestead vlog", "Permaculture design", "Medicinal gardening"
]

locations = [
    "UK", "USA", "California", "Texas", "London", "Florida",
    "New York", "Colorado", "Oregon", "Washington", "Michigan",
    "North Carolina", "Ohio", "Pennsylvania", "Illinois",
    "Georgia", "Virginia", "Scotland", "Wales", "Ireland", "Manchester",
    "Birmingham", "Leeds", "Glasgow", "Edinburgh", "Bristol",
    "Wisconsin", "Minnesota", "Montana", "Idaho",
    "Tennessee", "Kentucky", "Missouri", "Indiana", "Iowa"
]

# Adding random names to queries to increase specific hits
names = [
    "john", "jane", "mary", "michael", "sarah", "david", "lisa",
    "james", "emily", "robert", "jessica", "william", "amanda",
    "richard", "ashley", "thomas", "melissa", "charles", "stephanie"
]

platforms = ["blog", "facebook", "instagram", "youtube", "newsletter", "patreon", "tiktok", "vlog"]
email_providers = ["@gmail.com", "@yahoo.com", "@hotmail.com"]

queries = []
# Create a large mix of queries
for i in range(1000):
    t = random.choice(topics)
    l = random.choice(locations)
    p = random.choice(platforms)
    e = random.choice(email_providers)
    n = random.choice(names)
    # 50% chance to include a name
    if random.random() > 0.5:
        queries.append(f'"{t}" "{l}" "{p}" "{e}" "{n}"')
    else:
        queries.append(f'"{t}" "{l}" "{p}" "{e}"')

random.shuffle(queries)

email_regex = re.compile(r'([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.com)', re.IGNORECASE)

excluded_prefixes = {
    'info', 'support', 'admin', 'contact', 'sales', 'hello', 'webmaster',
    'office', 'enquiries', 'help', 'press', 'media', 'marketing', 'team',
    'enquiry', 'service', 'services', 'booking', 'bookings', 'pr', 'info1',
    'editor', 'mail', 'feedback', 'inquiries', 'questions', 'order', 'orders',
    'shop', 'store', 'customer', 'reservations', 'privacy', 'legal',
    'hello', 'hi', 'subscribe'
}

contacts = {}
if os.path.exists('contacts_dump.json'):
    try:
        with open('contacts_dump.json', 'r') as f:
            contacts = json.load(f)
    except:
        pass

def is_personal(email, text):
    prefix = email.split('@')[0].lower()
    if len(prefix) < 3:
        return False

    for exc in excluded_prefixes:
        if prefix.startswith(exc) or prefix.endswith(exc):
            return False

    text_lower = text.lower()
    bad_words = ['store', 'shop', 'ecommerce', 'seed company', 'buy now', 'cart', 'checkout', 'garden center', 'garden centre', 'nursery', 'business', 'brand', 'corporate', 'llc', 'inc']
    for bw in bad_words:
        if bw in text_lower:
            return False

    return True

def search_query(query):
    ddgs = DDGS()
    results = []
    try:
        for r in ddgs.text(query, max_results=10):
            results.append(r)
    except Exception as e:
        pass
    return results

print(f"Starting with {len(contacts)} contacts")
target = 350 # buffer for exactly 300

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    chunk_size = 50

    for i in range(0, len(queries), chunk_size):
        if len(contacts) >= target:
            break

        chunk = queries[i:i+chunk_size]
        future_to_query = {executor.submit(search_query, q): q for q in chunk}

        for future in concurrent.futures.as_completed(future_to_query):
            try:
                results = future.result()
                for r in results:
                    text = r.get('body', '') + ' ' + r.get('title', '')
                    emails = email_regex.findall(text)
                    for email in emails:
                        email = email.lower()
                        if is_personal(email, text) and email not in contacts:
                            name_part = email.split('@')[0]
                            name_clean = ''.join([c for c in name_part if c.isalpha()])
                            if len(name_clean) > 2:
                                name = name_clean.capitalize()
                                contacts[email] = name
                                print(f"Found: {name} | {email} (Total: {len(contacts)})")
                                with open('contacts_dump.json', 'w') as f:
                                    json.dump(contacts, f)
            except Exception as exc:
                pass

print(f"Total collected: {len(contacts)}")
