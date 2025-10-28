import json

with open("backend/model/funny_db.json", "r", encoding="utf-8") as file:
    data = json.load(file)

# Преобразуем закодированные строки в читаемый формат, например, в UTF-8
def decode_dict(data, encoding='windows-1251'):
    decoded_data = {}
    for key, value in data.items():
        decoded_key = key.encode(encoding, errors='ignore').decode('utf-8', errors='ignore')
        decoded_value = value.encode(encoding, errors='ignore').decode('utf-8', errors='ignore') if isinstance(value, str) else value
        decoded_data[decoded_key] = decoded_value
    return decoded_data

# Применяем декодирование к некорректному JSON
correct_json = decode_dict(data)

# Выводим результат
with open("correct_db.json", "w", encoding="utf-8") as file:
    json.dump(correct_json, file, ensure_ascii=False, indent=4)