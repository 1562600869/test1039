from models import load_data, save_data, validate_category


def add_food(name, category, protein_per_100g, iron_per_100g, b12_per_100g, calories_per_100g):
    validate_category(category)
    data = load_data()
    name = name.strip()
    if not name:
        raise ValueError("食品名称不能为空")

    data["foods"][name] = {
        "category": category,
        "protein_per_100g": float(protein_per_100g),
        "iron_per_100g": float(iron_per_100g),
        "b12_per_100g": float(b12_per_100g),
        "calories_per_100g": float(calories_per_100g),
    }
    save_data(data)
    return f"已添加食品: {name}"


def get_food(name):
    data = load_data()
    name = name.strip()
    if name not in data["foods"]:
        raise ValueError(f"未找到食品: {name}")
    return data["foods"][name]


def list_foods():
    data = load_data()
    return data["foods"]


def delete_food(name):
    data = load_data()
    name = name.strip()
    if name not in data["foods"]:
        raise ValueError(f"未找到食品: {name}")
    del data["foods"][name]
    save_data(data)
    return f"已删除食品: {name}"
