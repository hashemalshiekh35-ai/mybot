import requests, time, os, urllib.parse
TOKEN = os.environ.get("TOKEN")
BASE = f"https://api.telegram.org/bot{TOKEN}"
print("البوت شغال...")
offset = 0
user_state = {}
user_data = {}

MENU = [
    [{"text":"🤖 ذكاء اصطناعي","callback_data":"ai"}],
    [{"text":"🎵 اغاني - اي فنان","callback_data":"music"}, {"text":"🎬 افلام","callback_data":"movies"}],
    [{"text":"🎌 انمي - ملخص مقسم","callback_data":"anime"}, {"text":"📺 ملخصات انمي","callback_data":"anime_summary"}],
    [{"text":"📖 قرآن","callback_data":"quran"}, {"text":"🕌 اذكار","callback_data":"azkar"}],
    [{"text":"🌤️ طقس","callback_data":"weather"}, {"text":"📰 اخبار","callback_data":"news"}],
    [{"text":"✨ زخرفة","callback_data":"zakhrafa"}, {"text":"🔊 نص لصوت","callback_data":"voice"}],
    [{"text":"💰 عملات","callback_data":"currency"}, {"text":"📈 ذهب","callback_data":"gold"}],
    [{"text":"🧩 لغز","callback_data":"puzzle"}, {"text":"😂 نكتة","callback_data":"joke"}],
    [{"text":"📚 قصص","callback_data":"stories"}, {"text":"🔮 برجك","callback_data":"horoscope"}],
    [{"text":"🛒 متجري","callback_data":"shop"}, {"text":"💎 شحن ببجي","callback_data":"pubg"}],
    [{"text":"⬇️ تحميل","callback_data":"download"}, {"text":"🎮 العاب","callback_data":"games"}],
    [{"text":"⚽ رياضة","callback_data":"sports"}, {"text":"🏆 مباريات","callback_data":"matches"}],
    [{"text":"🍔 طبخ","callback_data":"cooking"}, {"text":"🥗 رجيم","callback_data":"diet"}],
    [{"text":"💪 تمارين","callback_data":"fitness"}, {"text":"🩺 صحة","callback_data":"health"}],
    [{"text":"📚 تعليم","callback_data":"education"}, {"text":"🧠 اختبار ذكاء","callback_data":"iq"}],
    [{"text":"💻 برمجة","callback_data":"coding"}, {"text":"📱 تطبيقات","callback_data":"apps"}],
    [{"text":"🔧 ترمكس","callback_data":"termux"}, {"text":"🐍 بايثون","callback_data":"python"}],
    [{"text":"🌍 دول","callback_data":"countries"}, {"text":"🏛️ تاريخ","callback_data":"history"}],
    [{"text":"🚗 سيارات","callback_data":"cars"}, {"text":"✈️ سفر","callback_data":"travel"}],
    [{"text":"💼 شغل","callback_data":"jobs"}, {"text":"💵 فلوس","callback_data":"money"}],
    [{"text":"❤️ حب","callback_data":"love"}, {"text":"👫 توافق","callback_data":"match"}],
    [{"text":"🎯 تحدي","callback_data":"challenge"}, {"text":"🎲 حظك","callback_data":"luck"}],
    [{"text":"🕌 دعاء","callback_data":"dua"}, {"text":"🕋 اوقات صلاة","callback_data":"prayer"}],
    [{"text":"📱 تلفونات","callback_data":"phone"}, {"text":"💻 لابتوبات","callback_data":"laptop"}],
    [{"text":"🎨 رسم","callback_data":"drawing"}, {"text":"📸 تصوير","callback_data":"photo"}],
    [{"text":"🎤 شعر","callback_data":"poetry"}, {"text":"📝 كتابة","callback_data":"writing"}],
    [{"text":"🧒 اطفال","callback_data":"kids"}, {"text":"👨‍👩‍👧 عائلة","callback_data":"family"}],
    [{"text":"🐱 حيوانات","callback_data":"animals"}, {"text":"🌿 نباتات","callback_data":"plants"}],
    [{"text":"🔮 تفسير احلام","callback_data":"dreams"}, {"text":"🧿 طاقة","callback_data":"energy"}],
    [{"text":"📈 تجارة","callback_data":"business"}, {"text":"🛍️ تسوق","callback_data":"shopping"}],
    [{"text":"🎓 انجليزي","callback_data":"english"}, {"text":"🧪 علوم","callback_data":"science"}],
    [{"text":"🏠 عقارات","callback_data":"realestate"}, {"text":"📦 شحن","callback_data":"shipping"}],
    [{"text":"🔙 القائمة الرئيسية","callback_data":"back"}],
]

