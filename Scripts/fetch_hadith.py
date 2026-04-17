from pathlib import Path
import json
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'Data'

def fetch_hadith():
    url = 'https://api.sunnah.com/v1/hadiths'