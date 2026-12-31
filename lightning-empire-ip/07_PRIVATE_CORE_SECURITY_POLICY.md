# 07 Private Core 隔離與金鑰政策

## 1. 範圍
Private Core 包含模型路由權重、長期記憶、機密提示詞、私有金鑰、內部端點設定。

## 2. 隔離規則
1. 永不納入 Git；`.gitignore` 排除 `private_core/keys`、`routing`、`memory`、`prompts_secret`。
2. Docker Compose 使用 `internal: true` 私有網路，不對外開放 ports。
3. Public Layer 僅透過環境變數取得外部端點，不直接讀取 Private Core 金鑰。

## 3. 金鑰管理
- 禁止硬編碼金鑰於程式碼或前端。
- 使用 `.env`／Secret Manager；正式環境應輪換金鑰。
- 日誌不得輸出完整 API Key、Token 或敏感提示詞。

## 4. 審計
- 定期檢查 commit 是否誤含 `.env`。
- 對外 API 應加入 `X-API-Key` 中介層與速率限制。
