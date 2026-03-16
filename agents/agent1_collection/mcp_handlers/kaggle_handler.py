"""
Обработчик для работы с Kaggle
"""

import pandas as pd
import os
import json
from pathlib import Path
from datetime import datetime

class KaggleHandler:
    """Класс для загрузки датасетов с Kaggle"""

    def __init__(self, parent_agent):
        self.agent = parent_agent
        self.base_path = Path('/app/data/raw')

        # Проверяем наличие Kaggle API ключей
        self.kaggle_username = os.getenv('KAGGLE_USERNAME')
        self.kaggle_key = os.getenv('KAGGLE_KEY')

        if not self.kaggle_username or not self.kaggle_key:
            print("Kaggle API ключи не найдены в .env файле")

    def download_dataset(self, dataset_ref, files=None):
        """
        Скачивает датасет с Kaggle

        Returns:
            str: путь к директории с сохраненным датасетом
        """
        print(f"\nЗагрузка Kaggle датасета: {dataset_ref}")

        # Создаем временную папку для скачивания
        temp_path = Path(f"/tmp/kaggle_{dataset_ref.replace('/', '_')}")
        temp_path.mkdir(parents=True, exist_ok=True)

        try:
            import kaggle

            # Скачиваем файлы
            if files:
                for file in files:
                    print(f"Скачивание файла: {file}")
                    kaggle.api.dataset_download_file(
                        dataset_ref,
                        file_name=file,
                        path=str(temp_path)
                    )
            else:
                print(f"Скачивание всех файлов...")
                kaggle.api.dataset_download_files(
                    dataset_ref,
                    path=str(temp_path),
                    unzip=True,
                    quiet=False
                )

            # Создаем целевую директорию с timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            repo_name = dataset_ref.replace('/', '_')
            target_dir = self.base_path / f"{timestamp}_{repo_name}"
            target_dir.mkdir(parents=True, exist_ok=True)

            print(f"\nСоздана директория: {target_dir}")

            # Находим все скачанные файлы
            parquet_files = list(temp_path.glob('*.parquet'))
            csv_files = list(temp_path.glob('*.csv'))

            saved_files = []

            # Обрабатываем каждый файл
            for file_path in parquet_files + csv_files:
                print(f"\nЧитаем: {file_path.name}")

                # Загружаем в зависимости от формата
                if file_path.suffix == '.parquet':
                    df = pd.read_parquet(file_path)
                else:
                    df = pd.read_csv(file_path)

                print(f"Строк: {len(df)}")
                print(f"Колонки: {list(df.columns)}")

                # Определяем имя для сохранения
                if 'label' in df.columns:
                    output_name = 'train.csv'
                else:
                    output_name = 'test.csv'

                output_file = target_dir / output_name
                df.to_csv(output_file, index=False)
                saved_files.append(output_name)

                print(f"Сохранено в: {output_file}")

            # Сохраняем метаданные
            metadata = {
                'dataset': dataset_ref,
                'download_date': datetime.now().isoformat(),
                'files': saved_files,
                'source': 'kaggle'
            }

            metadata_file = target_dir / 'metadata.json'
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)

            print(f"\nМетаданные сохранены: {metadata_file}")
            print(f"\nЗагрузка завершена: {target_dir}")

            return str(target_dir)

        except Exception as e:
            print(f"Ошибка при скачивании: {e}")
            return None
