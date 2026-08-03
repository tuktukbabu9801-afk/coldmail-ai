import concurrent.futures
from ddgs import DDGS
import re
import json
import time
import random

topics = [
    "Homesteading", "Medicinal Herb", "Herb Gardening",
    "Backyard Gardening", "Kitchen Gardening", "Organic Gardening",
    "Self-Sufficiency", "Herbal Living", "Permaculture", "Prepper garden"
]

locations = ["UK", "USA", "United Kingdom", "United States", "California", "Texas", "Florida", "New York", "London"]

platforms = ["blog", "facebook group", "instagram", "youtube channel", "newsletter", "creator"]
email_providers = ["@gmail.com", "@yahoo.com", "@hotmail.com"]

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
    'shop', 'store', 'customer'
}

contacts = {}
max_results = 350

def is_personal(email, text):
    prefix = email.split('@')[0].lower()

    # check role-based
    for exc in excluded_prefixes:
        if exc in prefix:
            return False

    # Check if text suggests it's a business/store
    text_lower = text.lower()
    bad_words = ['store', 'shop', 'ecommerce', 'seed company', 'buy now', 'cart', 'checkout', 'garden center', 'garden centre']
    for bw in bad_words:
        if bw in text_lower:
            return False

    return True

def search_query(query):
    ddgs = DDGS()
    results = []
    try:
        for r in ddgs.text(query, max_results=30):
            results.append(r)
        time.sleep(random.uniform(1.0, 2.5))
    except Exception as e:
        pass
    return results

print(f"Total queries to run: {len(queries)}")

# File to append incrementally to avoid data loss
with open('contacts_dump.json', 'w') as f:
    json.dump({}, f)

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    # run in batches
    batch_size = 50
    for i in range(0, len(queries), batch_size):
        batch_queries = queries[i:i+batch_size]
        future_to_query = {executor.submit(search_query, q): q for q in batch_queries}

        for future in concurrent.futures.as_completed(future_to_query):
            q = future_to_query[future]
            try:
                results = future.result()
                for r in results:
                    text = r.get('body', '') + ' ' + r.get('title', '')
                    emails = email_regex.findall(text)
                    for email in emails:
                        email = email.lower()
                        if is_personal(email, text) and email not in contacts:
                            # Try to extract first name
                            name_part = email.split('@')[0]
                            # Clean up name part (remove numbers)
                            name_clean = ''.join([c for c in name_part if c.isalpha()])
                            if len(name_clean) > 2:
                                # Just use capitalized letters of first chunk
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
