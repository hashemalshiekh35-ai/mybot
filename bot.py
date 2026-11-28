import requests, time, os, urllib.parse, re, subprocess
TOKEN = os.environ.get("TOKEN")
BASE = f"https://api.telegram.org/bot{TOKEN}"
print("البوت شغال - 8 ازرار - فيديو واحد...")
offset = 0
user_state = {}
songs_data = {}

# 8 ازرار بس - المهمة بس!
MENU = [
    [{"text":"🤖 ذكاء اصطناعي","callback_data":"ai"}],
    [{"text":"☕ استراحة - راحه ووناسه 🔥","callback_data":"rest"}],
    [{"text":"🎵 اغاني","callback_data":"music"}, {"text":"🎬 افلام - فيديو واحد","callback_data":"movies"}],
    [{"text":"📺 مسلسلات - كورية تركية عربية","callback_data":"series"}],
    [{"text":"🎌 انمي - فيديو واحد","callback_data":"anime"}],
    [{"text":"📖 قرآن + اذكار","callback_data":"quran"}],
    [{"text":"🛒 متجري + شحن ببجي","callback_data":"shop"}],
    [{"text":"🔙 القائمة الرئيسية","callback_data":"back"}],
]

PROMPTS = {
"ai":"🤖 ذكاء اصطناعي!\n\nاسألني على اي شي!",
"rest":"☕ استراحة!\n\nاكتب: وناسني",
"music":"🎵 اغاني!\n\nاكتب اسم اي فنان!",
"movies":"🎬 افلام - فيديو واحد!\n\nاكتب اسم اي فيلم! مثلا:\nشباب البومب\nفيلم 2020\nباتمان\n\nبيجيك فيديو واحد كامل، حتى لو 10 ساعات! ما اقسمه!",
"series":"📺 مسلسلات!\n\nاكتب اسم المسلسل! مثلا:\nالحفرة\nارطغرل\nشباب البومب\n\nاو اختر الدولة 👇",
"anime":"🎌 انمي - فيديو واحد!\n\nاكتب اسم اي انمي! مثلا: ون بيس\nاو اكتب: انمي جاء من عالم ثاني",
"quran":"📖 قرآن + اذكار!\n\nاكتب اسم اي سورة او اي ذكر!",
"shop":"🛒 متجري + شحن ببجي!\n\nاكتب اي منتج تريد، او اكتب: شحن ببجي\n\nمثلا: ابغى اشحن 325 شدة",
}

SERIES_MENU = [
    [{"text":"🇰🇷 كورية","callback_data":"series_korea"}, {"text":"🇹🇷 تركية","callback_data":"series_turkey"}],
    [{"text":"🇸🇦 عربية","callback_data":"series_arab"}, {"text":"🇺🇸 اجنبية","callback_data":"series_usa"}],
    [{"text":"📺 الحفرة - 4 اجزاء","callback_data":"series_hufra"}],
    [{"text":"🔙 القائمة الرئيسية","callback_data":"back"}],
]

# الحفرة - مترجم / مدبلج
HUFRA_LANG = [
    [{"text":"🇹🇷 مترجم - تركي مترجم عربي","callback_data":"hufra_sub"}],
    [{"text":"🎙️ مدبلج - عربي","callback_data":"hufra_dub"}],
    [{"text":"🔙 رجوع","callback_data":"back"}],
]

# الحفرة - 4 اجزاء
HUFRA_PARTS_SUB = [
    [{"text":"📺 الحفرة الجزء 1 - مترجم","callback_data":"hufra_sub_p1"}],
    [{"text":"📺 الحفرة الجزء 2 - مترجم","callback_data":"hufra_sub_p2"}],
    [{"text":"📺 الحفرة الجزء 3 - مترجم","callback_data":"hufra_sub_p3"}],
    [{"text":"📺 الحفرة الجزء 4 - مترجم","callback_data":"hufra_sub_p4"}],
    [{"text":"🔙 رجوع","callback_data":"back"}],
]
HUFRA_PARTS_DUB = [
    [{"text":"📺 الحفرة الجزء 1 - مدبلج","callback_data":"hufra_dub_p1"}],
    [{"text":"📺 الحفرة الجزء 2 - مدبلج","callback_data":"hufra_dub_p2"}],
    [{"text":"📺 الحفرة الجزء 3 - مدبلج","callback_data":"hufra_dub_p3"}],
    [{"text":"📺 الحفرة الجزء 4 - مدبلج","callback_data":"hufra_dub_p4"}],
    [{"text":"🔙 رجوع","callback_data":"back"}],
]

