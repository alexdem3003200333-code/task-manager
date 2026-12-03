# Менеджер задач

Django-приложение для личного списка задач: срок, приоритет, отметка о выполнении.
Каждый пользователь видит и меняет только свои задачи.

## Возможности

- регистрация, вход, выход (POST);
- создание, редактирование, удаление с подтверждением;
- переключение состояния «выполнена / в работе»;
- приоритеты с текстовыми и цветовыми метками;
- подсветка просроченных задач;
- адаптивная вёрстка на Bootstrap 4.

## Порядок сортировки списка

1. невыполненные выше выполненных;
2. высокий приоритет, затем обычный, затем низкий;
3. ближайший срок выполнения;
4. задачи без срока — в конце.

## Переменные окружения

| Переменная | Назначение |
| --- | --- |
| `DJANGO_SECRET_KEY` | секретный ключ Django, обязателен в бою |
| `DJANGO_DEBUG` | `1` для отладки, `0` на сервере |
| `DJANGO_ALLOWED_HOSTS` | список хостов через запятую |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | источники для CSRF, через запятую |

Файл `.env` в репозиторий не коммитится. Образец — `.env.example`.

## Локальный запуск

    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

## Развёртывание на учебном сервере

    git clone <адрес репозитория> task_manager
    cd task_manager
    cp .env.example .env
    # впишите в .env свой ключ, IP сервера и выделенный порт
    docker compose up -d --build

Приложение поднимется на порту из `compose.yaml`. База SQLite хранится в `./data`
и переживает перезапуск контейнера.

Точка входа WSGI — `task_manager.wsgi:application`.

## Тесты

    python manage.py test

## Проверка перед сдачей

    python manage.py check
    python manage.py test
