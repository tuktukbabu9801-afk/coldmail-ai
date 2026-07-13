from curl_cffi import requests
r = requests.get("https://clutch.co/ca/agencies/digital-marketing", impersonate="chrome124")
print(r.status_code)
print(r.text[:500])
