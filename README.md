# Effective Mobile — Auth & Access Control API

Backend-приложение с кастомной системой аутентификации и авторизации на DRF + PostgreSQL.

---

## Стек технологий

- Python 3.13
- Django 5.1 + Django REST Framework 3.15
- PostgreSQL
- PyJWT — генерация и верификация JWT-токенов
- bcrypt — хэширование паролей

---

## Установка и запуск

```bash
# 1. Установить зависимости
pip install -r requirements.txt

# 2. Создать базу данных PostgreSQL
createdb effectivemobile_db

# 3. Скопировать и настроить переменные окружения
cp .env.example .env
# Заполнить DB_PASSWORD и при необходимости SECRET_KEY

# 4. Применить миграции
python manage.py migrate

# 5. Заполнить тестовыми данными
python manage.py seed_data

# 6. Запустить сервер
python manage.py runserver
```

---

## Переменные окружения (.env)

| Переменная           | Описание                          | По умолчанию  |
|----------------------|-----------------------------------|---------------|
| SECRET_KEY           | Секрет для JWT-подписи            | —             |
| DEBUG                | Режим отладки                     | True          |
| DB_NAME              | Имя базы данных                   | effectivemobile_db |
| DB_USER              | Пользователь PostgreSQL           | postgres      |
| DB_PASSWORD          | Пароль PostgreSQL                 | —             |
| DB_HOST              | Хост PostgreSQL                   | localhost     |
| DB_PORT              | Порт PostgreSQL                   | 5432          |
| JWT_EXPIRATION_HOURS | Время жизни токена (часы)         | 24            |

---

## Тестовые пользователи (после seed_data)

| Email                 | Пароль       | Роль    |
|-----------------------|--------------|---------|
| admin@example.com     | admin1234    | admin   |
| manager@example.com   | manager1234  | manager |
| user@example.com      | user1234     | user    |
| guest@example.com     | guest1234    | guest   |

---

## API Endpoints

### Аутентификация

| Метод | URL                     | Доступ    | Описание                        |
|-------|-------------------------|-----------|---------------------------------|
| POST  | /api/auth/register      | Публичный | Регистрация нового пользователя |
| POST  | /api/auth/login         | Публичный | Вход, получение JWT-токена      |
| POST  | /api/auth/logout        | Auth      | Инвалидация токена              |
| GET   | /api/users/me           | Auth      | Данные текущего пользователя    |
| PUT   | /api/users/me           | Auth      | Обновление профиля              |
| DELETE| /api/users/me           | Auth      | Мягкое удаление аккаунта        |

### Управление доступом (только admin)

| Метод          | URL                           | Описание                    |
|----------------|-------------------------------|-----------------------------|
| GET/POST       | /api/admin/roles              | Список/создание ролей       |
| GET/PUT/DELETE | /api/admin/roles/{id}         | Управление ролью            |
| GET/POST       | /api/admin/elements           | Список/создание элементов   |
| GET/PUT/DELETE | /api/admin/elements/{id}      | Управление элементом        |
| GET/POST       | /api/admin/access-rules       | Список/создание правил      |
| GET/PUT/DELETE | /api/admin/access-rules/{id}  | Управление правилом         |

### Бизнес-объекты (Mock)

| Метод | URL                     | Необходимое право          |
|-------|-------------------------|----------------------------|
| GET   | /api/business/products  | products read              |
| GET   | /api/business/stores    | stores read                |
| GET   | /api/business/orders    | orders read                |

---

## Аутентификация

Аутентификация реализована через **JWT Bearer Token**.

**Процесс:**
1. Клиент выполняет `POST /api/auth/login` с email и паролем.
2. Сервер верифицирует пароль через bcrypt, возвращает JWT-токен.
3. Клиент передаёт токен в каждом запросе: `Authorization: Bearer <token>`.
4. Кастомный класс `JWTAuthentication` декодирует токен, проверяет его в таблице `token_blacklist`, загружает пользователя и передаёт в `request.user`.

