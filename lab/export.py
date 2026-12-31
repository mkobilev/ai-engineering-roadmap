"""Учебный экспорт событий. В стартовой версии есть дефект."""
import csv
import io
from datetime import date

EVENTS = [('2027-01-01', 'Вход'), ('2027-01-30', 'Отчёт, PDF'),
          ('2027-01-31', 'Выход')]


def export(start, end):
    days = (date.fromisoformat(end) - date.fromisoformat(start)).days
    if days < 0 or days > 30:
        raise ValueError('range')
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['date', 'event'])
    writer.writerows(row for row in EVENTS if start <= row[0] <= end)
    return output.getvalue()


if __name__ == '__main__':
    import sys
    print(export(*sys.argv[1:]), end='')
