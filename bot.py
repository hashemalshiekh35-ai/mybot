import requests, time, os, urllib.parse, re, subprocess
TOKEN = os.environ.get("TOKEN")

# سيرفر محلي - 2 قيقا!
LOCAL_API = os.environ.get("LOCAL_API", "http://localhost:8081")
BASE = f"{LOCAL_API}/bot{TOKEN}"

print("البوت شغال - 2 قيقا...")
offset = 0
user_state = {}
songs_data = {}

MENU = [
    [{"text":"🤖 ذكاء اصطناعي","callback_data":"ai"}],
    [{"text":"☕ استراحة","callback_data":"rest"}],
    [{"text":"🎵 اغاني","callback_data":"music"}, {"text":"🎬 افلام - تنزيل 2 قيقا","callback_data":"movies"}],
    [{"text":"📺 مسلسلات - بالسنين","callback_data":"series"}],
    [{"text":"🎌 انمي - فيديو واحد","callback_data":"anime"}],
    [{"text":"📖 قرآن + اذكار","callback_data":"quran"}],
    [{"text":"🛒 متجري + شحن ببجي","callback_data":"shop"}],
    [{"text":"🔙 القائمة الرئيسية","callback_data":"back"}],
]

PROMPTS = {
"ai":"🤖 ذكاء اصطناعي!\n\nاسألني على اي شي!",
"rest":"☕ استراحة!\n\nاكتب: وناسني",
"music":"🎵 اغاني!\n\nاكتب اسم اي فنان!",
"movies":"🎬 افلام - تنزيل 2 قيقا!\n\nاكتب اسم الفيلم! مثلا: شباب البومب\n\nبيجيك فيديو 2 قيقا، اضغط ⬇️ عشان يتنزل في تلفونك، وتتفرجه في البيت بدون نت!",
"series":"📺 مسلسلات - بالسنين!\n\nاختر نوع المسلسل 👇",
"anime":"🎌 انمي!\n\nاكتب اسم اي انمي!",
"quran":"📖 قرآن + اذكار!\n\nاكتب اسم اي سورة!",
"shop":"🛒 متجري + شحن ببجي!\n\nاكتب اي منتج، او اكتب: شحن ببجي",
}

SERIES_DB = {
 "arab": {
   "2018": ["شباب البومب 2018","طاش ما طاش","العاصوف","باب الحارة"],
   "2019": ["شباب البومب 2019","الميراث","الزند","عروس بيروت"],
   "2020": ["شباب البومب 2020","ممنوع التجول","اللعبة","بـ 100 وش"],
   "2021": ["شباب البومب 2021","رشاش","ممنوع التجول 2","الناجية"],
   "2022": ["شباب البومب 2022","منورة بأهلها","العيلة","الزند"],
   "2023": ["شباب البومب 2023","طاش العودة","سكة سفر","منورة"],
   "2024": ["شباب البومب 2024","سكة سفر 2","العتاولة","الحشاشين"],
   "2025": ["شباب البومب 2025","العتاولة 2","سكة سفر 3","شارع الاعشى"],
   "2026": ["شباب البومب 2026","مسلسلات رمضان 2026"],
 },
 "turkey": {
   "2018": ["الحفرة","قيامة ارطغرل","عروس اسطنبول"],
   "2019": ["الحفرة 2","المؤسس عثمان","ابنة السفير"],
   "2020": ["الحفرة 3","المؤسس عثمان 2","منزلي","زهرة الثالوث"],
   "2021": ["الحفرة 4","المؤسس عثمان 3","المنظمة","القضاء"],
   "2022": ["المؤسس عثمان 4","القضاء 2","الطائر الرفراف","عائلة"],
   "2023": ["المؤسس عثمان 5","الطائر الرفراف 2","المنظمة 3","شراب التوت"],
   "2024": ["المؤسس عثمان 6","الطائر الرفراف 3","شراب التوت 2","المدينة البعيدة"],
   "2025": ["المؤسس عثمان 7","المدينة البعيدة 2","حكاية ليلة"],
   "2026": ["المؤسس عثمان 8","مسلسلات تركية 2026"],
 },
 "india": {
   "2018": ["مسلسل هندي 2018","حبيبتي من تكون"],
   "2019": ["مسلسل هندي 2019"],
   "2020": ["مسلسل هندي 2020","قفص ذهبي"],
   "2021": ["مسلسل هندي 2021"],
   "2022": ["مسلسل هندي 2022"],
   "2023": ["مسلسل هندي 2023"],
   "2024": ["مسلسل هندي 2024"],
   "2025": ["مسلسل هندي 2025"],
   "2026": ["مسلسل هندي 2026"],
 },
 "korea": {
   "2018": ["مسلسل كوري 2018"],
   "2019": ["مسلسل كوري 2019"],
   "2020": ["لعبة الحبار","مسلسل كوري 2020"],
   "2021": ["لعبة الحبار","مسلسل كوري 2021"],
   "2022": ["مسلسل كوري 2022"],
   "2023": ["مسلسل كوري 2023"],
   "2024": ["لعبة الحبار 2","مسلسل كوري 2024"],
   "2025": ["لعبة الحبار 3","مسلسل كوري 2025"],
   "2026": ["مسلسل كوري 2026"],
 },
 "usa": {
   "2018": ["Game of Thrones","مسلسل اجنبي 2018"],
   "2019": ["Game of Thrones","مسلسل اجنبي 2019"],
   "2020": ["مسلسل اجنبي 2020"],
   "2021": ["مسلسل اجنبي 2021"],
   "2022": ["House of Dragon","مسلسل اجنبي 2022"],
   "2023": ["مسلسل اجنبي 2023"],
   "2024": ["مسلسل اجنبي 2024"],
   "2025": ["مسلسل اجنبي 2025"],
   "2026": ["مسلسل اجنبي 2026"],
 },
}

