import argparse
import requests
import json
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup



#get command line arguments
parser = argparse.ArgumentParser(description='Download information from ebay and convert to JSON.')
parser.add_argument('search_term')
parser.add_argument('--num_pages', type=int, default=10)
parser.add_argument('--csv', action='store_true', help='Save output as CSV instead of JSON')
args = parser.parse_args()

def price_fxn(text):
    text = text.strip().replace(',','')
    text = text.split(' to  ')[0]
    cleaned = ''
    for ch in text:
        if ch.isdigit() or ch == '.':
            cleaned += ch
    if cleaned:
        return int(float(cleaned))
    return None

def sold_fxn(text):
    text = text.strip().replace(',','')
    if 'sold' not in text:
         return None
    text = text.replace(',', '')
    cleaned = ''
    for ch in row_text:
        if ch.isdigit():
            cleaned += ch
        elif cleaned:
            break 
    if cleaned:
        return int(cleaned)
    return None

def shipping_fxn(text):
    text = text.strip().lower()
    if 'free' in row_text:
        return 0 
    text = text.replace(',', '')
    cleaned = ''
    for ch in text:
        if ch.isdigit() or ch == '.':
            cleaned += ch
    if cleaned:
        return int(float(cleaned))
    return None
        

items = []
for page_number in range(1,int(args.num_pages)+1):

    # build the url
    url = 'https://www.ebay.com/sch/i.html?_from=R40&_nkw='
    url += args.search_term
    url += '&_sacat=0&LH_TitleDesc=0&_pgn='
    url += str(page_number)
    url += '&rt=nc'
    print('url=', url)

    # download the html 
    def download_html_and_run_javascript(url):
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            page = browser.new_page()
            page.goto(url)
            page.wait_for_load_state("domcontentloaded")
            page.wait_for_timeout(7000)
            html = page.content()
            browser.close()
        return html

    #process the HTML
    html = download_html_and_run_javascript(url)
    soup = BeautifulSoup(html, 'html.parser')
    tags = soup.select('li.s-card')
    print('tags=',len(tags))

    for item_tag in tags:

        #name
        name = None
        name_tag = item_tag.select_one('.s-card__title')
        name = name_tag.text.strip()

        if name:
            clipped = item_tag.select_one('.clipped')
            if clipped: 
                clipped.decompose()
            name = name_tag.text.strip()

        if not name_tag or "Shop on eBay" in name_tag.text:
            continue
        name = name_tag.get_text(strip=True)


        #Price
        price = None 
        tags_price = item_tag.select('.s-card__price')
        for price_tag in tags_price: 
            price = price_fxn(price_tag.text.strip())

        # Status 
        status = None 
        for tags in item_tag.select('.s-card__subtitle-row'):
            status = tags.text.strip()
        
        free_returns = False
        items_sold = None
        shipping = None

        attribute_rows = item_tag.select('.s-card__attribute-row')

        for row in attribute_rows:
            row_text = row.text.lower()

            #SOLD ITEMS
            if 'sold' in row_text:
                items_sold = sold_fxn(row.text)
                
        #Shipping
            elif 'free returns' in row_text:
                free_returns = True

            elif 'shipping' in row_text or 'delivery' in row_text:
                shipping = shipping_fxn(row.text)
        
        items.append({
            'name':name, 
            'price':price,
            'status': status, 
            'shipping':shipping, 
            'free_returns': free_returns,
            'items_sold':items_sold
        })

filename = args.search_term + '.json'
with open(filename, 'w') as f:
    json.dump(items, f, indent=4)
print(f'Saved {len(items)} iems to {filename}')

if args.csv:
    filename = filename_base + ".csv"

    with open(filename, "w", newline="") as f:
        writer = csv.DicWriter(f, filename=[
            "name",
            "price",
            "status", 
            "shipping",
            "free_returns", 
            "items_sold" 
            ])
        writer.writeheader()
        writer.writerow(items)
                
else:
    filname = filename_base + ".json"
            
    with open(filename, "w") as f:
        json.dump(items, f, indent=4)
        print(f"{len(items)}) items saved to {filename}") 

    





                
    
        

