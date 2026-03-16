"""
Обработчик для работы с HuggingFace
"""

import pandas as pd
import json
from pathlib import Path
from datetime import datetime
from datasets import load_dataset

class HuggingFaceHandler:
    """Класс для загрузки датасетов с HuggingFace"""

    def __init__(self, parent_agent):
        self.agent = parent_agent
        self.base_path = Path('/app/data/raw')

    def load_dataset(self, dataset_name, split='train', text_column=None, label_column=None, limit=None):
        """
        Загружает датасет с HuggingFace

        Returns:
            str: путь к директории с сохраненным датасетом
        """
        print(f"\nЗагрузка HuggingFace датасета: {dataset_name}")

        try:
            # Загружаем датасет
            dataset = load_dataset(dataset_name)

            # Определяем доступные split'ы
            available_splits = list(dataset.keys())
            print(f"Доступные split'ы: {available_splits}")

            # Создаем целевую директорию с timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            repo_name = dataset_name.replace('/', '_')
            target_dir = self.base_path / f"{timestamp}_{repo_name}"
            target_dir.mkdir(parents=True, exist_ok=True)

            print(f"\nСоздана директория: {target_dir}")

            # Сохраняем каждый split
            saved_files = []

            for split_name in available_splits:
                print(f"\nОбработка split: {split_name}")
                df = dataset[split_name].to_pandas()

                if limit and split_name == 'train':
                    df = df.head(limit)
                    print(f"Ограничено {limit} записями")

                # Сохраняем в CSV
                output_file = target_dir / f"{split_name}.csv"
                df.to_csv(output_file, index=False)
                saved_files.append(f"{split_name}.csv")

                print(f"Строк: {len(df)}")
                print(f"Колонки: {list(df.columns)}")
                print(f"Сохранено в: {output_file}")

            # Сохраняем метаданные
            metadata = {
                'dataset': dataset_name,
                'download_date': datetime.now().isoformat(),
                'splits': available_splits,
                'files': saved_files,
                'source': 'huggingface'
            }

            metadata_file = target_dir / 'metadata.json'
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)

            print(f"\nМетаданные сохранены: {metadata_file}")
            print(f"\nЗагрузка завершена: {target_dir}")

            return str(target_dir)

        except Exception as e:
            print(f"Ошибка загрузки: {e}")
            return None
