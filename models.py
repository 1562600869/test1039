import json
import os
from datetime import datetime

DATA_FILE = os.path.expanduser("~/.vegan_diet.json")

CATEGORIES = ["豆制品", "蔬菜", "水果", "坚果", "谷物", "其他"]
MEALS = ["早餐", "午餐", "晚餐", "加餐"]

RECOMMENDED_INTAKE = {
    "protein": 60.0,
    "iron": 18.0,
    "b12": 2.4,
    "calories": 2000.0,
}

NUTRIENT_UNITS = {
    "protein": "g",
    "iron": "mg",
    "b12": "μg",
    "calories": "kcal",
}


def validate_category(category):
    if category not in CATEGORIES:
        raise ValueError(f"类别必须是以下之一: {', '.join(CATEGORIES)}")
    return category


def validate_meal(meal):
    if meal not in MEALS:
        raise ValueError(f"餐次必须是以下之一: {', '.join(MEALS)}")
    return meal


def validate_date(date_str):
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("日期格式必须是 YYYY-MM-DD")


def validate_positive_integer(value):
    try:
        num = int(value)
        if num <= 0:
            raise ValueError()
        return num
    except (ValueError, TypeError):
        raise ValueError("必须是正整数")


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"foods": {}, "logs": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "foods" not in data:
            data["foods"] = {}
        if "logs" not in data:
            data["logs"] = []
        return data
    except (json.JSONDecodeError, IOError):
        return {"foods": {}, "logs": []}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
