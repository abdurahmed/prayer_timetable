import json
from pathlib import Path
from flask import Flask, render_template
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'Data'

# Initialize Flask app
app = Flask(__name__, template_folder= BASE_DIR/'Templates')

PRAYER_CARD_FIELDS = [
    ('Fajr', 'fajr_start', 'fajr_jamaah'),
    ('Dhuhr', 'dhuhr_start', 'dhuhr_jamaah'),
    ('Asr', 'asr_start', 'asr_jamaah'),
    ('Maghrib', None, 'maghrib_jamaah'),
    ('Isha', 'isha_start', 'isha_jamaah')
]

DAILY_HADEETHS = [
    {
        'title': 'Intentions',
        'text': 'Actions are judged according to intentions.',
        'reference': 'Bukhari and Muslim'
    },
    {
        'title': 'Consistency',
        'text': 'The most beloved deeds to Allah are those done consistently, even if they are small.',
        'reference': 'Bukhari and Muslim'
    },
    {
        'title': 'Good Character',
        'text': 'The best of people are those with the best character.',
        'reference': 'Tirmidhi'
    },
    {
        'title': 'Kind Speech',
        'text': 'Whoever believes in Allah and the Last Day should speak good or remain silent.',
        'reference': 'Bukhari and Muslim'
    },
    {
        'title': 'Brotherhood',
        'text': 'None of you truly believes until he loves for his brother what he loves for himself.',
        'reference': 'Bukhari and Muslim'
    },
    {
        'title': 'Cleanliness',
        'text': 'Purification is half of faith.',
        'reference': 'Muslim'
    },
    {
        'title': 'Ease',
        'text': 'Make things easy and do not make them difficult.',
        'reference': 'Bukhari and Muslim'
    }
]

def parse_prayer_time(time_value, prayer_name):
    prayer_time = datetime.strptime(str(time_value).zfill(5), '%H:%M').time()

    if prayer_name in {'Dhuhr', 'Asr', 'Maghrib', 'Isha'} and prayer_time.hour < 12:
        return prayer_time.replace(hour=prayer_time.hour + 12)

    return prayer_time


def get_next_prayer (todays_row, next_day_row=None, now=None):
    
    if now is None:
        now = datetime.now().time()
    
    prayer_fields = [
        ('Fajr', 'fajr_jamaah'),
        ('Dhuhr', 'dhuhr_jamaah'),
        ('Asr', 'asr_jamaah'),
        ('Maghrib', 'maghrib_jamaah'),
        ('Isha', 'isha_jamaah')
    ]
        
    for prayer_name, jamaah_field in prayer_fields:
        
        prayer_time = parse_prayer_time(todays_row[jamaah_field], prayer_name)
        if now < prayer_time:
            return {
                'name': prayer_name,
                'time': todays_row[jamaah_field]
            }
            
    return {
        'name': 'Fajr',
        'time': next_day_row['fajr_jamaah'] if next_day_row else 'New Month. Time will be updated soon'
    }


def build_today_schedule(current_row, next_prayer):
    schedule = []

    for prayer_name, start_field, jamaah_field in PRAYER_CARD_FIELDS:
        schedule.append({
            'name': prayer_name,
            'start': current_row.get(start_field) if start_field else None,
            'jamaah': current_row.get(jamaah_field),
            'is_next': bool(next_prayer and next_prayer['name'] == prayer_name)
        })

    return schedule


def get_timetable_title(prayer_timetable):
    if not prayer_timetable:
        return 'Prayer Timetable'

    first_row = prayer_timetable[0]
    last_row = prayer_timetable[-1]
    gregorian_month = first_row.get('gregorian_month', '')
    hijri_month = first_row.get('hijri_month', '')

    if last_row.get('hijri_month') and last_row.get('hijri_month') != hijri_month:
        hijri_month = f"{hijri_month} / {last_row.get('hijri_month')}"

    return f"{gregorian_month} Prayer Timetable | {hijri_month}"


def get_daily_hadeeth(day_number):
    return DAILY_HADEETHS[(day_number - 1) % len(DAILY_HADEETHS)]

@app.route('/')
def home():
    json_path = DATA_DIR / 'prayer_times.json'
    
    with open(json_path, 'r', encoding='utf-8') as f:
        prayer_timetable = json.load(f)
        
        todays_day = datetime.now().day # Get the current day as an integer (e.g., 1, 2, ..., 31)
        current_row = None
        next_row = None
        
        for i, row in enumerate(prayer_timetable):
            if int(row['gregorian_day']) == todays_day:
                current_row = row
                next_row = prayer_timetable[i + 1] if i + 1 < len(prayer_timetable) else None
                break
            
        next_prayer = get_next_prayer(current_row, next_row) if current_row else None
        today_schedule = build_today_schedule(current_row, next_prayer) if current_row else []
        timetable_title = get_timetable_title(prayer_timetable)
        daily_hadeeth = get_daily_hadeeth(todays_day)
    
    return render_template(
            'index.html'
            , prayer_timetable=prayer_timetable
            , current_row=current_row
            , next_prayer=next_prayer
            , today_schedule=today_schedule
            , timetable_title=timetable_title
            , daily_hadeeth=daily_hadeeth
            , todays_day=todays_day
            )

if __name__ == '__main__':
    app.run(debug=True)
