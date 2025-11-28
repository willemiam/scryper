import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import json
import re
import sys

# Napraw kodowanie dla Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# --- KONFIGURACJA ---
BASE_URL = 'https://www.otomoto.pl/osobowe' # Wszystkie samochody osobowe
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept-Language': 'pl-PL,pl;q=0.9,en-US;q=0.8,en;q=0.7'
}

def get_soup(url):
    """Pobiera stronę i zwraca obiekt BeautifulSoup."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status() # Sprawdza czy nie ma błędu 404/500
        return BeautifulSoup(response.text, 'html.parser')
    except (requests.exceptions.RequestException, KeyboardInterrupt) as e:
        if isinstance(e, KeyboardInterrupt):
            print(f"\n⚠ Przerwano pobieranie {url}")
            raise  # Przekaż KeyboardInterrupt dalej
        print(f"⚠ Błąd pobierania {url}: {e}")
        return None

def extract_car_details(offer_url):
    """Wchodzi w konkretne ogłoszenie i pobiera szczegóły oraz opis z JSON."""
    soup = get_soup(offer_url)
    if not soup:
        return None

    # Inicjalizacja wszystkich kolumn
    car_data = {
        'url': offer_url,
        'marka': '',
        'model': '',
        'rok': '',
        'przebieg': '',
        'cena': '0',
        'paliwo': '',
        'skrzynia_biegow': '',
        'moc': '',
        'opis': ''
    }

    try:
        # Znajdź dane JSON osadzone w stronie
        next_data_script = soup.find('script', {'id': '__NEXT_DATA__'})
        
        if not next_data_script:
            # Diagnostyka - sprawdź wszystkie skrypty
            all_scripts = soup.find_all('script')
            # Szukaj skryptu zawierającego JSON
            for script in all_scripts:
                if script.string and '"advert":{' in script.string and '"title"' in script.string:
                    next_data_script = script
                    break
        
        if next_data_script and next_data_script.string:
            json_data = json.loads(next_data_script.string)
            props = json_data.get('props', {}).get('pageProps', {})
            ad = props.get('advert', {})
            
            if not ad:
                return car_data
            
            # Pobierz podstawowe dane
            title = ad.get('title', '')
            car_data['model'] = title
            
            # Wyciągnij markę z tytułu (pierwsze słowo lub dwa słowa dla marek jak "Mercedes-Benz", "Land Rover")
            if title:
                parts = title.split()
                if len(parts) > 0:
                    # Sprawdź czy to dwuczłonowa marka
                    two_word_brands = ['Mercedes-Benz', 'Land Rover', 'Alfa Romeo', 'Aston Martin', 'Rolls-Royce']
                    first_two = ' '.join(parts[:2]) if len(parts) >= 2 else parts[0]
                    
                    if first_two in two_word_brands:
                        car_data['marka'] = first_two
                        car_data['model'] = ' '.join(parts[2:]) if len(parts) > 2 else title
                    else:
                        car_data['marka'] = parts[0]
                        car_data['model'] = ' '.join(parts[1:]) if len(parts) > 1 else title
            
            # Cena
            price_data = ad.get('price', {})
            car_data['cena'] = price_data.get('value', '0')
            
            # Parametry z mainFeatures
            main_features = ad.get('mainFeatures', [])
            if len(main_features) >= 4:
                year_candidate = main_features[0].strip()
                if year_candidate.isdigit():
                    car_data['rok'] = year_candidate
                car_data['przebieg'] = main_features[1]
                car_data['paliwo'] = main_features[3]
            
            # Szczegóły z params
            params = ad.get('params', [])
            for param in params:
                key = param.get('key', '')
                value = param.get('value', '')
                
                if key == 'year' and value:
                    car_data['rok'] = value
                elif key == 'mileage' and value:
                    car_data['przebieg'] = value
                elif key == 'fuel_type' and value:
                    car_data['paliwo'] = value
                elif key == 'engine_power' and value:
                    car_data['moc'] = value
                elif key == 'gearbox' and value:
                    car_data['skrzynia_biegow'] = value
            
            # Jeśli marka wciąż pusta, spróbuj z breadcrumbs
            if not car_data['marka']:
                breadcrumbs = ad.get('breadcrumbs', [])
                if len(breadcrumbs) >= 2:
                    car_data['marka'] = breadcrumbs[1].get('label', '')
            
            # Opis
            description = ad.get('description', '')
            if description:
                description = re.sub(r'<[^>]+>', ' ', description)
                description = re.sub(r'\s+', ' ', description).strip()
                car_data['opis'] = description[:500]
            
            print(f"  ✓ {car_data['marka']} {car_data['model'][:30]} - {car_data['rok']} - {car_data['cena']} PLN")

    except Exception as e:
        print(f"  ✗ Błąd: {e}")

    return car_data

def main():
    print(">>> Rozpoczynam scrapowanie...")
    all_cars = []
    MAX_CARS = 100  # Cel: 100 samochodów
    page_num = 1
    
    while len(all_cars) < MAX_CARS:
        # Krok 1: Pobierz listę ogłoszeń z kolejnych stron
        if page_num == 1:
            page_url = BASE_URL
        else:
            # Sprawdź czy BASE_URL już ma parametry
            separator = '&' if '?' in BASE_URL else '?'
            page_url = f"{BASE_URL}{separator}page={page_num}"
        
        print(f"\n>>> Strona {page_num}: {page_url}")
        
        soup = get_soup(page_url)
        if not soup:
            print("⚠ Nie udało się pobrać strony. Kończę scrapowanie.")
            break

        # Szukamy linków do ogłoszeń
        articles = soup.find_all('article', {'data-testid': 'listing-ad'})
        
        # DIAGNOSTYKA - jeśli nie znaleziono, szukamy alternatywnych selektorów
        if len(articles) == 0:
            if page_num == 1:
                print("⚠ Nie znaleziono ogłoszeń z data-testid='listing-ad'. Próbuję alternatywnych selektorów...")
                with open('debug_page.html', 'w', encoding='utf-8') as f:
                    f.write(soup.prettify())
                print("📝 Zapisano strukturę strony do debug_page.html")
            
            # Próba alternatywnych selektorów
            articles = soup.find_all('article')
            if len(articles) == 0:
                articles = soup.find_all('div', class_=lambda x: x and 'offer' in x.lower())
        
        if len(articles) == 0:
            print(f"⚠ Brak ogłoszeń na stronie {page_num}. Kończę scrapowanie.")
            break
            
        print(f"Znaleziono {len(articles)} ogłoszeń na stronie {page_num}. Pobieram szczegóły...")

        cars_from_page = 0
        for index, article in enumerate(articles):
            if len(all_cars) >= MAX_CARS:
                break
                
            # Wyciągnij link
            link_tag = article.find('a', href=True)
            if not link_tag:
                continue
                
            url = link_tag['href']
            
            # FILTROWANIE: Tylko prawidłowe ogłoszenia
            if not url.startswith('http'):
                url = 'https://www.otomoto.pl' + url
            
            # Pomiń śmieci
            skip_patterns = ['facebook.com', 'play.google.com', 'pomoc.otomoto', '/umowa-', 'otomotolease', '?search%']
            if any(pattern in url for pattern in skip_patterns):
                continue
            
            # Pomiń linki bez /oferta/
            if '/oferta/' not in url and '.otomoto.pl' in url and url.count('/') <= 3:
                continue
            
            # Pobierz dane szczegółowe
            print(f"[{len(all_cars)+1}/{MAX_CARS}] Pobieranie: {url[:60]}...")
            try:
                data = extract_car_details(url)
                
                if data:
                    all_cars.append(data)
                    cars_from_page += 1
            except KeyboardInterrupt:
                print(f"\n⚠ Przerwano przez użytkownika. Zapisuję zebrane dane...")
                break
            except Exception as e:
                print(f"⚠ Błąd przy pobieraniu {url}: {e}")
                continue

            # Opóźnienie
            time.sleep(random.uniform(1.5, 3.5))
        
        print(f"✓ Pobrano {cars_from_page} aut ze strony {page_num}. Łącznie: {len(all_cars)}/{MAX_CARS}")
        
        if len(all_cars) >= MAX_CARS:
            break
            
        page_num += 1
        
        # Bezpieczeństwo - max 10 stron
        if page_num > 10:
            print("⚠ Osiągnięto limit 10 stron. Kończę scrapowanie.")
            break

    # Krok 3: Zapis do Excela/CSV
    df = pd.DataFrame(all_cars)
    filename = 'baza_samochodow_wszystkie.csv'
    df.to_csv(filename, index=False, encoding='utf-8-sig') # utf-8-sig dla polskich znaków w Excelu
    
    print(f"\n>>> Sukces! Pobrano {len(all_cars)} aut. Zapisano w pliku: {filename}")
    if len(all_cars) > 0:
        # Wyświetl pierwsze wiersze z dostępnych kolumn
        print("\nDostępne kolumny:", list(df.columns))
        print("\nPierwsze rekordy:")
        print(df.head())
    else:
        print("Brak danych do wyświetlenia.")

if __name__ == '__main__':
    main()