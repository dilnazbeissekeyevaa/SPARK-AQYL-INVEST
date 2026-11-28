# Aqyl Invest — MVP

Платформа, которая помогает начинающим инвесторам в Казахстане распознавать мошеннические инвестиционные предложения.

| Слой | Технологии |
|---|---|
| Frontend | Next.js 14 (App Router), React 18 |
| Backend | Python 3.12, FastAPI |
| База данных | PostgreSQL (локально в Docker или Neon) |
| ИИ | LLM-агент с вызовом инструментов: Google Gemini **или** любой OpenAI-совместимый API (OpenAI, Groq, OpenRouter, Ollama) |

## Почему раньше не работал ИИ-агент

На записи экрана видно две отдельные проблемы:

1. **`GEMINI_API_KEY` не задан.** Бэкенд не находил ключ и отвечал «AI guide is not configured».
2. **«Cannot reach the server. Is the backend running?»** Фронт не мог достучаться до FastAPI: бэкенд не был запущен, или фронт обращался не по тому адресу / упирался в CORS.

Что изменено в этой версии:

- Фронтенд всегда ходит на свой собственный адрес `/api/*`, а Next.js проксирует эти запросы на FastAPI (`frontend/app/api/[...path]/route.js`). CORS больше не мешает, а адрес бэкенда задаётся одной переменной `BACKEND_URL`.
- `.env` читается из `backend/.env` независимо от того, из какой папки запущен uvicorn. Раньше это частая причина того, что ключ «не виден».
- Gemini вызывается напрямую по REST, без SDK, поэтому версия библиотеки ни на что не влияет. Сообщения об ошибках понятные: неверный ключ, нет квоты, неверное имя модели, регион недоступен.
- Если ключа нет или провайдер вернул ошибку, агент переходит в **офлайн-режим**: те же инструменты (скан, проверка лицензий, калькуляторы, уроки), но без LLM. На демо чат не упадёт. В шапке чата видно, какой режим сейчас включён.
- Можно подключить не Gemini, а Groq / OpenAI / OpenRouter / локальную Ollama. Это пригодится, если Gemini недоступен из вашего региона или кончилась квота.

## Как устроен агент

`backend/app/agent/` — это цикл с вызовом инструментов (до 5 шагов):

| Инструмент | Что делает |
|---|---|
| `scan_offer` | Ищет признаки мошенничества в тексте (EN/RU/KZ): гарантии, давление, перевод на карту, рефералы, нереальные %, подозрительные ссылки |
| `check_license` | Ищет компанию или домен в копии реестров AFSA/АРРФР в PostgreSQL и ловит домены-клоны |
| `annualize_return` | Пересчитывает «3% в день» в годовые |
| `compound_growth` | Сложный процент, пополнения, инфляция |
| `pyramid_math` | Показывает, почему схема с фиксированной доходностью рушится |
| `find_lesson` | Подбирает уроки Aqyl Academy |

Модель сама решает, какой инструмент вызвать, получает результат и объясняет его на языке пользователя. Арифметику считает Python, а не LLM.

## Запуск: вариант 1, Docker (проще всего)

```bash
cp backend/.env.example backend/.env
# откройте backend/.env и вставьте GEMINI_API_KEY (https://aistudio.google.com/apikey)
docker compose up --build
```

Сайт: http://localhost:3000 · API-доки (Swagger): http://localhost:8000/docs

## Запуск: вариант 2, без Docker

**1. База.** Подойдёт любой PostgreSQL. Для Neon вставьте его строку подключения в `DATABASE_URL` как есть, она преобразуется автоматически.

**2. Бэкенд**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # вставьте GEMINI_API_KEY и DATABASE_URL
uvicorn app.main:app --reload --port 8000
```
Таблицы создаются автоматически при старте.

**3. Фронтенд** (в другом терминале)
```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

## Проверка, что всё работает

```bash
curl http://localhost:8000/api/health
```
Должно быть `"database": {"ok": true}` и `"ai": {"mode": "llm", "provider": "gemini", ...}`.
Если `"mode": "offline"`, в поле `reason` написано, чего не хватает.

Тесты агента (без сети, LLM подменяется заглушкой):
```bash
cd backend && python tests/test_agent.py
```

## Частые ошибки

| Симптом | Решение |
|---|---|
| В чате «Offline mode: No GEMINI_API_KEY…» | Ключ не в `backend/.env`, или бэкенд не перезапущен после правки |
| «gemini returned HTTP 400: API key not valid» | Скопируйте ключ заново, без пробелов и кавычек |
| HTTP 429 | Кончилась бесплатная квота. Подождите минуту или переключитесь на Groq: `LLM_PROVIDER=openai`, `OPENAI_BASE_URL=https://api.groq.com/openai/v1`, `OPENAI_MODEL=llama-3.3-70b-versatile` |
| HTTP 404 | Неверное `GEMINI_MODEL`. Используйте `gemini-2.5-flash` |
| «User location is not supported» | Gemini недоступен из региона сервера. Используйте Groq/OpenRouter |
| «Cannot reach the backend» | Не запущен uvicorn, или в `frontend/.env.local` указан неверный `BACKEND_URL` |
| `database.ok: false` | Проверьте `DATABASE_URL`. Для Neon нужен `?sslmode=require` |

## Реестр лицензий

В `backend/data/licensed_entities.csv` лежат 3 **примерные** строки, чтобы демо работало. Перед защитой выгрузите актуальные данные из официальных реестров (finreg.kz для АРРФР, publicreg.myafsa.com для AFSA) в CSV с колонками `name,regulator,license_type,website,status,source` и загрузите их:

```bash
cd backend && python -m scripts.import_registry path/to/registry.csv
```

## API

`POST /api/scan` · `POST /api/chat` · `GET /api/chat/status` · `GET /api/lessons` · `GET /api/stats` · `GET /api/licenses/search?q=` · `POST /api/waitlist` · `POST /api/auth/register` · `POST /api/auth/login` · `GET /api/me` · `GET /api/me/scans` · `GET /api/health`
