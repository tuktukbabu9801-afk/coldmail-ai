import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import time

if __name__ == '__main__':
    options = uc.ChromeOptions()
    options.headless = True
    driver = uc.Chrome(options=options)
    driver.get("https://clutch.co/ca/agencies/digital-marketing")
    time.sleep(5)
    print("Title:", driver.title)
    html = driver.page_source
    print(html[:500])
    driver.quit()