**Logout:** токен добавляется в таблицу `token_blacklist` — последующие запросы с ним возвращают 401.

**Коды ответов:**
- `401 Unauthorized` — токен отсутствует, невалиден, истёк или инвалидирован.
- `403 Forbidden` — пользователь аутентифицирован, но не имеет прав на ресурс.

---

## Схема базы данных системы авторизации

### Таблица `roles`

Описывает пользовательские роли.

| Поле        | Тип          | Описание              |
|-------------|--------------|-----------------------|
| id          | bigint PK    | Идентификатор         |
| name        | varchar(50)  | Уникальное имя роли   |
| description | text         | Описание роли         |

Предустановленные роли: `admin`, `manager`, `user`, `guest`.

---

### Таблица `business_elements`

Описывает защищаемые объекты (ресурсы) приложения.

| Поле        | Тип          | Описание              |
|-------------|--------------|-----------------------|
| id          | bigint PK    | Идентификатор         |
| name        | varchar(100) | Уникальное имя        |
| description | text         | Описание              |

Предустановленные элементы: `users`, `products`, `stores`, `orders`, `access_rules`.

---

### Таблица `access_roles_rules`

Матрица прав: какая роль что может делать с каким элементом.

| Поле                | Тип     | Описание                                              |
|---------------------|---------|-------------------------------------------------------|
| id                  | bigint  | Идентификатор                                         |
| role_id             | FK      | Ссылка на роль                                        |
| element_id          | FK      | Ссылка на бизнес-элемент                              |
| read_permission     | bool    | Чтение собственных объектов                           |
| read_all_permission | bool    | Чтение всех объектов                                  |
| create_permission   | bool    | Создание объектов                                     |
| update_permission   | bool    | Изменение собственных объектов (owner = user.id)      |
| update_all_permission | bool  | Изменение любых объектов                              |
| delete_permission   | bool    | Удаление собственных объектов (owner = user.id)       |
| delete_all_permission | bool  | Удаление любых объектов                               |

Уникальный индекс: `(role_id, element_id)`.

Суффикс `_all` означает, что пользователь имеет доступ ко **всем** объектам данного типа.
Без суффикса `_all` — только к объектам, где `owner = request.user.id`.

---

### Таблица `users`

| Поле        | Тип          | Описание                          |
|-------------|--------------|-----------------------------------|
| id          | bigint PK    | Идентификатор                     |
| first_name  | varchar(100) | Имя                               |
| last_name   | varchar(100) | Фамилия                           |
| middle_name | varchar(100) | Отчество (опционально)            |
| email       | varchar      | Email (уникальный)                |
| password    | varchar(255) | bcrypt-хэш пароля                 |
| role_id     | FK           | Ссылка на роль                    |
| is_active   | bool         | Статус аккаунта (мягкое удаление) |
| created_at  | timestamp    | Дата регистрации                  |
| updated_at  | timestamp    | Дата последнего обновления        |

---

### Таблица `token_blacklist`

| Поле       | Тип       | Описание                        |
|------------|-----------|---------------------------------|
| id         | bigint PK | Идентификатор                   |
| token      | text      | Инвалидированный JWT-токен      |
| expires_at | timestamp | Время истечения токена          |
| created_at | timestamp | Время добавления в чёрный список|

---

## Матрица прав по ролям

| Элемент      | admin         | manager          | user                   | guest       |
|--------------|---------------|------------------|------------------------|-------------|
| users        | Полный доступ | read_all         | read/update/delete own | —           |
| products     | Полный доступ | read_all, create, update_all | read_all  | read_all    |
| stores       | Полный доступ | read_all, update | read_all               | —           |
| orders       | Полный доступ | read_all, create, update_all | read/create/update/delete own | — |
| access_rules | Полный доступ | —                | —                      | —           |
