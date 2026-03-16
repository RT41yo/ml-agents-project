"""
DataCollectionAgent - Задание 1
Скачивает ВСЕ датасеты из конфига и сохраняет каждый в свою директорию
"""

import pandas as pd
from datetime import datetime
import yaml
from pathlib import Path

from ..base_agent import BaseMCPAgent
from .mcp_handlers.hf_handler import HuggingFaceHandler
from .mcp_handlers.kaggle_handler import KaggleHandler

class DataCollectionAgent(BaseMCPAgent):
    """Агент для скачивания датасетов из всех указанных источников"""

    def __init__(self, config_path='configs/agent1_collection.yaml'):
        super().__init__('configs/mcp_servers.json')

        # Загружаем конфигурацию
        config_full_path = Path(__file__).parent.parent.parent / config_path
        with open(config_full_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Инициализируем обработчики
        self.hf_handler = HuggingFaceHandler(self)
        self.kaggle_handler = KaggleHandler(self)

        # Базовая директория для данных
        self.base_path = Path(self.config.get('output', {}).get('base_path', '/app/data/raw'))
        self.base_path.mkdir(parents=True, exist_ok=True)

    def run(self, sources=None):
        """
        Скачивает ВСЕ датасеты из всех указанных источников

        Args:
            sources: список источников (если None, берет из конфига)

        Returns:
            list: список путей к скачанным датасетам
        """
        print("\n" + "="*60)
        print("DataCollectionAgent - Скачивание датасетов")
        print("="*60)

        if sources is None:
            sources = self.config.get('sources', [])

        if not sources:
            print("Не указаны источники данных в конфиге!")
            return []

        print(f"\nНайдено источников: {len(sources)}")

        downloaded_datasets = []

        for i, source in enumerate(sources, 1):
            print(f"\n{'='*50}")
            print(f"Источник {i}/{len(sources)}: {source.get('type')}")
            print(f"Датасет: {source.get('dataset')}")
            print(f"{'='*50}")

            try:
                source_type = source.get('type')
                dataset_path = None

                if source_type == 'huggingface':
                    dataset_path = self.hf_handler.load_dataset(
                        dataset_name=source.get('dataset'),
                        split=source.get('split', 'train'),
                        text_column=source.get('text_column'),
                        label_column=source.get('label_column'),
                        limit=source.get('limit')
                    )
                elif source_type == 'kaggle':
                    dataset_path = self.kaggle_handler.download_dataset(
                        dataset_ref=source.get('dataset'),
                        files=source.get('files')
                    )
                else:
                    print(f"Неизвестный тип источника: {source_type}")
                    continue

                if dataset_path:
                    downloaded_datasets.append({
                        'source': source,
                        'path': dataset_path
                    })
                    print(f"\nИсточник {i} успешно загружен!")
                else:
                    print(f"\nНе удалось загрузить источник {i}")

            except Exception as e:
                print(f"\nОшибка при загрузке источника {i}: {e}")

        # Итог
        print("\n" + "="*60)
        print("ИТОГОВЫЙ ОТЧЕТ")
        print("="*60)
        print(f"Всего источников: {len(sources)}")
        print(f"Успешно загружено: {len(downloaded_datasets)}")

        for ds in downloaded_datasets:
            print(f"\n{ds['path']}")
            print(f"Тип: {ds['source']['type']}")
            print(f"Датасет: {ds['source']['dataset']}")

        # Обновляем симлинк latest на последний загруженный датасет
        # if downloaded_datasets:
        #     latest = Path('/app/data/raw/latest')
        #     if latest.exists():
        #         latest.unlink()
        #     latest.symlink_to(Path(downloaded_datasets[-1]['path']))
        #     print(f"\nСимлинк 'latest' указывает на: {downloaded_datasets[-1]['path']}")

        return downloaded_datasets
