import requests, time, os, urllib.parse, re
TOKEN = os.environ.get("TOKEN")
if not TOKEN:
    print("❌ مافيش TOKEN! روح Variables وحط TOKEN")
    time.sleep(10)
BASE = f"https://api.telegram.org/bot{TOKEN}"
print("البوت شغال...")
offset = 0
user_state = {}
songs_data = {}
movies_data = {}
anime_data = {}

MENU = [
    [{"text":"🤖 ذكاء اصطناعي","callback_data":"ai"}],
    [{"text":"☕ استراحة - راحه ووناسه 🔥","callback_data":"rest"}],
    [{"text":"🎵 اغاني - اي فنان","callback_data":"music"}, {"text":"🎬 افلام","callback_data":"movies"}],
    [{"text":"🎌 انمي - ملخصات فيديو دبل الدبل","callback_data":"anime"}, {"text":"📺 ملخصات انمي فيديو","callback_data":"anime_summary"}],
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
"rest":"☕ استراحة - اهلا فيك! 🔥🔥\n\nاكتب: وناسني - واجيب لك كل شي دفعة وحدة!\nاو اكتب: اغنية / نكتة / فيلم / انمي",
"music":"🎵 اغاني!\n\nاكتب اسم اي فنان!",
"movies":"🎬 افلام!\n\nاكتب اسم اي فيلم! بالعربي او انجليزي!",
"anime":"🎌 انمي - ملخصات فيديو دبل الدبل! 🔥\n\nاكتب اسم اي انمي! مثلا: ون بيس، ناروتو",
"anime_summary":"📺 ملخصات انمي فيديو دبل الدبل! 🔥\n\nاكتب اسم اي انمي!",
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
    try:
        d={"chat_id":cid,"text":text}
        if kb: d["reply_markup"]={"inline_keyboard":kb}
        requests.post(f"{BASE}/sendMessage", json=d, timeout=20)
    except Exception as e:
        print("send error", e)

def send_audio(cid, audio, caption):
    try:
        requests.post(f"{BASE}/sendAudio", json={"chat_id":cid,"audio":audio,"caption":caption}, timeout=20)
    except Exception as e:
        print("audio error", e)

def real_ai(q):
    if "ترمكس" in q or "termux" in q.lower():
        return "📱 ترمكس Termux 🔥\n\npkg update && pkg upgrade\npkg install python\npkg install git\npkg install nodejs\nls - عرض الملفات\ncd - دخول مجلد"
    try:
        prompt=f"انت بوت صالح، بوت يمني ذكي. جاوب بالعربي البسيط، جواب طويل مفصل جدا. سؤال: {q}"
        r=requests.get("https://text.pollinations.ai/"+urllib.parse.quote(prompt), timeout=30)
        txt=r.text
        if txt and len(txt)>20 and "<html" not in txt:
            return txt[:3900]
    except Exception as e:
        print("ai error", e)
    return f"🤖 سؤالك: {q}\n\nاكتب سؤالك بشكل اوضح!"

def ask_anything(cid, cat, query):
    try:
        if cat=="rest":
            q = query.strip().lower()
            if q in ["وناسني", "وناسة", "استراحة", "زهقان", "طفشان", "ملل", ""]:
                send(cid, "☕ استراحة! بونسك دبل الدبل! 🔥")
                joke = real_ai("اعطيني نكتة يمنية مضحكة جدا")
                send(cid, f"😂 نكتة الاستراحة:\n\n{joke}")
                time.sleep(1)
                story = real_ai("اعطيني قصة قصيرة حلوة وممتعة للاستراحة")
                send(cid, f"📚 قصة الاستراحة:\n\n{story[:2000]}")
                kb_rest = [
                    [{"text":"🎵 اغنية تروقك","callback_data":"music"}, {"text":"🎬 فيلم حلو","callback_data":"movies"}],
                    [{"text":"🎌 انمي ملخص فيديو","callback_data":"anime"}, {"text":"😂 نكتة ثانية","callback_data":"joke"}],
                    [{"text":"🔙 القائمة الرئيسية","callback_data":"back"}],
                ]
                send(cid, "☕ استراحة - اختر وش تبغى بعد؟ 👇", kb_rest)
                return
            if "اغنية" in q:
                ask_anything(cid, "music", query.replace("اغنية","").strip() or "عمرو دياب")
                return
            if "فيلم" in q or "فلم" in q:
                ask_anything(cid, "movies", query.replace("فيلم","").replace("فلم","").strip() or "باتمان")
                return
            if "انمي" in q:
                ask_anything(cid, "anime", query.replace("انمي","").strip() or "ون بيس")
                return
            ans = real_ai(f"استراحة : {query}")
            send(cid, f"☕ استراحة - {query}\n\n{ans}")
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
            MOVIES_MAP = {"الجوكر":"Joker","جوكر":"Joker","باتمان":"Batman","تايتانيك":"Titanic","الأسد الملك":"Lion King","الاسد الملك":"Lion King","هاري بوتر":"Harry Potter","افنجرز":"Avengers","فروزن":"Frozen","موانا":"Moana","علاء الدين":"Aladdin","انترستيلر":"Interstellar","دون":"Dune","اوبنهايمر":"Oppenheimer","باربي":"Barbie","ون بيس":"One Piece","ناروتو":"Naruto","دراغون بول":"Dragon Ball","الفيل الازرق":"Blue Elephant","اللمبي":"El Limby"}
            q = query.replace("فلم ","").replace("فيلم ","").replace("فلم","").replace("فيلم","").strip()
            if q in MOVIES_MAP: q = MOVIES_MAP[q]
            send(cid, f"🔍 جاري البحث عن فيلم: {q}...")
            movies=[]
            try:
                r=requests.get(f"https://itunes.apple.com/search?term={urllib.parse.quote(q)}&media=movie&limit=5&country=US", timeout=15).json()
                movies=r.get("results",[])
            except: pass
            if movies:
                movies_data[cid]=movies
                kb=[[{"text":f"🎬 {m.get('trackName','')}", "callback_data":f"pick_movie_{i}"}] for i,m in enumerate(movies)]
                send(cid, f"🎬 لقيت افلام {q}! 👇", kb)
                return
            ans = real_ai(f"فيلم {q} - اشرح قصته كاملة")
            send(cid, f"🎬 فيلم {q}\n\n{ans}")
            return

        if cat in ["anime", "anime_summary"]:
            ANIME_MAP = {"ون بيس":"One Piece","ونبيس":"One Piece","ناروتو":"Naruto","دراغون بول":"Dragon Ball","دراجون بول":"Dragon Ball","هجوم العمالقة":"Attack on Titan","اتاك":"Attack on Titan","ديث نوت":"Death Note","بليتش":"Bleach","كيميتسو":"Demon Slayer","قاتل الشياطين":"Demon Slayer","جوجوتسو":"Jujutsu Kaisen","هنتر":"Hunter x Hunter","القناص":"Hunter x Hunter","كونان":"Detective Conan","سولو ليفلينج":"Solo Leveling","طوكيو غول":"Tokyo Ghoul","ون بنش مان":"One Punch Man","بلاك كلوفر":"Black Clover"}
            q_ar = query.strip()
            q = ANIME_MAP.get(q_ar, q_ar)
            send(cid, f"🎌 جاري تجهيز دبل الدبل ملخصات فيديو: {q_ar}...\n\nبجيب لك 10 فيديوهات! انتظر! 🔥🔥")
            SEARCHES = [f"ملخص انمي {q_ar} كامل", f"ملخص انمي {q_ar} كامل 3 ساعات", f"ملخص انمي {q_ar} كامل 4 ساعات", f"ملخص انمي {q_ar} مدبلج كامل", f"ملخص انمي {q_ar} الجزء الاول", f"ملخص انمي {q_ar} الجزء الثاني", f"ملخص انمي {q_ar} النهاية", f"ملخص انمي {q_ar} بدون حرق", f"ملخص انمي {q} كامل", f"ملخص انمي {q_ar} سريع"]
            TITLES = ["🎬 ملخص كامل","🎬 ملخص 3 ساعات 🔥","🎬 ملخص 4 ساعات 🔥🔥","🎬 ملخص مدبلج كامل","🎬 ملخص الجزء الاول","🎬 ملخص الجزء الثاني","🎬 ملخص النهاية","🎬 ملخص بدون حرق","🎬 ملخص انجليزي كامل","🎬 ملخص سريع"]
            all_vids=[]
            for si, sq in enumerate(SEARCHES):
                try:
                    html = requests.get(f"https://www.youtube.com/results?search_query={urllib.parse.quote(sq)}", headers={"User-Agent":"Mozilla/5.0"}, timeout=15).text
                    ids = re.findall(r'"videoId":"([^"]+)"', html)
                    ids = list(dict.fromkeys(ids))
                    if ids:
                        all_vids.append({"title": TITLES[si], "vid": ids[0]})
                except: pass
                time.sleep(0.5)
            if not all_vids:
                send(cid, f"ما لقيت فيديوهات لـ {q_ar}، جرب اسم ثاني")
                return
            anime_data[cid] = {"anime_vids": all_vids, "anime_name": q_ar, "anime_idx": 3}
            for i in range(min(3, len(all_vids))):
                v = all_vids[i]
                requests.post(f"{BASE}/sendMessage", json={"chat_id": cid, "text": f"{v['title']} - انمي {q_ar} 🔥\n\nاضغط تشغيل وشاهد 👇\n\nhttps://www.youtube.com/watch?v={v['vid']}"}, timeout=20)
                time.sleep(1)
            if len(all_vids) > 3:
                kb = [[{"text": f"التالي ➡️ باقي {len(all_vids)-3} فيديوهات", "callback_data": "anime_next_video"}]]
                send(cid, f"✅ ارسلت لك اول 3 فيديوهات!\n\nباقي {len(all_vids)-3} فيديوهات دبل الدبل! اضغط التالي 👇", kb)
            else:
                send(cid, f"✅ خلصت كل ملخصات {q_ar}!", MENU)
            return

        send(cid, f"🤖 جاري تجهيز دبل معلومات عن: {query}...")
        ans=real_ai(f"{cat} : {query} - اشرح شرح كامل دبل معلومات")
        if len(ans)>3900:
            send(cid, f"🔥 {query}\n\n"+ans[:3900])
            send(cid, "⬇️ تكملة:\n\n"+ans[3900:])
        else:
            send(cid, f"🔥 {query}\n\n"+ans)
    except Exception as e:
        print("ask_anything error", e)
        send(cid, "حصل خطأ بسيط، جرب مرة ثانية 🙏")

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
                            send(cid, "اهلا فيك في بوت صالح! 🔥🔥🔥\n\n70 زر! دبل دبل دبل!\n\nاختر! 👇", MENU)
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
                        try:
                            requests.post(f"{BASE}/answerCallbackQuery", json={"callback_query_id":cq["id"],"text":"✅"})
                        except: pass
                        if data.startswith("pick_song_"):
                            try:
                                idx=int(data.replace("pick_song_",""))
                                songs=songs_data.get(cid,[])
                                if 0 <= idx < len(songs):
                                    s=songs[idx]
                                    if s.get("previewUrl"):
                                        send_audio(cid, s["previewUrl"], f"🎵 {s.get('trackName','')} - {s.get('artistName','')}")
                                    else:
                                        send(cid, "ما لقيت معاينة لهذه الاغنية")
                            except Exception as e:
                                print("pick_song error", e)
                        elif data.startswith("pick_movie_"):
                            try:
                                idx=int(data.replace("pick_movie_",""))
                                movies=movies_data.get(cid,[])
                                if 0 <= idx < len(movies):
                                    m=movies[idx]
                                    send(cid, f"🎬 {m.get('trackName','')}\n\nشاهده هنا: {m.get('trackViewUrl','')}")
                            except Exception as e:
                                print("pick_movie error", e)
                        elif data=="anime_next_video":
                            try:
                                d = anime_data.get(cid, {})
                                vids = d.get("anime_vids", [])
                                idx = d.get("anime_idx", 0)
                                name = d.get("anime_name", "الانمي")
                                sent=0
                                for i in range(idx, min(idx+3, len(vids))):
                                    v=vids[i]
                                    requests.post(f"{BASE}/sendMessage", json={"chat_id": cid, "text": f"{v['title']} - انمي {name} 🔥\n\nاضغط تشغيل 👇\n\nhttps://www.youtube.com/watch?v={v['vid']}"}, timeout=20)
                                    sent+=1
                                    time.sleep(1)
                                idx=idx+sent
                                d["anime_idx"]=idx
                                anime_data[cid]=d
                                if idx < len(vids):
                                    kb2 = [[{"text": f"التالي ➡️ باقي {len(vids)-idx} فيديوهات", "callback_data": "anime_next_video"}]]
                                    send(cid, f"✅ ارسلت 3 فيديوهات! باقي {len(vids)-idx}! اضغط التالي 👇", kb2)
                                else:
                                    send(cid, f"✅✅ خلصت كل ملخصات {name} دبل الدبل!\n\nتبغى انمي ثاني؟ اكتب /start", MENU)
                            except Exception as e:
                                print("anime_next error", e)
                        elif data=="back":
                            user_state[cid]=""
                            send(cid, "اختر! 👇", MENU)
                        elif data in PROMPTS:
                            user_state[cid]=data
                            send(cid, PROMPTS[data], MENU)
                except Exception as e:
                    print("update error", e)
    except Exception as e:
        print("main loop error", e)
        time.sleep(3)
