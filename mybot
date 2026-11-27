import requests, time, os
TOKEN = os.environ.get("TOKEN")
BASE = f"https://api.telegram.org/bot{TOKEN}"
print("البوت شغال...")
offset = 0
while True:
    try:
        r = requests.get(f"{BASE}/getUpdates?offset={offset+1}&timeout=20", timeout=25).json()
        if r.get("ok"):
            for u in r.get("result", []):
                offset = u["update_id"]
                if "message" in u and "text" in u["message"]:
                    cid = u["message"]["chat"]["id"]
                    t = u["message"]["text"]
                    if t == "/start":
                        requests.post(f"{BASE}/sendMessage", json={"chat_id": cid, "text": "اهلا فيك في بوت صالح! 🔥\n\nاكتب: اغاني عمرو دياب"})
                    elif t.startswith("اغاني "):
                        q = t.replace("اغاني ", "")
                        res = requests.get(f"https://itunes.apple.com/search?term={q}&media=music&entity=song&limit=5", timeout=15).json()
                        for s in res.get("results", []):
                            requests.post(f"{BASE}/sendAudio", json={"chat_id": cid, "audio": s["previewUrl"], "caption": f"🎵 {s['trackName']} - {s['artistName']}"})
    except:
        time.sleep(3)
