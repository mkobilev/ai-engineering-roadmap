"""Check public course resources without loading video streams."""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def classify(code):
    if 200 <= code < 300:
        return 'OK'
    if code in (404, 410):
        return 'Нет ресурса'
    if code in (401, 403, 429, 451):
        return 'Ограничение доступа'
    if code in (408, 425) or code >= 500:
        return 'Временный сбой'
    return 'Проверить вручную'


def probe(url):
    parsed = urlsplit(url)
    video = parsed.hostname == 'www.youtube.com'
    if video:
        video_id = parse_qs(parsed.query)['v'][0]
        url = 'https://www.youtube.com/oembed?' + urlencode({
            'url': 'https://www.youtube.com/watch?v=' + video_id, 'format': 'json'})
    req = Request(url, headers={'User-Agent': 'AI-Engineering-Roadmap/1.0 (course link check)'})
    for attempt in range(2):
        try:
            with urlopen(req, timeout=12) as response:
                code = response.status
                if video and not json.load(response).get('title'):
                    return 'Проверить вручную', 'Нет заголовка oEmbed'
        except HTTPError as error:
            result = classify(error.code), f'HTTP {error.code}'
        except (URLError, OSError, ValueError) as error:
            result = 'Временный сбой', str(error)
        else:
            return classify(code), f'HTTP {code}'
        if result[0] != 'Временный сбой':
            return result
        if not attempt:
            time.sleep(2)
    return result


def main():
    rows = [line.split('|') for line in (ROOT / 'resources.txt').read_text(encoding='utf8').splitlines()]
    report = ['## Внешние материалы', '', '| Ключ | Адрес | Результат | Причина |', '|---|---|---|---|']
    failed = False
    with ThreadPoolExecutor(max_workers=4) as pool:
        for (key, _, _, url), (status, reason) in zip(rows, pool.map(probe, (row[3] for row in rows))):
            failed |= status == 'Нет ресурса'
            reason = reason.replace('|', '/').replace('\n', ' ')
            report.append(f'| {key} | {url} | {status} | {reason} |')
    print(*report, sep='\n')
    if 'GITHUB_STEP_SUMMARY' in os.environ:
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf8') as out:
            print(*report, sep='\n', file=out)
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
