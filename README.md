# ЦДЗ Assistant

Стартовый проект учебного помощника в формате Telegram Mini App.

## Что уже есть
- FastAPI backend
- Мини-приложение с адаптивным интерфейсом
- Health-check для Render
- Render Blueprint в `render.yaml`

## Локальный запуск
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Открой http://127.0.0.1:8000.

## Безопасность
Не добавляй токены, пароли или данные школьного аккаунта в GitHub. Секреты хранятся в Environment Variables на Render. Приложение помогает разбирать задания и учиться; пользователь сам проверяет и отправляет свою работу.
