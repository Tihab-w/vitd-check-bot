"""All user-facing text in English (en), Arabic (ar) and Amharic (am).

To add or edit a translation: change the strings below. Missing keys fall back
to English. Have a native speaker (ideally a medical one) review ar/am text
before public launch.
"""
from __future__ import annotations

LANGS = {"en": "English", "am": "አማርኛ", "ar": "العربية"}
RTL = {"ar"}

TEXT: dict[str, dict[str, str]] = {
    "en": {
        "welcome": (
            "👋 Welcome to *VitD Check*.\n\n"
            "I ask a few questions to estimate your *risk* of low vitamin D and suggest whether to see a doctor.\n\n"
            "⚠️ This is a screening tool only. It does NOT diagnose and is not medical advice. "
            "Only a doctor and a blood test can tell you your vitamin D level.\n\n"
            "Your answers are stored anonymously. See /privacy."
        ),
        "consent_btn": "✅ I understand, continue",
        "choose_lang": "Please choose your language:",
        "q_age": "How old are you?",
        "q_sex": "What is your sex?",
        "q_country": "Which country (and city) do you live in? Type it below.",
        "q_pregnant": "Are you pregnant or breastfeeding?",
        "q_symptoms": "Which of these symptoms do you have? Tap to select, then press Next.",
        "q_lifestyle": "Which of these describe your lifestyle? Tap to select, then press Next.",
        "q_risk": "Do any of these apply to you? Tap to select, then press Next.",
        "q_freetext": (
            "Anything else you'd like to tell me? (symptoms, medicines, medical history)\n"
            "Type it below, or press Skip."
        ),
        "next": "Next ➡️",
        "back": "⬅️ Back",
        "skip": "Skip ⏭",
        "yes": "Yes",
        "no": "No",
        "female": "Female",
        "male": "Male",
        "prefer_not": "Prefer not to say",
        "age_under18": "Under 18",
        "age_18-29": "18–29",
        "age_30-49": "30–49",
        "age_50-64": "50–64",
        "age_65+": "65+",
        "opt_fatigue": "Fatigue / tiredness",
        "opt_bone_pain": "Bone pain",
        "opt_muscle_weakness": "Muscle weakness or cramps",
        "opt_frequent_infections": "Frequent infections",
        "opt_low_mood": "Low mood",
        "opt_hair_loss": "Hair loss",
        "opt_slow_wound_healing": "Slow wound healing",
        "opt_back_pain": "Back pain",
        "opt_none": "None of these",
        "opt_low_sun": "Under 15 min/day of sun",
        "opt_indoors": "Mostly indoors / office work",
        "opt_covered_clothing": "Clothing covers most skin",
        "opt_sunscreen": "Regular sunscreen use",
        "opt_low_diet": "Rarely eat fish, eggs or fortified foods",
        "opt_no_supplements": "No supplements",
        "opt_dark_skin": "Dark skin tone",
        "opt_age_65": "Age 65 or older",
        "opt_obesity": "Overweight / obesity",
        "opt_far_from_equator": "Far from equator / long winters",
        "opt_kidney_liver": "Kidney or liver disease",
        "opt_malabsorption": "Malabsorption (celiac, Crohn's)",
        "opt_steroids_anticonvulsants": "Long-term steroids / anticonvulsants",
        "opt_fractures_osteoporosis": "Previous fractures / osteoporosis",
        "opt_previous_low_vitd": "Previously told I had low vitamin D",
        "opt_pregnant_or_breastfeeding": "Pregnancy or breastfeeding",
        "opt_age_group_65": "Age 65 or older",
        "analyzing": "⏳ Analysing your answers…",
        "result_title": "🩺 *Your vitamin D risk screening*",
        "risk_LOW": "🟢 Risk level: *LOW*",
        "risk_MODERATE": "🟠 Risk level: *MODERATE*",
        "risk_HIGH": "🔴 Risk level: *HIGH*",
        "factors_title": "*Main contributing factors:*",
        "extra_title": "*Also mentioned by you:*",
        "rec_title": "*Recommendation*",
        "rec_LOW": "Consider a check-up if symptoms persist, and ask your doctor whether a 25-hydroxyvitamin D blood test is needed.",
        "rec_MODERATE": "Please *book a doctor visit soon* and ask about a 25-hydroxyvitamin D blood test.",
        "rec_HIGH": "Please *see a doctor within the next few days* and ask about a 25-hydroxyvitamin D blood test.",
        "tips_title": "*General tips*",
        "tips": (
            "• Spend some time outdoors in daylight, avoiding sunburn.\n"
            "• Include foods such as oily fish, eggs and fortified foods in your diet.\n"
            "• Do not start or stop any medicine or supplement without asking a doctor or pharmacist."
        ),
        "why_title": "*Why this result*",
        "disclaimer": "_This is a screening tool, not a diagnosis or medical advice. Only a doctor can diagnose a deficiency._",
        "minor_notice": "👨‍👩‍👧 Because you are under 18, please share these results with a parent or guardian and see a doctor together.",
        "pregnancy_notice": "🤰 Because you are pregnant or breastfeeding, please discuss vitamin D with your doctor or midwife.",
        "red_flag": (
            "🚨 *What you described may need urgent medical attention.*\n\n"
            "Please contact your local emergency number or go to the nearest emergency department *now*. "
            "I can't continue the questionnaire safely.\n\n"
            "If you are thinking about harming yourself, contact emergency services or a crisis line in your country immediately, "
            "or reach out to someone you trust right now. You are not alone."
        ),
        "need_text": "Please type a short text answer, or use the buttons.",
        "cancelled": "Cancelled. Send /start to begin again.",
        "restarted": "Restarted.",
        "resume_prompt": "You have an unfinished questionnaire. What would you like to do?",
        "resume_btn": "▶️ Resume",
        "restart_btn": "🔄 Start over",
        "no_session": "No active questionnaire. Send /start to begin.",
        "rate_limited": "You have reached the daily limit of {n} assessments. Please try again tomorrow.",
        "ai_fallback": "Your answers were reviewed using our standard scoring rules.",
        "history_empty": "You have no saved results yet.",
        "history_title": "*Your past results*",
        "deleted": "✅ All your stored data has been deleted.",
        "privacy": (
            "🔒 *Privacy*\n\n"
            "• I store a one-way hash of your Telegram ID (not your name, username or phone number).\n"
            "• I store your questionnaire answers, your result and the date.\n"
            "• Free text you type is processed by an AI service (Anthropic Claude) to produce your result. It is never written to the logs.\n"
            "• /history shows your past results. /deletemydata erases everything I hold about you."
        ),
        "help": (
            "Commands:\n/start – begin a screening\n/restart – start over\n/cancel – cancel\n"
            "/history – past results\n/privacy – what I store\n/deletemydata – erase your data\n/language – change language"
        ),
        "error": "Sorry, something went wrong. Please send /start to try again.",
        "not_admin": "Not authorised.",
        "stats": "📊 Total: {total}\nLOW: {low}\nMODERATE: {mod}\nHIGH: {high}\nUsers: {users}",
        "lang_set": "Language set to English.",
        "unknown": "I didn't understand that. Send /start to begin or /help for commands.",
    },
    "ar": {
        "welcome": (
            "👋 مرحبًا بك في *VitD Check*.\n\n"
            "سأطرح عليك بعض الأسئلة لتقدير *احتمال* نقص فيتامين د واقتراح زيارة الطبيب.\n\n"
            "⚠️ هذه أداة فحص أولي فقط. لا تقدّم تشخيصًا وليست نصيحة طبية. "
            "الطبيب والتحليل المخبري وحدهما يحددان مستوى فيتامين د لديك.\n\n"
            "تُحفظ إجاباتك بشكل مجهول. راجع /privacy."
        ),
        "consent_btn": "✅ فهمت، تابع",
        "choose_lang": "اختر لغتك من فضلك:",
        "q_age": "كم عمرك؟",
        "q_sex": "ما جنسك؟",
        "q_country": "في أي بلد (ومدينة) تعيش؟ اكتب ذلك أدناه.",
        "q_pregnant": "هل أنتِ حامل أو مرضعة؟",
        "q_symptoms": "أي من هذه الأعراض لديك؟ اضغط للاختيار ثم اضغط التالي.",
        "q_lifestyle": "أي مما يلي ينطبق على نمط حياتك؟ اضغط للاختيار ثم اضغط التالي.",
        "q_risk": "هل ينطبق عليك أي مما يلي؟ اضغط للاختيار ثم اضغط التالي.",
        "q_freetext": "هل هناك شيء آخر تود إخباري به؟ (أعراض، أدوية، تاريخ مرضي)\nاكتبه أدناه أو اضغط تخطي.",
        "next": "التالي ⬅️",
        "back": "➡️ رجوع",
        "skip": "تخطي ⏭",
        "yes": "نعم",
        "no": "لا",
        "female": "أنثى",
        "male": "ذكر",
        "prefer_not": "أفضّل عدم الذكر",
        "age_under18": "أقل من 18",
        "age_18-29": "18–29",
        "age_30-49": "30–49",
        "age_50-64": "50–64",
        "age_65+": "65 فأكثر",
        "opt_fatigue": "إرهاق / تعب",
        "opt_bone_pain": "ألم في العظام",
        "opt_muscle_weakness": "ضعف أو تشنج عضلي",
        "opt_frequent_infections": "التهابات متكررة",
        "opt_low_mood": "انخفاض المزاج",
        "opt_hair_loss": "تساقط الشعر",
        "opt_slow_wound_healing": "بطء التئام الجروح",
        "opt_back_pain": "ألم في الظهر",
        "opt_none": "لا شيء مما سبق",
        "opt_low_sun": "أقل من 15 دقيقة شمس يوميًا",
        "opt_indoors": "معظم الوقت في الأماكن المغلقة",
        "opt_covered_clothing": "الملابس تغطي معظم الجلد",
        "opt_sunscreen": "استخدام منتظم لواقي الشمس",
        "opt_low_diet": "نادرًا ما آكل السمك أو البيض أو الأغذية المدعّمة",
        "opt_no_supplements": "لا أتناول مكملات",
        "opt_dark_skin": "بشرة داكنة",
        "opt_age_65": "عمري 65 فأكثر",
        "opt_obesity": "زيادة وزن / سمنة",
        "opt_far_from_equator": "بعيد عن خط الاستواء / شتاء طويل",
        "opt_kidney_liver": "مرض في الكلى أو الكبد",
        "opt_malabsorption": "سوء امتصاص (السيلياك، كرون)",
        "opt_steroids_anticonvulsants": "استخدام طويل للستيرويدات / مضادات الصرع",
        "opt_fractures_osteoporosis": "كسور سابقة / هشاشة عظام",
        "opt_previous_low_vitd": "أُخبرت سابقًا أن فيتامين د لدي منخفض",
        "opt_pregnant_or_breastfeeding": "الحمل أو الرضاعة",
        "opt_age_group_65": "عمري 65 فأكثر",
        "analyzing": "⏳ جارٍ تحليل إجاباتك…",
        "result_title": "🩺 *نتيجة فحص مخاطر فيتامين د*",
        "risk_LOW": "🟢 مستوى الخطر: *منخفض*",
        "risk_MODERATE": "🟠 مستوى الخطر: *متوسط*",
        "risk_HIGH": "🔴 مستوى الخطر: *مرتفع*",
        "factors_title": "*أهم العوامل المؤثرة:*",
        "extra_title": "*أشياء ذكرتها أنت أيضًا:*",
        "rec_title": "*التوصية*",
        "rec_LOW": "فكّر في إجراء فحص إذا استمرت الأعراض، واسأل طبيبك عمّا إذا كان تحليل 25-هيدروكسي فيتامين د ضروريًا.",
        "rec_MODERATE": "يُرجى *حجز موعد مع الطبيب قريبًا* والسؤال عن تحليل 25-هيدروكسي فيتامين د.",
        "rec_HIGH": "يُرجى *مراجعة الطبيب خلال الأيام القليلة القادمة* والسؤال عن تحليل 25-هيدروكسي فيتامين د.",
        "tips_title": "*نصائح عامة*",
        "tips": (
            "• اقضِ بعض الوقت في الهواء الطلق في ضوء النهار مع تجنب حروق الشمس.\n"
            "• أدخل في غذائك أطعمة مثل الأسماك الدهنية والبيض والأغذية المدعّمة.\n"
            "• لا تبدأ أو توقف أي دواء أو مكمل دون استشارة الطبيب أو الصيدلي."
        ),
        "why_title": "*سبب هذه النتيجة*",
        "disclaimer": "_هذه أداة فحص أولي وليست تشخيصًا أو نصيحة طبية. الطبيب وحده يستطيع تشخيص النقص._",
        "minor_notice": "👨‍👩‍👧 بما أن عمرك أقل من 18 عامًا، يُرجى مشاركة النتيجة مع أحد والديك أو وليّ أمرك وزيارة الطبيب معًا.",
        "pregnancy_notice": "🤰 بما أنك حامل أو مرضعة، يُرجى مناقشة فيتامين د مع طبيبك أو القابلة.",
        "red_flag": (
            "🚨 *ما وصفته قد يحتاج إلى عناية طبية عاجلة.*\n\n"
            "يُرجى الاتصال برقم الطوارئ المحلي أو التوجه إلى أقرب قسم طوارئ *الآن*. "
            "لا أستطيع متابعة الاستبيان بأمان.\n\n"
            "إذا كنت تفكر في إيذاء نفسك، فاتصل بخدمات الطوارئ أو بخط مساعدة في بلدك فورًا، "
            "أو تواصل مع شخص تثق به الآن. لست وحدك."
        ),
        "need_text": "يُرجى كتابة نص قصير أو استخدام الأزرار.",
        "cancelled": "تم الإلغاء. أرسل /start للبدء من جديد.",
        "restarted": "تمت إعادة البدء.",
        "resume_prompt": "لديك استبيان غير مكتمل. ماذا تريد أن تفعل؟",
        "resume_btn": "▶️ متابعة",
        "restart_btn": "🔄 البدء من جديد",
        "no_session": "لا يوجد استبيان نشط. أرسل /start للبدء.",
        "rate_limited": "لقد بلغت الحد اليومي وهو {n} تقييمات. حاول مرة أخرى غدًا.",
        "ai_fallback": "تمت مراجعة إجاباتك باستخدام قواعد التقييم القياسية لدينا.",
        "history_empty": "لا توجد نتائج محفوظة بعد.",
        "history_title": "*نتائجك السابقة*",
        "deleted": "✅ تم حذف جميع بياناتك المخزّنة.",
        "privacy": (
            "🔒 *الخصوصية*\n\n"
            "• أحفظ بصمة مشفّرة أحادية الاتجاه لمعرّف تيليجرام الخاص بك (وليس اسمك أو اسم المستخدم أو رقم هاتفك).\n"
            "• أحفظ إجاباتك ونتيجتك وتاريخها.\n"
            "• يُعالَج النص الحر الذي تكتبه بواسطة خدمة ذكاء اصطناعي (Anthropic Claude) لإنتاج نتيجتك، ولا يُكتب في السجلات أبدًا.\n"
            "• يعرض /history نتائجك السابقة. ويحذف /deletemydata كل ما أحتفظ به عنك."
        ),
        "help": (
            "الأوامر:\n/start – بدء الفحص\n/restart – البدء من جديد\n/cancel – إلغاء\n"
            "/history – النتائج السابقة\n/privacy – ما أخزّنه\n/deletemydata – حذف بياناتك\n/language – تغيير اللغة"
        ),
        "error": "عذرًا، حدث خطأ ما. أرسل /start للمحاولة مجددًا.",
        "not_admin": "غير مصرّح.",
        "stats": "📊 الإجمالي: {total}\nمنخفض: {low}\nمتوسط: {mod}\nمرتفع: {high}\nالمستخدمون: {users}",
        "lang_set": "تم ضبط اللغة على العربية.",
        "unknown": "لم أفهم ذلك. أرسل /start للبدء أو /help لعرض الأوامر.",
    },
    "am": {
        "welcome": (
            "👋 እንኳን ወደ *VitD Check* በደህና መጡ።\n\n"
            "የቫይታሚን ዲ እጥረት *የመኖር እድልዎን* ለመገመት እና ሐኪም መጎብኘት እንዳለብዎ ለመጠቆም ጥቂት ጥያቄዎችን እጠይቃለሁ።\n\n"
            "⚠️ ይህ የመጀመሪያ ደረጃ ማጣሪያ መሣሪያ ብቻ ነው። ምርመራ አያደርግም፣ የሕክምና ምክርም አይደለም። "
            "የቫይታሚን ዲ መጠንዎን ሐኪምና የደም ምርመራ ብቻ ሊወስኑ ይችላሉ።\n\n"
            "መልሶችዎ ማንነት ሳይታወቅ ይቀመጣሉ። /privacy ይመልከቱ።"
        ),
        "consent_btn": "✅ ተረድቻለሁ፣ ቀጥል",
        "choose_lang": "እባክዎ ቋንቋዎን ይምረጡ፦",
        "q_age": "ዕድሜዎ ስንት ነው?",
        "q_sex": "ጾታዎ ምንድነው?",
        "q_country": "የሚኖሩት በየትኛው አገር (እና ከተማ) ነው? ከታች ይጻፉ።",
        "q_pregnant": "እርጉዝ ወይም የሚያጠቡ ነዎት?",
        "q_symptoms": "ከእነዚህ ምልክቶች የትኞቹ አሉዎት? ለመምረጥ ይንኩ፣ ከዚያ ቀጣይ ይጫኑ።",
        "q_lifestyle": "ከእነዚህ ውስጥ የአኗኗር ዘይቤዎን የሚገልጹት የትኞቹ ናቸው? ይምረጡ፣ ከዚያ ቀጣይ ይጫኑ።",
        "q_risk": "ከእነዚህ ውስጥ የሚመለከትዎ አለ? ይምረጡ፣ ከዚያ ቀጣይ ይጫኑ።",
        "q_freetext": "ሌላ መንገር የሚፈልጉት ነገር አለ? (ምልክቶች፣ መድኃኒቶች፣ የሕክምና ታሪክ)\nከታች ይጻፉ ወይም ዝለል ይጫኑ።",
        "next": "ቀጣይ ➡️",
        "back": "⬅️ ተመለስ",
        "skip": "ዝለል ⏭",
        "yes": "አዎ",
        "no": "አይ",
        "female": "ሴት",
        "male": "ወንድ",
        "prefer_not": "መናገር አልፈልግም",
        "age_under18": "ከ18 በታች",
        "age_18-29": "18–29",
        "age_30-49": "30–49",
        "age_50-64": "50–64",
        "age_65+": "65 እና ከዚያ በላይ",
        "opt_fatigue": "ድካም",
        "opt_bone_pain": "የአጥንት ሕመም",
        "opt_muscle_weakness": "የጡንቻ ድክመት ወይም መኮማተር",
        "opt_frequent_infections": "ተደጋጋሚ ኢንፌክሽን",
        "opt_low_mood": "የስሜት መውረድ",
        "opt_hair_loss": "የፀጉር መርገፍ",
        "opt_slow_wound_healing": "ቁስል በዝግታ መዳን",
        "opt_back_pain": "የጀርባ ሕመም",
        "opt_none": "ከእነዚህ ውስጥ ምንም",
        "opt_low_sun": "በቀን ከ15 ደቂቃ ያነሰ ፀሐይ",
        "opt_indoors": "ብዙውን ጊዜ ቤት ውስጥ / የቢሮ ሥራ",
        "opt_covered_clothing": "ልብስ አብዛኛውን ቆዳ ይሸፍናል",
        "opt_sunscreen": "ዘወትር የፀሐይ መከላከያ ክሬም እጠቀማለሁ",
        "opt_low_diet": "አሳ፣ እንቁላል ወይም የተጠናከሩ ምግቦችን እምብዛም አልመገብም",
        "opt_no_supplements": "ተጨማሪ ምግብ አልወስድም",
        "opt_dark_skin": "ጥቁር የቆዳ ቀለም",
        "opt_age_65": "ዕድሜ 65 ወይም ከዚያ በላይ",
        "opt_obesity": "ከመጠን በላይ ክብደት / ውፍረት",
        "opt_far_from_equator": "ከምድር ወገብ ሩቅ / ረጅም ክረምት",
        "opt_kidney_liver": "የኩላሊት ወይም የጉበት በሽታ",
        "opt_malabsorption": "የምግብ ንጥረ ነገር አለመምጠጥ (ሴሊያክ፣ ክሮን)",
        "opt_steroids_anticonvulsants": "ለረጅም ጊዜ ስቴሮይድ / የሚጥል መድኃኒት",
        "opt_fractures_osteoporosis": "ቀደም ያለ ስብራት / የአጥንት መሳሳት",
        "opt_previous_low_vitd": "ቀደም ብሎ ቫይታሚን ዲ ዝቅተኛ እንደሆነ ተነግሮኛል",
        "opt_pregnant_or_breastfeeding": "እርግዝና ወይም ጡት ማጥባት",
        "opt_age_group_65": "ዕድሜ 65 ወይም ከዚያ በላይ",
        "analyzing": "⏳ መልሶችዎን በመተንተን ላይ…",
        "result_title": "🩺 *የቫይታሚን ዲ እጥረት ስጋት ማጣሪያ ውጤትዎ*",
        "risk_LOW": "🟢 የስጋት ደረጃ፦ *ዝቅተኛ*",
        "risk_MODERATE": "🟠 የስጋት ደረጃ፦ *መካከለኛ*",
        "risk_HIGH": "🔴 የስጋት ደረጃ፦ *ከፍተኛ*",
        "factors_title": "*ዋና አስተዋጽዖ አድራጊ ምክንያቶች፦*",
        "extra_title": "*እርስዎ የጠቀሷቸው ሌሎች፦*",
        "rec_title": "*ምክር*",
        "rec_LOW": "ምልክቶቹ ከቀጠሉ ምርመራ ማድረግን ያስቡ፣ እንዲሁም 25-ሃይድሮክሲ ቫይታሚን ዲ የደም ምርመራ ያስፈልግ እንደሆነ ሐኪምዎን ይጠይቁ።",
        "rec_MODERATE": "እባክዎ *በቅርቡ ሐኪም ጋር ቀጠሮ ይያዙ* እና ስለ 25-ሃይድሮክሲ ቫይታሚን ዲ የደም ምርመራ ይጠይቁ።",
        "rec_HIGH": "እባክዎ *በሚቀጥሉት ጥቂት ቀናት ውስጥ ሐኪም ያማክሩ* እና ስለ 25-ሃይድሮክሲ ቫይታሚን ዲ የደም ምርመራ ይጠይቁ።",
        "tips_title": "*አጠቃላይ ምክሮች*",
        "tips": (
            "• የፀሐይ ቃጠሎን በመጠንቀቅ በቀን ብርሃን ውጭ ጊዜ ያሳልፉ።\n"
            "• እንደ ዘይታማ አሳ፣ እንቁላል እና የተጠናከሩ ምግቦችን ይመገቡ።\n"
            "• ሐኪም ወይም ፋርማሲስት ሳያማክሩ ማንኛውንም መድኃኒት ወይም ተጨማሪ ምግብ አይጀምሩ ወይም አያቁሙ።"
        ),
        "why_title": "*ይህ ውጤት ለምን?*",
        "disclaimer": "_ይህ የማጣሪያ መሣሪያ ነው፤ ምርመራ ወይም የሕክምና ምክር አይደለም። እጥረትን ሊመረምር የሚችለው ሐኪም ብቻ ነው።_",
        "minor_notice": "👨‍👩‍👧 ዕድሜዎ ከ18 በታች ስለሆነ፣ እባክዎ ይህን ውጤት ለወላጅ ወይም ለአሳዳጊ ያሳዩ እና አብራችሁ ሐኪም ያማክሩ።",
        "pregnancy_notice": "🤰 እርጉዝ ወይም አጥቢ ስለሆኑ፣ ስለ ቫይታሚን ዲ ከሐኪምዎ ወይም ከአዋላጅዎ ጋር ይወያዩ።",
        "red_flag": (
            "🚨 *የገለጹት ነገር አስቸኳይ የሕክምና ክትትል ሊያስፈልገው ይችላል።*\n\n"
            "እባክዎ የአካባቢዎን የድንገተኛ ቁጥር ይደውሉ ወይም *አሁኑኑ* ወደ ቅርብ ድንገተኛ ክፍል ይሂዱ። "
            "መጠይቁን በደህና መቀጠል አልችልም።\n\n"
            "ራስዎን ለመጉዳት እያሰቡ ከሆነ፣ በአገርዎ የድንገተኛ አገልግሎት ወይም የቀውስ የእርዳታ መስመር ወዲያውኑ ያነጋግሩ፣ "
            "ወይም አሁኑኑ የሚያምኑትን ሰው ያግኙ። ብቻዎን አይደሉም።"
        ),
        "need_text": "እባክዎ አጭር ጽሑፍ ይጻፉ ወይም አዝራሮቹን ይጠቀሙ።",
        "cancelled": "ተሰርዟል። እንደገና ለመጀመር /start ይላኩ።",
        "restarted": "እንደገና ተጀምሯል።",
        "resume_prompt": "ያልተጠናቀቀ መጠይቅ አለዎት። ምን ማድረግ ይፈልጋሉ?",
        "resume_btn": "▶️ ቀጥል",
        "restart_btn": "🔄 እንደገና ጀምር",
        "no_session": "ንቁ መጠይቅ የለም። ለመጀመር /start ይላኩ።",
        "rate_limited": "የቀን ገደብዎ የሆነው {n} ግምገማዎች ደርሰዋል። እባክዎ ነገ ይሞክሩ።",
        "ai_fallback": "መልሶችዎ በመደበኛ የውጤት አሰጣጥ ደንቦቻችን ተገምግመዋል።",
        "history_empty": "እስካሁን የተቀመጠ ውጤት የለዎትም።",
        "history_title": "*ቀደምት ውጤቶችዎ*",
        "deleted": "✅ የተከማቸ መረጃዎ በሙሉ ተሰርዟል።",
        "privacy": (
            "🔒 *ግላዊነት*\n\n"
            "• የቴሌግራም መታወቂያዎን አንድ አቅጣጫዊ ሃሽ (ስምዎን፣ የተጠቃሚ ስምዎን ወይም ስልክ ቁጥርዎን አይደለም) አከማቻለሁ።\n"
            "• የመጠይቅ መልሶችዎን፣ ውጤትዎን እና ቀኑን አከማቻለሁ።\n"
            "• የሚጽፉት ነጻ ጽሑፍ ውጤትዎን ለማዘጋጀት በ AI አገልግሎት (Anthropic Claude) ይሰራል። በምዝግብ ማስታወሻ ውስጥ አይጻፍም።\n"
            "• /history ቀደምት ውጤቶችዎን ያሳያል። /deletemydata ስለ እርስዎ ያለኝን ሁሉ ይሰርዛል።"
        ),
        "help": (
            "ትዕዛዞች፦\n/start – ማጣሪያ ጀምር\n/restart – እንደገና ጀምር\n/cancel – ሰርዝ\n"
            "/history – ቀደምት ውጤቶች\n/privacy – የማከማቸው\n/deletemydata – መረጃዎን ሰርዝ\n/language – ቋንቋ ቀይር"
        ),
        "error": "ይቅርታ፣ የሆነ ችግር ተከስቷል። እንደገና ለመሞከር /start ይላኩ።",
        "not_admin": "ፈቃድ የለዎትም።",
        "stats": "📊 ጠቅላላ፦ {total}\nዝቅተኛ፦ {low}\nመካከለኛ፦ {mod}\nከፍተኛ፦ {high}\nተጠቃሚዎች፦ {users}",
        "lang_set": "ቋንቋ ወደ አማርኛ ተቀይሯል።",
        "unknown": "አልገባኝም። ለመጀመር /start ወይም ለትዕዛዞች /help ይላኩ።",
    },
}


def t(lang: str, key: str, **kwargs: object) -> str:
    """Translate ``key`` into ``lang`` (falls back to English, then to the key)."""
    table = TEXT.get(lang) or TEXT["en"]
    text = table.get(key) or TEXT["en"].get(key) or key
    return text.format(**kwargs) if kwargs else text


def option_label(lang: str, key: str) -> str:
    """Label for a checkbox option key."""
    return t(lang, f"opt_{key}")