SERIES_MENU = [
    [{"text":"🇸🇦 مسلسل عربي","callback_data":"series_type_arab"}],
    [{"text":"🇹🇷 مسلسل تركي","callback_data":"series_type_turkey"}],
    [{"text":"🇮🇳 مسلسل هندي","callback_data":"series_type_india"}],
    [{"text":"🇰🇷 مسلسل كوري","callback_data":"series_type_korea"}],
    [{"text":"🇺🇸 مسلسل اجنبي","callback_data":"series_type_usa"}],
    [{"text":"🔙 القائمة الرئيسية","callback_data":"back"}],
]

def years_kb(typ):
    kb=[]
    for y in ["2018","2019","2020","2021","2022","2023","2024","2025","2026"]:
        kb.append([{"text":f"📅 {y}","callback_data":f"series_year_{typ}_{y}"}])
    kb.append([{"text":"🔙 رجوع","callback_data":"series"}])
    return kb

def series_list_kb(typ, year):
    lst = SERIES_DB.get(typ, {}).get(year, [])
    kb=[]
    for s in lst:
        kb.append([{"text":f"📺 {s}","callback_data":f"series_pick_{typ}_{year}_{s}"}])
    kb.append([{"text":"🔙 رجوع للسنين","callback_data":f"series_type_{typ}"}])
    return kb

def parts_kb(series_name):
    if "الحفرة" in series_name:
        return [
            [{"text":"📺 الجزء 1","callback_data":f"part_{series_name}_1"}],
            [{"text":"📺 الجزء 2","callback_data":f"part_{series_name}_2"}],
            [{"text":"📺 الجزء 3","callback_data":f"part_{series_name}_3"}],
            [{"text":"📺 الجزء 4","callback_data":f"part_{series_name}_4"}],
            [{"text":"🔙 رجوع","callback_data":"series"}],
        ]
    else:
        return [
            [{"text":"📺 الجزء 1","callback_data":f"part_{series_name}_1"}],
            [{"text":"📺 الجزء 2","callback_data":f"part_{series_name}_2"}],
            [{"text":"📺 الجزء 3","callback_data":f"part_{series_name}_3"}],
            [{"text":"🔙 رجوع","callback_data":"series"}],
        ]

def episodes_kb(series_name, part):
    kb=[]
    for i in range(1, 11):
        kb.append([{"text":f"▶️ الحلقة {i} - تنزيل 2 قيقا","callback_data":f"ep_{series_name}_{part}_{i}"}])
    kb.append([{"text":"🔙 رجوع للاجزاء","callback_data":f"series_pick_back_{series_name}"}])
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

def download_and_send_for_offline(cid, search_text, caption_text):
    # 2 قيقا - مو 45MB!
    try:
        html = requests.get(f"https://www.youtube.com/results?search_query={urllib.parse.quote(search_text)}", headers={"User-Agent":"Mozilla/5.0"}, timeout=15).text
        ids = re.findall(r'"videoId":"([^"]+)"', html)
        ids = list(dict.fromkeys(ids))
        if not ids:
            send(cid, "ما لقيت فيديو"); return
        youtube_url = f"https://www.youtube.com/watch?v={ids[0]}"
        send(cid, "⏳ جاري تجهيز فيديو 2 قيقا... انتظر 🔥")
        subprocess.run(["yt-dlp", "-f", "mp4[height<=720]/best", "-o", "video.mp4", youtube_url], timeout=3600)
        if os.path.exists("video.mp4") and os.path.getsize("video.mp4") < 1900*1024*1024:
            with open("video.mp4", "rb") as f:
                files = {"video": f}
                data = {"chat_id": cid, "caption": caption_text + "\n\n⬇️ 2 قيقا! اضغط ⬇️ عشان يتنزل في تلفونك، وروح البيت واتفرجه بدون نت!"}
                requests.post(f"{BASE}/sendVideo", data=data, files=files, timeout=3600)
        else:
            send(cid, f"{caption_text}\n\n🎬 الفيلم اكبر من 2 قيقا!\n\nافتح الرابط:\n{youtube_url}")
        try: os.remove("video.mp4")
        except: pass
    except Exception as e:
        print("video error", e)
        send(cid, "جرب حلقة ثانية")

