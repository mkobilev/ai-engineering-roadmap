import csv
import io
import unittest
from export import export


class ExportTests(unittest.TestCase):
    def test_one_day(self):
        data = export('2027-01-30', '2027-01-30')
        self.assertEqual(list(csv.reader(io.StringIO(data))),
                         [['date', 'event'], ['2027-01-30', 'Отчёт, PDF']])

    def test_reverse(self):
        with self.assertRaises(ValueError):
            export('2027-01-02', '2027-01-01')
