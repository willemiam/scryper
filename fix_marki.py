import pandas as pd
import re

# Wczytaj CSV
df = pd.read_csv('baza_samochodow_wszystkie.csv')

print(f"Wczytano {len(df)} rekordów")
print(f"Pustych marek: {df['marka'].isna().sum()}")

# Dwuczłonowe marki
two_word_brands = ['Mercedes-Benz', 'Land Rover', 'Alfa Romeo', 'Aston Martin', 
                   'Rolls-Royce', 'Range Rover']

def extract_brand(model_text):
    """Wyciąga markę z pełnej nazwy modelu"""
    if pd.isna(model_text) or not model_text:
        return ''
    
    parts = str(model_text).split()
    if len(parts) == 0:
        return ''
    
    # Sprawdź dwuczłonowe marki
    first_two = ' '.join(parts[:2]) if len(parts) >= 2 else parts[0]
    if first_two in two_word_brands:
        return first_two
    
    # Pojedyncza marka (pierwsze słowo)
    return parts[0]

# Wypełnij puste marki
df['marka'] = df.apply(
    lambda row: extract_brand(row['model']) if pd.isna(row['marka']) or row['marka'] == '' else row['marka'],
    axis=1
)

# Zapisz poprawiony CSV
df.to_csv('baza_samochodow_wszystkie.csv', index=False, encoding='utf-8-sig')

print(f"\n✓ Zaktualizowano plik!")
print(f"Pustych marek po aktualizacji: {df['marka'].isna().sum()}")
print("\nPrzykładowe dane:")
print(df[['marka', 'model']].head(10))
