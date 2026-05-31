from datetime import datetime, timedelta
from collections import defaultdict

from models import (
    load_data,
    save_data,
    validate_meal,
    validate_date,
    validate_positive_integer,
    RECOMMENDED_INTAKE,
    NUTRIENT_UNITS,
)
from food_manager import get_food


def log_food(name, grams, meal, date=None):
    validate_meal(meal)
    grams = validate_positive_integer(grams)

    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    else:
        date = validate_date(date)

    food = get_food(name)
    data = load_data()

    log_entry = {
        "food_name": name.strip(),
        "grams": grams,
        "meal": meal,
        "date": date,
        "protein": food["protein_per_100g"] * grams / 100,
        "iron": food["iron_per_100g"] * grams / 100,
        "b12": food["b12_per_100g"] * grams / 100,
        "calories": food["calories_per_100g"] * grams / 100,
    }

    data["logs"].append(log_entry)
    save_data(data)
    return f"已记录: {grams}g {name} ({meal}) - {date}"


def calculate_daily_nutrients(date):
    date = validate_date(date)
    data = load_data()

    totals = {"protein": 0.0, "iron": 0.0, "b12": 0.0, "calories": 0.0}
    meal_breakdown = defaultdict(lambda: {"protein": 0.0, "iron": 0.0, "b12": 0.0, "calories": 0.0})
    food_breakdown = []

    for log in data["logs"]:
        if log["date"] == date:
            totals["protein"] += log["protein"]
            totals["iron"] += log["iron"]
            totals["b12"] += log["b12"]
            totals["calories"] += log["calories"]

            meal_breakdown[log["meal"]]["protein"] += log["protein"]
            meal_breakdown[log["meal"]]["iron"] += log["iron"]
            meal_breakdown[log["meal"]]["b12"] += log["b12"]
            meal_breakdown[log["meal"]]["calories"] += log["calories"]

            food_breakdown.append({
                "name": log["food_name"],
                "grams": log["grams"],
                "meal": log["meal"],
                "protein": log["protein"],
                "iron": log["iron"],
                "b12": log["b12"],
                "calories": log["calories"],
            })

    return {
        "date": date,
        "totals": totals,
        "meal_breakdown": dict(meal_breakdown),
        "food_breakdown": food_breakdown,
    }


def format_daily_summary(date):
    summary = calculate_daily_nutrients(date)
    totals = summary["totals"]

    output = []
    output.append(f"=== {date} 每日营养总结 ===")
    output.append("")
    output.append("营养素 | 摄入量 | 推荐量 | 完成率")
    output.append("--- | --- | --- | ---")

    for nutrient in ["protein", "iron", "b12", "calories"]:
        intake = totals[nutrient]
        recommended = RECOMMENDED_INTAKE[nutrient]
        unit = NUTRIENT_UNITS[nutrient]
        percentage = (intake / recommended * 100) if recommended > 0 else 0
        output.append(f"{nutrient.upper()} | {intake:.1f}{unit} | {recommended}{unit} | {percentage:.1f}%")

    output.append("")
    output.append("=== 餐次分解 ===")
    for meal in ["早餐", "午餐", "晚餐", "加餐"]:
        if meal in summary["meal_breakdown"]:
            mb = summary["meal_breakdown"][meal]
            output.append(f"{meal}: {mb['calories']:.0f}kcal | 蛋白质 {mb['protein']:.1f}g | 铁 {mb['iron']:.1f}mg | B12 {mb['b12']:.2f}μg")

    output.append("")
    output.append("=== 食物明细 ===")
    for fb in summary["food_breakdown"]:
        output.append(f"{fb['name']} ({fb['grams']}g, {fb['meal']}): {fb['calories']:.0f}kcal")

    return "\n".join(output)


def get_weekly_data(end_date=None):
    if end_date is None:
        end_date = datetime.now()
    else:
        end_date = datetime.strptime(validate_date(end_date), "%Y-%m-%d")

    start_date = end_date - timedelta(days=6)
    daily_data = []

    current = start_date
    while current <= end_date:
        date_str = current.strftime("%Y-%m-%d")
        summary = calculate_daily_nutrients(date_str)
        daily_data.append({
            "date": date_str,
            "calories": summary["totals"]["calories"],
            "protein": summary["totals"]["protein"],
        })
        current += timedelta(days=1)

    return daily_data


