# AliExpress Search Scraper

Fully automated scraper for **AliExpress search results** using **Selenium** and `undetected-chromedriver`.

## Features

* Scrapes **all pages** (60 products per page)
* Works with **any search query**
* Extracts data directly from **network JSON** (stable against HTML changes)
* Handles pagination, including a **special case for page 1**
* Saves **sorted results** to Excel (`.xlsx`)

> **Tested:** December 2025 — successfully scraped **3601 products** in one run.

---

## Fields Extracted

* `title` — Product title
* `price` — Sale price (formatted)
* `rating` — Star rating
* `orders` — Number of orders / sales
* `url` — Direct product link

---

## Requirements

* Python **3.9+**
* Google Chrome (latest version)
* Packages listed in `requirements.txt`

---

## Installation

```bash
git clone https://github.com/N1nerox/aliexpress-search-scraper.git
cd aliexpress-search-scraper

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

---

## Usage

Edit the **SEARCH_QUERRY** at the **top of `main.py`**:

```python
SEARCH_QUERY = "JJK statues"  # Change to any query
```

Run the scraper:

```bash
python main.py
```

### What the script does

1. Opens Google Chrome
2. Performs the search
3. Automatically parses **every page**
4. Returns to **page 1** and parses it
5. Saves results to:

   ```
   aliexpress_products_YYYYMMDD_HHMMSS.xlsx
   ```

Results are **sorted by orders (descending)**.

---

## Important Notes

* AliExpress JSON structure is current as of **December 2025**
* If parsing fails, enable debug logging in `read_logs()`
* **Do not run excessively** — risk of temporary IP block
* For **personal use only** — respect AliExpress ToS
* Runtime: **5–20 minutes**, depending on number of pages

---

## Debugging

If you see:

```
No items found in JSON
```

Uncomment the following lines in `read_logs()`:

```python
# with open("debug_raw_json.json", "w", encoding="utf-8") as f:
#     json.dump(data, f, ensure_ascii=False, indent=2)
```

This will save the raw JSON response for inspection.

---

## License

Personal / educational use only.