def hufra_episodes(part, lang):
    # كل جزء فيه 10 حلقات، تضغط الحلقة يجيك الفيديو
    kb=[]
    for i in range(1, 11):
        kb.append([{"text":f"▶️ الحفرة {lang} - الجزء {part} - الحلقة {i}","callback_data":f"hufra_ep_{lang}_{part}_{i}"}])
    kb.append([{"text":"🔙 رجوع للاجزاء","callback_data":"series_hufra"}])
    return kb

def send(cid, text, kb=None):
    try:
        d={"chat_id":cid,"text":text}
        if kb: d["reply_markup"]={"inline_keyboard":kb}
        requests.post(f"{BASE}/sendMessage", json=d, timeout=20)
    except: pass

def send_audio(cid, audio, caption):
    try:
        requests.post(f"{BASE}/sendAudio", json={"chat_id":cid,"audio":audio,"caption":caption}, timeout=20)
    except: pass

def real_ai(q):
    try:
        prompt=f"انت بوت صالح، بوت يمني ذكي. جاوب بالعربي البسيط، جواب مفصل. سؤال: {q}"
        r=requests.get("https://text.pollinations.ai/"+urllib.parse.quote(prompt), timeout=30)
        txt=r.text
        if txt and len(txt)>20 and "<html" not in txt:
            return txt[:3500]
    except: pass
    return f"سؤالك: {q}"

def download_and_send_one_video(cid, search_text, caption_text):
    # فيديو واحد كامل - ما نقسمه ابدا! حتى لو 10 ساعات
    try:
        html = requests.get(f"https://www.youtube.com/results?search_query={urllib.parse.quote(search_text)}", headers={"User-Agent":"Mozilla/5.0"}, timeout=15).text
        ids = re.findall(r'"videoId":"([^"]+)"', html)
        ids = list(dict.fromkeys(ids))
        if not ids:
            send(cid, "ما لقيت فيديو"); return
        youtube_url = f"https://www.youtube.com/watch?v={ids[0]}"
        send(cid, "⏳ جاري تحميل فيديو واحد كامل... انتظر شوي، الفيديو طويل 🔥")
        # نحمل فيديو واحد كامل - بدون تقسيم
        subprocess.run(["yt-dlp", "-f", "mp4/best", "-o", "video.mp4", youtube_url], timeout=3600)
        # نرسله فيديو واحد - ما نقسمه!
        with open("video.mp4", "rb") as f:
            files = {"video": f}
            data = {"chat_id": cid, "caption": caption_text}
            requests.post(f"{BASE}/sendVideo", data=data, files=files, timeout=3600)
        try: os.remove("video.mp4")
        except: pass
    except Exception as e:
        print("video error", e)
        send(cid, "الفيديو طويل مرة، جرب حلقة ثانية او اكتب اسم اوضح")

