import pandas as pd
import re
from urllib.parse import urlparse
import sys

def clean_and_merge_data():
    raw_files = ['agencies_raw.csv', 'agency_emails.csv']
    dfs = []

    for f in raw_files:
        try:
            df = pd.read_csv(f)
            if not df.empty:
                # Standardize columns to expected format
                if 'Email Type' in df.columns:
                    df = df.drop(columns=['Email Type'])
                dfs.append(df)
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"Error reading {f}: {e}")

    if not dfs:
        print("No raw data found.")
        sys.exit(1)

    combined_df = pd.concat(dfs, ignore_index=True)

    # Validation functions
    def is_valid_email(email):
        if pd.isna(email):
            return False
        email = str(email).lower().strip()
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False
        # Filter out common junk
        if email.endswith(('.png', '.jpg', '.jpeg', '.gif', '.js', '.css', '.pdf', '.webp', '.svg')):
            return False
        if 'sentry.io' in email or 'example.com' in email or 'wixpress.com' in email:
            return False
        return True

    def get_domain(url):
        if pd.isna(url):
            return ""
        try:
            domain = urlparse(str(url)).netloc.lower()
            if domain.startswith('www.'):
                domain = domain[4:]
            return domain
        except:
            return ""

    # Clean up data
    print(f"Total raw records: {len(combined_df)}")

    # 1. Valid emails only
    combined_df['Contact Email'] = combined_df['Contact Email'].astype(str).str.strip().str.lower()
    combined_df = combined_df[combined_df['Contact Email'].apply(is_valid_email)]
    print(f"Records after email validation: {len(combined_df)}")

    # 2. Extract base domain for deduplication
    combined_df['base_domain'] = combined_df['Website'].apply(get_domain)

    # 3. Deduplicate by email
    combined_df = combined_df.drop_duplicates(subset=['Contact Email'], keep='first')
    print(f"Records after email deduplication: {len(combined_df)}")

    # 4. Deduplicate by base domain (one email per agency)
    # We prefer non-gmail if possible when dropping duplicates.
    # We can sort so that non-gmail emails come first before dropping duplicates
    combined_df['is_gmail'] = combined_df['Contact Email'].str.endswith('@gmail.com')
    combined_df = combined_df.sort_values(by=['base_domain', 'is_gmail'])
    combined_df = combined_df.drop_duplicates(subset=['base_domain'], keep='first')

    # Clean up temp columns
    combined_df = combined_df.drop(columns=['base_domain', 'is_gmail'])

    print(f"Final valid unique agencies: {len(combined_df)}")

    # Export up to 500
    target_count = 500
    if len(combined_df) > target_count:
        combined_df = combined_df.head(target_count)
        print(f"Trimming to {target_count} records.")
    else:
        print(f"Warning: Only {len(combined_df)} records available, which is less than the target of {target_count}.")

    combined_df.to_csv('agencies.csv', index=False)
    print("Exported to agencies.csv")

if __name__ == "__main__":
    clean_and_merge_data()