def format_weekly_report(end_date=None):
    weekly_data = get_weekly_data(end_date)

    output = []
    output.append("=== 本周营养报告 ===")
    output.append("")

    max_calories = max(RECOMMENDED_INTAKE["calories"], max(d["calories"] for d in weekly_data) if weekly_data else 0)
    max_protein = max(RECOMMENDED_INTAKE["protein"], max(d["protein"] for d in weekly_data) if weekly_data else 0)

    output.append("热量折线图 (kcal):")
    output.append("")
    output.append(f"{'日期':<12} {'摄入量':<8} 图表")
    for d in weekly_data:
        bar_length = int(d["calories"] / max_calories * 30) if max_calories > 0 else 0
        bar = "█" * bar_length
        output.append(f"{d['date']:<12} {d['calories']:<8.0f} {bar}")
    output.append(f"{'推荐量':<12} {RECOMMENDED_INTAKE['calories']:<8.0f} {'─' * int(RECOMMENDED_INTAKE['calories'] / max_calories * 30)}")

    output.append("")
    output.append("蛋白质折线图 (g):")
    output.append("")
    output.append(f"{'日期':<12} {'摄入量':<8} 图表")
    for d in weekly_data:
        bar_length = int(d["protein"] / max_protein * 30) if max_protein > 0 else 0
        bar = "█" * bar_length
        output.append(f"{d['date']:<12} {d['protein']:<8.1f} {bar}")
    output.append(f"{'推荐量':<12} {RECOMMENDED_INTAKE['protein']:<8.0f} {'─' * int(RECOMMENDED_INTAKE['protein'] / max_protein * 30)}")

    output.append("")
    output.append(f"周平均热量: {sum(d['calories'] for d in weekly_data) / 7:.0f} kcal")
    output.append(f"周平均蛋白质: {sum(d['protein'] for d in weekly_data) / 7:.1f} g")

    return "\n".join(output)


def check_deficiency(days=7):
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days - 1)

    daily_totals = defaultdict(lambda: {"protein": 0.0, "iron": 0.0, "b12": 0.0, "calories": 0.0})
    days_with_records = set()

    current = start_date
    while current <= end_date:
        date_str = current.strftime("%Y-%m-%d")
        summary = calculate_daily_nutrients(date_str)
        if summary["food_breakdown"]:
            days_with_records.add(date_str)
            for nutrient in ["protein", "iron", "b12", "calories"]:
                daily_totals[nutrient][date_str] = summary["totals"][nutrient]
        current += timedelta(days=1)

    actual_days = len(days_with_records)
    deficiencies = []
    threshold = 0.8

    if actual_days > 0:
        for nutrient in ["protein", "iron", "b12", "calories"]:
            total = sum(daily_totals[nutrient].values())
            average = total / actual_days
            recommended = RECOMMENDED_INTAKE[nutrient]
            percentage = (average / recommended * 100) if recommended > 0 else 0

            if average < recommended * threshold:
                deficiencies.append({
                    "nutrient": nutrient,
                    "average": average,
                    "recommended": recommended,
                    "percentage": percentage,
                    "unit": NUTRIENT_UNITS[nutrient],
                })

    return deficiencies, actual_days


def format_deficiency_report(days=7):
    deficiencies, actual_days = check_deficiency(days)

    output = []
    output.append(f"=== 最近{days}天营养不足报告 ===")
    output.append(f"（实际基于 {actual_days} 天有记录的数据）")
    output.append("")

    if actual_days == 0:
        output.append("暂无任何摄入记录")
        return "\n".join(output)

    if not deficiencies:
        output.append("✓ 所有营养素摄入充足（达到推荐量80%以上）")
        return "\n".join(output)

    output.append("以下营养素平均摄入不足推荐量的80%:")
    output.append("")
    output.append("营养素 | 平均摄入量 | 推荐量 | 完成率")
    output.append("--- | --- | --- | ---")

    for d in deficiencies:
        output.append(
            f"{d['nutrient'].upper()} | {d['average']:.2f}{d['unit']} | "
            f"{d['recommended']}{d['unit']} | {d['percentage']:.1f}%"
        )

    return "\n".join(output)