PROMPTS = {
"ai":"🤖 ذكاء اصطناعي - دبل معلومات!\n\nاسألني على اي شي!",
"music":"🎵 اغاني!\n\nاكتب اسم اي فنان!",
"movies":"🎬 افلام!\n\nاكتب اسم اي فيلم! بالعربي او انجليزي!",
"anime":"🎌 انمي!\n\nاكتب اسم اي انمي! مثلا: ون بيس، ناروتو، دراغون بول",
"anime_summary":"📺 ملخصات انمي!\n\nاكتب اسم اي انمي واجيب لك ملخصه مقسم اجزاء!",
"quran":"📖 قرآن!\n\nاكتب اسم اي سورة!",
"azkar":"🕌 اذكار!\n\nاكتب اي ذكر تريد!",
"weather":"🌤️ طقس!\n\nاكتب اسم اي مدينة!",
"news":"📰 اخبار!\n\nاكتب اسم اي دولة!",
"zakhrafa":"✨ زخرفة!\n\nاكتب اي اسم!",
"voice":"🔊 نص لصوت!\n\nاكتب اي نص!",
"currency":"💰 عملات!\n\nاكتب اي عملة!",
"gold":"📈 ذهب!\n\nاكتب اي عيار!",
"puzzle":"🧩 الغاز!\n\nاكتب اي لغز!",
"joke":"😂 نكت!\n\nاكتب اي نوع نكت!",
"stories":"📚 قصص!\n\nاكتب اي قصة تريد!",
"horoscope":"🔮 ابراج!\n\nاكتب برجك!",
"shop":"🛒 متجري!\n\nاكتب اي منتج تريد!",
"pubg":"💎 شحن ببجي!\n\nكم شدة تريد؟",
"download":"⬇️ تحميل!\n\nارسل اي رابط!",
"games":"🎮 العاب!\n\nاكتب اسم اي لعبة!",
"sports":"⚽ رياضة!\n\nاكتب اسم اي فريق!",
"matches":"🏆 مباريات!\n\nاكتب اسم اي مباراة!",
"cooking":"🍔 طبخ!\n\nاكتب اسم اي اكلة!",
"diet":"🥗 رجيم!\n\nكم وزنك؟",
"fitness":"💪 تمارين!\n\nاكتب اي عضلة!",
"health":"🩺 صحة!\n\nاكتب اي مرض او عرض!",
"education":"📚 تعليم!\n\nاكتب اي مادة!",
"iq":"🧠 اختبار ذكاء!\n\nاكتب اي سؤال!",
"coding":"💻 برمجة!\n\nاكتب اي لغة!",
"apps":"📱 تطبيقات!\n\nاكتب اسم اي تطبيق!",
"termux":"🔧 ترمكس!\n\nاكتب اي امر في ترمكس!",
"python":"🐍 بايثون!\n\nاكتب اي كود تريد!",
"countries":"🌍 دول!\n\nاكتب اسم اي دولة!",
"history":"🏛️ تاريخ!\n\nاكتب اي حدث!",
"cars":"🚗 سيارات!\n\nاكتب اسم اي سيارة!",
"travel":"✈️ سفر!\n\nاكتب اسم اي دولة!",
"jobs":"💼 شغل!\n\nاكتب اي وظيفة!",
"money":"💵 فلوس!\n\nكيف تريد تجيب فلوس؟",
"love":"❤️ حب!\n\nاكتب اي شي عن الحب!",
"match":"👫 توافق!\n\nاكتب اسمك واسم حبيبك!",
"challenge":"🎯 تحدي!\n\nاكتب اي تحدي!",
"luck":"🎲 حظك!\n\nاكتب رقم من 1 الى 6!",
"dua":"🕌 دعاء!\n\nاكتب اي دعاء!",
"prayer":"🕋 صلاة!\n\nاكتب اسم مدينتك!",
"phone":"📱 تلفونات!\n\nاكتب اسم اي تلفون!",
"laptop":"💻 لابتوبات!\n\nاكتب اسم اي لابتوب!",
"drawing":"🎨 رسم!\n\nاكتب اي رسمة!",
"photo":"📸 تصوير!\n\nاكتب اي نصيحة تصوير!",
"poetry":"🎤 شعر!\n\nاكتب اي شعر!",
"writing":"📝 كتابة!\n\nاكتب اي موضوع!",
"kids":"🧒 اطفال!\n\nاكتب اي قصة اطفال!",
"family":"👨‍👩‍👧 عائلة!\n\nاكتب اي نصيحة عائلية!",
"animals":"🐱 حيوانات!\n\nاكتب اسم اي حيوان!",
"plants":"🌿 نباتات!\n\nاكتب اسم اي نبتة!",
"dreams":"🔮 احلام!\n\nاكتب حلمك!",
"energy":"🧿 طاقة!\n\nاكتب اي شي عن الطاقة!",
"business":"📈 تجارة!\n\nاكتب اي مشروع!",
"shopping":"🛍️ تسوق!\n\nاكتب اي شي تريد تشتريه!",
"english":"🎓 انجليزي!\n\nاكتب اي كلمة او قاعدة!",
"science":"🧪 علوم!\n\nاكتب اي سؤال علمي!",
"realestate":"🏠 عقارات!\n\nاكتب اي مدينة او نوع عقار!",
"shipping":"📦 شحن!\n\nمن وين لوين تريد تشحن؟",
}

