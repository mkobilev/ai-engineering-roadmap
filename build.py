"""Generate Markdown tracks and the two self-contained Pages entry points."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from course import roles

root = Path(__file__).resolve().parent
def read(path):
    return (root/path).read_text(encoding="utf-8")

def write(path, text):
    (root/path).write_text(text, encoding="utf-8")

def seconds(stamp):
    if not re.fullmatch(r'(?:\d+:)?[0-5]\d:[0-5]\d', stamp):
        raise ValueError(f'Некорректное время: {stamp}')
    total = 0
    for part in stamp.split(':'):
        total = total * 60 + int(part)
    return total

videos = json.loads(read('videos.json'))
for vid, info in videos.items():
    duration = seconds(info['duration'])
    if duration <= 0 or not all(info[field].strip() for field in ('skill','description','practice','level')):
        raise ValueError(f'Неполная карточка: {vid}')
    last = -1
    for stamp, title in info['chapters']:
        start = seconds(stamp)
        if not title.strip() or not last < start < duration:
            raise ValueError(f'Проверьте главу {vid} {stamp}')
        last = start

sources = {}
for row in read('resources.txt').splitlines():
    key, label, title, url = row.split('|')
    parsed = urlparse(url)
    if key in sources or parsed.scheme != 'https' or not parsed.hostname:
        raise ValueError(f'Проверьте ресурс {key}')
    video = ''
    if 'youtube' in parsed.hostname or parsed.hostname == 'youtu.be' or 'v' in parse_qs(parsed.query, keep_blank_values=True):
        match = re.fullmatch(r'https://www\.youtube\.com/watch\?v=([\w-]{11})(?:&t=(\d+)s)?', url, re.ASCII)
        if not match or match[1] not in videos:
            raise ValueError(f'Проверьте ссылку и карточку {key}')
        video = match[1]
        if match[2] and int(match[2]) not in [seconds(t) for t,_ in videos[video]['chapters']]:
            raise ValueError(f'Таймкод отсутствует в главах: {key}')
    sources[key] = dict(label=label, title=title, url=url, video=video)

for vid, info in videos.items():
    info['roles'] = [slug for slug,r in roles.items() if any(sources[k]['video']==vid for k in r['refs'])]
    if not info['roles']:
        raise ValueError(f'Нет маршрута для видео {vid}')

files = {p:read('lab/'+p) for p in ['export.py','test_export.py']}
files['search_lab.py'] = 'catalog = ' + roles['aqa']['data'].split('\ncatalog = ',1)[1] + '\n'
write('lab/search_lab.py', files['search_lab.py'])
roles['dev']['files']=['export.py','test_export.py']
roles['aqa']['files']=['search_lab.py']
public='https://mkobilev.github.io/ai-engineering-roadmap/'
index = ''
for slug, r in roles.items():
    steps=r['steps']
    assert len(set(s['key'] for s in steps))==len(steps)
    r['time']=sum(s['minutes'] for s in steps)
    index += f"| [{r['name']}](tracks/{slug}.md) | [{r['title']}]({public}#{slug}) | {r['time']} мин |\n"
    text=f"# {r['name']} · {r['title']}\n\n{r['lead']}\n\n{r['tools']}\n\n[Открыть на сайте]({public}#{slug}) · [Все роли](../README.md)\n\n"
    if slug=='qa':
        text+='[Открыть стенд с заказами]('+public+'#qa/matrix)\n\n'
    for f in r.get('files',[]):
        text+=f'[{f}](../lab/{f})\n\n'
    text+='## Исходные данные\n\n~~~text\n'+r['data']+'\n~~~\n\n'
    for i, s in enumerate(steps,1):
        assert len(s['answers'])==3 and 0<=s['right']<3
        text+=f"## {i}. {s['title']} · {s['minutes']} мин\n\n{s['action']}\n\n"
        if s['extra']:
            text+=s['extra']+'\n\n'
        text+='Передайте агенту исходные данные и формулировку задания.\n\n> '+s['prompt']+'\n\n'+s['question']+'\n\n'
        text+=''.join('- '+a+'\n' for a in s['answers'])
        text+='\n<details><summary>Разбор</summary>\n\n'+s['review']+'\n\n</details>\n\n'
    text+='## Попробуйте на работе\n\n'+r['transfer']+'\n\n## Материалы\n\n'
    for ref in r['refs']:
        x=sources[ref]
        text+=f"- [{x['title']}]({x['url']}) · {x['label']}\n"
        if x['video']:
            v = videos[x['video']]
            text+=f"  - {v['duration']} · {v['level']} уровень · {v['skill']}\n  - Практика. {v['practice']}\n"
    write('tracks/'+slug+'.md',text)
metadata = {
    'title': 'ИИ-агенты в работе — практикум для IT-команд | AI Roadmap',
    'description': 'Научитесь работать с ИИ-агентами и проверять их ответы. 20 заданий с разбором для разработчиков, QA, аналитиков, DevOps и тимлидов. Примеры промптов и видео.',
    'public': public,
    'image': public + 'social-preview.png',
    'alt': 'AI Roadmap — ИИ-агенты в работе. 6 маршрутов и 20 заданий с разбором.',
}
schema = {
    '@context': 'https://schema.org', '@type': 'Course',
    'name': 'ИИ-агенты в работе', 'inLanguage': 'ru', 'isAccessibleForFree': True,
    'url': public, 'image': metadata['image'], 'description': metadata['description'],
    'provider': {'@type': 'Organization', 'name': 'AI Roadmap', 'url': public},
}
routes = '\n'.join(
    f'<li><a href="https://github.com/mkobilev/ai-engineering-roadmap/blob/main/tracks/{slug}.md">'
    f'{escape(r["name"])} — {escape(r["title"])}</a></li>' for slug, r in roles.items()
)
page = read('template.html')
for key, value in metadata.items():
    page = page.replace('{{' + key + '}}', escape(value))
page = page.replace('{{routes}}', routes)
page = page.replace('{{schema}}', json.dumps(schema, ensure_ascii=False).replace('<', r'\u003c'))
data=dict(roles=roles,files=files,sources=sources,videos=videos)
page=page.replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c'))
for dest in ('docs/index.html','index.html'):
    write(dest,page)
write('README.md',read('readme.in').replace('<!--routes-->',index.rstrip()))