def ask_anything(cid, cat, query):
    try:
        if cat=="rest":
            if query.strip().lower() in ["وناسني","وناسة","استراحة","زهقان","طفشان","ملل",""]:
                joke = real_ai("اعطيني نكتة يمنية مضحكة جدا")
                send(cid, f"😂 نكتة:\n\n{joke}"); return
            ans = real_ai(f"استراحة : {query}")
            send(cid, f"☕ {query}\n\n{ans}"); return
        if cat=="music":
            send(cid, f"🔍 جاري البحث عن اغاني: {query}...")
            r=requests.get(f"https://itunes.apple.com/search?term={urllib.parse.quote(query)}&media=music&entity=song&limit=8", timeout=15).json()
            songs=r.get("results",[])
            if not songs:
                send(cid, f"ما لقيت اغاني لـ {query}"); return
            songs_data[cid]=songs
            kb=[[{"text":f"🎵 {s.get('trackName','')} - {s.get('artistName','')}", "callback_data":f"pick_song_{i}"}] for i,s in enumerate(songs)]
            send(cid, f"🎤 لقيت اغاني {query}! اختر 👇", kb); return
        if cat=="movies":
            q = query.strip()
            desc = real_ai(f"فيلم {q} - اشرح قصته كاملة، الممثلين، سنة الانتاج")
            download_and_send_for_offline(cid, f"فيلم {q} كامل", f"🎬 فيلم {q} - 2 قيقا 🔥\n\n📝 الوصف:\n{desc[:1200]}")
            return
        if cat=="series":
            q = query.strip()
            desc = real_ai(f"مسلسل {q} - اشرح قصته")
            download_and_send_for_offline(cid, f"مسلسل {q} الحلقة الاولى", f"📺 مسلسل {q} 🔥\n\n📝 الوصف:\n{desc[:1200]}")
            return
        if cat=="anime":
            q_ar = query.strip()
            if "عالم ثاني" in q_ar:
                send(cid, "🌍 انمي جاء من عالم ثاني!\n\n1. ريزرو\n2. موشوكو تنسي\n3. سورد ارت اونلاين\n4. اوفرلورد\n5. سلايم\n\nاكتب الاسم!"); return
            desc = real_ai(f"انمي {q_ar} - اشرح قصته")
            download_and_send_for_offline(cid, f"ملخص انمي {q_ar} كامل", f"🎌 انمي {q_ar} 🔥\n\n📝 الوصف:\n{desc[:1200]}")
            return
        if cat=="shop":
            if "ببجي" in query or "شحن" in query:
                send(cid, f"💎 شحن ببجي!\n\nطلبت: {query}\n\n60 شدة - 2500 ريال\n325 شدة - 11000 ريال\n660 شدة - 21000 ريال")
            else:
                send(cid, f"🛒 متجري - متجر الفارس!\n\nطلبت: {query}")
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
                            send(cid, "اهلا فيك في بوت صالح! 🔥🔥\n\nمسلسلات بالسنين + فيديو 2 قيقا!\n\nاختر! 👇", MENU)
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
                        elif data=="series":
                            user_state[cid]="series"
                            send(cid, "📺 مسلسلات - اختر النوع 👇", SERIES_MENU)
                        elif data.startswith("series_type_"):
                            typ=data.replace("series_type_","")
                            names={"arab":"عربي","turkey":"تركي","india":"هندي","korea":"كوري","usa":"اجنبي"}
                            user_state[cid]="series"
                            send(cid, f"📺 مسلسل {names.get(typ,'')} 🔥\n\nاختر السنة 👇", years_kb(typ))
                        elif data.startswith("series_year_"):
                            parts=data.replace("series_year_","").split("_",1)
                            typ=parts[0]; year=parts[1]
                            send(cid, f"📺 مسلسلات {year} 🔥\n\nاختر المسلسل 👇", series_list_kb(typ, year))
                        elif data.startswith("series_pick_"):
                            rest=data.replace("series_pick_","")
                            sp=rest.split("_",2)
                            typ=sp[0]; year=sp[1]; sname=sp[2]
                            send(cid, f"📺 {sname} - {year} 🔥\n\nاختر الجزء 👇", parts_kb(sname))
                        elif data.startswith("series_pick_back_"):
                            sname=data.replace("series_pick_back_","")
                            send(cid, f"📺 {sname} 🔥\n\nاختر الجزء 👇", parts_kb(sname))
                        elif data.startswith("part_"):
                            rest=data.replace("part_","").rsplit("_",1)
                            sname=rest[0]; part=rest[1]
                            send(cid, f"📺 {sname} - الجزء {part} 🔥\n\nاختر الحلقة 👇", episodes_kb(sname, part))
                        elif data.startswith("ep_"):
                            rest=data.replace("ep_","").rsplit("_",2)
                            sname=rest[0]; part=rest[1]; ep=rest[2]
                            desc = real_ai(f"مسلسل {sname} الجزء {part} الحلقة {ep} - اشرح احداث الحلقة")
                            download_and_send_for_offline(cid, f"مسلسل {sname} الجزء {part} الحلقة {ep} كاملة", f"📺 {sname} - الجزء {part} - الحلقة {ep} - 2 قيقا 🔥\n\n📝 الوصف:\n{desc[:1200]}")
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
