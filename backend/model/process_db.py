import json

key_type = "ВДТ (Устройство защит"
aim_type = "ВДТ"

with open("funny_db.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for item in data:
    if item["category"] == key_type:
        item["category"] = aim_type

with open("funny_db.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)
