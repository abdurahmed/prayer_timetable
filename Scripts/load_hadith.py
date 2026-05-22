from pathlib import Path
from mysql.connector import connect
import json
import os
import re
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'Data'
OUTPUT_FILE = DATA_DIR / 'hadiths.json'

def mysql_password():
    password = os.getenv('MYSQL_PASSWORD')
    
    if password is None:
        raise RuntimeError("MYSQL_PASSWORD environment variable not set.")
    
    return password

def extract_matn(text):
    match = re.search(r"\[matn\](.*?)\[/matn\]", text, flags=re.DOTALL)
    if match:
        return match.group(1)

    return text

def clean_arabic(text):
    text = text or ""
    text = BeautifulSoup(text, "html.parser").get_text(" ")
    text = re.sub(r"\[/?[a-zA-Z_]+(?: [^\]]*)?\]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def clean_english(text):
    text = BeautifulSoup(text or "", "html.parser").get_text(" ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def load_hadeeths_to_json():
    
    connection = connect(
        host='localhost',
        user='root',
        password=mysql_password(),
        database='sunnah'
    )
    
    hadiths = []
    
    bukhari_cursor = connection.cursor()
    bukhari_cursor.execute('''
                        SELECT
                            h.collection,
                            h.bookNumber,
                            h.hadithNumber,
                            h.englishText,
                            h.arabicText,
                            h.englishgrade1
                        FROM HadithTable h
                        JOIN (
                            SELECT arabicURN
                            FROM HadithTable
                            WHERE collection = 'bukhari'
                            ORDER BY RAND()
                            LIMIT 15
                        ) r ON h.arabicURN = r.arabicURN;
''')
    
    for row in bukhari_cursor:
        hadiths.append({
            'collection': row[0],
            'bookNumber': row[1],
            'hadithNumber': row[2],
            'englishText': clean_english(row[3]),
            'arabicText': clean_arabic(row[4]),
            'englishgrade': row[5]
        })
        
    muslim_cursor = connection.cursor()
    muslim_cursor.execute('''
                        SELECT
                            h.collection,
                            h.bookNumber,
                            h.hadithNumber,
                            h.englishText,
                            h.arabicText,
                            h.englishgrade1
                        FROM HadithTable h
                        JOIN (
                            SELECT arabicURN
                            FROM HadithTable
                            WHERE collection = 'muslim'
                            ORDER BY RAND()
                            LIMIT 15
                        ) r ON h.arabicURN = r.arabicURN;
''')
    
    for row in muslim_cursor:
        hadiths.append({
            'collection': row[0],
            'bookNumber': row[1],
            'hadithNumber': row[2],
            'englishText': clean_english(row[3]),
            'arabicText': clean_arabic(row[4]),
            'englishgrade': row[5]
        })
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(hadiths, f, ensure_ascii=False, indent=4)
    
    print(f"Dumped {len(hadiths)} hadiths to {OUTPUT_FILE}")
    
    muslim_cursor.close()
    bukhari_cursor.close()
    connection.close()
    
    return hadiths
    
if __name__ == "__main__":
    load_hadeeths_to_json()
