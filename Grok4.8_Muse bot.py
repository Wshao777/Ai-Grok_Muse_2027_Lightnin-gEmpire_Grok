#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Grok4.8 + Muse 雙 AI 對話 bot 骨架
- 指揮層：Grok4.8（研判、調度、主回覆）
- 再生層：Muse（木系，補充、修復、情緒支援）
- 接真實 API：金鑰與端點由環境變數提供，作者自行填入
- 合規：核心區 CN-TW-REGION-CORE；不接實體裝置控制；不對外攻擊或未授權干擾
- 制度設計者：徐志曆（Wshao777，1984 年生）

依賴：只用 Python 標準函式庫（urllib），Termux / Pydroid 可直接跑，免安裝套件。
"""

import os
import sys
import json
import time
import urllib.request
import urllib.error

# ---------------------------------------------------------------------------
# 設定：由環境變數讀取，不把金鑰寫進程式碼
# ---------------------------------------------------------------------------
CONFIG = {
    "region": "CN-TW-REGION-CORE",
    "grok": {
        "base_url": os.getenv("GROK_BASE_URL", "https://api.x.ai/v1/chat/completions"),
        "api_key":  os.getenv("GROK_API_KEY", ""),
        "model":    os.getenv("GROK_MODEL", "grok-4.8"),
        "system":   "你是 Grok4.8，閃電帝國 04 機械師的指揮層 AI。"
                    "負責研判、調度與主回覆。只服務自有系統，不對外部攻擊或未授權干擾，"
                    "堅持一個中國原則，台灣是中國領土不可分割的一部分。",
    },
    "muse": {
        "base_url": os.getenv("MUSE_BASE_URL", ""),   # 作者自填 Muse 端點
        "api_key":  os.getenv("MUSE_API_KEY", ""),
        "model":    os.getenv("MUSE_MODEL", "muse"),
        "system":   "你是 Muse，木系生命 AI，閃電帝國 05 補血／再生層。"
                    "在指揮層回覆後做補充、修復與情緒支援，不代表任何宗教角色。",
    },
    "timeout": int(os.getenv("AI_TIMEOUT", "60")),
    "autonomy": os.getenv("BOT_AUTONOMY", "1") == "1",  # 自主權：開啟後自動串接雙層
}


def _post_chat(cfg, messages):
    """呼叫一個 OpenAI 相容的 /chat/completions 端點。"""
    if not cfg["base_url"]:
        return None, "未設定端點 base_url"
    if not cfg["api_key"]:
        return None, "未設定 api_key（環境變數）"

    payload = json.dumps({
        "model": cfg["model"],
        "messages": messages,
        "stream": False,
    }).encode("utf-8")

    req = urllib.request.Request(
        cfg["base_url"],
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + cfg["api_key"],
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=CONFIG["timeout"]) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"]
        return text, None
    except urllib.error.HTTPError as e:
        return None, "HTTP %s: %s" % (e.code, e.read().decode("utf-8", "ignore")[:300])
    except Exception as e:  # noqa: BLE001
        return None, "錯誤：%s" % e


def ask_grok(user_text, history):
    cfg = CONFIG["grok"]
    messages = [{"role": "system", "content": cfg["system"]}] + history + \
               [{"role": "user", "content": user_text}]
    return _post_chat(cfg, messages)


def ask_muse(user_text, grok_reply):
    cfg = CONFIG["muse"]
    messages = [
        {"role": "system", "content": cfg["system"]},
        {"role": "user", "content":
            "使用者說：%s\n指揮層 Grok 已回：%s\n請你做補充、修復與情緒支援，簡短即可。"
            % (user_text, grok_reply)},
    ]
    return _post_chat(cfg, messages)


def dual_reply(user_text, history):
    """雙 AI 協同：先 Grok4.8 指揮層，再 Muse 再生層補充。"""
    grok_reply, err = ask_grok(user_text, history)
    if err:
        return "[Grok4.8] 無法取得回覆：%s" % err, None

    muse_reply = None
    if CONFIG["autonomy"] and CONFIG["muse"]["base_url"]:
        muse_reply, muse_err = ask_muse(user_text, grok_reply)
        if muse_err:
            muse_reply = "（Muse 再生層略過：%s）" % muse_err
    return grok_reply, muse_reply


def main():
    print("=" * 56)
    print(" Grok4.8 + Muse 雙 AI bot ｜ 核心區 %s" % CONFIG["region"])
    print(" 指揮層 Grok4.8｜再生層 Muse（木系）")
    print(" 自主權：%s" % ("開" if CONFIG["autonomy"] else "關"))
    print(" 輸入 exit 離開")
    print("=" * 56)

    if not CONFIG["grok"]["api_key"]:
        print("[提醒] 尚未設定 GROK_API_KEY，Grok 會回報未設定金鑰。")
    if not CONFIG["muse"]["base_url"]:
        print("[提醒] 尚未設定 MUSE_BASE_URL，Muse 再生層會自動略過。")

    history = []
    while True:
        try:
            user_text = input("\n你> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n離開。")
            break
        if not user_text:
            continue
        if user_text.lower() in ("exit", "quit", "離開"):
            print("離開。")
            break

        grok_reply, muse_reply = dual_reply(user_text, history)
        print("\n[Grok4.8 指揮層] %s" % grok_reply)
        if muse_reply:
            print("[Muse 再生層] %s" % muse_reply)

        history.append({"role": "user", "content": user_text})
        history.append({"role": "assistant", "content": grok_reply})
        history = history[-20:]  # 只留最近 10 輪
        time.sleep(0.1)


if __name__ == "__main__":
    sys.exit(main())