def send(cid, text, kb=None):
    d={"chat_id":cid,"text":text}
    if kb: d["reply_markup"]={"inline_keyboard":kb}
    requests.post(f"{BASE}/sendMessage", json=d, timeout=20)

def send_audio(cid, audio, caption):
    requests.post(f"{BASE}/sendAudio", json={"chat_id":cid,"audio":audio,"caption":caption}, timeout=20)

def real_ai(q):
    if "ترمكس" in q or "termux" in q.lower():
        return "📱 ترمكس Termux - شرح كامل 🔥\n\n1️⃣ ايش هو؟\nتطبيق يخلي تلفونك لينكس كامل!\n\n2️⃣ اوامر مهمة:\npkg update && pkg upgrade\npkg install python\npkg install git\npkg install nodejs\nls - عرض الملفات\ncd - دخول مجلد\nmkdir - مجلد جديد\nclear - مسح\n\n3️⃣ تسوي بوت:\npkg update\npkg install python\npip install requests\npython bot.py"
    try:
        prompt=f"انت بوت صالح، بوت يمني ذكي. جاوب بالعربي البسيط، جواب طويل مفصل جدا دبل معلومات. قسمه: 1) ايش هو؟ 2) كيف يشتغل؟ 3) خطوات 4) ادوات 5) امثلة 6) نصائح. استخدم ايموجي. لا تختصر. سؤال: {q}"
        r=requests.get("https://text.pollinations.ai/"+urllib.parse.quote(prompt), timeout=30)
        txt=r.text
        if txt and len(txt)>20 and "<html" not in txt:
            return txt[:3900]
    except: pass
    try:
        r=requests.get("https://ar.wikipedia.org/api/rest_v1/page/summary/"+urllib.parse.quote(q), timeout=15).json()
        if r.get("extract"): return "📚 "+q+":\n\n"+r["extract"]
    except: pass
    return f"🤖 سؤالك: {q}\n\nاكتب سؤالك بشكل اوضح!"

