import requests
from bs4 import BeautifulSoup
import json

url = 'https://www.otomoto.pl/osobowe/oferta/hyundai-tucson-ID6HCivy.html'
response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(response.content, 'html.parser')

script = soup.find('script', {'id': '__NEXT_DATA__'})
if script:
    data = json.loads(script.string)
    # Wypisz strukturę JSON
    print("=== STRUKTURA JSON ===")
    print(json.dumps(list(data.keys()), indent=2))
    
    if 'props' in data:
        print("\n=== props.keys() ===")
        print(json.dumps(list(data['props'].keys()), indent=2))
        
        if 'pageProps' in data['props']:
            print("\n=== pageProps.keys() ===")
            print(json.dumps(list(data['props']['pageProps'].keys()), indent=2))
else:
    print("Brak __NEXT_DATA__")
