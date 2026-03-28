# 🖼️ Remove Image Backgrounds (FastAPI)

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

Мини-сервис для удаления фона изображений с удобным API и простой админкой. Поток обрабатывает картинку через внешний Core API (photo2photo), заменяет фон на чистый зелёный, затем локально вырезает фон и возвращает итоговый PNG.

## ✨ Возможности
- REST API для удаления фона с двухступенчатым пайплайном
- Встроенная UI‑страница тестирования (/admin/tester)
- Панель администратора на sqladmin (/sqladmin)
- Автоматическое создание базы данных и статических директорий
- Гибкая конфигурация через переменные окружения

## 📁 Структура
```
Remove-image-backgrounds/
└── remover/
    ├── app/
    │   ├── main.py           # Инициализация FastAPI, роутеры, sqladmin, статик
    │   ├── routers/
    │   │   └── photo.py      # Эндпоинты: remove-background, remove-background-pipeline
    │   ├── services/
    │   │   └── coreapi.py    # Вызов внешнего Core API
    │   ├── ui.py             # /admin/tester
    │   ├── admin.py          # /sqladmin
    │   ├── db.py             # Движок SQLAlchemy (SQLite)
    │   ├── models_sa.py      # Модели БД (DeclarativeBase)
    │   └── config.py         # Настройки (pydantic-settings)
    ├── templates/
    │   ├── tester.html
    │   └── example.html
    ├── requirements.txt
    └── run.py                # Локальный запуск uvicorn
```

## ⚙️ Установка и запуск
1) Установите зависимости:
```
pip install -r remover/requirements.txt
```
2) Задайте переменные окружения (при необходимости авторизации Core API):
```
COREAPI_USERNAME=your_username
COREAPI_PASSWORD=your_password
```
Дополнительно можно переопределять префиксом COREAPI_ значения из [config.py](remover/app/config.py): `default_user_id`, `default_app_id`, `prompt_default`.

3) Запустите сервис:
```
python remover/run.py
# или
uvicorn remover.app.main:app --host 0.0.0.0 --port 9016
```

Откройте в браузере:
- Админ‑UI тестер: http://127.0.0.1:9016/admin/tester
- Swagger: http://127.0.0.1:9016/docs
- SQLAdmin: http://127.0.0.1:9016/sqladmin

## 🔌 Эндпоинты
- POST `/api/v1/remove-background` — прямой вызов Core API (скрыт из схемы)
- POST `/api/v1/remove-background-pipeline` — полный пайплайн:
  1) Core API → зелёный фон
  2) Локальный вырез по зелёному → итоговый PNG  
  Ответ: `{ "detail": "success", "status": 200, "url": "/static/results/final_*.png" }`

Параметры формы:
- `image`: файл
- `prompt`: текст подсказки (по умолчанию — жёсткий chroma key #00FF00)

## 🛡 Безопасность и чистота репозитория
- База данных `remover.db` создаётся автоматически и исключена из git
- Сгенерированные результаты кладутся в `remover/static/results` и исключены из git
- Токены/учётные данные не хранятся в коде — используйте переменные окружения

## 🧩 Зависимости
См. [remover/requirements.txt](remover/requirements.txt):
- fastapi, uvicorn
- sqlmodel, sqladmin, sqlalchemy
- requests, pydantic-settings
- Pillow

## 👤 Автор
Filippov D.A. — Backend Engineer  
Email: phoenixmediacall@gmail.com  
GitHub: https://github.com/FiliDa

---
Если проект полезен — поставьте ⭐ и предлагайте улучшения через Issues.
