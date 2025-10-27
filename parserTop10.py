import requests
from bs4 import BeautifulSoup, Tag
import time
from urllib.parse import urlparse
import pandas as pd
import re

# Конфиг
STOP_DOMAINS = {
    "metalloprokat.ru", "avito.ru", "mc.ru", "pulscen.ru", "blizko.ru",
    "market.yandex.ru", "leroymerlin.ru", "sdvor.com", "ozon.ru",
    "ozon.by", "metal100.ru", "satom.ru", "vseinstrumenti.ru", "stroyportal.ru",
    "sbermegamarket.ru", "petrovich.ru", "aliexpress.ru", "promportal.su",
    "wildberries.ru", "dns-shop.ru", "citilink.ru", "220-volt.ru", "alibaba.com",
    "lunda.ru", "chipdip.ru", "dzen.ru", "23met.ru", "steelradar.ru"
}

def clean_text(text):
    """Удаляет лишние пробелы и табуляции"""
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text.strip())

def get_h2_content(soup):
    """Возвращает словарь {h2: контент_блока}"""
    h2_blocks = {}
    for h2 in soup.find_all('h2'):
        content = []
        next_node = h2.next_sibling
        while next_node and getattr(next_node, 'name') != 'h2':
            if isinstance(next_node, Tag):
                content.append(clean_text(next_node.get_text()))
            next_node = next_node.next_sibling
        h2_blocks[clean_text(h2.get_text())] = ' '.join(content)
    return h2_blocks

def parse_url(url):
    try:
        response = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(response.text, 'html.parser')
        
        data = {
            "url": url,
            "title": clean_text(soup.title.text) if soup.title else None,
            "h1": clean_text(soup.h1.text) if soup.h1 else None,
            "description": clean_text(soup.find("meta", attrs={"name": "description"}).get("content")) 
                         if soup.find("meta", attrs={"name": "description"}) else None,
            **get_h2_content(soup)  # Распаковываем h2-контент
        }
        return data
    except Exception as e:
        print(f"⚠️ Ошибка: {url} ({e})")
        return None

# Чтение URL
with open("urls.txt", "r") as f:
    urls = [line.strip() for line in f if line.strip() and not urlparse(line).netloc.lower().replace("www.", "") in STOP_DOMAINS]

# Парсинг
results = []
for url in urls:
    if data := parse_url(url):
        results.append(data)
    time.sleep(1)

# Сохранение (без лишних пробелов в CSV)
df = pd.DataFrame(results)
df.to_csv("parsed_data.csv", index=False, sep=';', encoding='utf-8-sig')
print("✅ Готово! Данные в parsed_data.csv")