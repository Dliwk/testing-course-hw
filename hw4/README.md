# ДЗ 4. API-автотесты TestProject

Проверяю создание и получение заказа, ошибки в составе заказа, запрос по несуществующему ID и смену статуса. В тестах проверяю HTTP-коды и поля JSON. Созданные заказы удаляются после тестов.

## Запуск

В отдельной папке запустить приложение и базу.

```bash
git clone https://github.com/NZRV-88/TestProject.git
cd TestProject
docker compose up --build -d app db
```

Дождаться запуска приложения на порту 8080. В папке `hw4` выполнить:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest --alluredir=allure-results --clean-alluredir
```

Если адрес отличается от `http://localhost:8080`, задать его в `PIZZA_API_URL`.

## Отчёт

Для отчёта нужен Node.js. Эта команда собирает HTML в Allure Report 3:

```bash
npx --yes allure@3.34.1 awesome allure-results --single-file -o allure-report
```

![](allure.png)

![](allure-tests.png)
