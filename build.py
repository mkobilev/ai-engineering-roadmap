"""Generate Markdown tracks and the two self-contained Pages entry points."""
import json
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from course import roles

root = Path(__file__).resolve().parent
def read(path):
    return (root/path).read_text(encoding="utf-8")

def write(path, text):
    (root/path).write_text(text, encoding="utf-8")

sources = {}
for row in read('resources.txt').splitlines():
    key, label, title, url = row.split('|')
    assert key not in sources and url.startswith('https://')
    video = parse_qs(urlparse(url).query).get('v',[''])[0]
    sources[key] = dict(label=label, title=title, url=url, video=video)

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
    write('tracks/'+slug+'.md',text)
data=dict(roles=roles,files=files,sources=sources)
page=read('template.html').replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c'))
for dest in ('docs/index.html','index.html'):
    write(dest,page)
write('README.md',read('readme.in').replace('<!--routes-->',index.rstrip()))
