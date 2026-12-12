"""Interface translations: English (source), Tamil and Hindi.

    t("Field overview")                     -> text in the visitor's language
    t("Reading at {time}", time="9:28 am")   -> templates fill in after translating

The English text is the key, so call sites stay readable. A string missing
from the table falls back to English. The backend still returns some English
sentences (risk messages, recommendations, model advice); those are keyed here
too, so the page translates them without the backend changing.
"""

import streamlit as st

LANGS = ("en", "ta", "hi")


def lang():
    code = st.session_state.get("lang", "en")
    return code if code in LANGS else "en"


def t(text, **values):
    code = lang()
    if code != "en":
        row = _T.get(text)
        if row:
            text = row[0] if code == "ta" else row[1]
    return text.format(**values) if values else text


def keep(base, default):
    """Widget key for a widget whose option labels are translated.

    Streamlit remembers a widget's labels from when it was first drawn, so after
    a language switch the old labels would stick. Each language gets its own
    widget key instead; the choice itself lives in session_state[base] and is
    carried across. Store the widget's return value back into
    session_state[base], and don't pass default/index to the widget.
    """
    key = f"{base}.{lang()}"
    if key not in st.session_state:
        st.session_state[key] = st.session_state.get(base, default)
    return key


def crop_name(name, lower=False):
    """'Tomato' -> 'Tomato' / 'tomato' (English mid-sentence) / 'தக்காளி' / 'टमाटर'."""
    name = str(name).title()
    if lang() == "en":
        return name.lower() if lower else name
    return t(name)


def join(items):
    """'a, b and c' in the visitor's language."""
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + f" {t('and')} " + items[-1]


# ----------------------------------------------------------------- dates
_WEEKDAYS = {
    "ta": ["திங்கள்", "செவ்வாய்", "புதன்", "வியாழன்", "வெள்ளி", "சனி", "ஞாயிறு"],
    "hi": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"],
}
_MONTHS = {
    "ta": ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்",
           "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"],
    "hi": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त",
           "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
}


def month(moment, short=False):
    code = lang()
    if code == "en":
        return moment.strftime("%b" if short else "%B")
    return _MONTHS[code][moment.month - 1]


def weekday(moment):
    code = lang()
    if code == "en":
        return moment.strftime("%A")
    return _WEEKDAYS[code][moment.weekday()]


def clock(moment, seconds=False):
    """'6:42 pm' in English; 24-hour '18:42' in Tamil and Hindi."""
    if lang() == "en":
        return moment.strftime("%I:%M:%S %p" if seconds else "%I:%M %p").lstrip("0").lower()
    return moment.strftime("%H:%M:%S" if seconds else "%H:%M")


