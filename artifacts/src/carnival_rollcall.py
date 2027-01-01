#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
閃電帝國狂歡會 - 點名系統 (Lightning Empire Carnival Roll Call)
Python backend with Flask for attendance tracking.
"""

from flask import Flask, request, jsonify, render_template_string
import json
import os
from datetime import datetime
from pathlib import Path

app = Flask(__name__)

# 資料檔案
DATA_FILE = Path(__file__).parent / "attendance.json"
PARTICIPANTS_FILE = Path(__file__).parent / "participants.json"

# 預設參與者（來自 Bot Command Center 名冊 + 核心團隊）
DEFAULT_PARTICIPANTS = [
    {"id": "wshao777", "name": "徐志曆 (Wshao777)", "role": "最高指揮", "type": "human", "status": "present"},
    {"id": "gpt", "name": "GPT", "role": "架構分析", "type": "ai", "status": "absent"},
    {"id": "deepseek", "name": "DeepSeek", "role": "程式實作", "type": "ai", "status": "absent"},
    {"id": "flash_ultimate2025", "name": "@flash_ultimate2025_", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "furthunderboss", "name": "@FurThunderBoss_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "electric_spark", "name": "@Electric_SparkBot_0", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "thunderflash77", "name": "@ThunderFlash77_Bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "lightning_empire202", "name": "@lightning_empire202", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "loanintegration", "name": "@LoanIntegration_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "lightningempirewsh", "name": "@LightningEmpireWsh", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "lightning_wechatli", "name": "@Lightning_WeChatLi", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "lightningempire_bot", "name": "@LightningEmpire_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "grok_analyzer", "name": "@Grok_Analyzer_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "stormcar820", "name": "@stormcar820_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "aithunderbot", "name": "@AIThunderBot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "lightinggithub", "name": "@lightinggithub_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "lightinggithu", "name": "@Lightinggithu_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "lightningemperor", "name": "@LightningEmperor_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "phantom_sparks", "name": "@Phantom_Sparks_TetrisBot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "lightning_tetris", "name": "@Lightning_tetris_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "commandertetris", "name": "@Commandertetris_bot", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "thundertetris", "name": "@Thundertetris_boT", "role": "Bot", "type": "bot", "status": "absent"},
    {"id": "donlightning", "name": "@DonLightning_Bot", "role": "Bot", "type": "bot", "status": "absent"},
]

def load_data():
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"event": "閃電帝國狂歡會", "date": datetime.now().isoformat(), "records": []}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_participants():
    if PARTICIPANTS_FILE.exists():
        with open(PARTICIPANTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    # 初始化
    with open(PARTICIPANTS_FILE, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_PARTICIPANTS, f, ensure_ascii=False, indent=2)
    return DEFAULT_PARTICIPANTS

def save_participants(participants):
    with open(PARTICIPANTS_FILE, "w", encoding="utf-8") as f:
        json.dump(participants, f, ensure_ascii=False, indent=2)

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/participants", methods=["GET"])
def get_participants():
    participants = load_participants()
    return jsonify(participants)

@app.route("/api/checkin", methods=["POST"])
def checkin():
    data = request.json
    pid = data.get("id")
    status = data.get("status", "present")  # present / absent / late
    note = data.get("note", "")

    participants = load_participants()
    found = False
    for p in participants:
        if p["id"] == pid:
            p["status"] = status
            p["last_update"] = datetime.now().isoformat()
            p["note"] = note
            found = True
            break

    if not found:
        return jsonify({"error": "Participant not found"}), 404

    save_participants(participants)

    # 記錄到 attendance
    records = load_data()
    records["records"].append({
        "id": pid,
        "status": status,
        "note": note,
        "timestamp": datetime.now().isoformat()
    })
    save_data(records)

    return jsonify({"success": True, "participant": next(p for p in participants if p["id"] == pid)})

@app.route("/api/summary", methods=["GET"])
def summary():
    participants = load_participants()
    total = len(participants)
    present = sum(1 for p in participants if p.get("status") == "present")
    absent = sum(1 for p in participants if p.get("status") == "absent")
    late = sum(1 for p in participants if p.get("status") == "late")
    bots = sum(1 for p in participants if p.get("type") == "bot")
    bots_present = sum(1 for p in participants if p.get("type") == "bot" and p.get("status") == "present")

    return jsonify({
        "total": total,
        "present": present,
        "absent": absent,
        "late": late,
        "bots": bots,
        "bots_present": bots_present,
        "event": "閃電帝國狂歡會"
    })

# HTML 模板（內嵌，方便單檔執行）
HTML_TEMPLATE = r'''
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>⚡ 閃電帝國狂歡會 - 點名系統</title>
<style>
:root {
  --bg: #0a0e17;
  --card: #141a2e;
  --accent: #00d4ff;
  --accent2: #ffd700;
  --present: #00ff88;
  --absent: #ff4466;
  --late: #ffaa00;
  --text: #e0e6ff;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  background: var(--bg);
  color: var(--text);
  font-family: "Segoe UI", "Microsoft JhengHei", sans-serif;
  padding: 16px;
  min-height: 100vh;
}
header {
  text-align: center;
  margin-bottom: 20px;
  padding: 20px;
  background: linear-gradient(135deg, #0d1b3a, #1a0a2e);
  border-radius: 16px;
  border: 1px solid var(--accent);
  box-shadow: 0 0 30px rgba(0,212,255,0.2);
}
header h1 { font-size: 1.8rem; color: var(--accent); text-shadow: 0 0 10px var(--accent); }
header p { color: var(--accent2); margin-top: 6px; }
.summary {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 12px;
  margin-bottom: 20px;
}
.stat {
  background: var(--card);
  border-radius: 12px;
  padding: 14px;
  text-align: center;
  border: 1px solid rgba(0,212,255,0.3);
}
.stat .num { font-size: 1.8rem; font-weight: bold; color: var(--accent); }
.stat .label { font-size: 0.85rem; opacity: 0.8; }
.list { display: flex; flex-direction: column; gap: 10px; }
.participant {
  background: var(--card);
  border-radius: 12px;
  padding: 14px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-left: 4px solid #333;
  transition: all 0.2s;
}
.participant.present { border-left-color: var(--present); }
.participant.absent { border-left-color: var(--absent); }
.participant.late { border-left-color: var(--late); }
.participant:hover { transform: translateX(4px); }
.info .name { font-weight: 600; font-size: 1.05rem; }
.info .role { font-size: 0.8rem; opacity: 0.7; }
.actions { display: flex; gap: 8px; }
button {
  border: none;
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 0.85rem;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.15s;
}
.btn-present { background: var(--present); color: #000; }
.btn-absent { background: var(--absent); color: #fff; }
.btn-late { background: var(--late); color: #000; }
button:hover { filter: brightness(1.15); transform: scale(1.05); }
.status-badge {
  font-size: 0.75rem;
  padding: 2px 8px;
  border-radius: 999px;
  margin-left: 8px;
}
.status-present { background: rgba(0,255,136,0.2); color: var(--present); }
.status-absent { background: rgba(255,68,102,0.2); color: var(--absent); }
.status-late { background: rgba(255,170,0,0.2); color: var(--late); }
footer { text-align: center; margin-top: 30px; opacity: 0.5; font-size: 0.8rem; }
</style>
</head>
<body>
<header>
  <h1>⚡ 閃電帝國狂歡會</h1>
  <p>點名系統 · Roll Call · Chip Tower × ALL-AIALL-BOT</p>
</header>

<div class="summary" id="summary">
  <div class="stat"><div class="num" id="total">-</div><div class="label">總人數</div></div>
  <div class="stat"><div class="num" id="present">-</div><div class="label">已到</div></div>
  <div class="stat"><div class="num" id="absent">-</div><div class="label">未到</div></div>
  <div class="stat"><div class="num" id="bots">-</div><div class="label">Bot 到場</div></div>
</div>

<div class="list" id="list"></div>

<footer>
  Lightning Empire Carnival · 串聯 Chip-tower + ALL-AIALL-BOT · 2027
</footer>

<script>
async function load() {
  const [partsRes, sumRes] = await Promise.all([
    fetch('/api/participants'),
    fetch('/api/summary')
  ]);
  const parts = await partsRes.json();
  const sum = await sumRes.json();

  document.getElementById('total').textContent = sum.total;
  document.getElementById('present').textContent = sum.present;
  document.getElementById('absent').textContent = sum.absent;
  document.getElementById('bots').textContent = sum.bots_present + '/' + sum.bots;

  const list = document.getElementById('list');
  list.innerHTML = '';
  parts.forEach(p => {
    const div = document.createElement('div');
    div.className = `participant ${p.status || 'absent'}`;
    const statusClass = `status-${p.status || 'absent'}`;
    const statusText = {present:'已到', absent:'未到', late:'遲到'}[p.status] || '未到';
    div.innerHTML = `
      <div class="info">
        <div class="name">${p.name} <span class="status-badge ${statusClass}">${statusText}</span></div>
        <div class="role">${p.role} · ${p.type}</div>
      </div>
      <div class="actions">
        <button class="btn-present" onclick="checkin('${p.id}','present')">到</button>
        <button class="btn-late" onclick="checkin('${p.id}','late')">遲</button>
        <button class="btn-absent" onclick="checkin('${p.id}','absent')">缺</button>
      </div>
    `;
    list.appendChild(div);
  });
}

async function checkin(id, status) {
  await fetch('/api/checkin', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({id, status})
  });
  load();
}

load();
setInterval(load, 10000); // 每 10 秒自動刷新
</script>
</body>
</html>
'''

if __name__ == "__main__":
    print("⚡ 閃電帝國狂歡會點名系統啟動中...")
    print("瀏覽器開啟: http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
