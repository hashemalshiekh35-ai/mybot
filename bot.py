import os, requests, subprocess, glob, time, json

TOKEN = os.environ.get("TOKEN")
BASE = f"https://api.telegram.org/bot{TOKEN}"

def send_msg(chat_id, text, reply_markup=None):
    data = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    requests.post(f"{BASE}/sendMessage", data=data, timeout=60)

def send_video(chat_id, path, caption):
    size = os.path.getsize(path)
    if size < 45 * 1024 * 1024:
        with open(path, 'rb') as f:
            requests.post(f"{BASE}/sendVideo", data={"chat_id": chat_id, "caption": caption, "supports_streaming": True}, files={"video": f}, timeout=600)
        return
    send_msg(chat_id, f"📦 الفيديو كبير ({size//1024//1024} ميجا) - بقصه لك {int(size//(45*1024*1024))+1} اجزاء...")
    try:
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path], capture_output=True, text=True)
        duration = float(probe.stdout.strip())
    except:
        duration = 3600
    parts = int(size // (45*1024*1024)) + 1
    seg_time = int(duration // parts) + 1
    subprocess.run(["ffmpeg", "-y", "-i", path, "-c", "copy", "-map", "0", "-f", "segment", "-segment_time", str(seg_time), "-reset_timestamps", "1", "/tmp/part_%03d.mp4"], capture_output=True)
    files = sorted(glob.glob("/tmp/part_*.mp4"))
    for i, p in enumerate(files):
        with open(p, 'rb') as f:
            requests.post(f"{BASE}/sendVideo", data={"chat_id": chat_id, "caption": f"{caption}\n📦 الجزء {i+1}/{len(files)}", "supports_streaming": True}, files={"video": f}, timeout=600)
        os.remove(p)
    send_msg(chat_id, "✅ خلصت! كل الاجزاء وصلتك 🎬")

def main_menu():
    return {"keyboard": [["🔍 بحث فيلم / مسلسل"], ["🎬 افلام", "📺 مسلسلات"], ["ℹ️ مساعدة"]], "resize_keyboard": True}

def handle_search(chat_id, query):
    send_msg(chat_id, f"🔍 جاري البحث عن: {query}...")
    try:
        # بحث يوتيوب كمثال - تقدر تغيره لأي مصدر
        r = subprocess.run(["yt-dlp", f"ytsearch5:{query}", "--dump-json", "--no-playlist", "--skip-download"], capture_output=True, text=True, timeout=60)
        results = []
        for line in r.stdout.strip().split("\n"):
            if line.strip():
                try: results.append(json.loads(line))
                except: pass
        if not results:
            send_msg(chat_id, "❌ ما لقيت شي، جرب اسم ثاني")
            return
        for v in results[:5]:
            title = v.get("title", "بدون عنوان")
            url = v.get("webpage_url", "")
            send_msg(chat_id, f"🎬 <b>{title}</b>\n\nارسل الرابط هذا للتحميل:\n{url}")
    except Exception as e:
        send_msg(chat_id, f"❌ خطأ: {e}")

def download_and_send(chat_id, url):
    send_msg(chat_id, "⬇️ جاري التحميل... انتظر شوي")
    out = "/tmp/video.mp4"
    if os.path.exists(out): os.remove(out)
    cmd = ["yt-dlp", "-f", "mp4/best", "-o", out, url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
    if not os.path.exists(out):
        send_msg(chat_id, f"❌ فشل التحميل\n{r.stderr[-500:]}")
        return
    send_video(chat_id, out, "🎬 تم التحميل")
    os.remove(out)

def main():
    print("البوت شغال...", flush=True)
    offset = 0
    while True:
        try:
            r = requests.get(f"{BASE}/getUpdates", params={"offset": offset, "timeout": 30}, timeout=40)
            data = r.json()
            for upd in data.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text", "")
                if not chat_id or not text: continue
                print(f"رسالة: {text}", flush=True)
                if text == "/start":
                    send_msg(chat_id, "👋 اهلا فيك!\n\nارسل اسم فيلم او مسلسل للبحث\nاو ارسل رابط مباشر للتحميل\n\nالفيديو الكبير بنقصه لك قطع 45 ميجا ويرسلك 🎬", main_menu())
                elif text == "🔍 بحث فيلم / مسلسل":
                    send_msg(chat_id, "ارسل اسم الفيلم او المسلسل 🔍")
                elif text == "ℹ️ مساعدة":
                    send_msg(chat_id, "ارسل اسم فيلم للبحث، او ارسل رابط يوتيوب / فيديو للتحميل مباشرة")
                elif text.startswith("http"):
                    download_and_send(chat_id, text)
                else:
                    handle_search(chat_id, text)
        except Exception as e:
            print(f"خطأ: {e}", flush=True)
            time.sleep(5)

if __name__ == "__main__":
    main()
