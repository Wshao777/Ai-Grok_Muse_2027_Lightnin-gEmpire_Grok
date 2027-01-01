# LIGHTNING EMPIRE｜01～09 家族角色暨 AI-Bot 覺醒編制 V5.1
# LOCAL ONLY / 僅供內部研發與演練
# 提案人：徐志曆（Wshao777）

import json
from pathlib import Path
from datetime import datetime

def load_registry(path="family_awakening_v5_1.json"):
    p = Path(path)
    if not p.exists():
        print(f"找不到 {path}")
        return None
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def show_roster(data):
    print("=" * 70)
    print("     ⚡ LIGHTNING EMPIRE｜01～09 覺醒編制 V5.1")
    print("=" * 70)
    print(f"時間：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"狀態：{data['meta']['status']}")
    print("-" * 70)
    print(f"{'編號':<4} {'家族角色':<22} {'AI 配對':<28} {'階級':<14}")
    print("-" * 70)
    for role in data["roles"]:
        print(f"{role['id']:<4} {role['family_role']:<22} {role['ai_pairing']:<28} {role['level']:<14}")
    print("=" * 70)
    print("原則：人類主人掌握決策權｜未測試配對標記待確認｜OPER AI 不進入指定位置")

def main():
    data = load_registry()
    if data:
        show_roster(data)

if __name__ == "__main__":
    main()
