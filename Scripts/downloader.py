import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent # Get the parent directory of the current file (which is 'Scripts')
DATA_DIR = BASE_DIR / 'data'

def download_pdf(pdf_url, output_path = None):
    
    '''
    Downloads a PDF from the given URL and saves it to the specified output path.
    Returns the saved file path.
    '''
    
    DATA_DIR.mkdir(parents=True, exist_ok=True) # Ensure the data directory exists. Parents=True allows the creation of parent directories if they don't exist, and exist_ok=True prevents an error if the directory already exists.
    
    if output_path is None:
        output_path = DATA_DIR / 'latest_timetable.pdf' # Default output path
    
    response = requests.get(pdf_url, timeout=20)
    
    if response.status_code == 200:
        with open(output_path, 'wb') as f:
            f.write(response.content) # Write the PDF content to a file
        print(f"PDF downloaded successfully: {output_path}")
        return output_path
    else:
        raise Exception(f"Failed to download PDF. Status code: {response.status_code}")
        return None
    