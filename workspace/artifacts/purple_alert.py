#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import os

class PurpleAlert:
    def __init__(self, threshold_path=None):
        if threshold_path is None:
            threshold_path = os.path.join(os.path.dirname(__file__), "warning_thresholds.json")
        with open(threshold_path, "r", encoding="utf-8") as f:
            self.cfg = json.load(f)
        print("✅ 紫雷警示引擎已載入門檻設定（模擬用）")

    def eval_rain(self, rain_24h=0.0, rain_1h=0.0, rain_3h=0.0):
        r = self.cfg["rain_mm"]
        if rain_24h >= r.get("extremely_torrential_24h", 500):
            return "warning", "超大豪雨"
        if rain_24h >= r.get("torrential_24h", 350):
            return "warning", "大豪雨"
        if rain_24h >= r.get("extremely_heavy_24h", 200) or rain_3h >= r.get("extremely_heavy_3h", 100):
            return "warning", "豪雨"
        if rain_24h >= r.get("heavy_24h", 80) or rain_1h >= r.get("heavy_1h", 40):
            return "advisory", "大雨"
        return "normal", "無"

    def eval_heat(self, temp_c):
        h = self.cfg["heat_c"]
        if temp_c >= h.get("warning", 38):
            return "warning", "高溫橙色"
        if temp_c >= h.get("advisory", 36):
            return "advisory", "高溫黃色"
        return "normal", "正常"

    def eval_cold(self, temp_c):
        c = self.cfg["cold_c"]
        if temp_c <= c.get("warning", 6):
            return "warning", "低溫橙色"
        if temp_c <= c.get("advisory", 10):
            return "advisory", "低溫黃色"
        return "normal", "正常"

    def eval_wind(self, mean_ms=0.0, gust_ms=0.0):
        w = self.cfg["wind_ms"]
        if mean_ms >= w.get("warning_mean", 17.2) or gust_ms >= w.get("warning_gust", 24.5):
            return "warning", "強風警報"
        if mean_ms >= w.get("advisory_mean", 10.8) or gust_ms >= w.get("advisory_gust", 17.2):
            return "advisory", "強風注意"
        return "normal", "正常"

    def eval_aqi(self, aqi):
        a = self.cfg["aqi"]
        if aqi >= a.get("warning", 151):
            return "warning", "AQI 不健康"
        if aqi >= a.get("advisory", 101):
            return "advisory", "AQI 敏感族群不健康"
        return "normal", "正常"

    def evaluate(self, env):
        results = {
            "rain": self.eval_rain(env.get("rain_24h", 0.0), env.get("rain_1h", 0.0), env.get("rain_3h", 0.0)),
            "heat": self.eval_heat(env.get("temp_c", 25.0)),
            "cold": self.eval_cold(env.get("temp_c", 25.0)),
            "wind": self.eval_wind(env.get("wind_mean_ms", 0.0), env.get("wind_gust_ms", 0.0)),
            "aqi": self.eval_aqi(env.get("aqi", 50)),
        }
        levels = [v[0] for v in results.values()]
        if "warning" in levels:
            overall = "warning"
        elif "advisory" in levels:
            overall = "advisory"
        else:
            overall = "normal"
        return overall, results

    @staticmethod
    def score(overall):
        return {"normal": 0, "advisory": 1, "warning": 2}.get(overall, 0)
