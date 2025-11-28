import pandas as pd
import sys

# Pobierz nazwę pliku CSV z argumentu lub użyj domyślnej
csv_file = sys.argv[1] if len(sys.argv) > 1 else 'baza_samochodow.csv'

# Wczytaj CSV
df = pd.read_csv(csv_file)

# Konwertuj URL na klikalne linki
df['url'] = df['url'].apply(lambda x: f'<a href="{x}" target="_blank">🔗 Otwórz</a>' if pd.notna(x) else '')

# Zmień nazwy kolumn na bardziej czytelne
df.columns = ['Link', 'Marka', 'Model', 'Rok', 'Przebieg', 'Cena (PLN)', 'Paliwo', 'Skrzynia', 'Moc', 'Opis']

# Określ tytuł i źródło na podstawie nazwy pliku
if 'wszystkie' in csv_file:
    page_title = '🚗 Baza Samochodów Osobowych z Otomoto.pl'
    source_url = 'otomoto.pl/osobowe'
else:
    page_title = '🚗 Baza Samochodów SUV z Otomoto.pl'
    source_url = 'otomoto.pl/osobowe/seg-suv'

# Generuj HTML
html_table = df.to_html(escape=False, index=False, classes='table table-striped table-hover', border=0)

html_content = f'''<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Baza Samochodów - Otomoto.pl</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <link rel="stylesheet" href="https://cdn.datatables.net/1.13.4/css/dataTables.bootstrap5.min.css">
    <script src="https://cdn.datatables.net/1.13.4/js/jquery.dataTables.min.js"></script>
    <script src="https://cdn.datatables.net/1.13.4/js/dataTables.bootstrap5.min.js"></script>
    <style>
        body {{
            padding: 20px;
            background-color: #f8f9fa;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}
        .container-fluid {{
            max-width: 1600px;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            margin-bottom: 30px;
            text-align: center;
        }}
        .stats {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 25px;
            font-size: 16px;
        }}
        table.dataTable thead th {{
            background-color: #007bff;
            color: white;
            padding: 12px !important;
        }}
        td {{
            max-width: 400px;
            overflow: hidden;
            text-overflow: ellipsis;
            padding: 10px !important;
        }}
        a {{
            color: #007bff;
            text-decoration: none;
            font-weight: bold;
        }}
        a:hover {{
            color: #0056b3;
            text-decoration: underline;
        }}
        .dataTables_wrapper {{
            padding: 20px 0;
        }}
    </style>
</head>
<body>
    <div class="container-fluid">
        <h1>{page_title}</h1>
        <div class="stats">
            <strong>📊 Łącznie samochodów:</strong> {len(df)} | 
            <strong>📅 Data utworzenia:</strong> 27 listopada 2025 | 
            <strong>🔍 Źródło:</strong> {source_url}
        </div>
        {html_table}
    </div>
    <script>
        $(document).ready(function() {{
            $('table').DataTable({{
                pageLength: 25,
                order: [[5, 'asc']],
                language: {{
                    search: "🔍 Szukaj:",
                    lengthMenu: "Pokaż _MENU_ rekordów",
                    info: "Pokazuje _START_ do _END_ z _TOTAL_ samochodów",
                    infoEmpty: "Brak wyników",
                    infoFiltered: "(filtrowane z _MAX_ rekordów)",
                    paginate: {{
                        first: "Pierwszy",
                        last: "Ostatni",
                        next: "Następny",
                        previous: "Poprzedni"
                    }},
                    zeroRecords: "Nie znaleziono pasujących wyników"
                }}
            }});
        }});
    </script>
</body>
</html>'''

# Określ nazwę pliku wyjściowego
html_file = csv_file.replace('.csv', '.html')

# Zapisz plik HTML
with open(html_file, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f'✓ Utworzono plik: {html_file}')
print(f'✓ Zawiera {len(df)} samochodów')
print('✓ Otwórz plik w przeglądarce aby przeglądać dane')
