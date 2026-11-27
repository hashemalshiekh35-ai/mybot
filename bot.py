import requests, time, os, urllib.parse
TOKEN = os.environ.get("TOKEN")
BASE = f"https://api.telegram.org/bot{TOKEN}"
print("البوت شغال...")
offset = 0
user_state = {}
user_data = {}

# ===== 70 زر - افضل من اللي قبله =====
MENU = [
    [{"text":"🤖 ذكاء اصطناعي","callback_data":"ai"}],
    [{"text":"🎵 اغاني - اي فنان","callback_data":"music"}, {"text":"🎬 افلام","callback_data":"movies"}],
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
"ai":"🤖 ذكاء اصطناعي - دبل معلومات!\n\nاسألني على اي شي! مثلا: ايش هو ترمكس؟",
"music":"🎵 اغاني!\n\nاكتب اسم اي فنان!",
"movies":"🎬 افلام!\n\nاكتب اسم اي فيلم!",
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
    # ترمكس شرح خاص دبل
    if "ترمكس" in q or "termux" in q.lower():
        return "📱 ترمكس Termux - شرح كامل 🔥\n\n1️⃣ ايش هو؟\nتطبيق يخلي تلفونك لينكس كامل!\n\n2️⃣ اوامر مهمة:\npkg update && pkg upgrade\npkg install python\npkg install git\npkg install nodejs\nls - عرض الملفات\ncd - دخول مجلد\nmkdir - مجلد جديد\nclear - مسح\n\n3️⃣ تسوي بوت:\npkg update\npkg install python\npip install requests\npython bot.py\n\n4️⃣ ادوات: بوت تلجرام، موقع، تنزيل فيديو، برمجة"
    try:
        prompt=f"انت بوت صالح، بوت يمني ذكي. جاوب بالعربي البسيط، جواب طويل مفصل جدا دبل معلومات. قسمه: 1) ايش هو؟ 2) كيف يشتغل؟ 3) خطوات خطوة خطوة 4) ادوات مهمة 5) امثلة 6) نصائح 7) اسئلة شائعة. استخدم ايموجي. لا تختصر. سؤال: {q}"
        r=requests.get("https://text.pollinations.ai/"+urllib.parse.quote(prompt), timeout=30)
        txt=r.text
        if txt and len(txt)>20 and "<html" not in txt:
            return txt[:3900]
    except: pass
    try:
        r=requests.get("https://ar.wikipedia.org/api/rest_v1/page/summary/"+urllib.parse.quote(q), timeout=15).json()
        if r.get("extract"): return "📚 "+q+":\n\n"+r["extract"]
    except: pass
    return f"🤖 سؤالك: {q}\n\nهذا موضوع مهم! اكتب سؤالك بشكل اوضح، مثلا: ايش هو {q}؟"

def ask_anything(cid, cat, query):
    if cat=="music":
        send(cid, f"🔍 جاري البحث عن اغاني: {query}...")
        try:
            r=requests.get(f"https://itunes.apple.com/search?term={urllib.parse.quote(query)}&media=music&entity=song&limit=8&country=SA", timeout=15).json()
            songs=r.get("results",[])
            if not songs:
                send(cid, f"ما لقيت اغاني لـ {query}")
                return
            user_data[cid]=songs
            kb=[[{"text":f"🎵 {s['trackName']} - {s['artistName']}", "callback_data":f"pick_song_{i}"}] for i,s in enumerate(songs)]
            send(cid, f"🎤 لقيت اغاني {query}! اختر 👇", kb)
        except:
            send(cid, "حصل خطأ، جرب مرة ثانية")
        return
    if cat=="movies":
        send(cid, f"🔍 جاري البحث عن فيلم: {query}...")
        try:
            r=requests.get(f"https://itunes.apple.com/search?term={urllib.parse.quote(query)}&media=movie&limit=5&country=SA", timeout=15).json()
            movies=r.get("results",[])
            if not movies:
                send(cid, f"🎬 فيلم {query} ما لقيته"); return
            user_data[cid]=movies
            kb=[[{"text":f"🎬 {m['trackName']}", "callback_data":f"pick_movie_{i}"}] for i,m in enumerate(movies)]
            send(cid, f"🎬 لقيت افلام {query}! 👇", kb)
        except:
            send(cid, "حصل خطأ، جرب مرة ثانية")
        return
    # كل الازرار الباقية - دبل معلومات
    send(cid, f"🤖 جاري تجهيز دبل معلومات عن: {query}...\n\nانتظر! 🔥")
    ans=real_ai(f"{cat} : {query} - اشرح شرح كامل دبل معلومات، اوامر وادوات وخطوات وامثلة ونصائح")
    if len(ans)>3900:
        send(cid, f"🔥 {query}\n\n"+ans[:3900])
        send(cid, "⬇️ تكملة:\n\n"+ans[3900:])
    else:
        send(cid, f"🔥 {query}\n\n"+ans)
    send(cid, "تبغى دبل اكثر؟ اكتب: اوامر "+query+" او ادوات "+query, MENU)

while True:
    try:
        r=requests.get(f"{BASE}/getUpdates?offset={offset+1}&timeout=20", timeout=25).json()
        if r.get("ok"):
            for u in r.get("result", []):
                offset=u["update_id"]
                # رسالة نصية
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
                # ضغطة زر
                if "callback_query" in u:
                    cq=u["callback_query"]
                    cid=cq["message"]["chat"]["id"]
                    data=cq["data"]
                    requests.post(f"{BASE}/answerCallbackQuery", json={"callback_query_id":cq["id"],"text":"✅"})
                    if data.startswith("pick_song_"):
                        idx=int(data.replace("pick_song_",""))
                        songs=user_data.get(cid,[])
                        if idx < len(songs):
                            s=songs[idx]
                            send_audio(cid, s["previewUrl"], f"🎵 {s['trackName']} - {s['artistName']}")
                    elif data.startswith("pick_movie_"):
                        idx=int(data.replace("pick_movie_",""))
                        movies=user_data.get(cid,[])
                        if idx < len(movies):
                            m=movies[idx]
                            send(cid, f"🎬 {m['trackName']}\n\nشاهده هنا: {m.get('trackViewUrl','')}")
                    elif data=="back":
                        user_state[cid]=""
                        send(cid, "اختر! 👇", MENU)
                    elif data in PROMPTS:
                        user_state[cid]=data
                        send(cid, PROMPTS[data], MENU)
    except Exception as e:
        print(e)
        time.sleep(3)
