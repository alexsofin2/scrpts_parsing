import re
from collections import defaultdict
from typing import List, Tuple, Dict
import math

# Пример данных (заголовки конкурентов)
titles = [
    "Заклепка резьбовая стальная, стандартный бортик, с насечкой М6",
    "Резьбовая заклепка М6 с широким бортиком и насечками, оцинкованная сталь — купить в Москве | интернет-магазин Крепком",
    "Купить заклепки резьбовые гайки диаметром M6 в Москве по цене от 2,1 руб .",
    "Проверка безопасности соединения",
    "Глухая резьбовая заклепка М6 стальная стандартный бортик, рифленая L=23,5мм (g=0,5-3,0мм) купить в Новосибирске в интернет-магазине крепежа Krepmix.ru (Крепмикс.ру)",
    "Гайка-заклепка шестигранная М6 х15 LZH-C STALMAX купить оптом с доставкой",
    "Заклепки с резьбой (резьбовые) м6 и м8 купить в Москве по выгодной цене",
    "Резьбовая заклепка М6 с потайным бортиком и насечками, оцинкованная сталь — купить в Москве | интернет-магазин Крепком",
    "Резьбовые заклёпки М6 — купить в Москве, цена | Рывок",
    "Гайка заклепка уменьшенный бортик цинк STALMAX LZH-R M6x16 1-3,5 купить в 1001krep",
    "Заклепка резьбовая М6 купить оптом в Москве по низкой цене",
    "Заклепка с внутренней резьбой М-6 (6*1.0) уменьш. фланец, ж.ц. цена от 3 руб. ✓ купить в Москве",
    "Заклепка резьбовая с потайным бортиком STALMAX LZN-H M6x15,5 1,5-4 ОЦ купить в 1001 крепеж"
]



def normalize_text(text: str) -> str:
    """Более аккуратная нормализация с сохранением ключевых слов"""
    text = text.lower()
    # Сохраняем числа, размеры (М6), цены (экранирован дефис)
    text = re.sub(r"[^\w\s\dм\-]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    # Нормализация размеров
    text = re.sub(r"м[\-]?(\d)", r"м\1", text)
    return text

def calculate_tfidf(texts: List[str], ngram_range: Tuple[int, int] = (1, 3)) -> Dict[Tuple[str, ...], float]:
    """Расчёт TF-IDF для n-грамм разной длины"""
    ngram_doc_freq = defaultdict(int)
    total_docs = len(texts)
    ngram_scores = defaultdict(float)
    
    for text in texts:
        words = normalize_text(text).split()
        found_ngrams = set()
        
        for n in range(ngram_range[0], ngram_range[1] + 1):
            for i in range(len(words) - n + 1):
                ngram = tuple(words[i:i+n])
                if ngram not in found_ngrams:
                    ngram_doc_freq[ngram] += 1
                    found_ngrams.add(ngram)
    
    # Рассчитываем TF-IDF
    for text in texts:
        words = normalize_text(text).split()
        for n in range(ngram_range[0], ngram_range[1] + 1):
            for i in range(len(words) - n + 1):
                ngram = tuple(words[i:i+n])
                tf = 1 / len(words)  # Term Frequency
                idf = math.log(total_docs / (1 + ngram_doc_freq[ngram]))  # Inverse Document Frequency
                ngram_scores[ngram] += tf * idf
    
    return ngram_scores

def extract_key_phrases(texts: List[str], top_n: int = 5) -> List[Tuple[Tuple[str, ...], float]]:
    """Извлечение ключевых фраз с учётом их значимости"""
    tfidf_scores = calculate_tfidf(texts)
    
    # Фильтрация тривиальных n-грамм
    filtered_ngrams = {
        ngram: score for ngram, score in tfidf_scores.items() 
        if not all(len(word) < 3 for word in ngram)  # Отбрасываем короткие слова
    }
    
    # Сортировка по убыванию значимости
    return sorted(filtered_ngrams.items(), key=lambda x: -x[1])[:top_n]

def generate_meta_tags(texts: List[str]) -> Tuple[str, str]:
    """Улучшенная генерация мета-тегов"""
    key_phrases = extract_key_phrases(texts)
    
    # Выбираем самую значимую фразу для title
    title_phrase = " ".join(key_phrases[0][0]) if key_phrases else "Резьбовые заклепки"
    
    # Оптимизация длины title
    title = f"{title_phrase.capitalize()} | Купить оптом с доставкой"
    if len(title) > 60:
        title = title[:57] + "..."
    
    # Генерация description на основе топ-3 фраз
    top_phrases = [" ".join(ngram).capitalize() for ngram, score in key_phrases[:3]]
    description = f"{'. '.join(top_phrases)}. Гарантия качества. Доставка по всей России."
    
    # Оптимизация длины description
    if len(description) > 160:
        description = description[:157] + "..."
    
    return title, description





# Пример использования
title, description = generate_meta_tags(titles)
print("Title:", title)
print("Length:", len(title))
print("\nDescription:", description)
print("Length:", len(description))