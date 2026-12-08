import feedparser
from datetime import datetime, timedelta, timezone
from sympy import public
import requests
from selenium import webdriver
from bs4 import BeautifulSoup

def read_feed_yahoo():
    #search the yahoo rss feed
    feed = feedparser.parse('https://finance.yahoo.com/news/rssindex')
    print(f'Found {len(feed.entries)} yahoo entries')

    news = []

    now = datetime.now(timezone.utc)
    max_age = timedelta(hours=24)

    for entry in feed.entries:

        pub_datetime = datetime.strptime(
            entry.published,
            "%Y-%m-%dT%H:%M:%SZ"
        ).replace(tzinfo=timezone.utc)

        if pub_datetime >= max_age:
            news.append({
                'title': entry.title,
                'link': entry.link,
                'published': entry.published,
            })

    return news

def read_feed_expansion():
    from email.utils import parsedate_to_datetime

    economia = feedparser.parse('https://e01-expansion.uecdn.es/rss/economia.xml')
    banca = feedparser.parse('https://e01-expansion.uecdn.es/rss/empresasbanca.xml')

    print(f'Found expansion {len(economia.entries) + len(banca.entries)} entries')

    news = []

    today = datetime.today().date()
    yesterday = today - timedelta(days=1)

    for entry in range(len(economia.entries)):

        pub_datetime = parsedate_to_datetime(economia.entries[entry].published)

        pub_date = pub_datetime.date()

        if pub_date == today or pub_date == yesterday: #change this
            news.append({
            'title': economia.entries[entry].title,
            'link': economia.entries[entry].link,
            'published': economia.entries[entry].published,
        })

    for entry in range(len(banca.entries)):

        pub_datetime = parsedate_to_datetime(banca.entries[entry].published)

        pub_date = pub_datetime.date()

        if pub_date == today or pub_date == yesterday: #change this
            news.append({
            'title': banca.entries[entry].title,
            'link': banca.entries[entry].link,
            'published': banca.entries[entry].published,
        })

    return news

def read_feed_eleconomista():

    news = []

    for i in range(1, 4):
        url = f'https://www.eleconomista.es/noticias/economia/Pagina/{i}'

        driver = webdriver.Chrome()

        driver.get(url)
        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')

        driver.quit()

        content = soup.find('div', class_='main-content')
        titles = content.find_all('h2', class_='h3')

        for i in titles:
            title = i.text
            link = i.a.get('href')

            news.append({
                'title': title,
                'link': link.replace('//', 'http://'),
            })

    return news

def read_feed_elconfidencial():
    mercados = feedparser.parse('https://rss.elconfidencial.com/mercados/')
    economia = feedparser.parse('https://rss.elconfidencial.com/economia/')
    espana = feedparser.parse('https://rss.elconfidencial.com/espana/')

    feed = mercados.entries + economia.entries + espana.entries
    news = []

    max_age = datetime.now(timezone.utc) - timedelta(hours=24)

    for entry in feed:

        pub_datetime = datetime.fromisoformat(entry.published.replace("Z", "+00:00")).astimezone(timezone.utc)

        if pub_datetime >= max_age:
            news.append({
                'title': entry.title,
                'link': entry.link,
                'published': entry.published,
            })

    return news

def read_feeds():

    #yahoo = read_feed_yahoo()
    #print(f'Passed {len(yahoo)} yahoo entries')
    expansion = read_feed_expansion()
    print(f'Passed {len(expansion)} expansion entries')

    eleconomista = read_feed_eleconomista()
    print(f'Passed {len(eleconomista)} eleconomista entries')

    elconfidencial = read_feed_elconfidencial()
    print(f'Passed {len(elconfidencial)} elconfidencial entries')

    news = expansion + eleconomista + elconfidencial
    print(f'Found {len(news)} entries')

    return news

if __name__ == '__main__':
    print(read_feeds())
