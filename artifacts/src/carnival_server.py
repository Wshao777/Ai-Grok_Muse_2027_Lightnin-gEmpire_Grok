#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
閃電帝國狂歡會 - 點名系統後端
Lightning Empire Carnival Roll-Call Backend
支援 Flask，資料存於 memory + JSON 檔案
"""

from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime
import json
import os
import threading

app = Flask(__name__, static_folder='.')

# 資料檔
DATA_FILE = 'carnival_attendees.json'
attendees = []
lock = threading.Lock()

def load_data():
    global attendees
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                attendees = json.load(f)
        except:
            attendees = []

def save_data():
    with lock:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(attendees, f, ensure_ascii=False, indent=2)

load_data()

@app.route('/')
def index():
    return send_from_directory('.', 'carnival.html')

@app.route('/api/checkin', methods=['POST'])
def checkin():
    data = request.get_json(silent=True) or {}
    name = data.get('name', '').strip()
    role = data.get('role', '其他').strip()

    if not name:
        return jsonify({'success': False, 'message': '姓名不可為空'}), 400

    with lock:
        # 避免重複
        for a in attendees:
            if a['name'] == name:
                return jsonify({'success': False, 'message': f'{name} 已經點名過了'}), 400

        record = {
            'name': name,
            'role': role,
            'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        attendees.append(record)
        save_data()

    return jsonify({'success': True, 'message': '點名成功', 'record': record})

@app.route('/api/list', methods=['GET'])
def list_attendees():
    return jsonify(attendees)

@app.route('/api/clear', methods=['POST'])
def clear():
    # 簡易清除（可加密碼）
    global attendees
    with lock:
        attendees = []
        save_data()
    return jsonify({'success': True, 'message': '已清空名單'})

@app.route('/api/stats', methods=['GET'])
def stats():
    roles = {}
    for a in attendees:
        r = a.get('role', '其他')
        roles[r] = roles.get(r, 0) + 1
    return jsonify({
        'total': len(attendees),
        'by_role': roles
    })

if __name__ == '__main__':
    print("=" * 50)
    print("⚡ 閃電帝國狂歡會點名系統啟動")
    print("請開啟瀏覽器前往: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)
