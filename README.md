# Prayer Timetable

A small Flask web application that displays the Wright Street Mosque prayer timetable, today's prayer schedule, the next jamaa'ah time, and a daily hadith.

The project also includes a simple data pipeline that refreshes the app's JSON data from source files and web data.

## What The App Does

- Scrapes the latest Wright Street Mosque prayer timetable PDF link.
- Downloads the latest timetable PDF.
- Parses the PDF into `Data/prayer_times.json`.
- Loads a random monthly set of 30 hadiths from a local MySQL copy of the Sunnah.com dump.
- Saves the hadith selection to `Data/hadiths.json`.
- Serves the timetable and daily hadith through Flask.

## Project Structure

```text
Prayer-timetable/
├── Data/
│   ├── latest_timetable.pdf
│   ├── prayer_times.json
│   └── hadiths.json
├── Scripts/
│   ├── app.py
│   ├── downloader.py
│   ├── load_hadith.py
│   ├── pdf_parser.py
│   ├── pipeline.py
│   └── scraper.py
├── Templates/
│   └── index.html
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.12
- MySQL running locally
- Sunnah.com SQL dump imported into a local database called `sunnah`
- A `HadithTable` table available in that database

Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

The hadith loader expects your MySQL password to be available as an environment variable:

```bash
export MYSQL_PASSWORD="your_mysql_password"
```

For a persistent local setup on macOS/zsh, add that line to `~/.zshrc`.

## Running The Pipeline

Run the default data refresh pipeline:

```bash
python Scripts/pipeline.py
```

By default, this refreshes the prayer timetable only:

1. Finds the latest prayer timetable PDF.
2. Downloads it to `Data/latest_timetable.pdf`.
3. Parses prayer times into `Data/prayer_times.json`.
4. Validates the generated prayer timetable data before completing.

To also refresh the monthly hadith selection from your local MySQL Sunnah dump, run:

```bash
python Scripts/pipeline.py --with-hadiths
```

The `--with-hadiths` option requires the local MySQL setup described above. Without that option, the pipeline does not connect to MySQL and will not regenerate `Data/hadiths.json`.

## Running The Flask App

Start the app:

```bash
python Scripts/app.py
```

Then open the local URL shown in the terminal, usually:

```text
http://127.0.0.1:5000
```

## Data Notes

`Data/raw/` is ignored by git and should be used for local SQL dumps or large raw files.

The live Flask app reads from the generated JSON files in `Data/`, so the app does not need to query MySQL on every page load.

## Future Improvements

- Schedule `Scripts/pipeline.py` to run monthly.
- Add automated tests for the parser, hadith selection, and validation logic.
- Replace `print()` calls with Python logging.
- Add stronger validation for prayer time formats.
