#!/bin/bash

set -e   # Прерывать выполнение при любой ошибке

echo "Развёртывание: Защита от форсированного браузинга"


#1: Проверка версии Python
echo "[1/5] Проверка окружения..."
python --version || python3 --version

#2: Установка зависимостей
echo "[2/5] Установка зависимостей через Poetry..."
if command -v poetry &> /dev/null; then
    poetry install --no-interaction
else
    echo "Poetry не найден. Установка через pip..."
    pip install django requests
fi

#3: Применение миграций базы данных
echo "[3/5] Применение миграций Django..."
python manage.py migrate --no-input

#4: Сбор статических файлов (для продакшн)
echo "[4/5] Сбор статических файлов..."
python manage.py collectstatic --no-input --clear 2>/dev/null || true

#5: Запуск сервера разработки
echo "[5/5] Запуск Django-сервера на порту 3000..."
echo "  Откройте приложение по адресу:"
echo "  https://\${REPLIT_DOMAINS%%,*}"


python manage.py runserver 0.0.0.0:8080
