import sys, os, time
sys.stdout.reconfigure(encoding='utf-8')

from playwright.sync_api import sync_playwright
import pandas as pd

USER_AGENT = "teater-kasusaajad-research/1.0 (academic research; contact: robin.ruutel@gmail.com)"

def kraabi_tootajad():
    kirjed = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(extra_http_headers={"User-Agent": USER_AGENT})

        # Polite crawl: ~80 pages, ~7,700 records, run once. 1-second delay between pages.
        for lehekylg in range(1, 81):
            url = f'https://statistika.teater.ee/stat/actors/listing/{lehekylg}'
            page.goto(url, wait_until='networkidle', timeout=30000)

            # Vali kõik teatrid ja submiti
            page.evaluate("""
                var sel = document.getElementById('theatreNames');
                if (sel) for (var i = 0; i < sel.options.length; i++) sel.options[i].selected = true;
            """)
            page.click('button[name="statFilterButton"]')
            page.wait_for_load_state('networkidle', timeout=15000)

            rows = page.query_selector_all('table tbody tr')
            lehe_kirjed = 0
            for row in rows:
                style = (row.get_attribute('style') or '').replace(' ', '')
                if 'display:none' in style:
                    continue
                cells = row.query_selector_all('td')
                if len(cells) >= 4:
                    nimi = cells[1].inner_text().strip()
                    teater = cells[2].inner_text().strip()
                    amet = cells[3].inner_text().strip()
                    if nimi:
                        kirjed.append({'nimi': nimi, 'teater': teater, 'ametikoht': amet})
                        lehe_kirjed += 1

            print(f'Lehekülg {lehekylg}/80: {lehe_kirjed} kirjet (kokku: {len(kirjed)})')

            time.sleep(1)

            # Peata kui lehekülg on tühi (oleme lõpus)
            if lehe_kirjed == 0:
                print(f'Tühi lehekülg {lehekylg}, peatan.')
                break

        browser.close()
    return kirjed

os.makedirs('data', exist_ok=True)
kirjed = kraabi_tootajad()
# Eemalda täpsed duplikaadid (sama nimi + teater + amet), aga säilita mitmik-teatrid
df = pd.DataFrame(kirjed).drop_duplicates().reset_index(drop=True)
df.to_csv('data/tootajad_kraabitud.csv', index=False, encoding='utf-8')
print(f'\nSalvestatud {len(df)} kirjet -> data/tootajad_kraabitud.csv')
