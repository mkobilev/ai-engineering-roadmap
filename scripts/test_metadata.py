import json
import struct
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'meta' and 'content' in attrs:
            key = attrs.get('property') or attrs.get('name')
            self.tags.setdefault(key, []).append(attrs['content'])
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.links.append(attrs['href'])


class SocialMetadata(unittest.TestCase):
    def test_static_card(self):
        html = (ROOT / 'index.html').read_text(encoding='utf8')
        page = Page()
        page.feed(html.split('</head>')[0])
        base = 'https://mkobilev.github.io/ai-engineering-roadmap/'
        self.assertEqual(page.links, [base])
        self.assertEqual(page.tags['og:url'], [base])
        self.assertEqual(page.tags['twitter:card'], ['summary_large_image'])
        schema = json.loads(html.split('<script type="application/ld+json">')[1].split('</script>')[0])
        self.assertEqual(schema['@type'], 'Course')
        self.assertEqual(schema['url'], base)
        self.assertEqual(page.tags['description'], [schema['description']])
        title = html.split('<title>')[1].split('</title>')[0]
        self.assertIn(schema['name'], title)
        for prefix in ('og:', 'twitter:'):
            self.assertEqual(page.tags[prefix+'title'], [title])
            self.assertEqual(page.tags[prefix+'description'], [schema['description']])
            self.assertEqual(page.tags[prefix+'image'], [schema['image']])
            self.assertTrue(page.tags[prefix+'image:alt'][0])
        self.assertEqual(schema['image'], base+'social-preview.png')
        png = (ROOT / 'social-preview.png').read_bytes()
        self.assertEqual(png[:8], bytes.fromhex('89504e470d0a1a0a'))
        size = struct.unpack('>II', png[16:24])
        self.assertEqual(size, (1200, 630))
        for dim, pixels in zip(('width', 'height'), size):
            self.assertEqual(page.tags['og:image:'+dim], [str(pixels)])
        self.assertEqual(html.split('</main>')[0].count('/blob/main/tracks/'), 6)
        self.assertNotIn('{{', html.split('</main>')[0])