# ----------------------------------------------------------------- table
# English: (Tamil, Hindi)
_T = {
    # navigation and sidebar
    "Dashboard": ("முகப்பு", "डैशबोर्ड"),
    "AI Disease Detection": ("AI நோய் கண்டறிதல்", "AI रोग पहचान"),
    "Diagnosis History": ("கண்டறிதல் வரலாறு", "जाँच इतिहास"),
    "Environmental Risks": ("சுற்றுச்சூழல் அபாயங்கள்", "पर्यावरणीय खतरे"),
    "Farmer Recommendations": ("விவசாயி பரிந்துரைகள்", "किसान सलाह"),
    "Sensor Analytics": ("சென்சார் பகுப்பாய்வு", "सेंसर विश्लेषण"),
    "Overview": ("மேலோட்டம்", "अवलोकन"),
    "Crop health": ("பயிர் ஆரோக்கியம்", "फसल स्वास्थ्य"),
    "Field intelligence": ("வயல் தகவல்", "खेत की जानकारी"),
    "Farm settings": ("பண்ணை அமைப்புகள்", "खेत सेटिंग्स"),
    "Field station": ("வயல் நிலையம்", "फ़ील्ड स्टेशन"),
    "Crop": ("பயிர்", "फसल"),
    "Language": ("மொழி", "भाषा"),
    "Live sensor feed": ("நேரடி சென்சார் தரவு", "लाइव सेंसर डेटा"),
    "Takes a new reading every 5 seconds on the Dashboard and Sensor Analytics pages.": (
        "முகப்பு மற்றும் சென்சார் பகுப்பாய்வு பக்கங்களில் ஒவ்வொரு 5 விநாடிக்கும் புதிய அளவீடு எடுக்கிறது.",
        "डैशबोर्ड और सेंसर विश्लेषण पेज पर हर 5 सेकंड में नई रीडिंग लेता है।"),
    "Connected to the farm API": ("பண்ணை API உடன் இணைக்கப்பட்டுள்ளது", "फ़ार्म API से जुड़ा है"),
    "Model and rules run on this server": ("மாடலும் விதிகளும் இந்த சர்வரில் இயங்குகின்றன",
                                           "मॉडल और नियम इसी सर्वर पर चलते हैं"),
    "Field station online": ("வயல் நிலையம் இயங்குகிறது", "फ़ील्ड स्टेशन चालू है"),
    "Sensor values are simulated for this demo.": ("இந்த டெமோவில் சென்சார் மதிப்புகள் உருவகப்படுத்தப்பட்டவை.",
                                                   "इस डेमो में सेंसर के आंकड़े नकली (सिम्युलेटेड) हैं।"),
    "and": ("மற்றும்", "और"),

    # crops
    "Tomato": ("தக்காளி", "टमाटर"),
    "Rice": ("நெல்", "धान"),
    "Groundnut": ("நிலக்கடலை", "मूंगफली"),
    "Pepper": ("குடைமிளகாய்", "शिमला मिर्च"),
    "Potato": ("உருளைக்கிழங்கு", "आलू"),

    # sensor metrics
    "Soil moisture": ("மண் ஈரப்பதம்", "मिट्टी की नमी"),
    "Temperature": ("வெப்பநிலை", "तापमान"),
    "Humidity": ("காற்று ஈரப்பதம்", "हवा में नमी"),
    "Rain forecast": ("மழை முன்னறிவிப்பு", "बारिश का पूर्वानुमान"),

    # rule alerts
    "Irrigate now": ("இப்போதே நீர் பாய்ச்சவும்", "अभी सिंचाई करें"),
    "Hold irrigation": ("நீர் பாய்ச்சுவதை நிறுத்தி வைக்கவும்", "सिंचाई रोक कर रखें"),
    "Stop irrigating": ("நீர் பாய்ச்சுவதை நிறுத்தவும்", "सिंचाई बंद करें"),
    "Heat stress": ("வெப்ப அழுத்தம்", "गर्मी का तनाव"),
    "Flood risk": ("வெள்ள அபாயம்", "बाढ़ का खतरा"),
    "Disease-friendly weather": ("நோய் பரவ ஏற்ற வானிலை", "रोग के अनुकूल मौसम"),
    "No action needed": ("நடவடிக்கை தேவையில்லை", "कोई कार्रवाई ज़रूरी नहीं"),

    # health and risk levels
    "Healthy": ("ஆரோக்கியம்", "स्वस्थ"),
    "Needs attention": ("கவனம் தேவை", "ध्यान दें"),
    "At risk": ("அபாயத்தில்", "खतरे में"),
    "Unhealthy": ("ஆரோக்கியமற்றது", "अस्वस्थ"),
    "Low": ("குறைவு", "कम"),
    "Moderate": ("மிதமானது", "मध्यम"),
    "High": ("அதிகம்", "अधिक"),
    "Act now": ("உடனே செயல்படவும்", "तुरंत करें"),
    "Watch closely": ("கூர்ந்து கவனிக்கவும்", "ध्यान से निगरानी करें"),
    "Routine care": ("வழக்கமான பராமரிப்பு", "नियमित देखभाल"),
    "Heat risk": ("வெப்ப அபாயம்", "गर्मी का खतरा"),
    "Drought risk": ("வறட்சி அபாயம்", "सूखे का खतरा"),
    "Humidity risk": ("ஈரப்பத அபாயம்", "नमी का खतरा"),
    "Heavy rainfall risk": ("கனமழை அபாயம்", "भारी बारिश का खतरा"),
    "heat": ("வெப்பம்", "गर्मी"),
    "drought": ("வறட்சி", "सूखा"),
    "humidity": ("ஈரப்பதம்", "नमी"),
    "heavy rainfall": ("கனமழை", "भारी बारिश"),

    # greetings and relative time
    "Good morning": ("காலை வணக்கம்", "सुप्रभात"),
    "Good afternoon": ("மதிய வணக்கம்", "नमस्कार"),
    "Good evening": ("மாலை வணக்கம்", "शुभ संध्या"),
    "just now": ("இப்போதுதான்", "अभी-अभी"),
    "{n} min ago": ("{n} நிமிடம் முன்", "{n} मिनट पहले"),
    "{n} h ago": ("{n} மணி முன்", "{n} घंटे पहले"),
    "{n} d ago": ("{n} நாள் முன்", "{n} दिन पहले"),

    # shared components
    "Live · updates every 5 s": ("நேரலை · ஒவ்வொரு 5 விநாடிக்கும் புதுப்பிப்பு", "लाइव · हर 5 सेकंड में अपडेट"),
    "Reading at {time}": ("{time} அளவீடு", "{time} की रीडिंग"),
    "Collecting readings…": ("அளவீடுகள் சேகரிக்கப்படுகின்றன…", "रीडिंग जुटाई जा रही हैं…"),
    "No change": ("மாற்றம் இல்லை", "कोई बदलाव नहीं"),
    "First reading": ("முதல் அளவீடு", "पहली रीडिंग"),
    "{n} h gap": ("{n} மணி இடைவெளி", "{n} घंटे का अंतर"),
    "{n} d gap": ("{n} நாள் இடைவெளி", "{n} दिन का अंतर"),
    "Time": ("நேரம்", "समय"),

    # dashboard
    "Dry for {crop} · below {low}%": ("{crop} பயிருக்கு உலர்ந்த மண் · {low}% விடக் குறைவு",
                                       "{crop} के लिए सूखा · {low}% से कम"),
    "Too wet for {crop} · above {high}%": ("{crop} பயிருக்கு அதிக ஈரம் · {high}% விட அதிகம்",
                                            "{crop} के लिए बहुत गीला · {high}% से ज़्यादा"),
    "Ideal for {crop} · {low}–{high}%": ("{crop} பயிருக்கு ஏற்றது · {low}–{high}%",
                                          "{crop} के लिए आदर्श · {low}–{high}%"),
    "Heat stress · above {limit}°C": ("வெப்ப அழுத்தம் · {limit}°C விட அதிகம்", "गर्मी का तनाव · {limit}°C से ज़्यादा"),
    "Under {crop}'s {limit}°C limit": ("{crop} பயிரின் {limit}°C வரம்புக்குள்", "{crop} की {limit}°C सीमा के अंदर"),
    "Very humid · above {limit}%": ("அதிக ஈரப்பதம் · {limit}% விட அதிகம்", "बहुत नमी · {limit}% से ज़्यादा"),
    "Normal · up to {limit}%": ("இயல்பு · {limit}% வரை", "सामान्य · {limit}% तक"),
    "Heavy rain due · next 24 h": ("கனமழை வரலாம் · அடுத்த 24 மணி", "भारी बारिश संभव · अगले 24 घंटे"),
    "Rain due · next 24 h": ("மழை வரலாம் · அடுத்த 24 மணி", "बारिश संभव · अगले 24 घंटे"),
    "Little or no rain · 24 h": ("மழை குறைவு அல்லது இல்லை · 24 மணி", "बारिश कम या नहीं · 24 घंटे"),
    "{arrow} {value} since last": ("{arrow} {value} முன்பை விட", "पिछली से {arrow} {value}"),
    "Your <strong>{crop}</strong> zone is inside all of its limits.": (
        "உங்கள் <strong>{crop}</strong> பகுதி அனைத்து வரம்புகளுக்குள்ளும் உள்ளது.",
        "आपका <strong>{crop}</strong> क्षेत्र अपनी सभी सीमाओं के अंदर है।"),
    "{crops} needs attention.": ("{crops} பகுதிக்குக் கவனம் தேவை.", "{crops} पर ध्यान देने की ज़रूरत है।"),
    "{crops} need attention.": ("{crops} பகுதிகளுக்குக் கவனம் தேவை.", "{crops} पर ध्यान देने की ज़रूरत है।"),
    "Every crop zone looks healthy right now.": ("இப்போது எல்லாப் பயிர்ப் பகுதிகளும் நலமாக உள்ளன.",
                                                 "अभी सभी फसल क्षेत्र स्वस्थ दिख रहे हैं।"),
    "Your <strong>{crop}</strong> zone needs attention: {problems}.": (
        "உங்கள் <strong>{crop}</strong> பகுதிக்குக் கவனம் தேவை: {problems}.",
        "आपके <strong>{crop}</strong> क्षेत्र पर ध्यान दें: {problems}।"),
    "{day} · {crop} field": ("{day} · {crop} வயல்", "{day} · {crop} का खेत"),
    "Take a new reading": ("புதிய அளவீடு எடுக்கவும்", "नई रीडिंग लें"),
    "Within limits": ("வரம்புக்குள்", "सीमा के अंदर"),
    "selected": ("தேர்ந்தெடுக்கப்பட்டது", "चुना गया"),
    "Today's advisory": ("இன்றைய ஆலோசனை", "आज की सलाह"),
    "For your {crop} zone · {language}": ("உங்கள் {crop} பகுதிக்கு · {language}",
                                          "आपके {crop} क्षेत्र के लिए · {language}"),
    "All crop zones": ("அனைத்துப் பயிர்ப் பகுதிகள்", "सभी फसल क्षेत्र"),
    "Can't reach the field station": ("வயல் நிலையத்தை அணுக முடியவில்லை", "फ़ील्ड स्टेशन से संपर्क नहीं हो पा रहा"),
    "The dashboard couldn't get a sensor reading. Details: {error}": (
        "சென்சார் அளவீட்டைப் பெற முடியவில்லை. விவரம்: {error}",
        "सेंसर रीडिंग नहीं मिल सकी। विवरण: {error}"),
    "Field overview": ("வயல் மேலோட்டம்", "खेत का अवलोकन"),
    "Each crop zone is checked against its own limits using the latest reading.": (
        "சமீபத்திய அளவீட்டைக் கொண்டு ஒவ்வொரு பயிர்ப் பகுதியும் அதன் சொந்த வரம்புகளுடன் சரிபார்க்கப்படுகிறது.",
        "हर फसल क्षेत्र को ताज़ा रीडिंग से उसकी अपनी सीमाओं पर जाँचा जाता है।"),
    "{crop} zone: {status}.": ("{crop} பகுதி: {status}.", "{crop} क्षेत्र: {status}।"),
    "{crop} · plot {n}": ("{crop} · நிலம் {n}", "{crop} · प्लॉट {n}"),
    "Farmhouse": ("பண்ணை வீடு", "फ़ार्महाउस"),
    "Outlined zone = your selected crop": ("கோடிட்ட பகுதி = நீங்கள் தேர்ந்த பயிர்", "घिरा क्षेत्र = आपकी चुनी फसल"),

    # disease scanner
    "AI disease detection": ("AI நோய் கண்டறிதல்", "AI रोग पहचान"),
    "Photograph a single leaf in good light. The model checks it against 26 conditions across 5 crops "
    "and tells you what to do next.": (
        "நல்ல வெளிச்சத்தில் ஒரு இலையைப் புகைப்படம் எடுங்கள். 5 பயிர்களின் 26 நிலைகளுடன் மாடல் அதை ஒப்பிட்டு, "
        "அடுத்து என்ன செய்ய வேண்டும் என்று சொல்லும்.",
        "अच्छी रोशनी में एक पत्ती की फ़ोटो लें। मॉडल इसे 5 फसलों की 26 स्थितियों से मिलाकर बताएगा कि आगे क्या करना है।"),
    "Scanning…": ("ஸ்கேன் செய்கிறது…", "स्कैन हो रहा है…"),
    "Leaf photo": ("இலைப் புகைப்படம்", "पत्ती की फ़ोटो"),
    "Leaf photo to analyse": ("ஆய்வு செய்ய வேண்டிய இலைப் புகைப்படம்", "जाँच के लिए पत्ती की फ़ोटो"),
    "Capture": ("படம் எடுங்கள்", "फ़ोटो लें"),
    "Upload a sharp photo of one leaf, or take one with your phone camera.": (
        "ஒரு இலையின் தெளிவான புகைப்படத்தைப் பதிவேற்றுங்கள், அல்லது போன் கேமராவில் எடுங்கள்.",
        "एक पत्ती की साफ़ फ़ोटो अपलोड करें, या फ़ोन के कैमरे से लें।"),
    "Analyse": ("ஆய்வு", "जाँच"),
    "The model compares it with 26 known leaf conditions in seconds.": (
        "சில விநாடிகளில் 26 அறியப்பட்ட இலை நிலைகளுடன் மாடல் ஒப்பிடுகிறது.",
        "मॉडल कुछ ही सेकंड में इसे 26 जानी-पहचानी पत्ती की स्थितियों से मिलाता है।"),
    "Act": ("செயல்படுங்கள்", "कदम उठाएँ"),
    "See the likely condition, how sure the model is, and what to do next.": (
        "இலையின் நிலை, மாடலின் உறுதி, அடுத்து செய்ய வேண்டியது ஆகியவற்றைப் பாருங்கள்.",
        "संभावित स्थिति, मॉडल कितना पक्का है, और आगे क्या करना है, यह देखें।"),
    "Use daylight and avoid harsh shadows.": ("பகல் வெளிச்சத்தைப் பயன்படுத்துங்கள்; கடும் நிழலைத் தவிர்க்கவும்.",
                                              "दिन की रोशनी में फ़ोटो लें, गहरी छाया से बचें।"),
    "Fill the frame with a single leaf.": ("ஒரே இலை படம் முழுவதும் தெரியட்டும்.", "पूरे फ़्रेम में एक ही पत्ती रखें।"),
    "Hold steady so the veins are in focus.": ("நரம்புகள் தெளிவாகத் தெரிய கையை அசையாமல் வைத்திருங்கள்.",
                                               "हाथ स्थिर रखें ताकि पत्ती की नसें साफ़ दिखें।"),
    "How it works": ("எப்படி வேலை செய்கிறது", "यह कैसे काम करता है"),
    "Three steps from photo to advice.": ("புகைப்படத்திலிருந்து ஆலோசனை வரை மூன்று படிகள்.", "फ़ोटो से सलाह तक तीन कदम।"),
    "For a reliable result": ("நம்பகமான முடிவுக்கு", "भरोसेमंद नतीजे के लिए"),
    "Crops the model knows": ("மாடல் அறிந்த பயிர்கள்", "मॉडल जिन फसलों को पहचानता है"),
    "No disease signs found on this leaf.": ("இந்த இலையில் நோய் அறிகுறிகள் இல்லை.",
                                             "इस पत्ती पर रोग के कोई लक्षण नहीं मिले।"),
    "This leaf needs attention soon.": ("இந்த இலைக்கு விரைவில் கவனம் தேவை.", "इस पत्ती पर जल्द ध्यान देने की ज़रूरत है।"),
    "Signs of crop disease were found.": ("பயிர் நோயின் அறிகுறிகள் காணப்பட்டன.", "फसल रोग के लक्षण मिले हैं।"),
    "Healthy leaf": ("ஆரோக்கியமான இலை", "स्वस्थ पत्ती"),
    "Nutrient Deficiency": ("ஊட்டச்சத்துக் குறைபாடு", "पोषक तत्वों की कमी"),
    "Pest Infestation": ("பூச்சித் தாக்குதல்", "कीट प्रकोप"),
    "Disease": ("நோய்", "रोग"),
    "No close alternatives. The model strongly prefers this match.": (
        "நெருக்கமான மாற்று முடிவுகள் இல்லை. மாடல் இந்த முடிவையே உறுதியாகத் தேர்ந்தெடுக்கிறது.",
        "कोई करीबी विकल्प नहीं। मॉडल इसी नतीजे को साफ़ तौर पर चुनता है।"),
    "The model isn't sure about this photo": ("இந்தப் புகைப்படத்தைப் பற்றி மாடலுக்கு உறுதியில்லை",
                                              "मॉडल इस फ़ोटो को लेकर पक्का नहीं है"),
    "Treat this as a rough guess. Retake a closer, sharper photo of one leaf in daylight.": (
        "இதை ஒரு தோராயமான யூகமாகக் கருதுங்கள். பகல் வெளிச்சத்தில் ஒரு இலையை அருகில், தெளிவாக மீண்டும் படம் எடுங்கள்.",
        "इसे केवल अंदाज़ा समझें। दिन की रोशनी में एक पत्ती की पास से, साफ़ फ़ोटो फिर से लें।"),
    "Model confidence": ("மாடலின் உறுதி", "मॉडल का भरोसा"),
    "Model confidence {value} percent": ("மாடலின் உறுதி {value} சதவீதம்", "मॉडल का भरोसा {value} प्रतिशत"),
    "What to do": ("என்ன செய்ய வேண்டும்", "क्या करें"),
    "No recommendation available.": ("பரிந்துரை எதுவும் இல்லை.", "कोई सलाह उपलब्ध नहीं।"),
    "Other possibilities": ("பிற சாத்தியங்கள்", "अन्य संभावनाएँ"),
    "AI prediction is an initial indication, not a confirmed field diagnosis.": (
        "AI கணிப்பு ஒரு ஆரம்பக் குறிப்பு மட்டுமே; உறுதிசெய்யப்பட்ட வயல் கண்டறிதல் அல்ல.",
        "AI का अनुमान सिर्फ़ शुरुआती संकेत है, खेत में पक्की जाँच नहीं।"),
    "Upload a photo or use your camera.": ("புகைப்படத்தைப் பதிவேற்றுங்கள் அல்லது கேமராவைப் பயன்படுத்துங்கள்.",
                                           "फ़ोटो अपलोड करें या कैमरा इस्तेमाल करें।"),
    "Image source": ("படத்தின் மூலம்", "फ़ोटो का स्रोत"),
    "Upload a photo": ("புகைப்படம் பதிவேற்று", "फ़ोटो अपलोड करें"),
    "Use camera": ("கேமராவைப் பயன்படுத்து", "कैमरा इस्तेमाल करें"),
    "Take a photo of one leaf": ("ஒரு இலையைப் படம் எடுங்கள்", "एक पत्ती की फ़ोटो लें"),
    "Choose a leaf photo": ("இலைப் புகைப்படத்தைத் தேர்ந்தெடுங்கள்", "पत्ती की फ़ोटो चुनें"),
    "Can't read this image": ("இந்தப் படத்தைப் படிக்க முடியவில்லை", "यह फ़ोटो पढ़ी नहीं जा सकी"),
    "Upload a valid JPG, PNG or WebP photo.": ("சரியான JPG, PNG அல்லது WebP புகைப்படத்தைப் பதிவேற்றுங்கள்.",
                                               "सही JPG, PNG या WebP फ़ोटो अपलोड करें।"),
    "Scan this leaf": ("இந்த இலையை ஸ்கேன் செய்யவும்", "इस पत्ती को स्कैन करें"),
    "The scan didn't finish": ("ஸ்கேன் முடியவில்லை", "स्कैन पूरा नहीं हुआ"),
    "Saved to diagnosis history — view all scans": ("கண்டறிதல் வரலாற்றில் சேமிக்கப்பட்டது — அனைத்து ஸ்கேன்களையும் பாருங்கள்",
                                                     "जाँच इतिहास में सहेजा गया — सभी स्कैन देखें"),
    "Your crop appears healthy. Continue regular monitoring and maintain proper irrigation and crop care.": (
        "உங்கள் பயிர் ஆரோக்கியமாகத் தெரிகிறது. தொடர்ந்து கண்காணித்து, சரியான நீர்ப்பாசனமும் பயிர்ப் பராமரிப்பும் செய்யுங்கள்.",
        "आपकी फसल स्वस्थ दिख रही है। नियमित निगरानी जारी रखें और सही सिंचाई व देखभाल करते रहें।"),
    "Possible nutrient deficiency detected. Check soil health and conduct a soil test before applying "
    "suitable fertilizer.": (
        "ஊட்டச்சத்துக் குறைபாடு இருக்கலாம். பொருத்தமான உரம் இடுவதற்கு முன் மண் ஆரோக்கியத்தைச் சரிபார்த்து "
        "மண் பரிசோதனை செய்யுங்கள்.",
        "पोषक तत्वों की कमी हो सकती है। सही खाद डालने से पहले मिट्टी की सेहत देखें और मिट्टी की जाँच कराएँ।"),
    "Possible spider mite infestation detected. Inspect the underside of leaves and seek locally approved "
    "pest-control guidance.": (
        "சிலந்திப் பேன் தாக்குதல் இருக்கலாம். இலைகளின் அடிப்பகுதியைப் பரிசோதித்து, உள்ளூரில் அங்கீகரிக்கப்பட்ட "
        "பூச்சிக் கட்டுப்பாட்டு ஆலோசனையைப் பெறுங்கள்.",
        "मकड़ी कीट (स्पाइडर माइट) का प्रकोप हो सकता है। पत्तियों के नीचे की तरफ़ जाँचें और स्थानीय रूप से "
        "स्वीकृत कीट-नियंत्रण सलाह लें।"),
    "Possible crop disease detected. Remove severely affected plant material where appropriate, avoid wetting "
    "leaves during irrigation, and seek crop-specific disease management advice.": (
        "பயிர் நோய் இருக்கலாம். கடுமையாகப் பாதிக்கப்பட்ட பகுதிகளை முடிந்தவரை அகற்றுங்கள், நீர் பாய்ச்சும்போது "
        "இலைகளை நனைக்காதீர்கள், இந்தப் பயிருக்கான நோய் மேலாண்மை ஆலோசனையைப் பெறுங்கள்.",
        "फसल रोग हो सकता है। जहाँ ठीक लगे, बुरी तरह प्रभावित हिस्से हटा दें, सिंचाई में पत्तियों को गीला न करें, "
        "और इस फसल के लिए रोग-प्रबंधन सलाह लें।"),

    # leaf conditions the model knows
    "Early leaf spot": ("ஆரம்ப இலைப்புள்ளி நோய்", "अगेती पत्ती धब्बा"),
    "Late leaf spot": ("பிந்தைய இலைப்புள்ளி நோய்", "पछेती पत्ती धब्बा"),
    "Nutrition deficiency": ("ஊட்டச்சத்துக் குறைபாடு", "पोषण की कमी"),
    "Rust": ("துரு நோய்", "रतुआ (रस्ट)"),
    "Bacterial spot": ("பாக்டீரியா புள்ளி நோய்", "जीवाणु धब्बा"),
    "Early blight": ("ஆரம்பக் கருகல் நோய்", "अगेती झुलसा"),
    "Late blight": ("பிந்தைய கருகல் நோய்", "पछेती झुलसा"),
    "Bacterial leaf blight": ("பாக்டீரியா இலைக் கருகல் நோய்", "जीवाणु पत्ती झुलसा"),
    "Brown spot": ("பழுப்புப் புள்ளி நோய்", "भूरा धब्बा"),
    "Leaf blast": ("இலைக் குலைநோய்", "पत्ती ब्लास्ट (झोंका)"),
    "Leaf scald": ("இலைச் சுருள் கருகல்", "पत्ती झुलसन (स्काल्ड)"),
    "Sheath blight": ("இலையுறைக் கருகல் நோய்", "आवरण झुलसा (शीथ ब्लाइट)"),
    "Leaf mold": ("இலைப் பூஞ்சை நோய்", "पत्ती फफूंद"),
    "Septoria leaf spot": ("செப்டோரியா இலைப்புள்ளி நோய்", "सेप्टोरिया पत्ती धब्बा"),
    "Spider mites (two-spotted)": ("சிலந்திப் பேன் (இரு-புள்ளி)", "मकड़ी कीट (दो-धब्बेदार)"),
    "Target spot": ("இலக்குப் புள்ளி நோய்", "टारगेट धब्बा"),
    "Yellow leaf curl virus": ("மஞ்சள் இலைச்சுருள் வைரஸ்", "पीला पत्ती मोड़क वायरस"),
    "Mosaic virus": ("தேமல் வைரஸ்", "मोज़ेक वायरस"),

    # diagnosis history
    "Diagnosis history": ("கண்டறிதல் வரலாறு", "जाँच इतिहास"),
    "Every leaf the model has checked, what it found and how sure it was.": (
        "மாடல் சோதித்த ஒவ்வொரு இலையும், அது கண்டதும், அது எவ்வளவு உறுதியாக இருந்தது என்பதும்.",
        "मॉडल ने जाँची हर पत्ती, उसमें क्या मिला और मॉडल कितना पक्का था।"),
    "Can't load the diagnosis history": ("கண்டறிதல் வரலாற்றை ஏற்ற முடியவில்லை", "जाँच इतिहास लोड नहीं हो सका"),
    "No scans yet": ("இன்னும் ஸ்கேன் எதுவும் இல்லை", "अभी तक कोई स्कैन नहीं"),
    "Scan your first leaf and every result will be kept here.": (
        "உங்கள் முதல் இலையை ஸ்கேன் செய்யுங்கள்; ஒவ்வொரு முடிவும் இங்கே சேமிக்கப்படும்.",
        "अपनी पहली पत्ती स्कैन करें, हर नतीजा यहाँ सहेजा जाएगा।"),
    "Scan a leaf": ("இலையை ஸ்கேன் செய்யவும்", "पत्ती स्कैन करें"),
    "Search findings": ("முடிவுகளைத் தேடு", "नतीजे खोजें"),
    "Search by crop or condition, e.g. rust": ("பயிர் அல்லது நோய் மூலம் தேடுங்கள், எ.கா. துரு",
                                               "फसल या रोग से खोजें, जैसे रतुआ"),
    "Health": ("ஆரோக்கியம்", "स्वास्थ्य"),
    "No scans match these filters": ("இந்த வடிகட்டிகளுக்குப் பொருந்தும் ஸ்கேன் இல்லை", "इन फ़िल्टर से कोई स्कैन मेल नहीं खाता"),
    "Clear the search or pick another health status.": ("தேடலை அழிக்கவும் அல்லது வேறு ஆரோக்கிய நிலையைத் தேர்ந்தெடுக்கவும்.",
                                                        "खोज हटाएँ या कोई और स्वास्थ्य स्थिति चुनें।"),
    "None found": ("எதுவும் இல்லை", "कोई नहीं मिला"),
    "No scan showed a problem": ("எந்த ஸ்கேனிலும் பிரச்சினை இல்லை", "किसी स्कैन में समस्या नहीं मिली"),
    "{n} of {total} scans with a problem": ("பிரச்சினை உள்ள {total} ஸ்கேன்களில் {n}", "समस्या वाले {total} स्कैन में से {n}"),
    "Scans": ("ஸ்கேன்கள்", "स्कैन"),
    "of {n} in total": ("மொத்தம் {n} இல்", "कुल {n} में से"),
    "Healthy leaves": ("ஆரோக்கியமான இலைகள்", "स्वस्थ पत्तियाँ"),
    "{n} of {total} scans": ("{total} ஸ்கேன்களில் {n}", "{total} स्कैन में से {n}"),
    "Most frequent problem": ("அடிக்கடி வரும் பிரச்சினை", "सबसे आम समस्या"),
    "Average confidence": ("சராசரி உறுதி", "औसत भरोसा"),
    "How sure the model was": ("மாடல் எவ்வளவு உறுதியாக இருந்தது", "मॉडल कितना पक्का था"),
    "Other findings": ("பிற முடிவுகள்", "अन्य नतीजे"),
    "What the model found": ("மாடல் கண்டவை", "मॉडल को क्या मिला"),
    "Scans per finding, most frequent first.": ("ஒவ்வொரு முடிவுக்கும் ஸ்கேன்கள், அதிகம் உள்ளவை முதலில்.",
                                                "हर नतीजे के स्कैन, सबसे ज़्यादा वाले पहले।"),
    "Health split": ("ஆரோக்கியப் பகிர்வு", "स्वास्थ्य बँटवारा"),
    "Share of scans in each health status.": ("ஒவ்வொரு ஆரோக்கிய நிலையிலும் உள்ள ஸ்கேன்களின் பங்கு.",
                                              "हर स्वास्थ्य स्थिति में स्कैन का हिस्सा।"),
    "{status}: {n} scans ({share}%)": ("{status}: {n} ஸ்கேன்கள் ({share}%)", "{status}: {n} स्कैन ({share}%)"),
    "Health split of scans": ("ஸ்கேன்களின் ஆரோக்கியப் பகிர்வு", "स्कैन का स्वास्थ्य बँटवारा"),
    "All scans": ("அனைத்து ஸ்கேன்களும்", "सभी स्कैन"),
    "{n} scans, newest first.": ("{n} ஸ்கேன்கள், புதியவை முதலில்.", "{n} स्कैन, नए पहले।"),
    "Scanned": ("ஸ்கேன் நேரம்", "स्कैन का समय"),
    "Condition": ("நிலை", "स्थिति"),
    "Confidence": ("உறுதி", "भरोसा"),
    "Photo file": ("புகைப்படக் கோப்பு", "फ़ोटो फ़ाइल"),
    "Finding": ("முடிவு", "नतीजा"),

    # environmental risks
    "Environmental risks": ("சுற்றுச்சூழல் அபாயங்கள்", "पर्यावरणीय खतरे"),
    "How heat, dry soil, humidity and heavy rain threaten the field right now, measured against fixed "
    "risk thresholds.": (
        "வெப்பம், உலர்ந்த மண், ஈரப்பதம், கனமழை ஆகியவை இப்போது வயலுக்கு எவ்வளவு அபாயம் என்பதை நிலையான "
        "அபாய வரம்புகளுடன் அளவிடுகிறது.",
        "गर्मी, सूखी मिट्टी, नमी और भारी बारिश से अभी खेत को कितना खतरा है, तय सीमाओं के आधार पर।"),
    "Run a new analysis": ("புதிய ஆய்வு செய்யவும்", "नया विश्लेषण करें"),
    "Can't analyse the field right now": ("இப்போது வயலை ஆய்வு செய்ய முடியவில்லை", "अभी खेत का विश्लेषण नहीं हो सका"),
    "{n} of {total} factors are elevated: {names}.": ("{total} காரணிகளில் {n} அதிகரித்துள்ளன: {names}.",
                                                      "{total} में से {n} कारक बढ़े हुए हैं: {names}।"),
    "All {n} factors are within their normal ranges.": ("அனைத்து {n} காரணிகளும் இயல்பான வரம்பில் உள்ளன.",
                                                        "सभी {n} कारक सामान्य सीमा में हैं।"),
    "Overall risk: {level}": ("ஒட்டுமொத்த அபாயம்: {level}", "कुल खतरा: {level}"),
    "Moderate at {sign}{moderate}{unit} · high at {sign}{high}{unit}": (
        "{sign}{moderate}{unit} இல் மிதமானது · {sign}{high}{unit} இல் அதிகம்",
        "{sign}{moderate}{unit} पर मध्यम · {sign}{high}{unit} पर अधिक"),
    "{level} risk": ("{level} அபாயம்", "{level} खतरा"),
    "Analysed at {time}": ("{time} ஆய்வு", "{time} पर विश्लेषण"),
    "Risk factors": ("அபாயக் காரணிகள்", "खतरे के कारक"),
    "Each factor against its moderate and high thresholds.": ("ஒவ்வொரு காரணியும் அதன் மிதமான மற்றும் அதிக வரம்புகளுடன்.",
                                                              "हर कारक उसकी मध्यम और अधिक सीमा के सामने।"),
    "What this means": ("இதன் பொருள் என்ன", "इसका क्या मतलब है"),
    "Readings used": ("பயன்படுத்திய அளவீடுகள்", "इस्तेमाल हुई रीडिंग"),
    "Risk levels are based on simulated sensor readings and initial demonstration thresholds. They are not "
    "confirmed field warnings.": (
        "அபாய நிலைகள் உருவகப்படுத்தப்பட்ட சென்சார் அளவீடுகள் மற்றும் ஆரம்ப டெமோ வரம்புகளை அடிப்படையாகக் "
        "கொண்டவை. இவை உறுதிசெய்யப்பட்ட வயல் எச்சரிக்கைகள் அல்ல.",
        "खतरे के स्तर नकली सेंसर रीडिंग और शुरुआती डेमो सीमाओं पर आधारित हैं। ये खेत की पक्की चेतावनियाँ नहीं हैं।"),
    "Turn these risks into an action plan": ("இந்த அபாயங்களுக்கான செயல் திட்டத்தைப் பாருங்கள்",
                                              "इन खतरों से कार्य योजना बनाएँ"),
    "Immediate attention is recommended. Check the high-risk environmental conditions and take suitable "
    "protective measures.": (
        "உடனடி கவனம் தேவை. அதிக அபாயமுள்ள சூழல் நிலைகளைச் சரிபார்த்து, பொருத்தமான பாதுகாப்பு நடவடிக்கைகளை எடுங்கள்.",
        "तुरंत ध्यान दें। ज़्यादा खतरे वाली स्थितियों को जाँचें और सही बचाव के कदम उठाएँ।"),
    "Some environmental conditions need attention. Monitor your farm regularly and take preventive measures.": (
        "சில சூழல் நிலைகளுக்குக் கவனம் தேவை. உங்கள் பண்ணையைத் தொடர்ந்து கண்காணித்து, தடுப்பு நடவடிக்கைகளை எடுங்கள்.",
        "कुछ स्थितियों पर ध्यान देने की ज़रूरत है। खेत की नियमित निगरानी करें और बचाव के उपाय करें।"),
    "Environmental conditions are currently within the monitoring thresholds. Continue regular observation.": (
        "சூழல் நிலைகள் தற்போது கண்காணிப்பு வரம்புகளுக்குள் உள்ளன. வழக்கமான கண்காணிப்பைத் தொடருங்கள்.",
        "अभी सभी स्थितियाँ निगरानी की सीमा के अंदर हैं। नियमित निगरानी जारी रखें।"),
    # risk messages from the backend
    "Very high temperature detected. Crops may experience heat stress.": (
        "மிக அதிக வெப்பநிலை கண்டறியப்பட்டது. பயிர்களுக்கு வெப்ப அழுத்தம் ஏற்படலாம்.",
        "बहुत ज़्यादा तापमान मिला है। फसलों पर गर्मी का तनाव हो सकता है।"),
    "Soil moisture is very low. Crops may experience water stress.": (
        "மண் ஈரப்பதம் மிகக் குறைவு. பயிர்களுக்கு நீர்ப் பற்றாக்குறை ஏற்படலாம்.",
        "मिट्टी की नमी बहुत कम है। फसलों को पानी की कमी हो सकती है।"),
    "Very high humidity may increase the risk of fungal diseases.": (
        "மிக அதிக ஈரப்பதம் பூஞ்சை நோய் அபாயத்தை அதிகரிக்கலாம்.",
        "बहुत ज़्यादा नमी से फफूंद रोगों का खतरा बढ़ सकता है।"),
    "Heavy rainfall is forecast. Check field drainage and flood risk.": (
        "கனமழை முன்னறிவிக்கப்பட்டுள்ளது. வயல் வடிகால் மற்றும் வெள்ள அபாயத்தைச் சரிபார்க்கவும்.",
        "भारी बारिश का पूर्वानुमान है। खेत की जल निकासी और बाढ़ का खतरा जाँचें।"),
    "Temperature is elevated. Monitor crops for heat stress.": (
        "வெப்பநிலை அதிகரித்துள்ளது. பயிர்களில் வெப்ப அழுத்தத்தைக் கண்காணிக்கவும்.",
        "तापमान बढ़ा हुआ है। फसलों पर गर्मी के तनाव की निगरानी करें।"),
    "Temperature is within the normal monitoring range.": (
        "வெப்பநிலை இயல்பான கண்காணிப்பு வரம்பில் உள்ளது.", "तापमान सामान्य निगरानी सीमा में है।"),
    "Soil moisture is low. Monitor irrigation requirements.": (
        "மண் ஈரப்பதம் குறைவு. நீர்ப்பாசனத் தேவையைக் கண்காணிக்கவும்.",
        "मिट्टी की नमी कम है। सिंचाई की ज़रूरत पर नज़र रखें।"),
    "Soil moisture is within the normal monitoring range.": (
        "மண் ஈரப்பதம் இயல்பான கண்காணிப்பு வரம்பில் உள்ளது.", "मिट्टी की नमी सामान्य निगरानी सीमा में है।"),
    "Humidity is elevated. Monitor crops for disease symptoms.": (
        "ஈரப்பதம் அதிகரித்துள்ளது. பயிர்களில் நோய் அறிகுறிகளைக் கண்காணிக்கவும்.",
        "नमी बढ़ी हुई है। फसलों में रोग के लक्षणों पर नज़र रखें।"),
    "Humidity is within the normal monitoring range.": (
        "ஈரப்பதம் இயல்பான கண்காணிப்பு வரம்பில் உள்ளது.", "नमी सामान्य निगरानी सीमा में है।"),
    "Significant rainfall is forecast. Monitor field conditions.": (
        "குறிப்பிடத்தக்க மழை முன்னறிவிக்கப்பட்டுள்ளது. வயல் நிலையைக் கண்காணிக்கவும்.",
        "अच्छी-खासी बारिश का पूर्वानुमान है। खेत की स्थिति पर नज़र रखें।"),
    "No significant rainfall risk detected.": ("குறிப்பிடத்தக்க மழை அபாயம் இல்லை.", "बारिश का कोई बड़ा खतरा नहीं है।"),

    # farmer recommendations
    "Farmer recommendations": ("விவசாயி பரிந்துரைகள்", "किसान सलाह"),
    "Today's action plan, most urgent first. Tick off each step as you finish it.": (
        "இன்றைய செயல் திட்டம், அவசரமானவை முதலில். ஒவ்வொரு படியையும் முடித்ததும் குறியிடுங்கள்.",
        "आज की कार्य योजना, सबसे ज़रूरी पहले। हर कदम पूरा होने पर उस पर निशान लगाएँ।"),
    "Make a new plan": ("புதிய திட்டம் உருவாக்கவும்", "नई योजना बनाएँ"),
    "Can't build a plan right now": ("இப்போது திட்டம் உருவாக்க முடியவில்லை", "अभी योजना नहीं बन सकी"),
    "Today's plan": ("இன்றைய திட்டம்", "आज की योजना"),
    "Made at {time} from the latest reading.": ("சமீபத்திய அளவீட்டிலிருந்து {time} க்கு உருவாக்கப்பட்டது.",
                                                "ताज़ा रीडिंग से {time} पर बनी।"),
    "of {n} done": ("/ {n} முடிந்தது", "/ {n} पूरे"),
    "{urgent} urgent · {rest} to watch or routine": ("{urgent} அவசரம் · {rest} கண்காணிப்பு அல்லது வழக்கம்",
                                                     "{urgent} ज़रूरी · {rest} निगरानी या नियमित"),
    "Conditions behind this plan": ("இந்தத் திட்டத்தின் அடிப்படை நிலைகள்", "इस योजना के पीछे की स्थितियाँ"),
    "Mark as done": ("முடிந்ததாகக் குறி", "पूरा हुआ"),
    "General guidance": ("பொது வழிகாட்டுதல்", "सामान्य मार्गदर्शन"),
    "These recommendations are generated using simulated sensor readings and demonstration thresholds. "
    "Verify field conditions before taking farming actions.": (
        "இந்தப் பரிந்துரைகள் உருவகப்படுத்தப்பட்ட சென்சார் அளவீடுகள் மற்றும் டெமோ வரம்புகளைக் கொண்டு "
        "உருவாக்கப்பட்டவை. விவசாய நடவடிக்கை எடுக்கும் முன் வயல் நிலையைச் சரிபார்க்கவும்.",
        "ये सलाह नकली सेंसर रीडिंग और डेमो सीमाओं से बनी हैं। खेती का कोई कदम उठाने से पहले खेत की स्थिति जाँच लें।"),
    "One or more environmental risks are high. Prioritise protective actions and inspect your field conditions.": (
        "ஒன்று அல்லது அதற்கு மேற்பட்ட அபாயங்கள் அதிகமாக உள்ளன. பாதுகாப்பு நடவடிக்கைகளுக்கு முன்னுரிமை கொடுத்து "
        "வயலைப் பரிசோதியுங்கள்.",
        "एक या अधिक खतरे ज़्यादा हैं। बचाव के कदमों को पहले रखें और खेत की स्थिति जाँचें।"),
    "Some environmental conditions need attention. Follow the recommendations and monitor your farm.": (
        "சில சூழல் நிலைகளுக்குக் கவனம் தேவை. பரிந்துரைகளைப் பின்பற்றி உங்கள் பண்ணையைக் கண்காணியுங்கள்.",
        "कुछ स्थितियों पर ध्यान देने की ज़रूरत है। सलाह मानें और खेत की निगरानी करें।"),
    # recommendation texts from the backend
    "High temperature detected. Monitor crops during the hottest hours, maintain suitable soil moisture, and "
    "consider mulching to reduce soil water loss.": (
        "அதிக வெப்பநிலை கண்டறியப்பட்டது. வெயில் அதிகமான நேரங்களில் பயிர்களைக் கண்காணியுங்கள், மண் ஈரப்பதத்தைச் "
        "சரியாகப் பராமரியுங்கள், மண்ணின் நீர் இழப்பைக் குறைக்க மூடாக்கு இடுவதைப் பரிசீலியுங்கள்.",
        "ज़्यादा तापमान मिला है। सबसे गर्म घंटों में फसलों पर नज़र रखें, मिट्टी में सही नमी बनाए रखें, और "
        "पानी की कमी घटाने के लिए मल्चिंग पर विचार करें।"),
    "Temperature is increasing. Monitor crop leaves for heat stress and check irrigation requirements.": (
        "வெப்பநிலை உயர்கிறது. பயிர் இலைகளில் வெப்ப அழுத்தத்தைக் கண்காணித்து, நீர்ப்பாசனத் தேவையைச் சரிபார்க்கவும்.",
        "तापमान बढ़ रहा है। पत्तियों पर गर्मी के तनाव पर नज़र रखें और सिंचाई की ज़रूरत जाँचें।"),
    "Temperature is within the monitoring range. Continue regular crop observation.": (
        "வெப்பநிலை கண்காணிப்பு வரம்பில் உள்ளது. வழக்கமான பயிர்க் கண்காணிப்பைத் தொடருங்கள்.",
        "तापमान निगरानी सीमा में है। फसल की नियमित देखरेख जारी रखें।"),
    "Very low soil moisture detected. Inspect the soil and provide irrigation according to crop requirements "
    "and soil conditions.": (
        "மண் ஈரப்பதம் மிகக் குறைவாக உள்ளது. மண்ணைப் பரிசோதித்து, பயிர்த் தேவை மற்றும் மண் நிலைக்கு ஏற்ப நீர் பாய்ச்சுங்கள்.",
        "मिट्टी की नमी बहुत कम है। मिट्टी जाँचें और फसल की ज़रूरत व मिट्टी की हालत के हिसाब से सिंचाई करें।"),
    "Soil moisture is decreasing. Check the root-zone moisture and plan irrigation if required.": (
        "மண் ஈரப்பதம் குறைந்து வருகிறது. வேர்ப் பகுதியின் ஈரத்தைச் சரிபார்த்து, தேவைப்பட்டால் நீர்ப்பாசனத்தைத் திட்டமிடுங்கள்.",
        "मिट्टी की नमी घट रही है। जड़ों के पास की नमी जाँचें और ज़रूरत हो तो सिंचाई की योजना बनाएँ।"),
    "Soil moisture is within the monitoring range. Continue checking soil conditions.": (
        "மண் ஈரப்பதம் கண்காணிப்பு வரம்பில் உள்ளது. மண் நிலையைத் தொடர்ந்து சரிபார்க்கவும்.",
        "मिट्टी की नमी निगरानी सीमा में है। मिट्टी की हालत जाँचते रहें।"),
    "Very high humidity detected. Inspect leaves for fungal symptoms, improve airflow where possible, and "
    "avoid unnecessary overhead irrigation.": (
        "மிக அதிக ஈரப்பதம் கண்டறியப்பட்டது. இலைகளில் பூஞ்சை அறிகுறிகளைப் பரிசோதியுங்கள், முடிந்த இடங்களில் "
        "காற்றோட்டத்தை மேம்படுத்துங்கள், தேவையற்ற மேல்நிலைத் தெளிப்பு நீர்ப்பாசனத்தைத் தவிர்க்கவும்.",
        "बहुत ज़्यादा नमी मिली है। पत्तियों पर फफूंद के लक्षण जाँचें, जहाँ हो सके हवा का बहाव बढ़ाएँ, और "
        "बेवजह ऊपर से छिड़काव वाली सिंचाई न करें।"),
    "Humidity is elevated. Monitor crops for leaf spots and other possible disease symptoms.": (
        "ஈரப்பதம் அதிகரித்துள்ளது. இலைப்புள்ளிகள் மற்றும் பிற நோய் அறிகுறிகளுக்காகப் பயிர்களைக் கண்காணியுங்கள்.",
        "नमी बढ़ी हुई है। पत्तियों पर धब्बों और रोग के दूसरे लक्षणों पर नज़र रखें।"),
    "Humidity is within the monitoring range. Continue regular crop health monitoring.": (
        "ஈரப்பதம் கண்காணிப்பு வரம்பில் உள்ளது. வழக்கமான பயிர் ஆரோக்கியக் கண்காணிப்பைத் தொடருங்கள்.",
        "नमी निगरानी सीमा में है। फसल स्वास्थ्य की नियमित निगरानी जारी रखें।"),
    "Heavy rainfall is forecast. Check drainage channels, protect vulnerable areas, and avoid unnecessary "
    "irrigation. Monitor fields for waterlogging.": (
        "கனமழை முன்னறிவிக்கப்பட்டுள்ளது. வடிகால் வாய்க்கால்களைச் சரிபார்த்து, பாதிக்கக்கூடிய பகுதிகளைப் பாதுகாத்து, "
        "தேவையற்ற நீர்ப்பாசனத்தைத் தவிர்க்கவும். வயலில் நீர் தேங்குவதைக் கண்காணிக்கவும்.",
        "भारी बारिश का पूर्वानुमान है। नालियाँ जाँचें, कमज़ोर हिस्सों को बचाएँ और बेवजह सिंचाई न करें। "
        "खेत में जलभराव पर नज़र रखें।"),
    "Significant rainfall is forecast. Check field drainage and monitor soil water levels.": (
        "குறிப்பிடத்தக்க மழை முன்னறிவிக்கப்பட்டுள்ளது. வயல் வடிகாலைச் சரிபார்த்து, மண்ணின் நீர் அளவைக் கண்காணிக்கவும்.",
        "अच्छी-खासी बारिश का पूर्वानुमान है। खेत की जल निकासी जाँचें और मिट्टी में पानी के स्तर पर नज़र रखें।"),
    "No significant rainfall risk detected. Continue normal field monitoring.": (
        "குறிப்பிடத்தக்க மழை அபாயம் இல்லை. வழக்கமான வயல் கண்காணிப்பைத் தொடருங்கள்.",
        "बारिश का कोई बड़ा खतरा नहीं है। खेत की सामान्य निगरानी जारी रखें।"),

    # sensor analytics
    "Sensor analytics": ("சென்சார் பகுப்பாய்வு", "सेंसर विश्लेषण"),
    "Every reading from the field station, charted against your crop's limits, with the complete sensor "
    "log below.": (
        "வயல் நிலையத்தின் ஒவ்வொரு அளவீடும் உங்கள் பயிரின் வரம்புகளுடன் வரைபடமாக, கீழே முழு சென்சார் பதிவுடன்.",
        "फ़ील्ड स्टेशन की हर रीडिंग, आपकी फसल की सीमाओं के साथ चार्ट में, और नीचे पूरा सेंसर रिकॉर्ड।"),
    "Show the last": ("கடைசி அளவீடுகள்", "पिछली रीडिंग दिखाएँ"),
    "{n} readings": ("{n} அளவீடுகள்", "{n} रीडिंग"),
    "A new reading is logged on each visit": ("ஒவ்வொரு வருகையிலும் புதிய அளவீடு பதிவாகிறது",
                                              "हर बार खोलने पर नई रीडिंग दर्ज होती है"),
    "No change since the last reading": ("மாற்றம் இல்லை", "कोई बदलाव नहीं"),
    "{arrow} {value} since the last reading": ("{arrow} {value} முன்பை விட", "पिछली से {arrow} {value}"),
    "{change} · range {lo}–{hi}": ("{change} · வரம்பு {lo}–{hi}", "{change} · दायरा {lo}–{hi}"),
    "Can't load sensor history": ("சென்சார் வரலாற்றை ஏற்ற முடியவில்லை", "सेंसर इतिहास लोड नहीं हो सका"),
    "No readings yet": ("இன்னும் அளவீடுகள் இல்லை", "अभी तक कोई रीडिंग नहीं"),
    "Open the Dashboard or turn on the live sensor feed to start logging readings.": (
        "அளவீடுகளைப் பதிவுசெய்யத் தொடங்க முகப்பைத் திறக்கவும் அல்லது நேரடி சென்சார் தரவை இயக்கவும்.",
        "रीडिंग दर्ज करना शुरू करने के लिए डैशबोर्ड खोलें या लाइव सेंसर डेटा चालू करें।"),
    "Soil moisture history": ("மண் ஈரப்பத வரலாறு", "मिट्टी की नमी का इतिहास"),
    "Shaded band: ideal range for {crop}.": ("நிழலிட்ட பட்டை: {crop} பயிருக்கு ஏற்ற வரம்பு.",
                                             "छायांकित पट्टी: {crop} के लिए आदर्श दायरा।"),
    "Ideal for {crop} {low}–{high}%": ("{crop} பயிருக்கு ஏற்றது {low}–{high}%", "{crop} के लिए आदर्श {low}–{high}%"),
    "Temperature history": ("வெப்பநிலை வரலாறு", "तापमान का इतिहास"),
    "Dashed line: heat-stress limit for {crop}.": ("புள்ளிக்கோடு: {crop} பயிரின் வெப்ப அழுத்த வரம்பு.",
                                                   "डैश वाली रेखा: {crop} के लिए गर्मी के तनाव की सीमा।"),
    "Heat stress above {limit}°C": ("{limit}°C க்கு மேல் வெப்ப அழுத்தம்", "{limit}°C से ऊपर गर्मी का तनाव"),
    "Humidity history": ("ஈரப்பத வரலாறு", "नमी का इतिहास"),
    "Dashed line: above this, with mild temperatures, fungal disease is more likely.": (
        "புள்ளிக்கோடு: இதற்கு மேல், மிதமான வெப்பநிலையில் பூஞ்சை நோய் வர வாய்ப்பு அதிகம்.",
        "डैश वाली रेखा: इसके ऊपर, हल्के तापमान में फफूंद रोग की संभावना बढ़ती है।"),
    "Disease-friendly above {limit}%": ("{limit}% க்கு மேல் நோய் பரவ ஏற்றது", "{limit}% से ऊपर रोग के अनुकूल"),
    "Rain forecast history": ("மழை முன்னறிவிப்பு வரலாறு", "बारिश पूर्वानुमान का इतिहास"),
    "Forecast rain for the next 24 hours at each reading.": ("ஒவ்வொரு அளவீட்டிலும் அடுத்த 24 மணி நேர மழை முன்னறிவிப்பு.",
                                                             "हर रीडिंग पर अगले 24 घंटे की बारिश का पूर्वानुमान।"),
    "{mm} mm+: hold irrigation of dry soil": ("{mm} mm+: உலர்ந்த மண்ணுக்கும் நீர் பாய்ச்சுவதை நிறுத்தி வைக்கவும்",
                                              "{mm} mm+: सूखी मिट्टी की सिंचाई भी रोकें"),
    "{mm} mm+: heavy rain": ("{mm} mm+: கனமழை", "{mm} mm+: भारी बारिश"),
    "Latest {value} {unit}": ("சமீபத்தியது {value} {unit}", "ताज़ा {value} {unit}"),
    "Complete sensor records": ("முழு சென்சார் பதிவுகள்", "पूरा सेंसर रिकॉर्ड"),
    "{n} readings, newest first.": ("{n} அளவீடுகள், புதியவை முதலில்.", "{n} रीडिंग, नई पहले।"),
    "Download CSV": ("CSV பதிவிறக்கு", "CSV डाउनलोड करें"),
    "Alerts": ("எச்சரிக்கைகள்", "चेतावनियाँ"),
}
