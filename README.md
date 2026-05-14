Django 6, DRF, Channels, Daphne, SimpleJWT, Celery, PostgreSQL, RabbitMQAPI drf-spectacular Swagger UI и ReDocFrontendVue 3, Vite, Vuetify, axiosDesktopPython 3, Tkinter, websocket-client Docker Compose

Запуск через Docker
Самый простой способ одна команда в корне репозитория:
docker compose up -d --build
После запуска сервисы доступны по адресам:
СервисАдресREST API http://localhost:8000/api/
Swagger UI http://localhost:8000/api/schema/swagger-ui/
ReDoc http://localhost:8000/api/schema/redoc/
Веб приложение http://localhost:8080/
Django Admin http://localhost:8000/admin/
RabbitMQ Management http://localhost:15672/ (вход guest / guest)
PostgreSQL localhost:8001

Создание суперпользователя для админки
Модель пользователя использует email вместо username:
docker compose exec backend python manage.py createsuperuser
Укажите email и пароль эти же данные используются для входа в /admin/.

Как зарегистрироваться
Откройте веб-приложение: http://localhost:8080/
Перейдите на страницу /register
Введите email, пароль и подтверждение пароля
После отправки формы появится сообщение: Письмо с ключом отправлено на почту
Письмо с ключом активации придёт на указанный email

Как получить ключ активации
Ключ приходит автоматически после регистрации. Если нужен новый:
Войдите в личный кабинет (/login в /profile)
Нажмите кнопку Обновить ключ
Старый ключ будет удалён, новый придёт на почту

Как запустить десктопное приложение
Установка зависимостей
pip install -r desktop/requirements.txt
Запуск
python desktop/main.py
Использование
В поле ввода вставьте ключ активации из письма
Нажмите Подключиться
Приложение отправит ключ на сервер и получит данные свободной виртуальной машины
Статус подключения обновляется в реальном времени через WebSocket: Подключено, Отключено, Ожидание.

Локальный запуск
Нужны запущенные PostgreSQL и RabbitMQ. Пример окружения:
cp .env.example .env
Backend
pip install -r requirements.txt
cd backend
python manage.py migrate
python manage.py collectstatic --noinput
daphne -b 127.0.0.1 -p 8000 config.asgi:application
В отдельном терминале Celery worker:
cd backend
celery -A config worker -l info
Frontend
cd frontend
npm ci
npm run dev
Vite запустится на порту 5173.

Тесты
pip install -r requirements-dev.txt
pytest
Тесты используют SQLite в памяти и Celery в eager режиме. Конфигурация pytest.ini в корне

Структура проекта
backend/
frontend/
desktop/
docker/
requirements.txt
requirements-dev.txt

API
Полная документация с примерами запросов и ответов в Swagger UI: http://localhost:8000/api/schema/swagger-ui/
Краткий список эндпоинтов:
POST /api/register/ Регистрация
POST /api/login/ Получить JWT токены
POST /api/token/refresh/ Обновить access токен
GET /api/profile/ Профиль пользователя
POST /api/profile/refresh-key/ Сгенерировать новый ключ
PUT /api/profile/change-password/ Сменить пароль
POST /api/activate-key/ Активировать ключ, получить прокси