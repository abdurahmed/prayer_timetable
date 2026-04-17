from sys import exception

from bs4 import BeautifulSoup
import requests

def get_latest_pdf_url():
    """
    Fetches the latest PDF URL from the specified category page of the Wright Street Mosque website.
    """
    
    category_url = "https://www.wrightstreetmosque.com/category/prayer-timetables/"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    # Step 1: Fetch the category page and extract the latest post URL
    category_response = requests.get(category_url, headers=headers, timeout=20)

    if category_response.status_code != 200:
        raise Exception(f"Failed to fetch category page. Status code: {category_response.status_code}")
    
    category_soup = BeautifulSoup(category_response.text, 'html.parser')
        
    titles = category_soup.select('h3.entry-title a') #searches html structure and finds all a tags that are children of h3 tags with class entry-title, which is the structure of the post titles on the category page
        
    if not titles:
        raise Exception("No timetable posts found on the category page.")
    
    latest_post_url = titles[0].get("href") #gets the value of the href attribute of the first a tag, which is the URL of the latest timetable post

    # Step 2: Opening latest post url and extract pdf file
    latest_post_response = requests.get(latest_post_url, headers=headers, timeout=20)
    
    if latest_post_response.status_code != 200:
        raise Exception(f"Failed to fetch the latest post page. Status code: {latest_post_response.status_code}")


    latest_post_soup = BeautifulSoup(latest_post_response.text, 'html.parser') #parses the HTML content of the latest post page using BeautifulSoup
    
    pdf_links = latest_post_soup.select('a[href$=".pdf"]') #searches the HTML structure of the latest post page and finds all a tags that have an href attribute ending with .pdf, which is the structure of the PDF links on the post page
    
    if not pdf_links:
        raise Exception("No PDF links found in the latest post.")
                
    pdf_url = pdf_links[0].get("href")
    
    return pdf_url

if __name__ == "__main__":
    print(get_latest_pdf_url())