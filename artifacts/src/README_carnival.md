# 閃電帝國狂歡會點名系統

串聯：
- Lightning-Empire_Chip-tower
- Lightning-Empire-ALL-AIALL-BOT
- Lightning-Empire branch

## 使用方式

### 1. 安裝依賴
```bash
pip install flask
```

### 2. 啟動後端
```bash
python carnival_server.py
```

### 3. 開啟網頁
瀏覽器前往 `http://127.0.0.1:5000`

或直接開啟 `carnival.html`（本地模式，使用 localStorage）

## 功能
- 輸入姓名 / Bot 代號 + 角色點名
- 即時顯示已到場名單
- 資料持久化（JSON 檔）
- 支援手機 / 桌面
- 閃電帝國風格 UI

## 檔案
- `carnival.html`：前端頁面
- `carnival_server.py`：Flask 後端
- `carnival_attendees.json`：自動產生的點名資料

---
⚡ Lightning Empire · Wshao777 · 2027
