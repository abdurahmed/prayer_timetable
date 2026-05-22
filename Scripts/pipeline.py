import argparse
from scraper import get_latest_pdf_url
from downloader import download_pdf
from pdf_parser import extract_prayer_times


def validate_prayer_times(prayer_times):
    required_fields = [
        "day", "hijri_day", "hijri_month", "gregorian_day", "gregorian_month",
        "fajr_start", "fajr_jamaah", "sunrise",
        "dhuhr_start", "dhuhr_jamaah",
        "asr_start", "asr_jamaah",
        "maghrib_jamaah",
        "isha_start", "isha_jamaah"
    ]
    
    if not prayer_times:
        raise RuntimeError("No prayer times extracted. Please check the PDF parsing logic.")
        
    for row in prayer_times:
        for field in required_fields:
            if field not in row or not row[field]:
                raise RuntimeError(f"Missing required field '{field}' in prayer time entry.")


def validate_hadeeths(hadeeths):
    if not hadeeths:
        raise RuntimeError("No hadeeths extracted. Please check the hadeeth loading logic.")
    
    if len(hadeeths) != 30:
        raise RuntimeError(f"Expected 30 hadeeths, but found {len(hadeeths)}. Please check the hadeeth loading logic.")
    
    for hadeeth in hadeeths:
        if not hadeeth.get('englishText'):
            raise RuntimeError(f"Missing English text: {hadeeth}")
        
        if not hadeeth.get('arabicText'):
            raise RuntimeError(f"Missing Arabic text: {hadeeth}")


def refresh_hadeeths():
    from load_hadith import load_hadeeths_to_json

    print("Loading hadiths into JSON...")
    hadeeths = load_hadeeths_to_json()
    validate_hadeeths(hadeeths)


def refresh_prayer_times():
    print("Fetching the latest timetable PDF URL...")
    pdf_url = get_latest_pdf_url()
    
    print(f"Downloading PDF from {pdf_url}...")
    pdf_path = download_pdf(pdf_url)
    
    print(f"Extracting prayer times from {pdf_path}...")
    prayer_times = extract_prayer_times(pdf_path)
    validate_prayer_times(prayer_times)

    return prayer_times


def run_pipeline(include_hadiths=False):
    if include_hadiths:
        refresh_hadeeths()
    
    prayer_times = refresh_prayer_times()

    print("Pipeline completed. Extracted prayer times: ")
    print(f"{len(prayer_times)} entries found.")
    return prayer_times


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Refresh prayer timetable data.")
    parser.add_argument(
        "--with-hadiths",
        action="store_true",
        help="Also refresh Data/hadiths.json from the local MySQL Sunnah dump."
    )
    args = parser.parse_args()

    run_pipeline(include_hadiths=args.with_hadiths)
