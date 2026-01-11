from selenium import webdriver
from selenium.webdriver.chrome.options import Options
options = Options()
options.add_argument("--headless")
driver = webdriver.Chrome(options=options)
driver.get("https://www.merckmanuals.com/professional/searchresults?query=Musculoskeletal%20chest%20wall%20pain")
open("page.html","w",encoding="utf-8").write(driver.page_source)
print(driver.title)
driver.quit()
