from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

proxies = [
    "123.123.123.123:8080",
    "456.456.456.456:8080"
]

queries = ["купить трубу", "стальные трубы оптом"]

for query in queries:
    proxy = random.choice(proxies)
    
    options = Options()
    options.add_argument(f"--proxy-server=http://{proxy}")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(options=options)
    try:
        driver.get(f"https://www.google.com/search?q={query}")
        time.sleep(random.uniform(3, 7))
        # ... ваш парсинг ...
    finally:
        driver.quit()
    time.sleep(random.uniform(10, 30))  # Большая пауза между запросами



queries = ["купить трубу"]

def google_parse(query):
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_argument("--window-size=1920,1080")
    # options.add_argument("--headless=new")  # Раскомментируйте после теста

    driver = webdriver.Chrome(options=options)
    try:
        # Сначала заходим на главную страницу
        driver.get("https://google.com")
        time.sleep(2)
        
        # Затем выполняем поиск
        driver.get(f"https://www.google.com/search?q={query}")
        
        # Ждём загрузки результатов
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div#search"))
        )
        
        # Альтернативные селекторы
        results = driver.find_elements(By.CSS_SELECTOR, "div.g, div.MjjYud")
        for item in results:
            try:
                title = item.find_element(By.CSS_SELECTOR, "h3").text
                link = item.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
                print(f"{title}\n{link}\n")
            except:
                continue
                
    except Exception as e:
        print(f"Ошибка: {e}")
        # Сохраняем скриншот для диагностики
        driver.save_screenshot("error.png")
    finally:
        driver.quit()

for query in queries:
    google_parse(query)