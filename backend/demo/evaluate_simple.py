"""
оценка модели по train.xlsx
нужен ENDPOINT
"""

import requests
import pandas as pd
from tqdm import tqdm
from compute_metrics import compute_metrics_pipeline


def main():
    # Настройки
    ENDPOINT = "http://localhost:7777/predict"  # Замените на ваш endpoint
    INPUT_FILE = "../dataset/train.xlsx"

    print(f"Загрузка данных из {INPUT_FILE}...")
    df = pd.read_excel(INPUT_FILE)

    print(f"Загружено {len(df)} строк")
    print(f"Колонки: {list(df.columns)}")

    # Получаем название первого и последнего столбца
    first_col = df.columns[0]
    last_col = df.columns[-1]

    print(f"\nПервый столбец (отправляем в /predict): '{first_col}'")
    print(f"Последний столбец (эталон): '{last_col}'")

    # Собираем предсказания
    predictions = []

    print(f"\nОбработка строк...")
    for idx, row in tqdm(df.iterrows(), total=len(df), desc="Обработка"):
        # Берём значение из первого столбца
        input_value = str(row[first_col])

        try:
            response = requests.post(
                ENDPOINT,
                json={
                    "name": input_value,
                    "manufacturer": "string",
                    "article": "string"
                },
                timeout=10
            )
            response.raise_for_status()

            result = response.json()
            print(input_value, result)
            # Ожидаем, что вернётся строка через запятую или список
            if isinstance(result, dict) and 'analogs' in result:
                analogs = result['analogs']
                # Если список - преобразуем в строку через запятую
                if isinstance(analogs, list):
                    predicted_str = ', '.join(str(x) for x in analogs)
                else:
                    predicted_str = str(analogs)
            elif isinstance(result, str):
                predicted_str = result
            elif isinstance(result, list):
                predicted_str = ', '.join(str(x) for x in result)
            else:
                predicted_str = ""

        except Exception as e:
            # В случае ошибки - пустой результат
            predicted_str = ""
            print(f"\nОшибка для строки {idx}: {e}")

        predictions.append(predicted_str)

    # Добавляем предсказания в DataFrame
    df['predictions'] = predictions

    # Вычисляем метрики
    print("\n" + "=" * 50)
    print("Вычисление метрик...")
    print("=" * 50)

    metrics = compute_metrics_pipeline(
        df[last_col],  # Эталонные значения из последнего столбца
        df['predictions']  # Предсказанные значения
    )

    # Выводим метрики
    print("\nРЕЗУЛЬТАТЫ:")
    print(metrics)

    # Сохраняем результаты
    output_file = "evaluation_results.csv"
    df.to_csv(output_file, index=False)
    print(f"\nРезультаты сохранены в {output_file}")

    # Сохраняем метрики
    metrics_df = pd.DataFrame([metrics])
    metrics_file = "evaluation_metrics.csv"
    metrics_df.to_csv(metrics_file, index=False)
    print(f"Метрики сохранены в {metrics_file}")


if __name__ == "__main__":
    main()
