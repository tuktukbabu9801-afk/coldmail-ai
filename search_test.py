from ddgs import DDGS
ddgs = DDGS()
results = list(ddgs.text('"homesteading" "gmail.com" blog', max_results=10))
for r in results:
    print(r)
