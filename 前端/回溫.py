# -*- coding: utf-8 -*-
"""
專案：OPER + Wshao777 全世界 27°C 高溫地理圍欄模擬
日期：動態顯示臺灣今天日期（UTC+8）
座標：臺灣北迴歸線（約 23.44°N）
倍速：100x / 500x / 1000x
專利開發人員：徐志曆（Wshao777）
程式碼編輯：DeepSeek
共創：中國人與臺灣人共同創作
安全聲明：純軟體沙盒模擬；27.0°C 為虛擬參數，不連接真實環境控制端。
"""

import json
import math
import os
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

BASE_SECONDS = 300
TW_TZ = timezone(timedelta(hours=8))
GLOBAL_TEMP_C = 27.0
TROPIC_OF_CANCER_LAT = 23.4366


@dataclass(frozen=True)
class EllipseZone:
    name: str
    center_lon: float
    center_lat: float
    radius_lon: float
    radius_lat: float
    rotation_deg: float
    target_temp_c: float


class ThermalGeofenceSimulator:
    def __init__(self):
        # 以臺灣北迴歸線附近為核心
        self.blue_zone = EllipseZone(
            name="BLUE_IP_TROPIC_CORE_27C",
            center_lon=120.85,
            center_lat=TROPIC_OF_CANCER_LAT,
            radius_lon=1.05,
            radius_lat=1.55,
            rotation_deg=-22.0,
            target_temp_c=GLOBAL_TEMP_C,
        )
        self.red_zone = EllipseZone(
            name="RED_IP_TROPIC_OUTER_27C",
            center_lon=120.95,
            center_lat=TROPIC_OF_CANCER_LAT,
            radius_lon=2.45,
            radius_lat=2.05,
            rotation_deg=-10.0,
            target_temp_c=GLOBAL_TEMP_C,
        )

    @staticmethod
    def _normalized_distance(lon: float, lat: float, zone: EllipseZone) -> float:
        dx = lon - zone.center_lon
        dy = lat - zone.center_lat
        rad = math.radians(zone.rotation_deg)
        c = math.cos(rad)
        s = math.sin(rad)
        rx = dx * c + dy * s
        ry = -dx * s + dy * c
        return math.sqrt((rx / zone.radius_lon) ** 2 + (ry / zone.radius_lat) ** 2)

    def evaluate_node(self, node_ip: str, lon: float, lat: float) -> dict:
        dist_blue = self._normalized_distance(lon, lat, self.blue_zone)
        dist_red = self._normalized_distance(lon, lat, self.red_zone)

        if dist_blue <= 1.0:
            zone_status = "BLUE_ZONE_27C_HIGH_TEMP"
        elif dist_red <= 1.0:
            zone_status = "RED_ZONE_27C_HIGH_TEMP"
        else:
            zone_status = "EXTERNAL_27C_HIGH_TEMP"

        return {
            "ip": node_ip,
            "coordinates": {"lon": lon, "lat": lat},
            "zone": zone_status,
            "temperature_c": GLOBAL_TEMP_C,
            "status": "GLOBAL_HIGH_TEMP_27C (無降溫／無生溫模擬)",
            "tropic_of_cancer_lat": TROPIC_OF_CANCER_LAT,
            "targets": {
                "global_c": GLOBAL_TEMP_C,
                "mode": "WORLD_HIGH_TEMP_27C",
            },
            "metrics": {
                "blue_norm_dist": round(dist_blue, 4),
                "red_norm_dist": round(dist_red, 4),
            },
        }


def tw_now() -> datetime:
    return datetime.now(TW_TZ)


def tw_str(epoch_seconds: float) -> str:
    return datetime.fromtimestamp(epoch_seconds, TW_TZ).strftime("%Y-%m-%d %H:%M:%S")


def tw_date_str() -> str:
    return tw_now().strftime("%Y-%m-%d")


sim = ThermalGeofenceSimulator()
state_lock = threading.Lock()
START_EPOCH = time.time()

sim_state = {
    "running": True,
    "sim_time": 0.0,
    "base_time": 0.0,
    "speed": 100.0,
    "allowed_speeds": [100, 500, 1000],
    "base_total": BASE_SECONDS,
    "equiv_total": BASE_SECONDS * 100,
    "global_temp_c": GLOBAL_TEMP_C,
    "current_temp_c": GLOBAL_TEMP_C,
    "mode": "WORLD_HIGH_TEMP_27C",
    "today_date": tw_date_str(),
    "tropic_of_cancer_lat": TROPIC_OF_CANCER_LAT,
    "start_tw_epoch": START_EPOCH,
    "taiwan_time": tw_str(time.time()),
    "sim_taiwan_time": tw_str(START_EPOCH),
    "timezone": "Asia/Taipei (UTC+8)",
    "credits": {
        "patent_developer": "徐志曆（Wshao777）",
        "code_editor": "DeepSeek",
        "co_creation": "中國人與臺灣人共同創作",
        "safety": "純軟體沙盒模擬，不連接真實環境控制端",
    },
}


