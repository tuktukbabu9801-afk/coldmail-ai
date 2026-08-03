import re

email_regex = re.compile(r'([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.com)')

text = "Email us at butterflymeadowshomeandfarm@gmail.com and also info@homestead.com"

emails = email_regex.findall(text)
print(emails)
