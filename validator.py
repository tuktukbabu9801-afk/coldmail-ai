import csv

def validate():
    emails = set()
    with open('business_emails.csv', 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            email = row[2].lower()
            if email in emails:
                print(f"Duplicate found: {email}")
            emails.add(email)
            if any(bad in email for bad in ['gmail.com', 'yahoo.com', 'outlook.com', 'aol.com', 'hotmail.com']):
                print(f"Bad email found: {email}")

    print(f"Total unique valid emails: {len(emails)}")

if __name__ == '__main__':
    validate()
