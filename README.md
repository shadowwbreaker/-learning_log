# Менеджер задач

Практическая работа на Python 3.12 и Django 5.2. [Работающее приложение](https://learning-log-rksi.vercel.app/task-manager/) · [Ветка GitHub](https://github.com/shadowwbreaker/-learning_log/tree/practice-2-task-manager).

## Локальный запуск

```sh
python3.12 -m venv ll_env
source ll_env/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

В Windows используйте `py -3.12 -m venv ll_env` и `.\ll_env\Scripts\Activate.ps1`. Приложение откроется на http://127.0.0.1:8000/, админка — на /admin/.

## Запуск на учебном сервере

1. В учебной сети подключитесь через `ssh student@192.168.1.11`. Выполните `newproject <фамилия>-task-manager` и запишите каталог и первый порт.
2. Загрузите содержимое ветки `practice-2-task-manager` в выделенный каталог. Сохраните настройки, созданные командой newproject в `.env`. В частности, оставьте COMPOSE_PROJECT_NAME и PORT1.
3. Допишите переменные ниже. В APP_PORT и адресе CSRF укажите выданный порт. Секрет можно создать командой `python3 -c "import secrets; print(secrets.token_urlsafe(64))"`.

```dotenv
DJANGO_SECRET_KEY=<новый случайный ключ>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=192.168.1.11,127.0.0.1,localhost
DJANGO_CSRF_TRUSTED_ORIGINS=http://192.168.1.11:<выданный порт>
DJANGO_USE_HTTPS=False
APP_BIND_IP=0.0.0.0
APP_PORT=<выданный порт>
```

```sh
docker compose up -d --build
docker compose ps
docker compose exec web python manage.py createsuperuser
```

Миграции и сборка статики выполняются при запуске. SQLite хранится в именованном томе по пути `/app/data/db.sqlite3`. Не используйте `docker compose down -v`, если хотите сохранить данные. В локальном режиме `SQLITE_PATH` позволяет указать другой путь. Не добавляйте `.env`, базы и виртуальное окружение в Git.

После запуска сдайте ссылку на эту ветку и фактический адрес `http://192.168.1.11:<выданный порт>/`. Публичная копия на Vercel использует PostgreSQL и хранит данные отдельно от учебного сервера. Для неё требуются `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False` и `DJANGO_USE_HTTPS=True`.

## Проверки

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Список показывает активные задачи первыми, затем сортирует по приоритету и сроку. Задачи без срока идут последними внутри своего приоритета.
