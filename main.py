import argparse
import sys

from models import CATEGORIES, MEALS
from food_manager import add_food, list_foods
from nutrition_tracker import (
    log_food,
    format_daily_summary,
    format_weekly_report,
    format_deficiency_report,
)


def main():
    parser = argparse.ArgumentParser(description="素食饮食管理追踪系统")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    parser_add = subparsers.add_parser("add-food", help="添加食品到数据库")
    parser_add.add_argument("name", help="食品名称")
    parser_add.add_argument("--category", required=True, choices=CATEGORIES,
                          help=f"食品类别: {', '.join(CATEGORIES)}")
    parser_add.add_argument("--protein-per-100g", type=float, required=True,
                          help="每100克蛋白质含量 (g)")
    parser_add.add_argument("--iron-per-100g", type=float, required=True,
                          help="每100克铁含量 (mg)")
    parser_add.add_argument("--b12-per-100g", type=float, required=True,
                          help="每100克维生素B12含量 (μg)")
    parser_add.add_argument("--calories-per-100g", type=float, required=True,
                          help="每100克热量 (kcal)")

    parser_log = subparsers.add_parser("log", help="记录食品摄入")
    parser_log.add_argument("name", help="食品名称")
    parser_log.add_argument("--grams", type=int, required=True, help="摄入克数（正整数）")
    parser_log.add_argument("--meal", required=True, choices=MEALS,
                          help=f"餐次: {', '.join(MEALS)}")
    parser_log.add_argument("--date", help="日期 (YYYY-MM-DD), 默认为今天")

    parser_daily = subparsers.add_parser("daily-summary", help="查看每日营养总结")
    parser_daily.add_argument("--date", help="日期 (YYYY-MM-DD), 默认为今天")

    subparsers.add_parser("weekly-report", help="查看本周营养报告（热量和蛋白质折线图）")

    parser_deficiency = subparsers.add_parser("deficiency", help="检查营养不足")
    parser_deficiency.add_argument("--days", type=int, default=7, help="检查最近N天，默认7天")

    subparsers.add_parser("list-foods", help="列出所有已添加的食品")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == "add-food":
            result = add_food(
                args.name,
                args.category,
                args.protein_per_100g,
                args.iron_per_100g,
                args.b12_per_100g,
                args.calories_per_100g,
            )
            print(result)

        elif args.command == "log":
            result = log_food(args.name, args.grams, args.meal, args.date)
            print(result)

        elif args.command == "daily-summary":
            from datetime import datetime
            date = args.date if args.date else datetime.now().strftime("%Y-%m-%d")
            print(format_daily_summary(date))

        elif args.command == "weekly-report":
            print(format_weekly_report())

        elif args.command == "deficiency":
            print(format_deficiency_report(args.days))

        elif args.command == "list-foods":
            foods = list_foods()
            if not foods:
                print("暂无食品数据")
            else:
                print("=== 食品列表 ===")
                for name, info in foods.items():
                    print(f"{name} ({info['category']}): 蛋白质{info['protein_per_100g']}g | "
                          f"铁{info['iron_per_100g']}mg | B12{info['b12_per_100g']}μg | "
                          f"热量{info['calories_per_100g']}kcal / 100g")

    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"发生错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
