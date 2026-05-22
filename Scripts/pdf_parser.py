import json
from pathlib import Path
import pdfplumber
import unicodedata
import re

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'Data'

# Define a mapping of normalized Hijri month names to their proper Unicode display versions
HIJRI_MONTHS = {
    "muharram": {
        "display": "Muḥarram",
        "pattern": r"muharram"
    },
    "safar": {
        "display": "Ṣafar",
        "pattern": r"saff?ar"
    },
    "rabi_al_awwal": {
        "display": "Rabīʿ al-Awwal",
        "pattern": r"rabb?i[\s-]*(al|ul)?[\s-]*aww?al"
    },
    "rabi_al_thani": {
        "display": "Rabīʿ al-Thānī",
        "pattern": r"rabb?i[\s-]*(al|ul|us|uth|ath)?[\s-]*(th|s)?aa?nn?i"
    },
    "jumada_al_ula": {
        "display": "Jumādā al-Ūlā",
        "pattern": r"j(u|a)mm?ah?d?a?[\s-]*(al|ul)?[\s-]*(u|uw|uww|oo)ll?ah?"
    },
    "jumada_al_thani": {
        "display": "Jumādā al-Thāni",
        "pattern": r"j(u|a)mm?ah?d?a?[\s-]*(al|ul|us|uth|ath)?[\s-]*(th|s)?aa?nn?i"
    },
    "rajab": {
        "display": "Rajjab",
        "pattern": r"rajj?ab"
    },
    "shaban": {
        "display": "Shaʿbān",
        "pattern": r"shaa?baa?n"
    },
    "ramadan": {
        "display": "Ramaḍān",
        "pattern": r"ramadaa?n"
    },
    "shawwal": {
        "display": "Shawwāl",
        "pattern": r"shawwaa?l"
    },
    "dhu_al_qadah": {
        "display": "Dhūl Qaʿdah",
        "pattern": r"dhul?[\s-]*(ul|al)?[\s-]*qaa?dah?"
    },
    "dhu_al_hijjah": {
        "display": "Dhūl Ḥijjah",
        "pattern": r"dhul?[\s-]*(ul|al)?[\s-]*hijj?ah?"
    },
}

# Create a list of the normalized hijri month keys for easy indexing and rollover detection
HIJRI_MONTH_KEYS = list(HIJRI_MONTHS.keys())

GREGORIAN_MONTHS = [
    "january", "february", "march", "april",
    "may", "june", "july", "august",
    "september", "october", "november", "december"
]

def clean_cell_value(value):
    if value is None:
        return ""
    
    return re.sub(r'\s+', " ", str(value).strip())

def compress_table_row(row):
    
    compressed_row = []
    for cell in row:
        cell = clean_cell_value(cell)
        
        if not cell:
            continue
        
        compressed_row.append(cell)
        
    return compressed_row

def normalize_text(text):
    """
    This function takes a string input and normalizes it by removing accents and special characters.
    It uses Unicode normalization to decompose characters into their base characters and diacritical marks,
    and then encodes the text to ASCII while ignoring non-ASCII characters. Finally,
    it strips leading and trailing whitespace from the normalized text.
    """
    
    if not text:
        return ""
    
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ASCII', 'ignore').decode('ascii')
    return text.lower().strip()


def safe_value(*values):
    """
    This function takes multiple values as input and returns the first non-empty value. If all values are empty, it returns None.
    """
    
    return next((value for value in values if value), None)


def extract_prayer_times(pdf_filename):
    pdf_path = DATA_DIR / pdf_filename
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    #Open PDF
    with pdfplumber.open(pdf_path) as pdf:
        pdf_first_page = pdf.pages[0] # Get the first page of the PDF
        table = pdf_first_page.extract_table() # Extract the table from the first page
        
        if table is None:
            raise Exception("No table found in the PDF.")
        
        headers = compress_table_row(table[0])
        
        rows = table[1:]
        
        starting_hijri_month_key = None
        
        for header in headers:
            normalised_header = normalize_text(header)
            for hijri_month_key, hijri_month_info in HIJRI_MONTHS.items():
                if re.search(hijri_month_info["pattern"], normalised_header, re.IGNORECASE):
                    starting_hijri_month_key = hijri_month_key
                    break
            if starting_hijri_month_key:
                break
        
        gregorian_month_header = next(
            (header for header in headers if normalize_text(header) in GREGORIAN_MONTHS),
            None
            )
        
        if not starting_hijri_month_key:
            raise Exception("No Hijri month header found in the table.")
        
        if not gregorian_month_header:
            raise Exception("No Gregorian month header found in the table.")
        
        current_hijri_index = HIJRI_MONTH_KEYS.index(starting_hijri_month_key)
        
        previous_hijri_day = None
        
        records = []
        
        for index, row in enumerate(rows, start=1):
            
            row = compress_table_row(row)
            
            if len(row) < 13:
                print(f"Warning: Row {index} is missing values. Skipping: {row}")
                continue
            
            if len(row) != len(headers):
                print(f"Warning: Row {index} has a different number of columns than headers. Skipping this row.")
                continue
            
            hijri_day = int(row[1])
            
            # detect month rollover (e.g., 30 -> 1)
            if previous_hijri_day and hijri_day < previous_hijri_day:
                current_hijri_index += 1
            
            # Convert normalised month name into unicode display version
            hijri_month_key = HIJRI_MONTH_KEYS[current_hijri_index]
            hijri_month = HIJRI_MONTHS[hijri_month_key]['display']

            previous_hijri_day = hijri_day

            
            record = {
                "day": row[0],

                "hijri_day": hijri_day,
                "hijri_month": hijri_month,

                "gregorian_day": row[2],
                "gregorian_month": gregorian_month_header,

                "fajr_start": row[3],
                "fajr_jamaah": row[4],

                "sunrise": row[5],

                "dhuhr_start": row[6],
                "dhuhr_jamaah": row[7],

                "asr_start": row[8],
                "asr_jamaah": row[9],

                "maghrib_jamaah": row[10],

                "isha_start": row[11],
                "isha_jamaah": row[12]
            }
            
            records.append(record)

        output_path = DATA_DIR / 'prayer_times.json'
        
        with open(output_path, 'w') as f:
            json.dump(records, f, indent=4, ensure_ascii=False) # Save the extracted data as a JSON file with indentation for readability and ensure_ascii=False to preserve Unicode characters in the output
        
        return records
        
        
if __name__ == "__main__":
    records = extract_prayer_times("latest_timetable.pdf")

    print(f"Saved {len(records)} prayer time rows to data/prayer_times.json")
    print("PDF parsing completed successfully.")