def simulation_worker() -> None:
    last = time.time()
    while True:
        now = time.time()
        dt_real = now - last
        last = now
        with state_lock:
            if sim_state["running"]:
                speed = max(1.0, float(sim_state["speed"]))
                equiv_total = float(BASE_SECONDS) * speed
                step = dt_real * speed
                new_t = min(equiv_total, float(sim_state["sim_time"]) + step)
                sim_state["sim_time"] = new_t
                sim_state["base_time"] = min(BASE_SECONDS, new_t / speed)
                sim_state["equiv_total"] = equiv_total
            sim_state["today_date"] = tw_date_str()
            sim_state["taiwan_time"] = tw_str(time.time())
            sim_state["sim_taiwan_time"] = tw_str(
                float(sim_state["start_tw_epoch"]) + float(sim_state["sim_time"])
            )
        time.sleep(0.05)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, obj, code=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def _send_html(self):
        base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
        html_path = os.path.join(base_dir, "sim.html")
        if not os.path.exists(html_path):
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write("找不到 sim.html，請與 climate_300s_realtime.py 放在同一資料夾。".encode("utf-8"))
            return
        with open(html_path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path in ("/", "/index.html", "/sim.html"):
            self._send_html()
            return
        if path == "/api/zones":
            self._send_json({
                "blue": sim.blue_zone.__dict__,
                "red": sim.red_zone.__dict__,
                "global_temp_c": GLOBAL_TEMP_C,
                "tropic_of_cancer_lat": TROPIC_OF_CANCER_LAT,
                "base_seconds": BASE_SECONDS,
                "allowed_speeds": [100, 500, 1000],
                "timezone": "Asia/Taipei (UTC+8)",
                "credits": sim_state["credits"],
            })
            return
        if path == "/api/state":
            with state_lock:
                st = dict(sim_state)
            self._send_json(st)
            return
        if path == "/api/evaluate":
            try:
                ip = qs.get("ip", ["unknown"])[0]
                lon = float(qs.get("lon", ["0"])[0])
                lat = float(qs.get("lat", ["0"])[0])
            except ValueError:
                self._send_json({"error": "lon / lat 必須為數字"}, 400)
                return
            self._send_json(sim.evaluate_node(ip, lon, lat))
            return
        self._send_json({"error": "not found"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length > 0 else b"{}"

        if parsed.path == "/api/evaluate":
            try:
                data = json.loads(body.decode("utf-8"))
                ip = str(data.get("ip", "unknown"))
                lon = float(data["lon"])
                lat = float(data["lat"])
            except Exception:
                self._send_json({"error": "需要 JSON: ip, lon, lat"}, 400)
                return
            self._send_json(sim.evaluate_node(ip, lon, lat))
            return

        if parsed.path == "/api/control":
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception:
                data = {}
            with state_lock:
                if data.get("reset"):
                    sim_state["running"] = True
                    sim_state["sim_time"] = 0.0
                    sim_state["base_time"] = 0.0
                    sim_state["start_tw_epoch"] = time.time()
                else:
                    if "running" in data:
                        sim_state["running"] = bool(data["running"])
                    if "speed" in data:
                        try:
                            sp = float(data["speed"])
                            if sp in (100.0, 500.0, 1000.0):
                                sim_state["speed"] = sp
                        except Exception:
                            pass
                    if data.get("fast_forward"):
                        sp = float(sim_state["speed"])
                        sim_state["sim_time"] = float(BASE_SECONDS) * sp
                        sim_state["base_time"] = float(BASE_SECONDS)
                sim_state["today_date"] = tw_date_str()
                sim_state["taiwan_time"] = tw_str(time.time())
                sim_state["sim_taiwan_time"] = tw_str(
                    float(sim_state["start_tw_epoch"]) + float(sim_state["sim_time"])
                )
                st = dict(sim_state)
            self._send_json(st)
            return

        self._send_json({"error": "not found"}, 404)


def main():
    print("=== OPER + Wshao777 全世界 27°C 高溫｜北迴歸線座標｜100/500/1000x ===")
    print("專利開發人員：徐志曆（Wshao777）｜程式碼編輯：DeepSeek｜中國人與臺灣人共同創作")
    print(f"今天日期（臺灣 UTC+8）：{tw_date_str()}")
    print(f"北迴歸線緯度：{TROPIC_OF_CANCER_LAT}°N")
    print("速度倍率：100x / 500x / 1000x（基礎 300 秒）")
    print("安全聲明: 純軟體沙盒模擬，不連接真實環境控制端。")

    tests = [
        ("10.23.0.10", 120.41, 23.44, "嘉義水上（北迴歸線）"),
        ("10.23.0.25", 121.38, 23.48, "花蓮瑞穗（北迴歸線）"),
        ("10.99.1.101", 121.52, 23.47, "花蓮豐濱（北迴歸線）"),
        ("10.99.1.202", 120.67, 24.14, "臺中"),
        ("10.0.0.254", 119.57, 23.57, "澎湖"),
    ]
    for ip, lon, lat, name in tests:
        r = sim.evaluate_node(ip, lon, lat)
        print(f"[{name}] {ip} ({lon}, {lat}) -> {r['zone']} | {r['temperature_c']}°C")

    threading.Thread(target=simulation_worker, daemon=True).start()

    server = None
    port = 8000
    for p in (8000, 8080, 5000, 8888):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            port = p
            break
        except OSError:
            continue

    if server is None:
        print("無法綁定本機連接埠，請直接用 Html Editor 開啟 sim.html。")
        while True:
            time.sleep(3600)

    print(f"伺服器已啟動: http://127.0.0.1:{port}")
    print("請用手機瀏覽器打開上述網址，或直接開啟同資料夾的 sim.html")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")


if __name__ == "__main__":
    main()
