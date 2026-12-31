import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import check_links


class ResourceChecks(unittest.TestCase):
    def test_statuses(self):
        for code, expected in [(200, 'OK'), (404, 'Нет ресурса'), (410, 'Нет ресурса'),
                               (403, 'Ограничение доступа'), (429, 'Ограничение доступа'),
                               (503, 'Временный сбой'), (400, 'Проверить вручную')]:
            with self.subTest(code=code):
                self.assertEqual(check_links.classify(code), expected)

    @patch('check_links.time.sleep')
    @patch('check_links.urlopen')
    def test_transient_failure_retried(self, request, sleep):
        request.side_effect = URLError('timeout')
        status, _ = check_links.probe('https://example.org/article')
        self.assertEqual(status, 'Временный сбой')
        self.assertEqual(request.call_count, 2)

    @patch('check_links.urlopen')
    def test_missing_video(self, request):
        request.side_effect = HTTPError('', 404, 'Not Found', {}, None)
        status, reason = check_links.probe('https://www.youtube.com/watch?v=BH0lUGVtYpA&t=780s')
        self.assertEqual((status, reason), ('Нет ресурса', 'HTTP 404'))
        self.assertIn('/oembed?', request.call_args.args[0].full_url)
        request.assert_called_once()
