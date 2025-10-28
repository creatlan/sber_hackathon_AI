## Локальная установка и запуск проекта

Коротко: здесь — минимальные шаги для быстрого запуска проекта локально на Windows (PowerShell). Описано: установка Python-зависимостей, запуск MongoDB в Docker, запуск локального Flask-демо и основного FastAPI сервера, сборка и запуск фронтенда на Vite, добавление CLOUD_API в `.env`.

### Предварительные требования
- Windows (PowerShell) — этот документ рассчитан на PowerShell (v5.1+).
- Python 3.10/3.11 (рекомендуется). Проверить: `python --version`.
- Node.js (16+/18+ recommended). Проверить: `node --version` и `npm --version`.
- Docker Desktop (для запуска MongoDB контейнера).

Если чего-то нет — установите заранее (Python, Node, Docker).

---

## 1) Подготовка Python окружения и установка зависимостей

Обычно достаточно одного окружения в корне проекта. Выполните в PowerShell (в корне репозитория):

```powershell
# создать виртуальное окружение
python -m venv .venv

# активировать (PowerShell)
.\.venv\Scripts\Activate.ps1

# обновить pip и установить зависимости основного backend
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

## 2) Наполнение `.env`

Создайте файл `.env` в корне проекта. Пример содержимого:

```
CLOUD_API=REPLACE_WITH_YOUR_KEY
MONGO_URI=mongodb://localhost:27017 # значение по умолчанию
```

Откуда взять ключ CLOUD_API:
- Перейдите на https://cloud.ru — войдите или зарегистрируйтесь.
- В личном кабинете найдите раздел API / Keys / Access tokens (интерфейс может называться по-разному).
- Создайте новый ключ и скопируйте значение в `CLOUD_API`.

Важно: не коммитьте `.env` в git. Добавьте его в `.gitignore`, если ещё не добавлен.

---

## 4) Запуск основного backend (FastAPI / uvicorn)

Основной сервер находится в `backend/app/main.py` (FastAPI). Запуск из корня репозитория (после активации `.venv`):

```powershell
# из корня репозитория, где вы активировали .venv
uvicorn backend.app.main:app --host 0.0.0.0 --port 7777 --reload

# или запустить файл напрямую (main.py содержит uvicorn.run в блоке __main__)
python -m backend.app.main
```

После старта API будет доступен по адресу: http://127.0.0.1:7777

Документация OpenAPI: http://127.0.0.1:7777/docs

---

## 5) Фронтенд — Vite (dev и build)

Перейдите в папку `frontend` и выполните:

```powershell
cd frontend
npm install

# режим разработки (hot-reload) — запустит на http://localhost:5173
npm run dev

# собрать для продакшн
npm run build

# просмотреть собранную версию локально
npm run preview
```

---