def ask_anything(cid, cat, query):
    try:
        if cat=="rest":
            if query.strip().lower() in ["وناسني","وناسة","استراحة","زهقان","طفشان","ملل",""]:
                send(cid, "☕ استراحة! بونسك! 🔥")
                joke = real_ai("اعطيني نكتة يمنية مضحكة جدا")
                send(cid, f"😂 نكتة:\n\n{joke}")
                return
            ans = real_ai(f"استراحة : {query}")
            send(cid, f"☕ {query}\n\n{ans}")
            return

        if cat=="music":
            send(cid, f"🔍 جاري البحث عن اغاني: {query}...")
            r=requests.get(f"https://itunes.apple.com/search?term={urllib.parse.quote(query)}&media=music&entity=song&limit=8", timeout=15).json()
            songs=r.get("results",[])
            if not songs:
                send(cid, f"ما لقيت اغاني لـ {query}"); return
            songs_data[cid]=songs
            kb=[[{"text":f"🎵 {s.get('trackName','')} - {s.get('artistName','')}", "callback_data":f"pick_song_{i}"}] for i,s in enumerate(songs)]
            send(cid, f"🎤 لقيت اغاني {query}! اختر 👇", kb)
            return

        if cat=="movies":
            q = query.strip()
            desc = real_ai(f"فيلم {q} - اشرح قصته كاملة، الممثلين، سنة الانتاج")
            # فيديو واحد + الوصف تحت
            download_and_send_one_video(cid, f"فيلم {q} كامل", f"🎬 فيلم {q} - فيديو واحد كامل 🔥\n\n📝 الوصف:\n{desc[:1200]}\n\n⬇️ اضغط ▶️ واتفرج! اضغط ⬇️ عشان يتنزل في الاستوديو!")
            return

        if cat=="series":
            q = query.strip()
            # الحفرة - خاص
            if "حفرة" in q or "cukur" in q.lower() or "çukur" in q.lower():
                send(cid, "📺 مسلسل الحفرة 🔥🔥\n\nتبغاه مترجم ولا مدبلج؟", HUFRA_LANG)
                return
            desc = real_ai(f"مسلسل {q} - اشرح قصته، كم جزء، كم حلقة")
            # فيديو واحد + الوصف تحت
            download_and_send_one_video(cid, f"مسلسل {q} الحلقة الاولى كاملة", f"📺 مسلسل {q} - فيديو واحد 🔥\n\n📝 الوصف:\n{desc[:1200]}\n\n⬇️ اضغط ▶️ واتفرج!")
            return

        if cat=="anime":
            q_ar = query.strip()
            if "عالم ثاني" in q_ar or "ايسيكاي" in q_ar:
                send(cid, "🌍 انمي جاء من عالم ثاني!\n\n1. ريزرو\n2. موشوكو تنسي\n3. سورد ارت اونلاين\n4. اوفرلورد\n5. سلايم\n6. كونوسوبا\n\nاكتب الاسم!")
                return
            desc = real_ai(f"انمي {q_ar} - اشرح قصته")
            download_and_send_one_video(cid, f"ملخص انمي {q_ar} كامل", f"🎌 ملخص انمي {q_ar} - فيديو واحد 🔥\n\n📝 الوصف:\n{desc[:1200]}\n\n⬇️ اضغط ▶️ واتفرج!")
            return

        if cat=="shop":
            if "ببجي" in query or "شدات" in query or "شحن" in query:
                send(cid, f"💎 شحن ببجي!\n\nطلبت: {query}\n\n60 شدة - 2500 ريال\n325 شدة - 11000 ريال\n660 شدة - 21000 ريال\n\nاكتب: ابغى اشحن {query}")
            else:
                send(cid, f"🛒 متجري - متجر الفارس!\n\nطلبت: {query}\n\nللطلب اكتب: ابغى اشتري {query}")
            return

        ans=real_ai(f"{cat} : {query}")
        send(cid, f"🔥 {query}\n\n{ans}")
    except Exception as e:
        print("ask error", e)
        send(cid, "حصل خطأ، جرب مرة ثانية")

