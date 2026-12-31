#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智療喪屍醫療系統核心 v2 — 全世界公園醫療站
純本機模擬。虛構演練設定，不構成任何醫療建議。
不連接實際醫療設備、不建立實際網路連線。
"""
import csv
import os
import random
from datetime import datetime

from purple_alert import PurpleAlert

TRIAGE_MAP = {
    "E0": {"priority": 0, "isolation": "無", "name": "未感染"},
    "E1": {"priority": 1, "isolation": "觀察區", "name": "潛伏期"},
    "E2": {"priority": 2, "isolation": "單獨隔離", "name": "輕度"},
    "E3": {"priority": 3, "isolation": "負壓隔離", "name": "中度"},
    "E4": {"priority": 4, "isolation": "負壓隔離+專責", "name": "重度"},
    "E5": {"priority": 5, "isolation": "重症監護", "name": "危重"},
}

class ParkNode:
    def __init__(self, row):
        self.id = row["節點ID"]
        self.name = row["名稱"]
        self.region = row.get("國家/地區", "") + " / " + row.get("城市", "")
        self.role = row["角色"]
        self.level = row["醫療站等級"]
        self.beds = int(row["床位数"])
        self.occupied = 0
        self.alert = None

    @property
    def free_beds(self):
        return self.beds - self.occupied

    def admit(self, patients):
        admitted = min(patients, self.free_beds)
        self.occupied += admitted
        return admitted

class ZhiliaoZombieEngine:
    def __init__(self, base_dir=None):
        base_dir = base_dir or os.path.dirname(__file__)
        self.alert = PurpleAlert(os.path.join(base_dir, "warning_thresholds.json"))
        self.parks = []
        path = os.path.join(base_dir, "parks_world.csv")
        with open(path, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                self.parks.append(ParkNode(row))
        self.hub = next((p for p in self.parks if "主醫療樞紐" in p.role), self.parks[0])
        print(f"✅ 智療喪屍引擎 v2 初始化：共 {len(self.parks)} 個全世界公園節點（模擬）")
        print(f"   主醫療樞紐：{self.hub.name}（{self.hub.region}，{self.hub.beds} 床）")
        print("   注意：純本機模擬，不連接實際醫療設備與網路")

    def simulate_env(self, node):
        return {
            "rain_24h": round(random.uniform(0, 260), 1),
            "rain_1h": round(random.uniform(0, 60), 1),
            "rain_3h": round(random.uniform(0, 130), 1),
            "temp_c": round(random.uniform(5, 40), 1),
            "wind_mean_ms": round(random.uniform(0, 22), 1),
            "wind_gust_ms": round(random.uniform(0, 32), 1),
            "aqi": random.randint(20, 190),
        }

    def assess_env(self, node):
        env = self.simulate_env(node)
        overall, detail = self.alert.evaluate(env)
        node.alert = {"overall": overall, "detail": detail, "env": env}
        return node.alert

    def simulate_infections(self, node, n=10):
        risk = self.alert.score(node.alert["overall"]) if node.alert else 0
        base_weights = [0.35, 0.20, 0.20, 0.15, 0.07, 0.03]
        weights = base_weights[:]
        if risk == 1:
            weights[0] -= 0.10
            weights[3] += 0.06
            weights[4] += 0.04
        elif risk == 2:
            weights[0] -= 0.20
            weights[3] += 0.10
            weights[4] += 0.07
            weights[5] += 0.03
        weights = [max(0.0, w) for w in weights]
        s = sum(weights)
        weights = [w / s for w in weights]
        grades = ["E0", "E1", "E2", "E3", "E4", "E5"]
        return random.choices(grades, weights=weights, k=n)

    def triage(self, grades):
        counts = {}
        for g in grades:
            counts[g] = counts.get(g, 0) + 1
        return counts

    def allocate(self, node, counts):
        admitted = {}
        order = sorted(counts.keys(), key=lambda g: TRIAGE_MAP[g]["priority"], reverse=True)
        remaining = node.free_beds
        for g in order:
            need = counts[g]
            give = min(need, remaining)
            admitted[g] = give
            remaining -= give
        node.admit(sum(admitted.values()))
        overflow = sum(counts.values()) - sum(admitted.values())
        return admitted, overflow

    def run_round(self):
        print("\n" + "=" * 70)
        print(f"🩺 智療喪屍演練（全世界公園） [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")
        print("=" * 70)
        total_patients = 0
        total_admitted = 0
        total_overflow = 0
        warning_nodes = []

        for p in self.parks:
            alert = self.assess_env(p)
            grades = self.simulate_infections(p, n=random.randint(4, 12))
            counts = self.triage(grades)
            admitted, overflow = self.allocate(p, counts)
            total_patients += len(grades)
            total_admitted += sum(admitted.values())
            total_overflow += overflow
            if alert["overall"] == "warning":
                warning_nodes.append((p, alert))
            icon = {"normal": "🟢", "advisory": "🟡", "warning": "🔴"}[alert["overall"]]
            print(f"{icon} {p.name}（{p.region}，{p.level}）")
            print(f"   環境：{alert['overall']} | 雨24h={alert['env']['rain_24h']}mm 溫={alert['env']['temp_c']}°C")
            print(f"   分診：{counts} | 收治：{admitted} | 溢出：{overflow} | 床位 {p.occupied}/{p.beds}")

        print("-" * 70)
        print(f"📊 本輪彙總：患者 {total_patients} 人 | 收治 {total_admitted} | 溢出 {total_overflow}")
        if warning_nodes:
            print(f"🔴 警示節點 {len(warning_nodes)} 個")
        print("=" * 70)

    def run_drill(self, rounds=3, interval=0.0):
        import time
        print("\n🚀 智療喪屍演練開始（全世界公園醫療站 - 純本機模擬）")
        for i in range(rounds):
            print(f"\n--- 第 {i+1}/{rounds} 輪 ---")
            self.run_round()
            if interval and i < rounds - 1:
                time.sleep(interval)
        print("\n🏁 演練結束。主樞紐：中科公園（台灣）")
        print("⚠️ 本系統為虛構演練模擬，不構成任何醫療建議")

if __name__ == "__main__":
    engine = ZhiliaoZombieEngine()
    engine.run_drill(rounds=2)
