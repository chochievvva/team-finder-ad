# TeamFinder (Вариант 1: «Избранное» и фильтрация пользователей)

Платформа для поиска единомышленников и команды для совместной работы над pet-проектами.

## Реализованная функциональность

- Регистрация, вход, выход и смена пароля (идентификация по `email`).
- Автоматическая генерация аватара с первой буквой имени пользователя при создании аккаунта (на основе Pillow и шрифта из `static/fonts/`).
- Публичные профили пользователей, редактирование профиля с валидацией телефона (`8XXXXXXXXXX` / `+7XXXXXXXXXX`, нормализация к `+7...`, проверка уникальности между форматами) и ссылки на GitHub.
- Создание, редактирование и завершение проектов, присоединение и отказ от участия в проектах.
- **Вариант 1:** добавление/удаление проектов в «Избранное» (с главной страницы и со страницы проекта), страница `/projects/favorites/`, а также 4 фильтра пользователей на `/users/list/` для авторизованных пользователей.
- Постраничная пагинация (по 12 проектов и по 12 участников на странице).
- Административная панель Django (`/admin/`) для управления пользователями и проектами.
- Автоматические тесты (`users/tests.py`, `projects/tests.py`).

## Уточнения по реализации (для ревьюера)

1. **Маршруты и редиректы:** корневой путь `/` перенаправляет на `/projects/list/` (в соответствии со ссылками в `templates_var1/includes/header.html`).
2. **Контекст шаблонов:**
   - В `projects/list/` передаются `projects` и `page_obj` (шаблон `project_list.html` итерируется по `page_obj`).
   - В `users/list/` передаются `participants`, `page_obj`, `active_filter` и `query_prefix` (в соответствии с `participants.html` Варианта 1).
   - В `edit_profile` и `change_password` используется ключ контекста `form` (вместо опечатки `from` в описании).
3. **AJAX-ответ `toggle-participate`:** возвращается JSON `{"status": "ok", "participant": <bool>}` в соответствии со скриптом `static/js/projects.js`.
4. **Поле `phone` у `User`:** в БД имеет `blank=True, default=""`, чтобы корректно работала регистрация без телефона; обязательность, формат и уникальность проверяются при редактировании профиля в `EditProfileForm`.
5. **Порт PostgreSQL:** в `docker-compose.yml` внешний порт выставлен `5436:5432` в соответствии с `.env_example` (`POSTGRES_PORT=5436`).

## Запуск проекта

1. Создайте и активируйте виртуальное окружение:
   - Windows (PowerShell):
     ```powershell
     python -m venv venv
     venv\Scripts\Activate.ps1
     ```
   - Linux/macOS:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
3. Создайте `.env` на основе `.env_example` и укажите `TASK_VERSION=1` и `POSTGRES_PORT=5436`.

4. Создайте `.env` на основе `.env_example` и укажите `TASK_VERSION=1` и `POSTGRES_PORT=5436`.

5. Запустите PostgreSQL в Docker:

   ```bash
   docker compose up -d
   ```

6. Примените миграции и создайте суперпользователя:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

7. Запустите сервер разработки:
   ```bash
   python manage.py runserver
   ```
   Сайт будет доступен по адресу: http://localhost:8000

## Запуск тестов

```bash
python manage.py test
```