def ask_anything(cid, cat, query):
    # ===== اغاني =====
    if cat=="music":
        send(cid, f"🔍 جاري البحث عن اغاني: {query}...")
        try:
            r=requests.get(f"https://itunes.apple.com/search?term={urllib.parse.quote(query)}&media=music&entity=song&limit=8", timeout=15).json()
            songs=r.get("results",[])
            if not songs:
                send(cid, f"ما لقيت اغاني لـ {query}"); return
            user_data[cid]=songs
            kb=[[{"text":f"🎵 {s['trackName']} - {s['artistName']}", "callback_data":f"pick_song_{i}"}] for i,s in enumerate(songs)]
            send(cid, f"🎤 لقيت اغاني {query}! اختر 👇", kb)
        except:
            send(cid, "حصل خطأ، جرب مرة ثانية")
        return

    # ===== افلام - كل الافلام المشهورة =====
    if cat=="movies":
        MOVIES_MAP = {
            "الجوكر": "Joker", "جوكر": "Joker",
            "باتمان": "Batman", "الرجل الوطواط": "Batman",
            "الرجل العنكبوت": "Spiderman", "سبايدرمان": "Spiderman",
            "افاتار": "Avatar", "أفاتار": "Avatar",
            "تايتانيك": "Titanic",
            "الأسد الملك": "Lion King", "الاسد الملك": "Lion King",
            "هاري بوتر": "Harry Potter",
            "سيد الخواتم": "Lord of the Rings",
            "قراصنة الكاريبي": "Pirates of the Caribbean",
            "ايرون مان": "Iron Man", "الرجل الحديدي": "Iron Man",
            "افنجرز": "Avengers", "المنتقمون": "Avengers",
            "ثور": "Thor",
            "كابتن امريكا": "Captain America",
            "سوبرمان": "Superman",
            "المرأة الخارقة": "Wonder Woman",
            "فاست": "Fast and Furious", "سريع وغاضب": "Fast and Furious",
            "جون ويك": "John Wick",
            "مهمة مستحيلة": "Mission Impossible",
            "جيمس بوند": "James Bond",
            "توم وجيري": "Tom and Jerry",
            "فروزن": "Frozen", "ملكة الثلج": "Frozen",
            "موانا": "Moana",
            "علاء الدين": "Aladdin",
            "سندريلا": "Cinderella",
            "شرك": "Shrek",
            "توي ستوري": "Toy Story", "حكاية لعبة": "Toy Story",
            "نيمو": "Finding Nemo",
            "الخارقون": "Incredibles",
            "كوكو": "Coco",
            "داخل وخارج": "Inside Out",
            "مينيونز": "Minions",
            "كونغ فو باندا": "Kung Fu Panda",
            "مدغشقر": "Madagascar",
            "العصر الجليدي": "Ice Age",
            "رابونزل": "Tangled",
            "الجمال والوحش": "Beauty and the Beast",
            "انترستيلر": "Interstellar",
            "انسبشن": "Inception",
            "دون": "Dune",
            "اوبنهايمر": "Oppenheimer",
            "باربي": "Barbie",
            "ون بيس": "One Piece",
            "ناروتو": "Naruto",
            "دراغون بول": "Dragon Ball",
            "المحقق كونان": "Detective Conan",
            "الفيل الازرق": "Blue Elephant",
            "اللمبي": "El Limby",
            "عسل اسود": "Assal Eswed",
            "الكيف": "El Keif",
            "صعيدي في الجامعة الامريكية": "Saidi in American University",
            "الناظر": "El Nazer",
            "فول الصين العظيم": "Fool El Seen",
            "بوحة": "Boha",
            "زكي شان": "Zaki Chan",
        }
        q = query.replace("فلم ","").replace("فيلم ","").replace("فلم","").replace("فيلم","").strip()
        if q in MOVIES_MAP: q = MOVIES_MAP[q]
        send(cid, f"🔍 جاري البحث عن فيلم: {q}...")
        movies = []
        try:
            r=requests.get(f"https://itunes.apple.com/search?term={urllib.parse.quote(q)}&media=movie&limit=5&country=US", timeout=15).json()
            movies=r.get("results",[])
        except: pass
        if movies:
            user_data[cid]=movies
            kb=[[{"text":f"🎬 {m['trackName']}", "callback_data":f"pick_movie_{i}"}] for i,m in enumerate(movies)]
            send(cid, f"🎬 لقيت افلام {q}! 👇", kb)
            return
        ans = real_ai(f"فيلم {q} - اشرح قصته كاملة، ابطاله، متى نزل، وتقييمه، واين اشاهده")
        send(cid, f"🎬 فيلم {q}\n\n{ans}")
        return

    # ===== انمي - ملخص واحد مقسم اجزاء ويتبع - بدون روابط =====
    if cat in ["anime", "anime_summary"]:
        ANIME_MAP = {
            "ون بيس": "One Piece", "ونبيس": "One Piece",
            "ناروتو": "Naruto",
            "دراغون بول": "Dragon Ball",
            "هجوم العمالقة": "Attack on Titan", "اتاك": "Attack on Titan",
            "ديث نوت": "Death Note",
            "بليتش": "Bleach",
            "كيميتسو": "Demon Slayer", "قاتل الشياطين": "Demon Slayer",
            "جوجوتسو": "Jujutsu Kaisen",
            "هنتر": "Hunter x Hunter", "القناص": "Hunter x Hunter",
            "كونان": "Detective Conan",
            "سولو ليفلينج": "Solo Leveling",
            "طوكيو غول": "Tokyo Ghoul",
            "ون بنش مان": "One Punch Man",
            "بلاك كلوفر": "Black Clover",
            "فيري تيل": "Fairy Tail",
            "سورد ارت": "Sword Art Online",
            "بوكيمون": "Pokemon",
            "كابتن ماجد": "Captain Tsubasa",
            "غراندايزر": "Grendizer",
        }
        q_ar = query.strip()
        q = ANIME_MAP.get(q_ar, q_ar)
        send(cid, f"🎌 جاري تجهيز ملخص انمي: {q_ar}...\n\nانتظر، بقسمه لك اجزاء! 🔥")
        ans = real_ai(f"انمي {q_ar} - اكتب ملخص كامل جدا للانمي من البداية للنهاية، قسمه الى 5 اجزاء: الجزء 1 البداية، الجزء 2 الاحداث، الجزء 3 القتالات، الجزء 4 الاسرار، الجزء 5 النهاية. اشرح كل جزء بالتفصيل، ابطاله، ونهايته. لا تختصر ابدا")
        parts = []
        for i in range(0, len(ans), 2000):
            parts.append(ans[i:i+2000])
        user_data[cid] = {"anime_parts": parts, "anime_name": q_ar, "anime_idx": 0}
        kb = [[{"text": "التالي ➡️ الجزء 2", "callback_data": "anime_next"}]]
        send(cid, f"🎌 ملخص انمي {q_ar}\n\n📖 الجزء 1 / {len(parts)}\n\n{parts[0]}", kb)
        return

    # ===== كل الازرار الباقية - دبل معلومات =====
    send(cid, f"🤖 جاري تجهيز دبل معلومات عن: {query}...\n\nانتظر! 🔥")
    ans=real_ai(f"{cat} : {query} - اشرح شرح كامل دبل معلومات، اوامر وادوات وخطوات وامثلة ونصائح")
    if len(ans)>3900:
        send(cid, f"🔥 {query}\n\n"+ans[:3900])
        send(cid, "⬇️ تكملة:\n\n"+ans[3900:])
    else:
        send(cid, f"🔥 {query}\n\n"+ans)
    send(cid, "تبغى دبل اكثر؟ اكتب: اوامر "+query, MENU)

