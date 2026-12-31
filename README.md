# ИИ-агенты в работе

[Открыть сайт](https://mkobilev.github.io/ai-engineering-roadmap/) · [Видео и статьи](https://mkobilev.github.io/ai-engineering-roadmap/#library)

Выберите задачу, похожую на вашу. В каждой главе можно забрать готовый пример для агента, попробовать решить задачу самостоятельно и свериться с разбором. В [библиотеке](https://mkobilev.github.io/ai-engineering-roadmap/#library) выберите роль и уровень, найдите нужную главу и выполните задание под видео. Просмотр отмечается вручную и не влияет на прогресс по занятиям.

| Роль | Задача | Практика |
|---|---|---|
| [Разработчик](tracks/dev.md) | [Откуда взялся 31-й день?](https://mkobilev.github.io/ai-engineering-roadmap/#dev) | 75 мин |
| [Ручное тестирование](tracks/qa.md) | [Куда пропали заказы после сброса?](https://mkobilev.github.io/ai-engineering-roadmap/#qa) | 40 мин |
| [Автоматизация QA](tracks/aqa.md) | [Почему зелёный тест пропустил баг?](https://mkobilev.github.io/ai-engineering-roadmap/#aqa) | 70 мин |
| [Системный аналитик](tracks/analyst.md) | [Две заявки на одно место](https://mkobilev.github.io/ai-engineering-roadmap/#analyst) | 60 мин |
| [DevOps / SRE](tracks/ops.md) | [После релиза выросла задержка](https://mkobilev.github.io/ai-engineering-roadmap/#ops) | 50 мин |
| [Тимлид](tracks/lead.md) | [Агент сэкономил время. Чьё?](https://mkobilev.github.io/ai-engineering-roadmap/#lead) | 55 мин |

Для первого знакомства подойдёт [стенд с заказами](https://mkobilev.github.io/ai-engineering-roadmap/#qa/matrix). Введите «кофе», сбросьте фильтр и посмотрите, какие заказы вернулись. Стенд работает прямо в браузере.

## Как заниматься

Скопируйте запрос вместе с учебными данными и передайте его в чат или агенту. Если работаете в OpenCode, начните с Plan. Переходите к изменению файлов в Build после проверки плана. Оставьте агенту доступ только к отдельной папке с упражнением. Данные в примерах вымышлены. Не добавляйте пароли или реальные журналы.

Сайт сохраняет отметки в текущем браузере. Старые отметки первого издания не засчитываются за новые задания. Ссылки на прежние маршруты открывают соответствующую роль. Запросы к моделям сайт не отправляет. Обложки загружаются с YouTube. При открытии через HTTP или HTTPS сайт подключает Яндекс Метрику с Вебвизором для анализа посещений и действий на страницах. При открытии HTML с диска скрипт Метрики не запускается.

## Локальный запуск

Откройте index.html или выполните в корне проекта команду и перейдите на http://127.0.0.1:8000/.

~~~sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
~~~

Для пересборки нужен Python 3.10+, для проверки логики — Node.js 18+. Внешние библиотеки не требуются.

~~~sh
python3 build.py
python3 -m unittest discover -s lab -v
node check.cjs
git diff --exit-code -- README.md docs tracks index.html lab/search_lab.py
~~~

GitHub Pages публикует корень main. В docs лежит тот же сайт. [Как добавить материал](CONTRIBUTING.md)

## Разработка

[План работ](ROADMAP.md) · [Журнал изменений](CHANGELOG.md) · [Инструкции для агентов](AGENTS.md) · [Процесс OpenSpec](DEVELOPMENT.md) · [Каталог возможностей](FEATURES.md) · [Архитектура](ARCHITECTURE.md)
