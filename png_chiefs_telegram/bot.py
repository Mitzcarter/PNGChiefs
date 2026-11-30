"""Monitor the public PNG Chiefs news page and notify a Telegram group."""
import os, json, re, time, html
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup

BASE = 'https://nrlpng.co'
LISTING = BASE + '/news/'
STATE = Path('seen.json')
HEADERS = {'User-Agent': 'Mozilla/5.0 (compatible; ChiefsNewsNotifier/1.0; personal noncommercial link monitoring)'}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)
CATEGORIES = {'news', 'signings', 'commercial', 'community', 'media-release', 'uncategorized'}


def page(url):
    r = SESSION.get(url, timeout=25)
    r.raise_for_status()
    return BeautifulSoup(r.text, 'html.parser')


def candidate_links(soup):
    found = []
    for a in soup.select('a[href]'):
        url = urljoin(LISTING, a.get('href', ''))
        parsed = urlparse(url)
        parts = [p for p in parsed.path.split('/') if p]
        if parsed.netloc not in {'nrlpng.co', 'www.nrlpng.co'} or len(parts) != 2:
            continue
        if parts[0] not in CATEGORIES:
            continue
        # Ignore obvious UI links when possible.
        if url not in found:
            found.append(url)
    return found


def article(url):
    soup = page(url)
    h1 = soup.select_one('h1')
    if not h1:
        raise ValueError('Article title not found: ' + url)
    title = h1.get_text(' ', strip=True)
    description = ''
    for selector in ('meta[property="og:description"]', 'meta[name="description"]'):
        tag = soup.select_one(selector)
        if tag and tag.get('content'):
            description = tag['content'].strip()
            break
    if not description:
        for p in soup.select('main p, article p'):
            s = p.get_text(' ', strip=True)
            if len(s) > 45:
                description = s
                break
    image = None
    for selector in ('meta[property="og:image"]', 'meta[name="twitter:image"]'):
        tag = soup.select_one(selector)
        if tag and tag.get('content'):
            image = urljoin(url, tag['content'])
            break
    return {'title': title, 'description': description[:550], 'image': image, 'url': url}


def telegram(method, data):
    token = os.environ['TELEGRAM_BOT_TOKEN']
    response = SESSION.post(f'https://api.telegram.org/bot{token}/{method}', data=data, timeout=35)
    response.raise_for_status()
    result = response.json()
    if not result.get('ok'):
        raise RuntimeError(f'Telegram {method} error: {result.get("description")}')
    return result


def send(item):
    chat = os.environ['TELEGRAM_CHAT_ID']
    title = html.escape(item['title'])
    description = html.escape(item['description'])
    url = html.escape(item['url'], quote=True)
    caption = f'🏉 <b>PNG Chiefs | Official Website</b>\n\n<b>{title}</b>'
    if description:
        caption += f'\n\n{description}'
    caption += f'\n\n<a href="{url}">Read the full announcement</a>'
    payload = {'chat_id': chat, 'parse_mode': 'HTML', 'disable_web_page_preview': 'true'}
    # Image sending is an optional enhancement. Fall back to a text message.
    if item['image']:
        try:
            photo_payload = {'chat_id': chat, 'photo': item['image'], 'caption': caption[:1024], 'parse_mode': 'HTML'}
            telegram('sendPhoto', photo_payload)
            return
        except (requests.RequestException, RuntimeError) as e:
            print('Photo unavailable, sending text:', str(e)[:160])
    payload['text'] = caption[:4096]
    telegram('sendMessage', payload)


def main():
    if not os.environ.get('TELEGRAM_BOT_TOKEN') or not os.environ.get('TELEGRAM_CHAT_ID'):
        raise SystemExit('Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID as repository secrets.')
    soup = page(LISTING)
    links = candidate_links(soup)
    if not links:
        raise SystemExit('No article links found. Site structure may have changed. No messages sent.')
    print(f'Found {len(links)} article links.')
    if STATE.exists():
        state = json.loads(STATE.read_text(encoding='utf-8'))
        seen = set(state.get('seen', []))
        initialized = True
    else:
        seen = set()
        initialized = False
    if not initialized:
        # Start without blasting the Telegram group with the entire archive.
        STATE.write_text(json.dumps({'seen': links}, indent=2), encoding='utf-8')
        print('Initial baseline saved. Future articles will be sent.')
        return
    new = [link for link in reversed(links) if link not in seen]
    print(f'{len(new)} unseen article(s).')
    # Limit each run for group safety, catching up over future runs.
    for link in new[:10]:
        item = article(link)
        send(item)
        seen.add(link)
        STATE.write_text(json.dumps({'seen': sorted(seen)}, indent=2), encoding='utf-8')
        time.sleep(1)


if __name__ == '__main__':
    main()
