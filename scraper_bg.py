import concurrent.futures
from ddgs import DDGS
import re
import json
import time
import random
import os

topics = [
    "Homesteading", "Medicinal Herb", "Herb Gardening",
    "Backyard Gardening", "Kitchen Gardening", "Organic Gardening",
    "Self-Sufficiency", "Herbal Living", "Permaculture", "Prepper garden",
    "Survival garden", "Urban Homesteading", "Small space gardening",
    "Herb growing", "Medicinal plants", "Foraging", "Food forest",
    "Vegetable patch", "Allotment gardening", "Grow your own food"
]

locations = ["UK", "USA", "United Kingdom", "United States", "California", "Texas", "Florida", "New York", "London", "Oregon", "Washington", "Colorado", "Michigan", "North Carolina"]

platforms = ["blog", "facebook group", "instagram", "youtube channel", "newsletter", "creator"]

queries = []
for topic in topics:
    for loc in locations:
        for platform in platforms:
            queries.append(f'"{topic}" "{platform}" "{loc}" "@gmail.com"')
            queries.append(f'"{topic}" "{platform}" "{loc}" "@yahoo.com"')

# Shuffle queries
random.shuffle(queries)

email_regex = re.compile(r'([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.com)', re.IGNORECASE)

excluded_prefixes = {
    'info', 'support', 'admin', 'contact', 'sales', 'hello', 'webmaster',
    'office', 'enquiries', 'help', 'press', 'media', 'marketing', 'team',
    'enquiry', 'service', 'services', 'booking', 'bookings', 'pr', 'info1',
    'editor', 'mail', 'feedback', 'inquiries', 'questions', 'order', 'orders',
    'shop', 'store', 'customer', 'reservations', 'privacy', 'legal'
}

# Load existing
contacts = {}
if os.path.exists('contacts_dump.json'):
    try:
        with open('contacts_dump.json', 'r') as f:
            contacts = json.load(f)
    except:
        pass

max_results = 350

def is_personal(email, text):
    prefix = email.split('@')[0].lower()

    # check role-based
    for exc in excluded_prefixes:
        if exc in prefix:
            return False

    # Check if text suggests it's a business/store
    text_lower = text.lower()
    bad_words = ['store', 'shop', 'ecommerce', 'seed company', 'buy now', 'cart', 'checkout', 'garden center', 'garden centre', 'nursery', 'business']
    for bw in bad_words:
        if bw in text_lower:
            return False

    return True

def search_query(query):
    ddgs = DDGS()
    results = []
    try:
        for r in ddgs.text(query, max_results=20):
            results.append(r)
        # Small delay to avoid rate limit
        time.sleep(random.uniform(0.5, 1.5))
    except Exception as e:
        pass
    return results

print(f"Total queries to run: {len(queries)}")
print(f"Starting with {len(contacts)} contacts")

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    # run in batches
    batch_size = 100
    for i in range(0, len(queries), batch_size):
        batch_queries = queries[i:i+batch_size]
        future_to_query = {executor.submit(search_query, q): q for q in batch_queries}

        for future in concurrent.futures.as_completed(future_to_query):
            try:
                results = future.result()
                for r in results:
                    text = r.get('body', '') + ' ' + r.get('title', '')
                    emails = email_regex.findall(text)
                    for email in emails:
                        email = email.lower()
                        if is_personal(email, text) and email not in contacts:
                            # Extract first name
                            name_part = email.split('@')[0]
                            # Clean up name part (remove numbers, dots, underscores, etc.)
                            name_clean = ''.join([c for c in name_part if c.isalpha()])
                            if len(name_clean) > 2:
                                name = name_clean.capitalize()
                                contacts[email] = name
                                print(f"Found: {name} | {email}")

                                # Save incrementally
                                with open('contacts_dump.json', 'w') as f:
                                    json.dump(contacts, f)
            except Exception as exc:
                pass

        print(f"--- Batch {i//batch_size + 1} completed. Total found: {len(contacts)} ---")
        if len(contacts) >= max_results:
            break

print(f"Total collected: {len(contacts)}")
