from scraper import get_latest_pdf_url
from downloader import download_pdf
from pdf_parser import extract_prayer_times

pdf_url = get_latest_pdf_url()
pdf_path = download_pdf(pdf_url)

def run_pipeline():
    print("Fetching the latest timetable PDF URL...")
    pdf_url = get_latest_pdf_url()
    
    print(f"Downloading PDF from {pdf_url}...")
    pdf_path = download_pdf(pdf_url)
    
    print(f"Extracting prayer times from {pdf_path}...")
    prayer_times = extract_prayer_times(pdf_path)
    
    print("Pipeline completed. Extracted prayer times: ")
    print(f"{len(prayer_times)} entries found.") #the len function is used to count the number of entries in the prayer_times list and print that count to the console. This provides feedback on how many prayer time entries were successfully extracted from the PDF.
    
    return prayer_times

if __name__ == "__main__":
    run_pipeline()