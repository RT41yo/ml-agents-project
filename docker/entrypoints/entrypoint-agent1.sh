#!/bin/bash
set -e

echo "========================================="
echo "Запуск DataCollectionAgent (Задание 1)"
echo "========================================="
echo "Время: $(date)"
echo "Конфиг: /app/configs/agent1_collection.yaml"
echo "========================================="

# Загружаем переменные окружения
if [ -f /app/.env ]; then
    export $(cat /app/.env | grep -v '^#' | xargs)
fi

# Запускаем агента
python /app/scripts/run_agent1.py

echo "Агент завершил работу"
