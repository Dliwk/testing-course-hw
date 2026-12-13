# ДЗ 5. Web-автотесты

Три задачи из UI Testing Playground: Dynamic ID, Text Input и AJAX Data. Локаторы и действия вынесены в Page Objects.

## Запуск

В отдельной папке запустить сайт:

```bash
git clone https://github.com/Inflectra/ui-test-automation-playground.git
cd ui-test-automation-playground
npm ci
node app.js
```

Нужен Firefox. В папке `hw5` выполнить:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest --alluredir=allure-results --clean-alluredir
```

По умолчанию тесты идут на `http://localhost:3000`. Другой адрес можно задать в `PLAYGROUND_URL`. Для уже установленных Firefox и geckodriver можно задать пути в `FIREFOX_BIN` и `GECKODRIVER`.

Для прогона на скриншотах jQuery 3.2.1 раздавался с локального сервера. Внешние стили и скрипты, которые этим трём задачам не нужны, были отключены во временной копии сайта.

## Отчёт

Для отчёта нужен Node.js. Эта команда собирает HTML в Allure Report 3:

```bash
npx --yes allure@3.34.1 awesome allure-results --single-file -o allure-report
```

![](allure.png)

![](allure-tests.png)