while True:
    try:
        r=requests.get(f"{BASE}/getUpdates?offset={offset+1}&timeout=20", timeout=25).json()
        if r.get("ok"):
            for u in r.get("result", []):
                offset=u["update_id"]
                try:
                    if "message" in u and "text" in u["message"]:
                        cid=u["message"]["chat"]["id"]
                        t=u["message"]["text"].strip()
                        if t=="/start":
                            user_state[cid]=""
                            send(cid, "اهلا فيك في بوت صالح! 🔥🔥\n\n8 ازرار بس! فيديو واحد كامل!\n\nاختر! 👇", MENU)
                        elif user_state.get(cid) in PROMPTS:
                            ask_anything(cid, user_state[cid], t)
                            send(cid, "اكتب شي ثاني، او /start لمجال ثاني!", MENU)
                        else:
                            send(cid, "اكتب /start واختر 👇", MENU)
                    if "callback_query" in u:
                        cq=u["callback_query"]
                        cid=cq["message"]["chat"]["id"]
                        data=cq["data"]
                        try: requests.post(f"{BASE}/answerCallbackQuery", json={"callback_query_id":cq["id"],"text":"✅"})
                        except: pass
                        if data.startswith("pick_song_"):
                            try:
                                idx=int(data.replace("pick_song_",""))
                                s=songs_data.get(cid,[])[idx]
                                if s.get("previewUrl"): send_audio(cid, s["previewUrl"], f"🎵 {s.get('trackName','')} - {s.get('artistName','')}")
                            except: pass
                        elif data=="series_hufra":
                            send(cid, "📺 مسلسل الحفرة 🔥\n\nتبغاه مترجم ولا مدبلج؟", HUFRA_LANG)
                        elif data=="hufra_sub":
                            send(cid, "📺 الحفرة - مترجم 🔥\n\nاختر الجزء 👇", HUFRA_PARTS_SUB)
                        elif data=="hufra_dub":
                            send(cid, "📺 الحفرة - مدبلج 🔥\n\nاختر الجزء 👇", HUFRA_PARTS_DUB)
                        elif data.startswith("hufra_sub_p"):
                            part=data.replace("hufra_sub_p","")
                            send(cid, f"📺 الحفرة - مترجم - الجزء {part} 🔥\n\nاختر الحلقة 👇", hufra_episodes(part, "مترجم"))
                        elif data.startswith("hufra_dub_p"):
                            part=data.replace("hufra_dub_p","")
                            send(cid, f"📺 الحفرة - مدبلج - الجزء {part} 🔥\n\nاختر الحلقة 👇", hufra_episodes(part, "مدبلج"))
                        elif data.startswith("hufra_ep_"):
                            # hufra_ep_مترجم_1_5
                            parts=data.replace("hufra_ep_","").rsplit("_",2)
                            lang=parts[0]; part=parts[1]; ep=parts[2]
                            desc = real_ai(f"مسلسل الحفرة الجزء {part} الحلقة {ep} {lang} - اشرح احداث الحلقة")
                            download_and_send_one_video(cid, f"مسلسل الحفرة الجزء {part} الحلقة {ep} {lang} كاملة", f"📺 الحفرة - {lang} - الجزء {part} - الحلقة {ep} - فيديو واحد 🔥\n\n📝 الوصف:\n{desc[:1200]}\n\n⬇️ اضغط ▶️ واتفرج!")
                        elif data.startswith("series_"):
                            mp={"series_korea":"مسلسلات كورية","series_turkey":"مسلسلات تركية","series_arab":"مسلسلات عربية","series_usa":"مسلسلات اجنبية"}
                            name=mp.get(data,"مسلسلات")
                            user_state[cid]="series"
                            send(cid, f"📺 {name} 🔥\n\nاكتب اسم المسلسل! مثلا:\nكورية: اكتب اي مسلسل كوري\nتركية: اكتب الحفرة، ارطغرل\nعربية: اكتب شباب البومب\nاجنبية: اكتب Game of Thrones")
                        elif data=="back":
                            user_state[cid]=""
                            send(cid, "اختر! 👇", MENU)
                        elif data in PROMPTS:
                            user_state[cid]=data
                            if data=="series":
                                send(cid, PROMPTS[data], SERIES_MENU)
                            else:
                                send(cid, PROMPTS[data], MENU)
                except Exception as e:
                    print("update error", e)
    except Exception as e:
        print("loop error", e)
        time.sleep(3)
