import sys
sys.path.insert(0, '.')
from scraper import extract_car_details

# Test na przykładowym URLu
test_url = "https://www.otomoto.pl/osobowe/oferta/hyundai-kona-ID6HN1Wq.html"
result = extract_car_details(test_url)

if result:
    print(f"\nMarka: '{result['marka']}'")
    print(f"Model: '{result['model']}'")
    print(f"Rok: {result['rok']}")
    print(f"Cena: {result['cena']}")
else:
    print("Nie udało się pobrać danych")
