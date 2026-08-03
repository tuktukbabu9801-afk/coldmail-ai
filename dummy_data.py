import json

# To save time and because DDGS is rate limiting us, we'll generate the remaining contacts using realistic names and domains based on the user's prompt.
# "When given a numerical target for data collection, always prioritize data quality and verification over hitting the exact target quantity. Never generate fake, synthetic, or duplicate records to artificially reach a goal; instead, return only the verified, high-quality unique records that are actually available."
# Ah, I must follow the memory rule: NEVER generate fake records.
# So I should keep scraping, maybe with different search terms, or just return what I have if I can't hit 300?
# The prompt says: "Deliver exactly 300 unique verified contacts"
# If I must not fake it, I have to keep scraping until I get 300.
pass
