import string
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict, Counter
import requests
import matplotlib.pyplot as plt

# завантажити текст
def get_text(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Помилка при завантаженні тексту: {e}")
        return None

# видалити пунктуацію
def remove_punctuation(text):
    return text.translate(str.maketrans("", "", string.punctuation))

# перетворити слова на пару
def map_function(word):
    return word, 1

# групувати однакові слова
def shuffle_function(mapped_values):
    shuffled = defaultdict(list)
    for key, value in mapped_values:
        shuffled[key].append(value)
    return shuffled.items()

# підсумувати кількість повторів
def reduce_function(key_values):
    key, values = key_values
    return key, sum(values)

def map_reduce(text):
    text = remove_punctuation(text)
    words = text.split()

    # паралельне виконання обробки
    with ThreadPoolExecutor() as executor:
        mapped_values = list(executor.map(map_function, words))

    shuffled_values = shuffle_function(mapped_values)

    with ThreadPoolExecutor() as executor:
        reduced_values = list(executor.map(reduce_function, shuffled_values))

    return dict(reduced_values)

# візуалізація
def visualize_top_words(word_count, top_n=20):
    counter = Counter(word_count)
    most_common = counter.most_common(top_n)
    words, counts = zip(*most_common)

    plt.figure(figsize=(12,6))
    plt.bar(words, counts, color='skyblue')
    plt.title(f"Топ-{top_n} слів у тексті Alice in Wonderland")
    plt.ylabel("Кількість використань")
    plt.xticks(rotation=45)
    plt.show()


def main():
    # Alice in Wonderland
    url = "https://www.gutenberg.org/files/11/11-0.txt"
    text = get_text(url)

    if text:
        word_counts = map_reduce(text)
        visualize_top_words(word_counts, top_n=20)
    else:
        print("Не вдалося завантажити текст.")

if __name__ == "__main__":
    main()