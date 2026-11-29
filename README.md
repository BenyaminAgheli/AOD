# Divar Laptop Scraper

## Files

- `config.py`: all shared configuration values.
- `main.py`: runs the complete workflow.
- `scraper.py`: collects listing links and extracts listing details.
- `cpu_extractor.py`: contains the CPU text normalization and matching rules.
- `storage.py`: reads and writes JSON files.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The scripts use the Chromium executable configured in `config.py`.
If your Chromium path differs, change `BROWSER_EXECUTABLE` there.

## Run

```bash
python main.py
```

## Configuration

Change `ADS_LIMIT` in `config.py`:

- `20`: process up to 20 ads.
- `-1`: process all ads.

## Output

- `ads/all_ads.json`: historical archive, grouped by date.
- `ads/YYYY-MM-DD.json`: links discovered today.
- `results/YYYY-MM-DD.json`: full ad details.
