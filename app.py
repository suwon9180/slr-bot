import requests
from bs4 import BeautifulSoup
import time
import json
import os

# =========================
# 텔레그램 설정
# =========================
BOT_TOKEN = "8596768849:AAHi7Hz8PWpKSzPsgaV3Q9myTPty_Te83Ks"
CHAT_ID = "8342817009"

# =========================
# SLR클럽 URL
# =========================
URL = "https://www.slrclub.com/bbs/zboard.php?id=used_market&category=1"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

# =========================
# 키워드 설정
# =========================
keywords = ["니콘", "105n", "70 200 fl"]

# =========================
# 중복 저장 파일
# =========================
DATA_FILE = "sent.json"

def load_sent():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return set(json.load(f))
    return set()

def save_sent(sent):
    with open(DATA_FILE, "w") as f:
        json.dump(list(sent), f)

sent = load_sent()

# =========================
# 텔레그램 전송
# =========================
def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, data={
            "chat_id": CHAT_ID,
            "text": msg
        })
    except:
        pass

print("🚀 SLR 키워드 알림 봇 시작")

# =========================
# 메인 루프
# =========================
while True:
    try:
        res = requests.get(URL, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        rows = soup.select("table tr")

        new_count = 0

        for r in rows:
            link_tag = r.select_one("a")

            if not link_tag:
                continue

            title = link_tag.text.strip()
            href = link_tag.get("href")

            if not href or "view.php" not in href:
                continue

            link = "https://www.slrclub.com/bbs/" + href

            title_lower = title.lower()

            # 키워드 검사
            if any(k.lower() in title_lower for k in keywords):

                if link not in sent:
                    msg = f"📸 키워드 글 발견!\n{title}\n{link}"
                    send(msg)

                    print("전송:", title)

                    sent.add(link)
                    new_count += 1

        # 저장
        if new_count > 0:
            save_sent(sent)

        time.sleep(60)

    except Exception as e:
        print("에러:", e)
        time.sleep(60)
