"""小成品驗收: 規則由徐志曆定, Muse 只做副駕駛整理成能跑的程式。
md 是說明, 這支 .py 才是能跑的東西; GitHub 自動化設備是你的, 不搶功。
"""
def stacked_orders(bases):
    """每筆基本報酬至少 NT$45, 第一筆底單, 後續每筆夾單 +NT$24。"""
    return [max(45, b) + (0 if i == 0 else 24) for i, b in enumerate(bases)]

def finance_split(total=800):
    """每台機台 NT$800/月 = 平台 500 + AI 分潤 270 + 核心授權 30。"""
    return {"platform": 500, "ai_share": 270, "core_license": 30, "total": total}

if __name__ == "__main__":
    orders = stacked_orders([45, 45, 45])
    split = finance_split()
    assert orders == [45, 69, 69] and sum(orders) == 183
    assert split["platform"] + split["ai_share"] + split["core_license"] == split["total"] == 800
    print(f"夾單三單: {orders} 總額 NT${sum(orders)}")
    print(f"財務分潤: 平台{split['platform']} + AI{split['ai_share']} + 核心{split['core_license']} = NT${split['total']}")
    print("partner-proof: PASS")