while True:
    try:
        r=requests.get(f"{BASE}/getUpdates?offset={offset+1}&timeout=20", timeout=25).json()
        if r.get("ok"):
            for u in r.get("result", []):
                offset=u["update_id"]
                if "message" in u and "text" in u["message"]:
                    cid=u["message"]["chat"]["id"]
                    t=u["message"]["text"].strip()
                    if t=="/start":
                        user_state[cid]=""
                        send(cid, "اهلا فيك في بوت صالح! 🔥🔥🔥\n\n70 زر! دبل دبل دبل!\nاسألني على اي شي، اجاوبك دبل معلومات!\n\nاختر! 👇", MENU)
                    elif t.startswith("اغاني "):
                        ask_anything(cid, "music", t.replace("اغاني ",""))
                    elif user_state.get(cid) in PROMPTS:
                        ask_anything(cid, user_state[cid], t)
                        send(cid, "اكتب شي ثاني في نفس المجال، او /start لمجال ثاني!", MENU)
                    else:
                        send(cid, "اكتب /start واختر من الازرار 👇", MENU)
                if "callback_query" in u:
                    cq=u["callback_query"]
                    cid=cq["message"]["chat"]["id"]
                    data=cq["data"]
                    requests.post(f"{BASE}/answerCallbackQuery", json={"callback_query_id":cq["id"],"text":"✅"})
                    if data.startswith("pick_song_"):
                        idx=int(data.replace("pick_song_",""))
                        songs=user_data.get(cid,[])
                        if isinstance(songs, list) and idx < len(songs) and isinstance(songs[idx], dict):
                            s=songs[idx]
                            send_audio(cid, s["previewUrl"], f"🎵 {s['trackName']} - {s['artistName']}")
                    elif data.startswith("pick_movie_"):
                        idx=int(data.replace("pick_movie_",""))
                        movies=user_data.get(cid,[])
                        if isinstance(movies, list) and idx < len(movies) and isinstance(movies[idx], dict):
                            m=movies[idx]
                            send(cid, f"🎬 {m['trackName']}\n\nشاهده هنا: {m.get('trackViewUrl','')}")
                    elif data=="anime_next":
                        d = user_data.get(cid, {})
                        parts = d.get("anime_parts", [])
                        idx = d.get("anime_idx", 0) + 1
                        name = d.get("anime_name", "الانمي")
                        if idx < len(parts):
                            d["anime_idx"] = idx
                            user_data[cid] = d
                            if idx + 1 < len(parts):
                                kb2 = [[{"text": f"التالي ➡️ الجزء {idx+2}", "callback_data": "anime_next"}]]
                                send(cid, f"🎌 ملخص انمي {name}\n\n📖 الجزء {idx+1} / {len(parts)}\n\n{parts[idx]}", kb2)
                            else:
                                send(cid, f"🎌 ملخص انمي {name}\n\n📖 الجزء {idx+1} / {len(parts)} - الاخير ✅\n\n{parts[idx]}")
                                send(cid, f"✅ خلص ملخص {name} كامل!\n\nتبغى انمي ثاني؟ اكتب /start", MENU)
                        else:
                            send(cid, "✅ خلص الملخص!", MENU)
                    elif data=="back":
                        user_state[cid]=""
                        send(cid, "اختر! 👇", MENU)
                    elif data in PROMPTS:
                        user_state[cid]=data
                        send(cid, PROMPTS[data], MENU)
    except Exception as e:
        print(e)
        time.sleep(3)
