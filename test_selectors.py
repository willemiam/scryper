import requests
from bs4 import BeautifulSoup

url = 'https://www.otomoto.pl/osobowe/oferta/hyundai-tucson-ID6HCivy.html'
response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(response.content, 'html.parser')

# Zapisz HTML do pliku
with open('single_ad_debug.html', 'w', encoding='utf-8') as f:
    f.write(soup.prettify())
print("✅ Zapisano HTML do single_ad_debug.html")

print("=== TESTOWANIE SELEKTORÓW ===\n")

# Test 1: Wszystkie h-tagi (tytuły mogą zawierać cenę)
print("1. H-TAGI:")
for h in soup.find_all(['h1', 'h2', 'h3', 'h4'])[:10]:
    print(f"   {h.name}.{h.get('class')}: {h.text.strip()[:60]}")

# Test 2: Sprawdź wszystkie spany
print("\n2. SPAN-Y (zценą/kwotą):")
for span in soup.find_all('span')[:50]:
    text = span.text.strip()
    if 'zł' in text.lower() or 'pln' in text.lower() or text.isdigit():
        print(f"   {span.get('class')}: {text[:50]}")

# Test 3: Wszystkie DIV-y z parametrami
print("\n3. DIV-Y (parametry):")
for div in soup.find_all('div', limit=100):
    classes = div.get('class', [])
    if classes:
        class_str = ' '.join(classes)
        if any(keyword in class_str.lower() for keyword in ['param', 'spec', 'detail', 'item']):
            print(f"   {classes}: {div.text.strip()[:50]}")

print("\n=== KONIEC TESTÓW ===")
