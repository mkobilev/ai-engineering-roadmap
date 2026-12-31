from pathlib import Path
import json

root = Path(__file__).resolve().parent
roles = dict(dev='Разработчик', qa='Ручное тестирование', aqa='Автоматизация QA',
             analyst='Аналитик', ops='DevOps / SRE', lead='Тимлид')
def rows(name):
    for line in (root / name).read_text(encoding='utf8').splitlines():
        yield line.split('|')

sources = {key: [kind, title, url] for key, kind, title, url in rows('resources.txt')}
lessons = []
for role, key, minutes, title, theory, prompt, check, refs in rows('lessons.txt'):
    assert role in ['base', *roles] and key not in [x['key'] for x in lessons]
    assert all(r in sources for r in refs.split())
    lessons.append(dict(role=role,key=key,time=int(minutes),title=title,
                        theory=theory,prompt=prompt,check=check,refs=refs.split()))
for role, name in roles.items():
    text = f'# {name}\n\n[Учебные данные и запуск](../lab/README.md) · [Все роли](../README.md)\n\n'
    units = [x for x in lessons if x['role'] in ('base',role)]
    assert len(units) == 5
    for i, unit in enumerate(units,1):
        text += ('## '+str(i)+'. {title} · {time} мин\n\n{theory}\n\n'
                 '> {prompt}\n\n**Самопроверка**\n\n{check}\n\n').format(**unit)
        for ref in unit['refs']:
            kind,title,url = sources[ref]
            text += f'- [{title}]({url}) — {kind}\n'
        text += '\n'
    (root/'tracks'/f'{role}.md').write_text(text, encoding='utf8')
data = dict(roles=roles, lessons=lessons, sources=sources,
            lab=(root/'lab/README.md').read_text(encoding='utf8'),
            code=(root/'lab/export.py').read_text(encoding='utf8'),
            tests=(root/'lab/test_export.py').read_text(encoding='utf8'))
html = (root/'template.html').read_text(encoding='utf8')
(root/'docs/index.html').write_text(html.replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')),encoding='utf8')
# GitHub Pages supports both the repository root and /docs.
(root/'index.html').write_bytes((root/'docs/index.html').read_bytes())
