#!/usr/bin/env python3
"""
Скрипт для запуска DataCollectionAgent (Задание 1)

Использование:
    python scripts/run_agent1.py
    python scripts/run_agent1.py --config configs/my_config.yaml
"""

import argparse
import sys
from pathlib import Path

# Добавляем корневую папку проекта в путь
sys.path.append(str(Path(__file__).parent.parent))

from agents.agent1_collection.data_collection_agent import DataCollectionAgent

def main():
    # Парсим аргументы командной строки
    parser = argparse.ArgumentParser(description='DataCollectionAgent')
    parser.add_argument(
        '--config',
        type=str,
        default='configs/agent1_collection.yaml',
        help='Путь к конфигурационному файлу'
    )
    parser.add_argument(
        '--source',
        type=str,
        help='Быстрый запуск: указать датасет (например, "imdb" или "kaggle:username/dataset")'
    )

    args = parser.parse_args()

    print("="*60)
    print("DataCollectionAgent - Задание 1")
    print("="*60)

    # Создаем агента
    agent = DataCollectionAgent(config_path=args.config)

    # Если указан быстрый запуск
    if args.source:
        if args.source.startswith('kaggle:'):
            # Быстрый запуск Kaggle
            dataset_ref = args.source.replace('kaggle:', '')
            sources = [{
                'type': 'kaggle',
                'dataset': dataset_ref
            }]
        else:
            # Быстрый запуск HuggingFace
            sources = [{
                'type': 'huggingface',
                'dataset': args.source,
                'split': 'train'
            }]
        df = agent.run(sources=sources)
    else:
        # Обычный запуск из конфига
        df = agent.run()

    print("\n" + "="*60)
    print("Работа агента завершена")
    print("="*60)

    return 0

if __name__ == "__main__":
    sys.exit(main())
