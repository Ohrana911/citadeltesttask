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

Скриншоты работы
<img width="2548" height="533" alt="Снимок экрана 2026-05-14 123848" src="https://github.com/user-attachments/assets/0bf016b0-9039-4e62-9364-4b2b882a5da6" />
<img width="2553" height="1180" alt="Снимок экрана 2026-05-14 123641" src="https://github.com/user-attachments/assets/4cde1bd2-ea29-492b-8e84-bf90837398ae" />
<img width="1648" height="735" alt="Снимок экрана 2026-05-14 123324" src="https://github.com/user-attachments/assets/844e97bb-41aa-4d7d-b15e-ff694fbea9fc" />
<img width="2555" height="544" alt="Снимок экрана 2026-05-14 120209" src="https://github.com/user-attachments/assets/da2992be-55a8-4cac-9326-cdaf07f20fa7" />
<img width="1122" height="930" alt="Снимок экрана 2026-05-14 115946" src="https://github.com/user-attachments/assets/0eaebd8c-c675-4ffb-b61f-be6f1adb0911" />
<img width="420" height="408" alt="Снимок экрана 2026-05-14 115642" src="https://github.com/user-attachments/assets/bfbe0338-3610-40d7-9111-6836d46c43c0" />
<img width="2483" height="433" alt="Снимок экрана 2026-05-14 114830" src="https://github.com/user-attachments/assets/8aa26b15-7f18-45ca-a4f5-072cc7887d27" />
<img width="1027" height="488" alt="Снимок экрана 2026-05-14 114700" src="https://github.com/user-attachments/assets/2ff14497-901e-4de8-9e89-8d0e0865cb8c" />
<img width="814" height="585" alt="Снимок экрана 2026-05-14 114614" src="https://github.com/user-attachments/assets/69568edd-54db-41ab-a70d-7ed9bee7b686" />
<img width="2552" height="1031" alt="Снимок экрана 2026-05-14 114522" src="https://github.com/user-attachments/assets/d5a39851-6778-40d9-b91c-ed78c352b803" />
<img width="958" height="246" alt="Снимок экрана 2026-05-14 114306" src="https://github.com/user-attachments/assets/ba9353a1-f0fa-4806-89bb-8e7d9818386d" />
<img width="406" height="158" alt="Снимок экрана 2026-05-14 114257" src="https://github.com/user-attachments/assets/a092eedb-39a3-4d96-9546-d0396760c6eb" />
<img width="412" height="405" alt="Снимок экрана 2026-05-14 110332" src="https://github.com/user-attachments/assets/1b1de3e4-5347-424e-9090-bc41e5df145c" />
<img width="1580" height="436" alt="Снимок экрана 2026-05-14 125736" src="https://github.com/user-attachments/assets/5eb508f5-830a-40a9-818b-4bd913def8b3" />
<img width="2283" height="1314" alt="Снимок экрана 2026-05-14 125622" src="https://github.com/user-attachments/assets/f2c8662c-f1c3-491b-86c9-4b6cff5bf586" />
<img width="2176" height="689" alt="Снимок экрана 2026-05-14 124548" src="https://github.com/user-attachments/assets/d2877fe9-7234-47d8-85da-cdf69d76400a" />
<img width="2542" height="1347" alt="Снимок экрана 2026-05-14 123941" src="https://github.com/user-attachments/assets/999992a4-cab7-46a9-9aa9-9e65a8c91578" />
