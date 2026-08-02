1. **Develop Scraping Script:** Create a Python script (`scrape_emails.py`) using `duckduckgo_search`, `requests`, and `beautifulsoup4` to search for target business categories in the US and extract their contact information.
2. **Handle Requirements & Constraints:** The script will filter out free email providers (Gmail, Yahoo, etc.), match emails to the business domain, implement incremental saving to a CSV file to prevent data loss, and avoid directory/aggregator domains as per memory guidelines.
3. **Run Scraping Script:** Execute the script to collect verified emails. It will iterate through multiple search queries to find up to 250 unique business emails, strictly verifying the emails exist on the website.
4. **Pre-commit Steps:** Ensure testing, verifications, reviews and reflections are done.
5. **Finalize:** Save the results to `business_emails.csv` and complete the task.
