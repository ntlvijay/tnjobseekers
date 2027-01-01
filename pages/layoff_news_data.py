"""Bilingual (EN + Tamil) Layoff News & Company Briefings for Tamil Nadu & India job seekers.

Editorial standard: Clear, factual Indian newsroom reporting grounded in documented industry
restructuring events, company quarterly disclosures, Tamil Nadu industrial corridors, and
official Indian labour/EPFO statutes. Every article includes explicit sources and official
references for reader transparency and E-E-A-T trust. Independent career reporting — not
official company statements or legal advice.
"""

from datetime import date

NEWS_CATEGORIES = (
    ("all", "All News", "அனைத்துச் செய்திகள்"),
    ("it-services", "IT Services & MNCs", "IT நிறுவனங்கள்"),
    ("tech-startups", "Tech & Startups", "டெக் & ஸ்டார்ட்அப்"),
    ("tn-local", "Tamil Nadu Local", "தமிழ்நாடு உள்ளூர்"),
    ("rights-policy", "Labour & PF Rules", "சட்டம் & PF விதிகள்"),
)

_TA_MONTHS = {
    1: "ஜன",
    2: "பிப்",
    3: "மார்",
    4: "ஏப்",
    5: "மே",
    6: "ஜூன்",
    7: "ஜூலை",
    8: "ஆக",
    9: "செப்",
    10: "அக்",
    11: "நவ",
    12: "டிச",
}


def format_news_date(iso_date: str, lang: str = "en") -> str:
    """Format YYYY-MM-DD into a clean newsroom date (e.g. '20 Dec 2026' or '20 டிச 2026')."""
    try:
        dt = date.fromisoformat(iso_date)
    except ValueError:
        return iso_date
    if lang == "ta":
        return f"{dt.day} {_TA_MONTHS[dt.month]} {dt.year}"
    return dt.strftime("%d %b %Y").lstrip("0")


LAYOFF_NEWS = (
    {
        "slug": "india-startup-layoffs-2026-recap-ai-restructuring",
        "category": "tech-startups",
        "cat_en": "Tech & Startups",
        "cat_ta": "டெக் & ஸ்டார்ட்அப்",
        "company": "India Startups · 2026 Recap",
        "dateline_en": "Bengaluru / Chennai",
        "dateline_ta": "பெங்களூரு / சென்னை",
        "published": "2026-12-31",
        "read_mins": 5,
        "title_en": "2026 India startup layoffs recap: Nearly 6,400 roles cut across 49 startups as AI reshapes hiring",
        "title_ta": "2026 இந்திய ஸ்டார்ட்அப் பணிநீக்க அறிக்கை: 49 நிறுவனங்களில் 6,400 பணியிழப்பு — AI மாற்றம் என்ன சொல்கிறது?",
        "summary_en": "Indian startups cut nearly 6,400 jobs across 49 companies in 2026, down from ~9,000 in 2025, as restructuring shifted from cash crunches to AI automation.",
        "summary_ta": "2026-இல் 49 இந்திய ஸ்டார்ட்அப்களில் சுமார் 6,400 பணியிடங்கள் குறைக்கப்பட்டன; நிதிப் பற்றாக்குறையை விட AI ஆட்டோமேஷன் மற்றும் மறுசீரமைப்பே முக்கியக் காரணமாக மாறியுள்ளது.",
        "takeaway_en": "Fewer total cuts do not mean easier hiring: entry-level tech hiring fell 15–20% and mid-level staff (4–10 yrs) faced the sharpest squeeze, so protect your dues and focus on hands-on skills.",
        "takeaway_ta": "மொத்தப் பணிநீக்க எண்ணிக்கை குறைந்தாலும் வேலை வாய்ப்பு எளிதாகவில்லை — புதிய பட்டதாரி ஆளெடுப்பு 15–20% குறைந்துள்ளது; 4–10 ஆண்டு அனுபவமுள்ளவர்களும் சவாலைச் சந்தித்ததால் ஆவணப் பாதுகாப்பும் நேரடி திறன் மேம்பாடும் அவசியம்.",
        "sections": (
            {
                "h_en": "The 2026 numbers: Fewer raw cuts than 2025, but a deeper structural shift",
                "h_ta": "2026 புள்ளிவிவரம்: 2025-ஐ விட எண்ணிக்கை குறைவு, ஆனால் மாற்றம் ஆழமானது",
                "p_en": (
                    "According to year-end data compiled by executive search firm Longhouse and reported by The Economic Times, Indian startups cut nearly 6,400 roles across 49 companies during 2026 — lower than the roughly 9,000 layoffs across 40+ startups recorded in 2025.\n\n"
                    "The bigger story, however, is why the cuts happened. Earlier waves were largely forced by funding freezes, cash crunches, and sudden regulatory shocks. Throughout 2026, startup restructuring — including efficiency and AI-linked trims reported at companies such as Livspace, Flipkart, Swiggy Instamart, GoKwik, and Acko — reflected permanent operating-model changes rather than temporary fundraising pauses."
                ),
                "p_ta": (
                    "திறன் ஆலோசனை நிறுவனமான Longhouse தொகுத்து The Economic Times வெளியிட்ட ஆண்டு இறுதித் தகவலின்படி, 2026-இல் 49 இந்திய ஸ்டார்ட்அப் நிறுவனங்களில் சுமார் 6,400 பணியிடங்கள் குறைக்கப்பட்டன. இது 2025-இல் 40-க்கும் மேற்பட்ட ஸ்டார்ட்அப்களில் நடந்த சுமார் 9,000 பணிநீக்கங்களை விட எண்ணிக்கையில் குறைவானது.\n\n"
                    "ஆனால் இந்த ஆண்டு பணிநீக்கத்திற்கான காரணம் மாறிவிட்டது. முன்பு முதலீட்டுப் பற்றாக்குறை மற்றும் நிதி நெருக்கடியே முக்கியக் காரணமாக இருந்தது. 2026-இல் Livspace, Flipkart, Swiggy Instamart, GoKwik, Acko போன்ற நிறுவனங்களில் பதிவான ஆள்குறைப்புகள் தற்காலிக நிதித் தடையால் அல்லாமல், AI ஆட்டோமேஷன் மற்றும் நிரந்தரச் செயல்பாட்டு மாற்றங்களால் நடந்தன."
                ),
            },
            {
                "h_en": "Fresher hiring down 15–20% and mid-level squeeze (4–10 years)",
                "h_ta": "புதிய பட்டதாரி ஆளெடுப்பு 15–20% சரிவு & 4–10 ஆண்டு அனுபவத்தினருக்கு அழுத்தம்",
                "p_en": (
                    "Staffing data from the same review highlights two clear pressure points for Tamil Nadu graduates and Bengaluru/Chennai tech workers. First, entry-level technology hiring dropped by roughly 15% to 20% compared to 2025 as routine coding, manual QA testing, basic data reporting, and L1 support workflows were increasingly automated.\n\n"
                    "Second, mid-level professionals with 4 to 10 years of experience bore a major share of restructuring where layers of middle management or non-hands-on coordination shrank. At the same time, active demand stayed strong for applied AI workflows, cloud engineering, data infrastructure, cybersecurity, and hands-on product roles across Bengaluru, Chennai GCCs, and Coimbatore."
                ),
                "p_ta": (
                    "தமிழ்நாடு பட்டதாரிகள் மற்றும் சென்னை, பெங்களூரு தொழில்நுட்ப ஊழியர்களுக்கு இரண்டு முக்கிய அழுத்தங்கள் இந்த ஆய்வில் தெளிவாகத் தெரிகின்றன. முதலாவதாக, வழக்கமான கோடிங், மேனுவல் டெஸ்டிங், அடிப்படை டேட்டா அறிக்கை மற்றும் L1 சப்போர்ட் பணிகளை AI எளிதாக்கியதால், 2025-ஐ விட 2026-இல் புதிய பட்டதாரி (Fresher) டெக் ஆளெடுப்பு சுமார் 15% முதல் 20% வரை குறைந்துள்ளது.\n\n"
                    "இரண்டாவதாக, நேரடி தொழில்நுட்பம் அல்லாத ஒருங்கிணைப்பு மற்றும் நடுத்தர மேலாண்மை அடுக்குகள் சுருங்கியதால் 4 முதல் 10 ஆண்டு அனுபவம் உள்ள ஊழியர்கள் அதிகம் பாதிக்கப்பட்டனர். அதே நேரத்தில் Applied AI, கிளவுட், டேட்டா கட்டமைப்பு, சைபர் செக்யூரிட்டி மற்றும் நேரடி தயாரிப்புப் பணிகளுக்கு பெங்களூரு, சென்னை GCC மற்றும் கோவையில் தேவை தொடர்ந்து வலுவாக உள்ளது."
                ),
            },
            {
                "h_en": "Protecting your settlement, PF, and safety if your startup restructures",
                "h_ta": "ஸ்டார்ட்அப் மறுசீரமைப்பில் உங்கள் செட்டில்மென்ட், PF மற்றும் பாதுகாப்பை உறுதி செய்வது எப்படி",
                "p_en": (
                    "Startup exits move fast — sometimes with same-day laptop revocation. Before signing any mutual separation letter, ask politely for 48 hours to review the written breakup. Under India's enforced Four Labour Codes, pending earned wages are due within 2 working days (Code on Wages Section 17(2)), gratuity is due within 30 days (Code on Social Security Section 56(3)–(4), including 1-year pro-rata gratuity for fixed-term staff under Section 53), and CBIC Circular No. 178/10/2022-GST confirms no 18% GST applies to employee notice buyouts.\n\n"
                    "On PF, check your Date of Exit and KYC on the official EPFO portal — under EPF Scheme, 2026 you can claim up to 75% via Form 31 after 1 month unemployed (keeping 25% minimum balance), and remember Section 192A TDS is 10% with PAN or 20% without PAN if combined continuous service is under 5 years and withdrawal exceeds ₹50,000. Always verify recruiters independently and never pay upfront registration or resume fees."
                ),
                "p_ta": (
                    "ஸ்டார்ட்அப் பணிநீக்கங்கள் மிக வேகமாக — சில சமயம் அன்றே லேப்டாப் அணுகலை நிறுத்தி — நடக்கும். எந்தவொரு பிரிவு ஒப்பந்தத்திலும் கையெழுத்திடும் முன் படிக்க 48 மணி நேரம் கேளுங்கள். அமலான 4 தொழிலாளர் சட்டத் தொகுப்புகளின்படி, உழைத்த இறுதி சம்பளம் 2 வேலை நாட்களிலும் (ஊதியச் சட்டம் பிரிவு 17(2)), கிராஜுவிட்டி 30 நாட்களிலும் (சமூகப் பாதுகாப்புச் சட்டம் பிரிவு 56(3)–(4); Fixed-term ஊழியருக்கு 1 ஆண்டு விகிதாச்சாரக் கிராஜுவிட்டி பிரிவு 53) வழங்கப்பட வேண்டும்; CBIC சுற்றறிக்கை 178/10/2022-GST படி நோட்டீஸ் பைஅவுட்டிற்கு 18% GST இல்லை.\n\n"
                    "PF-க்கு அதிகாரப்பூர்வ EPFO தளத்தில் Date of Exit மற்றும் KYC-ஐச் சரிபாருங்கள் — EPF Scheme, 2026 படி 1 மாதம் வேலையின்றி இருந்தால் Form 31 மூலம் 75% முன்பணம் எடுக்கலாம் (25% குறைந்தபட்ச இருப்பு). மொத்த தொடர் சேவை 5 ஆண்டுகளுக்குள் இருந்து ₹50,000-க்கு மேல் எடுத்தால் பிரிவு 192A TDS (PAN உடன் 10% / PAN இன்றி 20%) பொருந்தும். அவசரத்தில் கட்டணம் கேட்கும் போலி வேலை முகவர்களிடம் ஏமாற வேண்டாம்."
                ),
            },
        ),
        "checklist_en": (
            "Check your notice pay, unused leave cash, and gratuity in our Final Settlement Calculator before signing any startup release letter.",
            "Estimate Form 31 (75%) vs Form 19 payout and Section 192A TDS using our free PF Withdrawal Calculator before touching your UAN balance.",
            "Ask HR 15 days before your Last Working Day about converting corporate family health insurance into an individual plan.",
            "Screen sudden WhatsApp or Gmail 'urgent startup hiring' offers with our Fake Job / HR Check tool before sharing documents.",
        ),
        "checklist_ta": (
            "ஸ்டார்ட்அப் பிரிவுக் கடிதத்தில் கையெழுத்திடும் முன் எங்கள் செட்டில்மென்ட் கணக்கீட்டுக் கருவியில் நோட்டீஸ் சம்பளம், விடுப்புப் பணம் மற்றும் கிராஜுவிட்டியைச் சரிபாருங்கள்.",
            "PF எடுப்பதற்கு முன் எங்கள் இலவச PF & TDS கணக்கீட்டுக் கருவியில் Form 31 (75%) vs Form 19 தொகை மற்றும் வரி விவரத்தைப் பாருங்கள்.",
            "கடைசி வேலை நாளுக்கு 15 நாட்கள் முன்பே அலுவலக குடும்ப மருத்துவக் காப்பீட்டை தனி பாலிசியாக மாற்ற HR-இடம் மெயிலில் கேளுங்கள்.",
            "WhatsApp அல்லது Gmail-இல் வரும் திடீர் வேலை அழைப்புகளை ஆவணங்கள் அனுப்பும் முன் எங்கள் போலி HR சோதனைக் கருவியில் சரிபாருங்கள்.",
        ),
        "sources": (
            {
                "name_en": "The Economic Times — Startups & Tech Layoffs Coverage",
                "name_ta": "The Economic Times — ஸ்டார்ட்அப் & டெக் பணிநீக்கச் செய்திகள்",
                "note_en": "Reporting on 2026 Indian startup layoffs (Longhouse data: ~6,400 roles across 49 startups vs ~9,000 in 2025) and AI-led restructuring.",
                "note_ta": "2026 இந்திய ஸ்டார்ட்அப் பணிநீக்கங்கள் (Longhouse தகவல்: 49 நிறுவனங்களில் ~6,400 பணிகள்) மற்றும் AI மறுசீரமைப்பு குறித்த செய்திகள்.",
                "url": "https://economictimes.indiatimes.com/tech/startups",
                "official": False,
            },
            {
                "name_en": "Financial Express — Startups & Digital Economy",
                "name_ta": "Financial Express — ஸ்டார்ட்அப் & டிஜிட்டல் பொருளாதாரம்",
                "note_en": "Coverage of Indian consumer-tech restructuring, fresher hiring trends, and specialized AI/cloud hiring.",
                "note_ta": "இந்திய டெக் ஸ்டார்ட்அப் மறுசீரமைப்பு, புதிய பட்டதாரி ஆளெடுப்புப் போக்கு மற்றும் AI/கிளவுட் தேவைகள் குறித்த செய்திகள்.",
                "url": "https://www.financialexpress.com/business/start-ups/",
                "official": False,
            },
            {
                "name_en": "Ministry of Labour & Employment, Govt. of India",
                "name_ta": "இந்திய அரசு — தொழிலாளர் நல அமைச்சகம்",
                "note_en": "Official statutory portal for India's Four Labour Codes, 2-day final wage timeline, and gratuity rules.",
                "note_ta": "இந்தியாவின் 4 தொழிலாளர் சட்டத் தொகுப்புகள், 2 நாள் ஊதிய விதி மற்றும் கிராஜுவிட்டி விதிகளுக்கான அதிகாரப்பூர்வ தளம்.",
                "url": "https://www.labour.gov.in/",
                "official": True,
            },
            {
                "name_en": "EPFO Official Portal — Member Services & Circulars",
                "name_ta": "EPFO அதிகாரப்பூர்வ தளம் — உறுப்பினர் சேவைகள் & சுற்றறிக்கைகள்",
                "note_en": "Official guidance on EPF Scheme, 2026 withdrawals, Date of Exit, and KYC verification.",
                "note_ta": "EPF Scheme, 2026 PF எடுப்பு, Date of Exit மற்றும் KYC சரிபார்ப்புக்கான அதிகாரப்பூர்வ தளம்.",
                "url": "https://www.epfo.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "epfo-3-0-auto-claim-5-lakh-upi-atm-withdrawal-status",
        "category": "rights-policy",
        "cat_en": "Labour & PF Rules",
        "cat_ta": "சட்டம் & PF விதிகள்",
        "company": "EPFO 3.0 · PF Rules",
        "dateline_en": "New Delhi / Chennai",
        "dateline_ta": "புதுடெல்லி / சென்னை",
        "published": "2026-12-30",
        "read_mins": 5,
        "title_en": "EPFO 3.0 update: Rs 5 lakh auto-claims live, what is real vs pending on UPI and ATM PF withdrawals",
        "title_ta": "EPFO 3.0 புதுப்பிப்பு: ₹5 லட்சம் தானியங்கி க்ளெய்ம் அமல் — UPI/ATM PF எடுப்பு உண்மை நிலை என்ன?",
        "summary_en": "Separate official EPFO rules from viral forwards: auto-settlement limits up to Rs 5 lakh are active for eligible advances, while UPI and ATM PF withdrawals remain pending official notification.",
        "summary_ta": "வைரல் தகவல்களுக்குப் பதில் அதிகாரப்பூர்வ EPFO விதிகளை அறியுங்கள்: ₹5 லட்சம் வரையிலான தானியங்கி க்ளெய்ம் அமலில் உள்ளது; UPI மற்றும் ATM வழி PF எடுப்பு இன்னும் அதிகாரப்பூர்வ அறிவிப்பிற்காகக் காத்திருக்கிறது.",
        "takeaway_en": "Do not fall for WhatsApp links promising instant ATM or UPI PF cash today. Use only the official EPFO Unified Member Portal and verify your Date of Exit and KYC before claiming.",
        "takeaway_ta": "இன்றே UPI அல்லது ATM வழியாக PF பணம் எடுக்கலாம் என வரும் போலி வாட்ஸ்அப் லிங்குகளை நம்ப வேண்டாம். அதிகாரப்பூர்வ EPFO போர்டலில் மட்டுமே உங்கள் Date of Exit மற்றும் KYC விவரங்களைச் சரிபாருங்கள்.",
        "sections": (
            {
                "h_en": "What is actually live right now: Rs 5 lakh auto-settlement and CITES processing",
                "h_ta": "இப்போது அமலில் உள்ளவை: ₹5 லட்சம் தானியங்கி க்ளெய்ம் மற்றும் CITES",
                "p_en": (
                    "For employees facing a sudden layoff or medical need, EPFO has expanded automated claim settlement up to Rs 5 lakh for eligible Form 31 advances (illness, education, and marriage) alongside centralized backend IT processing (CITES). Because auto-claims bypass manual desk review when UAN, Aadhaar, PAN, and bank details match cleanly, settlement times have shortened noticeably for clean profiles.\n\n"
                    "For job exits under the EPF Scheme, 2026, members unemployed for 1 full month can apply for a partial advance up to 75% via Form 31 (with a 25% minimum balance retained). Full 100% final settlement via Form 19 still follows a 12-month waiting period until the EPFO Central Board proposal to shorten it back to 2 months receives formal Gazette notification."
                ),
                "p_ta": (
                    "திடீர் பணிநீக்கம் அல்லது மருத்துவத் தேவையைச் சந்திக்கும் ஊழியர்களுக்கு உதவும் வகையில், தகுதியான Form 31 முன்பணக் கோரிக்கைகளுக்கான (மருத்துவம், கல்வி, திருமணம்) தானியங்கி க்ளெய்ம் வரம்பை EPFO ₹5 லட்சம் வரை உயர்த்தியுள்ளது. CITES மையப்படுத்தப்பட்ட தகவல் தொழில்நுட்பம் காரணமாக UAN, ஆதார், PAN மற்றும் வங்கி விவரங்கள் சரியாகப் பொருந்தும்போது க்ளெய்ம் விரைவாக முடிகிறது.\n\n"
                    "EPF Scheme, 2026 விதிப்படி, 1 முழு மாதம் வேலையின்றி இருந்தால் Form 31 மூலம் 75% வரை முன்பணம் எடுக்கலாம் (25% குறைந்தபட்ச இருப்பு கணக்கில் இருக்கும்). 100% முழு PF எடுப்பிற்கு (Form 19) தற்போது 12 மாதக் காத்திருப்பு உள்ளது; இதனை 2 மாதமாகக் குறைக்கும் வாரியப் பரிந்துரை அரசிதழ் அறிவிப்பிற்குப் பிறகே அமலாகும்."
                ),
            },
            {
                "h_en": "Fact-check: Are UPI and ATM PF withdrawals live for members today?",
                "h_ta": "உண்மைச் சரிபார்ப்பு: UPI மற்றும் ATM வழி PF எடுப்பு அமலில் உள்ளதா?",
                "p_en": (
                    "Despite viral social-media posts claiming anyone can already swipe a card or use a UPI app to pull PF money immediately, UPI- and ATM-linked PF withdrawals under the EPFO 3.0 framework are not yet live for general subscribers.\n\n"
                    "The feature requires final technical integration with the NPCI payment rails, strict fraud controls, and formal notification through official EPFO circulars and Gazette orders. Any website, app, or agent offering 'instant UPI PF activation' for a fee or asking for your OTP is a scam."
                ),
                "p_ta": (
                    "இன்றே ATM கார்டு அல்லது UPI ஆப் மூலம் PF பணத்தை உடனே எடுக்கலாம் என சமூக வலைத்தளங்களில் பரவும் செய்திகள் தவறானவை. EPFO 3.0 திட்டத்தின் கீழ் முன்மொழியப்பட்ட UPI மற்றும் ATM வழி PF எடுப்பு வசதி இன்னும் பொதுச் சந்தாதாரர்களுக்கு அமலுக்கு வரவில்லை.\n\n"
                    "NPCI கட்டமைப்புடன் முழுத் தொழில்நுட்ப இணைப்பு, மோசடித் தடுப்புப் பாதுகாப்பு மற்றும் அதிகாரப்பூர்வ EPFO சுற்றறிக்கை/அரசிதழ் அறிவிப்பு வெளியான பிறகே இந்த வசதி தொடங்கும். 'உடனடி UPI PF ஆக்டிவேஷன்' எனக் கட்டணம் கேட்கும் அல்லது OTP கேட்கும் எந்த இணையதளமும் முகவர்களும் மோசடியாகும்."
                ),
            },
            {
                "h_en": "Tax and KYC checks for Tamil Nadu employees after a job exit",
                "h_ta": "வேலையை விட்டு வெளியேறிய தமிழ்நாடு ஊழியர்கள் கவனிக்க வேண்டிய வரி மற்றும் KYC விவரங்கள்",
                "p_en": (
                    "Before filing any claim on the Unified Member Portal, confirm your previous employer marked the Date of Exit accurately and that your Aadhaar-seeded bank account matches your PAN. Under Section 192A, if combined continuous service across all transferred PF accounts under one UAN is under 5 years and the withdrawal exceeds Rs 50,000, EPFO deducts 10% TDS when PAN is linked or 20% TDS without PAN.\n\n"
                    "If you join a new company, prefer transferring your old PF balance into the new UAN so your tax-free 5-year continuous service clock keeps running."
                ),
                "p_ta": (
                    "Unified Member Portal-இல் க்ளெய்ம் போடும் முன், முந்தைய நிறுவனம் உங்கள் வெளியேறும் தேதியைச் (Date of Exit) சரியாகப் பதிவு செய்துள்ளதா என்பதையும் ஆதார்-வங்கி-PAN இணைப்பு சரியாக உள்ளதா என்பதையும் சரிபாருங்கள். பிரிவு 192A படி, ஒரே UAN-இல் உள்ள மொத்த தொடர் பணிக்காலம் 5 ஆண்டுகளுக்குள் இருந்து ₹50,000-க்கு மேல் எடுத்தால், PAN இணைத்திருந்தால் 10% TDS (PAN இல்லையெனில் 20% TDS) பிடிக்கப்படும்.\n\n"
                    "புதிய வேலையில் சேர்ந்தால், பழைய PF பணத்தை எடுப்பதற்குப் பதில் புதிய UAN-க்கு மாற்றுவது (Transfer) 5 ஆண்டு வரிவிலக்குத் தொடர்ச்சியைக் காப்பாற்றும்."
                ),
            },
        ),
        "checklist_en": (
            "Log in only on unifiedportal-mem.epfindia.gov.in to confirm Date of Exit, UAN-Aadhaar link, and bank account verification.",
            "Estimate eligible Form 31 (75%) vs Form 19 payout and Section 192A TDS with our free PF Withdrawal Calculator before claiming.",
            "Ignore any WhatsApp forward, third-party app, or agent promising instant ATM/UPI PF cash or asking for OTPs.",
            "Keep checking official epfo.gov.in circulars and the Ministry of Labour portal for formal Gazette dates on 2-month full withdrawal and UPI rollout.",
        ),
        "checklist_ta": (
            "unifiedportal-mem.epfindia.gov.in அதிகாரப்பூர்வ தளத்தில் மட்டுமே Date of Exit, ஆதார் இணைப்பு மற்றும் வங்கி KYC விவரங்களைச் சரிபாருங்கள்.",
            "க்ளெய்ம் போடும் முன் எங்கள் இலவச PF கணக்கீட்டுக் கருவியில் Form 31 (75%) vs Form 19 தொகை மற்றும் பிரிவு 192A TDS வரியை மதிப்பிடுங்கள்.",
            "உடனடி ATM/UPI PF பணம் எனக் கூறி OTP அல்லது கட்டணம் கேட்கும் வாட்ஸ்அப் லிங்க் மற்றும் முகவர்களை முற்றிலும் தவிர்க்கவும்.",
            "2 மாத முழு PF எடுப்பு மற்றும் UPI வசதிக்கான அதிகாரப்பூர்வ அறிவிப்புகளை epfo.gov.in தளத்தில் மட்டும் சரிபாருங்கள்.",
        ),
        "sources": (
            {
                "name_en": "EPFO Official Portal — Circulars & Member Services",
                "name_ta": "EPFO அதிகாரப்பூர்வ தளம் — சுற்றறிக்கைகள் & சேவைகள்",
                "note_en": "Primary official portal for EPFO notifications, auto-claim guidelines, and EPFO 3.0 rollout announcements.",
                "note_ta": "EPFO சுற்றறிக்கைகள், தானியங்கி க்ளெய்ம் விதிகள் மற்றும் EPFO 3.0 அறிவிப்புகளுக்கான அதிகாரப்பூர்வ தளம்.",
                "url": "https://www.epfo.gov.in/",
                "official": True,
            },
            {
                "name_en": "EPFO Unified Member Portal (Member Interface)",
                "name_ta": "EPFO ஒருங்கிணைந்த உறுப்பினர் தளம் (Member Interface)",
                "note_en": "Official login portal to verify UAN KYC, mark/check Date of Exit, transfer PF, and file Form 31/19 claims.",
                "note_ta": "UAN KYC, Date of Exit சரிபார்ப்பு, PF மாற்றம் மற்றும் Form 31/19 விண்ணப்பத்திற்கான அதிகாரப்பூர்வ தளம்.",
                "url": "https://unifiedportal-mem.epfindia.gov.in/memberinterface/",
                "official": True,
            },
            {
                "name_en": "The Economic Times — Wealth & PF Policy Desk",
                "name_ta": "The Economic Times — தனிநபர் நிதி & PF செய்திகள்",
                "note_en": "Reporting on Rs 5 lakh auto-settlement expansion, EPFO 3.0 modernization, and Section 192A TDS rules.",
                "note_ta": "₹5 லட்சம் தானியங்கி க்ளெய்ம், EPFO 3.0 மாற்றங்கள் மற்றும் பிரிவு 192A TDS விதிகள் குறித்த செய்திகள்.",
                "url": "https://economictimes.indiatimes.com/wealth/invest",
                "official": False,
            },
        ),
    },
    {
        "slug": "chennai-coimbatore-gcc-hiring-vs-it-services-shift",
        "category": "tn-local",
        "cat_en": "Tamil Nadu Local",
        "cat_ta": "தமிழ்நாடு உள்ளூர்",
        "company": "Chennai & Coimbatore GCCs",
        "dateline_en": "Chennai / Coimbatore",
        "dateline_ta": "சென்னை / கோயம்புத்தூர்",
        "published": "2026-12-30",
        "read_mins": 5,
        "title_en": "GCC hiring vs IT services slowdown: Where Chennai and Coimbatore engineers are finding roles in 2026",
        "title_ta": "IT சேவை மந்தம் vs GCC ஆளெடுப்பு: சென்னை, கோயம்புத்தூர் பொறியாளர்களுக்கு எங்கே வேலை வாய்ப்பு?",
        "summary_en": "While traditional IT services firms trimmed legacy support and manual QA roles, Global Capability Centres across Chennai and engineering hubs in Coimbatore continue hiring hands-on specialists.",
        "summary_ta": "பாரம்பரிய IT சேவை நிறுவனங்கள் பழைய சப்போர்ட் மற்றும் மேனுவல் டெஸ்டிங் பணிகளைக் குறைத்துள்ள நிலையில், சென்னை GCC நிறுவனங்களும் கோவை பொறியியல் மையங்களும் திறமையானவர்களைத் தொடர்ந்து எடுக்கின்றன.",
        "takeaway_en": "If your project ramps down in an IT services campus, target Chennai GCCs and Coimbatore/Madurai product teams that value 15–30 day joiners with proven cloud, data, security, or embedded skills.",
        "takeaway_ta": "IT சேவை நிறுவன ப்ராஜெக்ட் முடிந்தால், 15–30 நாட்களில் சேரக்கூடிய Cloud, Data, Security அல்லது Embedded திறன் கொண்டவர்களைத் தேடும் சென்னை GCC மற்றும் கோவை/மதுரை நிறுவனங்களை இலக்காக்குங்கள்.",
        "sections": (
            {
                "h_en": "What changed in 2026: Revenue decoupled from mass headcount hiring",
                "h_ta": "2026-இல் மாறிய போக்கு: வருவாய் வளர்ச்சியும் மொத்த ஆளெடுப்பும் பிரிந்தது",
                "p_en": (
                    "Industry coverage across The Hindu and BusinessLine throughout 2026 points to a structural shift in India's IT sector: global clients now expect automation and AI-assisted delivery gains to be reflected in lower billing effort. As a result, traditional pyramid-style mass hiring in Chennai's large IT services parks across Siruseri, Sholinganallur, and Karapakkam slowed sharply.\n\n"
                    "Roles centred on repetitive L1 monitoring, manual regression testing, and template coding absorbed most of the squeeze through tighter bench limits and quiet exits, while fresher campus hiring turned more selective."
                ),
                "p_ta": (
                    "2026 முழுவதும் The Hindu மற்றும் BusinessLine செய்திகள் சுட்டிக்காட்டுவது போல, இந்திய IT துறையில் ஒரு அடிப்படை மாற்றம் ஏற்பட்டுள்ளது. ஆட்டோமேஷன் மற்றும் AI உதவியுடன் குறைந்த நேரத்தில் பணியை முடிக்க வாடிக்கையாளர்கள் எதிர்பார்ப்பதால், சிறுசேரி, சோழிங்கநல்லூர், காரப்பாக்கம் போன்ற பெரிய IT சேவை வளாகங்களில் பழைய மாதிரியான மொத்த ஆளெடுப்பு குறைந்துள்ளது.\n\n"
                    "மீண்டும் மீண்டும் செய்யும் L1 சப்போர்ட், மேனுவல் டெஸ்டிங் மற்றும் சாதாரண கோடிங் பணிகள் கடுமையான பெஞ்ச் விதிகள் மற்றும் மறைமுக வெளியேற்றங்களைச் சந்தித்தன; புதிய பட்டதாரி தேர்வும் மிகத் தேர்ந்தெடுக்கப்பட்டதாக மாறியுள்ளது."
                ),
            },
            {
                "h_en": "Where demand stays healthy: Chennai GCCs and Coimbatore Tier-2 hubs",
                "h_ta": "தேவை அதிகம் உள்ள இடங்கள்: சென்னை GCC & கோவை பொறியியல் மையங்கள்",
                "p_en": (
                    "Global Capability Centres (GCCs) in Chennai — concentrated along OMR, Taramani, Perungudi, Guindy, and DLF Porur — have acted as a major buffer for displaced IT services talent. Banking, insurance, automotive R&D, and B2B SaaS centres continue hiring hands-on engineers in Java/Python/.NET, cloud infrastructure, cybersecurity, data engineering, SAP, and QA automation.\n\n"
                    "Outside Chennai, Coimbatore's Saravanampatti and Tidel Park corridors, along with ELCOT campuses in Madurai and Tiruchirappalli, show steady niche hiring in embedded C/C++, EV electronics, CAD/CAM engineering, cloud support, and BFSI operations."
                ),
                "p_ta": (
                    "சென்னை OMR, தரமணி, பெருங்குடி, கிண்டி மற்றும் போரூர் DLF பகுதிகளில் உள்ள உலகளாவிய திறன் மையங்கள் (GCCs) பாதிக்கப்பட்ட IT ஊழியர்களுக்குப் பெரிய நம்பிக்கையாக உள்ளன. வங்கி, காப்பீடு, ஆட்டோமோட்டிவ் R&D மற்றும் B2B SaaS மையங்கள் Java/Python/.NET, Cloud, சைபர் செக்யூரிட்டி, டேட்டா இன்ஜினியரிங், SAP மற்றும் QA ஆட்டோமேஷன் பிரிவுகளில் தொடர்ந்து ஆளெடுக்கின்றன.\n\n"
                    "சென்னைக்கு வெளியே கோயம்புத்தூர் சரவணம்பட்டி, டைடல் பார்க் மற்றும் மதுரை, திருச்சி ELCOT வளாகங்களில் Embedded C/C++, EV எலக்ட்ரானிக்ஸ், CAD/CAM, கிளவுட் சப்போர்ட் மற்றும் வங்கிச் சேவைப் பணிகளில் சீரான ஆளெடுப்பு நடக்கிறது."
                ),
            },
            {
                "h_en": "Notice buyouts and practical positioning for faster offers",
                "h_ta": "நோட்டீஸ் பைஅவுட் & விரைவான வேலை வாய்ப்பிற்கான நடைமுறை வழிகள்",
                "p_en": (
                    "Many GCC hiring managers prefer candidates who can join within 15 to 30 days rather than waiting through a 90-day notice period. Before agreeing to any buyout deduction from your old employer, verify whether your offer letter calculates buyout on Basic or Gross salary — and remember CBIC Circular No. 178/10/2022-GST confirmed no 18% GST applies to employee notice buyouts.\n\n"
                    "Keep your resume outcome-focused with concrete production metrics, apply directly on official company career portals, and ignore any recruiter asking for registration fees or upfront deposits."
                ),
                "p_ta": (
                    "பல GCC நிறுவனங்கள் 90 நாள் நோட்டீஸ் காலத்திற்குக் காத்திருப்பதை விட 15–30 நாட்களில் சேரக்கூடியவர்களை விரும்புகின்றன. பழைய நிறுவனத்தில் நோட்டீஸ் பைஅவுட் செலுத்தும் முன், ஆஃபர் கடிதத்தில் Basic அல்லது Gross எதன் அடிப்படையில் கணக்கிடப்படுகிறது என்பதைச் சரிபாருங்கள். மத்திய வரி வாரியத்தின் CBIC சுற்றறிக்கை 178/10/2022-GST படி ஊழியர் நோட்டீஸ் பைஅவுட்டிற்கு 18% GST விதிக்கக் கூடாது.\n\n"
                    "ரெஸ்யூமில் நீங்கள் செய்த உண்மையான சாதனைகளை எண்களுடன் எழுதி, நிறுவனத்தின் அதிகாரப்பூர்வ வேலைப் பக்கங்களில் மட்டுமே விண்ணப்பியுங்கள்; பதிவு கட்டணம் கேட்கும் ஆட்களிடம் ஏமாற வேண்டாம்."
                ),
            },
        ),
        "checklist_en": (
            "Shortlist 15–20 Chennai GCCs (OMR/Taramani/Guindy/Porur) and Coimbatore/Madurai/Trichy product or engineering firms matching your stack.",
            "Rewrite your top 3 resume bullets with measurable production outcomes — uptime, latency, automation hours saved, or defects prevented.",
            "Check your Basic vs Gross notice buyout gap in our Notice Buyout Calculator before committing a joining date.",
            "Post an immediate-joiner request (no phone number or personal ID in public text) on வேலைPechu /requests/ and verify every HR message with our Scam Check.",
        ),
        "checklist_ta": (
            "உங்கள் திறனுக்குப் பொருந்தும் சென்னை GCC (OMR/தரமணி/கிண்டி/போரூர்) மற்றும் கோவை/மதுரை/திருச்சி நிறுவனங்கள் 15–20-ஐப் பட்டியலிடுங்கள்.",
            "ரெஸ்யூமின் முதல் 3 வரிகளில் நீங்கள் நேரடியாகச் செய்த தொழில்நுட்ப சாதனைகளை எண்களுடன் (ஆட்டோமேஷன், பிழை குறைப்பு, செயல்திறன்) எழுதுங்கள்.",
            "புதிய நிறுவனத்தில் சேரும் தேதியை உறுதி செய்வதற்கு முன் எங்கள் நோட்டீஸ் பைஅவுட் கணக்கீட்டுக் கருவியில் Basic vs Gross தொகையைச் சரிபாருங்கள்.",
            "வேலைPechu /requests/ பகுதியில் உடனடிப் பணியாளர் பதிவை இடுங்கள் (தொலைபேசி எண் வேண்டாம்); சந்தேகமான HR செய்திகளை Scam Check கருவியில் சரிபாருங்கள்.",
        ),
        "sources": (
            {
                "name_en": "Guidance Tamil Nadu — Official State Investment & GCC Portal",
                "name_ta": "Guidance Tamil Nadu — தமிழ்நாடு அரசு முதலீடு & GCC தளம்",
                "note_en": "Official Tamil Nadu government updates on GCC expansions, electronics, and IT/ITeS corridors across the state.",
                "note_ta": "தமிழ்நாட்டில் GCC விரிவாக்கம், எலக்ட்ரானிக்ஸ் மற்றும் IT/ITeS மையங்கள் குறித்த அதிகாரப்பூர்வ அரசு தளம்.",
                "url": "https://investingintamilnadu.com/",
                "official": True,
            },
            {
                "name_en": "The Hindu BusinessLine — Info-Tech Desk",
                "name_ta": "The Hindu BusinessLine — தகவல் தொழில்நுட்பப் பிரிவு",
                "note_en": "Reporting on Indian IT services restructuring, AI-driven efficiency, and South India GCC hiring trends.",
                "note_ta": "இந்திய IT மறுசீரமைப்பு, AI மாற்றங்கள் மற்றும் தென்னிந்திய GCC ஆளெடுப்புப் போக்கு குறித்த செய்திகள்.",
                "url": "https://www.thehindubusinessline.com/info-tech/",
                "official": False,
            },
            {
                "name_en": "The Hindu — Business & Economy",
                "name_ta": "The Hindu — வணிகம் & பொருளாதாரம்",
                "note_en": "Coverage of Tamil Nadu industrial, IT park, and employment shifts in Chennai and Tier-2 cities.",
                "note_ta": "சென்னை மற்றும் இரண்டாம் நிலை தமிழ்நாடு நகரங்களின் IT, தொழில்துறை வேலை மாற்றங்கள் குறித்த செய்திகள்.",
                "url": "https://www.thehindu.com/business/",
                "official": False,
            },
            {
                "name_en": "NASSCOM — India Technology Industry Insights",
                "name_ta": "NASSCOM — இந்திய டெக் தொழில் அறிக்கைகள்",
                "note_en": "Industry research on GCC talent demand, AI reskilling, and specialist engineering roles in India.",
                "note_ta": "இந்தியாவில் GCC திறன் தேவை, AI பயிற்சி மற்றும் சிறப்புப் பொறியியல் பணிகள் குறித்த தொழில் அறிக்கைகள்.",
                "url": "https://www.nasscom.in/",
                "official": False,
            },
        ),
    },
    {
        "slug": "tcs-bench-restructuring-employee-guide",
        "category": "it-services",
        "cat_en": "IT Services & MNCs",
        "cat_ta": "IT நிறுவனங்கள்",
        "company": "TCS",
        "dateline_en": "Chennai",
        "dateline_ta": "சென்னை",
        "published": "2026-12-20",
        "read_mins": 5,
        "title_en": "TCS tightens bench rules and redeployment timelines: What Chennai and Tamil Nadu IT staff need to know",
        "title_ta": "TCS பெஞ்ச் விதிகள் & பணி மாற்றக் கெடு கடுமையாக்கம்: சென்னை, தமிழ்நாடு IT ஊழியர்கள் அறிய வேண்டியவை",
        "summary_en": "Stricter 35-day unbilled tracking, return-to-office attendance rules, and skill-based redeployment across major Indian IT campuses are shrinking the safety cushion between client projects. Here is what happened and how affected staff can protect their dues.",
        "summary_ta": "பெரிய இந்திய IT வளாகங்களில் 35 நாள் பெஞ்ச் கண்காணிப்பு, அலுவலக வருகை விதிகள் மற்றும் திறன் அடிப்படையிலான பணி மாற்றம் தீவிரமாகியுள்ளது. என்ன நடந்துள்ளது, ஊழியர்கள் தங்களைப் பாதுகாத்துக்கொள்வது எப்படி எனப் பார்ப்போம்.",
        "takeaway_en": "Do not wait passively on the bench past 30 days. Document every internal Resource Management Group (RMG) interview by email, save your personal payslips early, and run outside interviews in parallel.",
        "takeaway_ta": "30 நாட்களுக்கு மேல் பெஞ்சில் அமைதியாகக் காத்திருக்க வேண்டாம். ஒவ்வொரு உள் RMG நேர்காணலையும் மெயிலில் பதிவு செய்து, தனிப்பட்ட சம்பள ரசீதுகளைச் சேமித்து, வெளி நேர்காணல்களையும் இணையாகத் தொடங்குங்கள்.",
        "sections": (
            {
                "h_en": "What happened: 35-day annual bench cap and global workforce restructuring",
                "h_ta": "என்ன நடந்தது: 35 நாள் ஆண்டு பெஞ்ச் வரம்பு & உலகளாவிய ஆள்குறைப்பு",
                "p_en": (
                    "Across 2025–2026 disclosures and reporting in The Economic Times and Mint, India's largest IT services employer Tata Consultancy Services (TCS) overhauled its bench policy — mandating at least 225 billed business days in a 12-month period and effectively capping annual unbilled bench time at 35 business days. This coincided with a broader workforce restructuring targeting roughly 2% of its global workforce (~12,000+ roles, concentrated in mid-to-senior levels amid AI and automation shifts), prompting employee-union scrutiny from bodies like KITU even as fresher onboarding via NQT continued.\n\n"
                    "In Chennai campuses across SIPCOT Siruseri, Karapakkam, Sholinganallur, and Velachery, employees released from client accounts now face weekly follow-ups from the Resource Management Group (RMG) to land billable roles quickly or reskill into active cloud, data, and AI-enabled projects."
                ),
                "p_ta": (
                    "2025–2026 அறிக்கைகள் மற்றும் The Economic Times, Mint செய்திகளின்படி, இந்தியாவின் மிகப்பெரிய IT நிறுவனமான TCS தனது பெஞ்ச் விதியை மாற்றியமைத்து ஆண்டிற்குக் குறைந்தது 225 வேலை நாட்கள் பில்லிங் (அதாவது அதிகபட்சம் 35 வேலை நாட்கள் மட்டுமே பெஞ்ச்) என்ற கடுமையான இலக்கை அமல்படுத்தியது. இதனுடன் AI மற்றும் ஆட்டோமேஷன் மாற்றங்களை முன்னிட்டு சுமார் 2% (12,000+ நடுத்தர மற்றும் மூத்த பதவிகள்) உலகளாவிய பணியாளர் மறுசீரமைப்பும் நடந்தது; இது KITU போன்ற ஊழியர் சங்கங்களின் கவனத்தை ஈர்த்தாலும் NQT வழியான புதிய பட்டதாரி ஆளெடுப்பு தொடர்ந்தது.\n\n"
                    "சென்னை சிறுசேரி SIPCOT, காரப்பாக்கம், சோழிங்கநல்லூர், வேளச்சேரி வளாகங்களில் ப்ராஜெக்டிலிருந்து விடுவிக்கப்படும் ஊழியர்களுக்கு RMG (Resource Management Group) குழு வாரந்தோறும் தீவிர கண்காணிப்பு நடத்தி விரைவான பணி மாற்றத்தை எதிர்பார்க்கிறது."
                ),
            },
            {
                "h_en": "How quiet exits usually unfold inside large IT services firms",
                "h_ta": "பெரிய IT நிறுவனங்களில் திடீர் வெளியேற்ற அழுத்தம் எப்படித் தொடங்கும்?",
                "p_en": (
                    "Unlike Silicon Valley startups that issue public mass-layoff memos, large Indian IT services companies rarely announce headline layoffs. Instead, exits typically begin quietly through prolonged bench warnings, repeated project-fit rejections, sudden skill-gap flags, or short Performance Improvement Plans (PIPs) following appraisal cycles.\n\n"
                    "Employees in legacy application support, manual QA, or non-technical coordination roles are the most vulnerable. During an HR separation meeting, staff are sometimes nudged verbally to submit a resignation 'so your relieving letter stays clean'. Never resign on the spot under verbal pressure — ask HR politely by email to confirm your Last Working Day, full notice period pay, leave encashment, and neutral relieving letter wording before deciding."
                ),
                "p_ta": (
                    "வெளிநாட்டு ஸ்டார்ட்அப்கள் போல இந்தியப் பெரிய IT நிறுவனங்கள் பொதுவாக மொத்தப் பணிநீக்கம் என அறிவிப்பதில்லை. அதற்குப் பதில் நீண்ட பெஞ்ச் எச்சரிக்கை, உள் நேர்காணல் நிராகரிப்புகள் அல்லது மதிப்பாய்வுக்குப் பிந்தைய குறுகிய கால PIP வழியாகவே வெளியேற்ற அழுத்தம் உருவாகிறது.\n\n"
                    "பழைய சப்போர்ட், மேனுவல் டெஸ்டிங் மற்றும் நேரடி தொழில்நுட்பம் அல்லாத பணிகளில் உள்ளவர்கள் இதில் அதிகம் பாதிக்கப்படுகின்றனர். HR சந்திப்பில் 'சுமூகமான ரிலீவிங் கடிதத்திற்கு நீங்களே ராஜினாமா செய்யுங்கள்' என வாய்மொழியாகக் கேட்கப்பட்டால் அவசரப்பட வேண்டாம்; கடைசி வேலை நாள், முழு நோட்டீஸ் சம்பளம் மற்றும் கடித விவரத்தை மெயிலில் உறுதிப்படுத்திய பிறகே முடிவெடுங்கள்."
                ),
            },
            {
                "h_en": "Where affected Chennai and Tamil Nadu engineers are landing next",
                "h_ta": "சென்னை மற்றும் தமிழ்நாடு ஊழியர்களுக்கு மாற்று வாய்ப்புகள் எங்கே?",
                "p_en": (
                    "While traditional service benches are tighter, NASSCOM industry reports show Global Capability Centres (GCCs) across Chennai's OMR, Taramani, Guindy, and DLF Porur continue hiring hands-on engineers in Java, Python, .NET, cloud infrastructure, cybersecurity, SAP, and data engineering. Product teams in Chennai and Coimbatore actively prefer candidates who can join in 15 to 30 days.\n\n"
                    "Refresh your resume around measurable production outcomes — incidents automated, deployment time cut, or cloud cost saved — rather than generic support bullet points."
                ),
                "p_ta": (
                    "பழைய சப்போர்ட் பணிகள் சுருங்கினாலும், NASSCOM அறிக்கைகளின்படி சென்னை OMR, தரமணி, கிண்டி, போரூர் DLF பகுதிகளில் உள்ள GCC நிறுவனங்கள் Java, Python, .NET, Cloud, சைபர் செக்யூரிட்டி, SAP மற்றும் டேட்டா இன்ஜினியரிங் திறன் கொண்டவர்களைத் தொடர்ந்து எடுக்கின்றன. 15–30 நாட்களில் சேரக்கூடியவர்களுக்கு முன்னுரிமை கிடைக்கிறது.\n\n"
                    "பொதுவான வேலை விவரங்களுக்குப் பதில், நீங்கள் தானியங்கி ஆக்கிய பணிகள் மற்றும் மேம்படுத்திய செயல்திறனை எண்களுடன் ரெஸ்யூமில் குறிப்பிடுங்கள்."
                ),
            },
        ),
        "checklist_en": (
            "Save your last 6 payslips, Form 16, appraisal history, and UAN passbook to personal storage — never copy client or proprietary files.",
            "Keep a polite email trail of every internal RMG opening you apply to and every project interview you attend.",
            "Estimate your notice pay, unused earned leave cash, and gratuity using our Settlement Calculator before any HR discussion.",
            "Start outside applications in Chennai and Coimbatore GCCs by Day 15 on the bench instead of waiting for Day 35.",
        ),
        "checklist_ta": (
            "கடைசி 6 மாத சம்பள ரசீது, Form 16, மதிப்பாய்வு நகல், UAN பாஸ்புக்கைத் தனிப்பட்ட சேமிப்பில் எடுத்து வையுங்கள் (நிறுவன/வாடிக்கையாளர் கோப்புகளை எடுக்க வேண்டாம்).",
            "RMG உள் வாய்ப்புகளுக்கு விண்ணப்பித்த மற்றும் நேர்காணலில் பங்கேற்ற விவரங்களை மெயிலில் பதிவு செய்து வையுங்கள்.",
            "HR சந்திப்பிற்கு முன் எங்கள் செட்டில்மென்ட் கணக்கீட்டுக் கருவியில் உங்கள் நோட்டீஸ் சம்பளம், விடுப்புப் பணம் மற்றும் கிராஜுவிட்டியைச் சரிபாருங்கள்.",
            "பெஞ்ச் 35-வது நாள் வரை காத்திருக்காமல் 15-வது நாளிலிருந்தே சென்னை, கோவை GCC நிறுவனங்களில் வெளி விண்ணப்பங்களைத் தொடங்குங்கள்.",
        ),
        "sources": (
            {
                "name_en": "The Economic Times — IT & Tech Industry Coverage",
                "name_ta": "The Economic Times — IT & டெக் செய்திகள்",
                "note_en": "Coverage on Indian IT bench policy tightening, utilisation metrics, and variable pay shifts.",
                "note_ta": "இந்திய IT பெஞ்ச் விதிகள், பயன்பாட்டு அளவீடுகள் மற்றும் போனஸ் மாற்றங்கள் குறித்த செய்திகள்.",
                "url": "https://economictimes.indiatimes.com/tech/information-tech",
                "official": False,
            },
            {
                "name_en": "Mint — Technology & IT Services Desk",
                "name_ta": "Mint — டெக்னாலஜி & IT சேவைப் பிரிவு",
                "note_en": "Reporting on quarterly IT headcount trends, GCC hiring, and RMG redeployment windows.",
                "note_ta": "காலாண்டு IT ஆளெடுப்புப் போக்கு மற்றும் GCC வேலை வாய்ப்பு அறிக்கைகள்.",
                "url": "https://www.livemint.com/technology",
                "official": False,
            },
            {
                "name_en": "Ministry of Labour & Employment, Govt. of India",
                "name_ta": "இந்திய அரசு — தொழிலாளர் நல அமைச்சகம்",
                "note_en": "Official statutory framework for Indian wage settlement and employee rights.",
                "note_ta": "இந்திய ஊதிய செட்டில்மென்ட் மற்றும் தொழிலாளர் உரிமைக்கான அதிகாரப்பூர்வ அரசு தளம்.",
                "url": "https://www.labour.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "infosys-pip-freshers-appraisal-layoff-news",
        "category": "it-services",
        "cat_en": "IT Services & MNCs",
        "cat_ta": "IT நிறுவனங்கள்",
        "company": "Infosys",
        "dateline_en": "Chennai / Bengaluru",
        "dateline_ta": "சென்னை / பெங்களூரு",
        "published": "2026-12-18",
        "read_mins": 5,
        "title_en": "Infosys campus assessment exits and PIP reviews: What happened and how affected staff should respond",
        "title_ta": "Infosys பயிற்சித் தேர்வு வெளியேற்றங்கள் & PIP மதிப்பாய்வு: என்ன நடந்தது, ஊழியர்கள் செய்ய வேண்டியவை",
        "summary_en": "Hundreds of trainee separations after Mysuru campus assessment failures drew Labour Ministry attention, alongside tougher annual appraisal bands for experienced staff. Here is the full context and practical next steps.",
        "summary_ta": "மைசூரு பயிற்சித் தேர்வு வெளியேற்றங்கள் நாடு முழுவதும் கவனத்தை ஈர்த்த நிலையில், அனுபவ ஊழியர்களுக்கான மதிப்பாய்வு விதிகளும் கடுமையாகி உள்ளன. முழு விவரம் மற்றும் ஊழியர் வழிகாட்டி இங்கே.",
        "takeaway_en": "Whether you are a fresher exiting training or a five-year engineer on a performance plan, insist on clear written terms, verify your PF Date of Exit, and never pay 're-entry' agents.",
        "takeaway_ta": "புதிய பட்டதாரியாக இருந்தாலும் 5 ஆண்டு அனுபவ ஊழியராக இருந்தாலும் எழுத்துப்பூர்வ நிபந்தனைகளை உறுதி செய்து, PF வெளியேற்றத் தேதியைச் சரிபாருங்கள்; போலி முகவர்களிடம் பணம் தர வேண்டாம்.",
        "sections": (
            {
                "h_en": "What happened: Mysuru trainee assessment exits and tighter appraisal bands",
                "h_ta": "என்ன நடந்தது: மைசூரு பயிற்சித் தேர்வு வெளியேற்றங்களும் கடுமையான மதிப்பாய்வும்",
                "p_en": (
                    "Between February and April 2025, Infosys drew intense national coverage across The Hindu, The Economic Times, and Moneycontrol after conducting four successive rounds of trainee exits at its Mysuru Global Education Centre — dismissing close to 800 System Engineer (SE) and Digital Specialist Engineer (DSE) trainees who did not clear the Generic Foundation Training Program (GFTP) internal assessments within permitted attempts. IT union NITES escalated complaints to the Labour Ministry, while Infosys stated the evaluations were standard contractual training criteria and offered one month's ex-gratia pay along with outplacement and alternative upskilling pathways (such as UpGrad, NIIT, and BPM training).\n\n"
                    "Alongside trainee exits, experienced employees across delivery centres including Chennai's Mahindra World City and Sholinganallur have reported stricter annual appraisal distribution, with staff placed in lower ratings moved onto closely tracked 30-to-60-day Performance Improvement Plans (PIPs)."
                ),
                "p_ta": (
                    "2025 பிப்ரவரி முதல் ஏப்ரல் வரை மைசூரு பயிற்சி மையத்தில் நான்கு கட்டங்களாக சுமார் 800 SE/DSE புதிய பட்டதாரிகளை Generic Foundation Training Program (GFTP) உள் தேர்வுகளில் தேர்ச்சி பெறவில்லை என Infosys வெளியேற்றிய செய்தி The Hindu, The Economic Times மற்றும் Moneycontrol ஊடகங்களில் பெரும் விவாதத்தை ஏற்படுத்தியது. இதற்கு எதிராக NITES சங்கம் தொழிலாளர் நல அமைச்சகத்தில் புகார் அளித்தது; அதேநேரம் பயிற்சித் தேர்ச்சி ஒப்பந்த விதி எனக் கூறிய நிறுவனம் ஒரு மாத கூடுதல் ஊதியம், UpGrad/NIIT மற்றும் BPM மாற்றுப் பயிற்சி உதவிகளை வழங்கியது.\n\n"
                    "இதனுடன் சென்னை மஹிந்திரா வேர்ல்ட் சிட்டி, சோழிங்கநல்லூர் உள்ளிட்ட வளாகங்களில் அனுபவ ஊழியர்களுக்கான வருடாந்திர மதிப்பாய்வும் கடுமையாக்கப்பட்டு, கீழ் தரமதிப்பீடு பெற்றவர்களுக்கு 30–60 நாள் PIP விதிக்கப்படுகிறது."
                ),
            },
            {
                "h_en": "If you are a fresher affected after campus training",
                "h_ta": "பயிற்சி முடிவில் வெளியேற்றப்பட்ட புதிய பட்டதாரிகள் என்ன செய்யலாம்?",
                "p_en": (
                    "Being released after months of waiting for an onboarding letter feels deeply discouraging, yet it does not stain your long-term career. Keep your offer letter, training duration record, and separation/relieving letter neatly filed.\n\n"
                    "Build your resume around the exact programming languages, SQL/database queries, and capstone projects you completed during training. Mid-sized software companies, SaaS startups, and banking tech hubs in Chennai, Coimbatore, Madurai, and Trichy evaluate freshers through practical coding tests and rarely hold a large-firm trainee exit against candidates who communicate clearly."
                ),
                "p_ta": (
                    "பயிற்சித் தேர்வில் வெளியேற்றப்படுவது மன உளைச்சலைத் தந்தாலும் அது உங்கள் எதிர்காலத்தை முடித்துவிடாது. ஆஃபர் கடிதம், பயிற்சி சான்று மற்றும் வெளியேற்றக் கடிதத்தைப் பத்திரமாக வைத்திருங்கள்.\n\n"
                    "பயிற்சியின்போது நீங்கள் கற்ற புரோகிராமிங், SQL மற்றும் ப்ராஜெக்ட் விவரங்களை ரெஸ்யூமில் தெளிவாகக் குறிப்பிடுங்கள். சென்னை, கோவை, மதுரை, திருச்சியில் உள்ள நடுத்தர மென்பொருள் மற்றும் SaaS நிறுவனங்கள் நேரடி கோடிங் திறனைப் பார்த்தே பணியமர்த்துகின்றன."
                ),
            },
            {
                "h_en": "Handling an experienced-hire PIP without losing notice pay",
                "h_ta": "அனுபவ ஊழியர் PIP வந்தால் நோட்டீஸ் சம்பளத்தை இழக்காமல் கையாள்வது",
                "p_en": (
                    "If you are placed on a PIP, stay calm and email HR requesting measurable weekly goals in writing. At the same time, begin interviewing outside immediately so you control your timeline.\n\n"
                    "Check your appointment letter's exact notice period clause before signing any exit paperwork. Never sign a backdated letter or a waiver giving up notice pay under verbal pressure; ask HR to confirm payout dates and a clean relieving letter without negative performance remarks by email."
                ),
                "p_ta": (
                    "உங்களை PIP-இல் வைத்தால் பதறாமல், வாராந்திர அளவிடக்கூடிய இலக்குகளை மெயிலில் கேளுங்கள். அதே நேரத்தில் வெளி நிறுவன நேர்காணல்களையும் தொடங்கிவிடுங்கள்.\n\n"
                    "ஆஃபர் கடிதத்தில் உள்ள நோட்டீஸ் கால விதியைச் சரிபாருங்கள். வாய்மொழி அழுத்தத்தால் நோட்டீஸ் சம்பளத்தை விட்டுக்கொடுக்கும் கடிதத்தில் கையெழுத்திட வேண்டாம்; பணம் வரும் தேதி மற்றும் எதிர்மறைக் குறிப்பு இல்லாத ரிலீவிங் கடிதத்தை மெயிலில் உறுதிப்படுத்துங்கள்."
                ),
            },
        ),
        "checklist_en": (
            "Ask HR in writing for measurable PIP targets and confirm notice period payout rules before signing anything.",
            "Check your relieving or separation letter carefully to confirm no negative performance language is printed.",
            "Verify your PF account's Date of Exit on the EPFO portal within 30–60 days so future background checks stay clean.",
            "Avoid paid WhatsApp agents claiming 'backdoor IT re-entry' or 'assured placement' — genuine companies never charge candidates.",
        ),
        "checklist_ta": (
            "PIP இலக்குகளையும் நோட்டீஸ் சம்பள விவரத்தையும் மெயிலில் உறுதிப்படுத்தாமல் எந்தக் கடிதத்திலும் கையெழுத்திட வேண்டாம்.",
            "ரிலீவிங் அல்லது வெளியேற்றக் கடிதத்தில் எதிர்மறைக் குறிப்புகள் இல்லாமல் உள்ளதா என்பதைச் சரிபாருங்கள்.",
            "30–60 நாட்களுக்குள் EPFO தளத்தில் உங்கள் PF வெளியேற்றத் தேதி (Date of Exit) சரியாக உள்ளதா எனப் பாருங்கள்.",
            "பணம் கட்டினால் 'மீண்டும் பெரிய IT நிறுவனத்தில் வேலை' எனச் சொல்லும் போலி முகவர்களைத் தவிர்க்கவும்.",
        ),
        "sources": (
            {
                "name_en": "The Hindu — Business & IT Workplace Reports",
                "name_ta": "The Hindu — வணிகம் & IT பணிச்சூழல் செய்திகள்",
                "note_en": "Coverage of Mysuru campus trainee assessment separations and labour department responses.",
                "note_ta": "மைசூரு பயிற்சித் தேர்வு வெளியேற்றங்கள் மற்றும் தொழிலாளர் துறை நடவடிக்கைகள் குறித்த செய்திகள்.",
                "url": "https://www.thehindu.com/business/",
                "official": False,
            },
            {
                "name_en": "The Economic Times — IT & Career News",
                "name_ta": "The Economic Times — IT & வேலைவாய்ப்புச் செய்திகள்",
                "note_en": "Reports on Mysuru trainee ex-gratia terms, NITES complaints, and appraisal/PIP cycles across Indian IT.",
                "note_ta": "பயிற்சி ஊழியர் இழப்பீடு, NITES புகார்கள் மற்றும் மதிப்பாய்வு PIP செய்திகள்.",
                "url": "https://economictimes.indiatimes.com/tech/information-tech",
                "official": False,
            },
            {
                "name_en": "Samadhan Portal — Ministry of Labour & Employment",
                "name_ta": "சமாதான் தளம் — மத்திய தொழிலாளர் நல அமைச்சகம்",
                "note_en": "Official free government portal for industrial disputes and statutory wage grievances.",
                "note_ta": "ஊதிய மற்றும் பணி உரிமைப் புகார்களுக்கான அதிகாரப்பூர்வ இலவச அரசு தளம்.",
                "url": "https://samadhan.labour.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "wipro-restructuring-mid-level-managers-news",
        "category": "it-services",
        "cat_en": "IT Services & MNCs",
        "cat_ta": "IT நிறுவனங்கள்",
        "company": "Wipro",
        "dateline_en": "Chennai / Bengaluru",
        "dateline_ta": "சென்னை / பெங்களூரு",
        "published": "2026-12-15",
        "read_mins": 5,
        "title_en": "Mid-level managers under pressure at Wipro and peer IT firms: How to protect your exit dues",
        "title_ta": "Wipro மற்றும் IT நிறுவனங்களில் நடுத்தர மேலாளர் ஆள்குறைப்பு: என்ன நடந்தது & இறுதித் தொகை பாதுகாப்பு",
        "summary_en": "Management restructuring and fewer middle layers across Wipro and peer IT firms have put 8-to-15-year project managers under sharper review. Here is what changed and every rupee to check before signing off.",
        "summary_ta": "Wipro உள்ளிட்ட IT நிறுவனங்களில் நிர்வாக அடுக்குகள் சுருக்கப்படுவதால் 8–15 ஆண்டு அனுபவ மேலாளர்கள் அதிக அழுத்தத்தைச் சந்திக்கின்றனர். என்ன மாற்றம் நடந்தது, வெளியேறும் முன் சரிபார்க்க வேண்டிய பண விவரங்கள் இங்கே.",
        "takeaway_en": "Mid-career exits often cross the 4.5-year service mark — double-check your gratuity on (Basic + DA), unused earned leave cash, accrued variable pay, and family health insurance portability before your last working day.",
        "takeaway_ta": "4.5 ஆண்டுகளுக்கு மேல் பணிபுரிந்திருந்தால் (Basic + DA) அடிப்படையிலான கிராஜுவிட்டி, மீதி விடுப்புப் பணம், நிலுவை போனஸ் மற்றும் குடும்ப மருத்துவக் காப்பீடு மாற்றத்தை (Portability) மறக்காதீர்கள்.",
        "sections": (
            {
                "h_en": "What happened: Fewer management layers and margin focus",
                "h_ta": "என்ன நடந்தது: நிர்வாக அடுக்குக் குறைப்பு & லாப வரம்பு மறுசீரமைப்பு",
                "p_en": (
                    "As documented in Wipro's quarterly earnings releases and coverage in Business Standard and Mint, Wipro and rival tier-1 IT service providers have spent the last several quarters streamlining Strategic Market Units (SMUs), cutting overlapping management layers, and improving operating margins amid slower consulting demand in North America and Europe.\n\n"
                    "Across Chennai campuses such as Sholinganallur ELCOT SEZ and Guindy, as well as Bengaluru headquarters, purely administrative project management and delivery-coordination positions (typically 8 to 15 years of experience) are steadily being folded into hands-on technical architect or engineering manager roles."
                ),
                "p_ta": (
                    "Wipro-வின் காலாண்டு நிதி அறிக்கைகள் மற்றும் Business Standard, Mint செய்திகளின்படி, வட அமெரிக்கா மற்றும் ஐரோப்பாவில் ஆலோசனைத் தேவை மந்தமானதைத் தொடர்ந்து Wipro மற்றும் சக IT நிறுவனங்கள் நிர்வாக அடுக்குகளைக் குறைத்து செலவுக் கட்டுப்பாட்டைத் தீவிரப்படுத்தியுள்ளன.\n\n"
                    "சென்னை சோழிங்கநல்லூர் ELCOT SEZ, கிண்டி மற்றும் பெங்களூரு வளாகங்களில் நேரடி தொழில்நுட்பப் பணி இன்றி ஒருங்கிணைப்பு மட்டும் செய்யும் 8–15 ஆண்டு அனுபவ மேலாளர் பதவிகள், டெக்னிக்கல் ஆர்க்கிடெக்ட் மற்றும் என்ஜினீயரிங் மேலாளர் பதவிகளுடன் இணைக்கப்படுகின்றன."
                ),
            },
            {
                "h_en": "Payout items senior employees frequently overlook",
                "h_ta": "மூத்த ஊழியர்கள் அடிக்கடி தவறவிடும் இறுதிப் பண விவரங்கள்",
                "p_en": (
                    "Experienced staff walking out of an unexpected HR call often focus only on the relieving letter and miss lakhs in statutory or contractual dues. Verify four items line by line: (1) full notice pay in lieu if released early, (2) gratuity calculated as (15 / 26) × last drawn (Basic + DA) × completed years of service, (3) encashment of accumulated earned/privilege leave, and (4) quarterly variable pay or approved expense claims already earned.\n\n"
                    "Do not overlook medical cover: corporate group family insurance ends at midnight on your Last Working Day. Initiate insurer portability at least 15 days beforehand so parents' and family pre-existing waiting periods stay intact."
                ),
                "p_ta": (
                    "திடீர் HR சந்திப்பில் பல மூத்த ஊழியர்கள் ரிலீவிங் கடிதத்தை மட்டும் பார்த்துவிட்டு லட்சக்கணக்கான ரூபாய் உரிமைகளைச் சரிபார்க்கத் தவறுகிறார்கள். நான்கு விவரங்களைக் கட்டாயம் சரிபாருங்கள்: (1) முழு நோட்டீஸ் கால சம்பளம், (2) (15 / 26) × கடைசி (Basic + DA) × பணி ஆண்டுகள் என்ற கிராஜுவிட்டி, (3) மீதமுள்ள விடுப்புப் பணம், (4) ஏற்கனவே சேர வேண்டிய காலாண்டு போனஸ்/பயணப் படியின் நிலுவை.\n\n"
                    "அலுவலகக் குடும்ப மருத்துவக் காப்பீடு கடைசி வேலை நாளோடு முடிந்துவிடும். காத்திருப்புக் காலத்தை இழக்காமல் இருக்க 15 நாட்கள் முன்பே Portability கோரிக்கை அளியுங்கள்."
                ),
            },
            {
                "h_en": "Repositioning an 8–15 year resume for Chennai and Bengaluru GCCs",
                "h_ta": "8–15 ஆண்டு அனுபவ ரெஸ்யூமை இன்றைய GCC சந்தைக்கு ஏற்ப மாற்றுவது",
                "p_en": (
                    "Hiring leaders at Chennai GCCs, BFSI tech hubs, and mid-sized product companies skip generic 'managed a 25-member delivery team' resumes. Lead with tangible business outcomes — cloud migration savings, SLA uptime gains, platform modernisation, or client account growth.\n\n"
                    "Pair your delivery leadership with current hands-on fluency in cloud cost ops, data pipelines, security governance, or AI-assisted engineering workflows, and lean on warm referrals from former clients and engineering peers."
                ),
                "p_ta": (
                    "'25 பேர் கொண்ட அணியை வழிநடத்தினேன்' என்ற பொதுவான வரிகளுக்குப் பதில் நீங்கள் சேமித்த செலவு, மேம்படுத்திய SLA செயல்திறன் மற்றும் நவீனமாக்கிய தொழில்நுட்பங்களை எண்களுடன் குறிப்பிடுங்கள்.\n\n"
                    "சென்னை GCC மற்றும் வங்கி டெக் மையங்களில் முன்னாள் சக ஊழியர்கள் வழியாக நேரடி பரிந்துரை (Referral) பெறுவது விரைவான நேர்காணல் வாய்ப்பைத் தரும்."
                ),
            },
        ),
        "checklist_en": (
            "Check if your tenure has crossed 4 years and 240 days — verify gratuity eligibility on exact (Basic + DA).",
            "Download earned leave balances, quarterly variable pay letters, and last 6 payslips before portal access ends.",
            "Request corporate health insurance portability at least 15 days before your Last Working Day.",
            "Map your savings plus estimated final settlement against monthly EMIs and school fees so you negotiate calmly.",
        ),
        "checklist_ta": (
            "உங்கள் பணிக்காலம் 4 ஆண்டு 240 நாட்களைத் தாண்டியுள்ளதா எனப் பார்த்து (Basic + DA) அடிப்படையில் கிராஜுவிட்டியைச் சரிபாருங்கள்.",
            "நிறுவன போர்டல் அணுகல் முடிவதற்குள் மீதி விடுப்பு நாட்கள், போனஸ் கடிதங்கள் மற்றும் 6 மாத ரசீதுகளைச் சேமித்து வையுங்கள்.",
            "குடும்ப மருத்துவக் காப்பீட்டை இழக்காமல் இருக்க கடைசி வேலை நாளுக்கு 15 நாட்கள் முன்பே Portability கோரிக்கை அளியுங்கள்.",
            "உங்கள் சேமிப்பும் இறுதித் தொகையும் எத்தனை மாதம் EMI மற்றும் குடும்பச் செலவைத் தாங்கும் என்பதை முன்கூட்டியே கணக்கிடுங்கள்.",
        ),
        "sources": (
            {
                "name_en": "The Hindu BusinessLine — IT Services & Corporate Restructuring",
                "name_ta": "The Hindu BusinessLine — IT & நிறுவன மறுசீரமைப்புச் செய்திகள்",
                "note_en": "Coverage of Wipro's operating-model changes, SMU realignments, and Indian IT margin drives.",
                "note_ta": "Wipro நிர்வாக மறுசீரமைப்பு மற்றும் இந்திய IT நிறுவன லாப வரம்பு நடவடிக்கைகள் குறித்த செய்திகள்.",
                "url": "https://www.thehindubusinessline.com/info-tech/",
                "official": False,
            },
            {
                "name_en": "Mint — Indian IT Earnings & Workforce Analysis",
                "name_ta": "Mint — இந்திய IT நிதி அறிக்கை & ஊழியர் பகுப்பாய்வு",
                "note_en": "Quarterly analysis of fewer middle-management layers and utilisation across tier-1 IT firms.",
                "note_ta": "முன்னணி IT நிறுவனங்களில் நடுத்தர மேலாளர் பதவிக் குறைப்பு குறித்த காலாண்டுப் பகுப்பாய்வு.",
                "url": "https://www.livemint.com/technology",
                "official": False,
            },
            {
                "name_en": "Code on Social Security, 2020 (Sections 53 & 56) — India Code",
                "name_ta": "சமூகப் பாதுகாப்புச் சட்டம், 2020 (பிரிவு 53 & 56) — India Code",
                "note_en": "Official Government of India statute portal for gratuity calculation and the 30-day payout timeline.",
                "note_ta": "கிராஜுவிட்டி கணக்கீடு மற்றும் 30 நாள் வழங்கல் விதிக்கான அதிகாரப்பூர்வ சட்டத் தளம்.",
                "url": "https://indiacode.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "cognizant-chennai-project-rampdowns-layoff-news",
        "category": "it-services",
        "cat_en": "IT Services & MNCs",
        "cat_ta": "IT நிறுவனங்கள்",
        "company": "Cognizant",
        "dateline_en": "Chennai / Coimbatore",
        "dateline_ta": "சென்னை / கோவை",
        "published": "2026-12-12",
        "read_mins": 5,
        "title_en": "Cognizant project ramp-downs in Chennai and Coimbatore: Navigating bench rules and exit terms",
        "title_ta": "சென்னை, கோவை Cognizant ப்ராஜெக்ட் குறைப்புகள்: என்ன நடந்தது & பெஞ்ச் வழிகாட்டி",
        "summary_en": "Following Cognizant's NextGen optimisation programme and US healthcare/BFSI client shifts, Chennai and Coimbatore campuses feel project ramp-downs immediately. Here is what happened and how to protect your notice pay.",
        "summary_ta": "Cognizant-இன் NextGen செலவுக் குறைப்புத் திட்டம் மற்றும் அமெரிக்க ஹெல்த்கேர்/BFSI ப்ராஜெக்ட் மாற்றங்கள் சென்னை, கோவை வளாகங்களில் உடனடி தாக்கத்தை ஏற்படுத்துகின்றன. முழு விவரம் இங்கே.",
        "takeaway_en": "Treat the first 14 days after a project release as prime time — pursue internal project openings and outside Chennai or Coimbatore GCC interviews at the same time.",
        "takeaway_ta": "ப்ராஜெக்ட் முடிந்த முதல் 14 நாட்களை மிக முக்கியமாகப் பயன்படுத்தி உள் வாய்ப்புகள் மற்றும் சென்னை/கோவை வெளி நிறுவன நேர்காணல்கள் இரண்டையும் வேகமாகத் தொடங்குங்கள்.",
        "sections": (
            {
                "h_en": "What happened: NextGen optimisation and US account ramp-downs",
                "h_ta": "என்ன நடந்தது: NextGen செலவுக் குறைப்பு & வெளிநாட்டு ப்ராஜெக்ட் மாற்றங்கள்",
                "p_en": (
                    "As reported in Cognizant's SEC quarterly filings and coverage in Business Standard and The Economic Times, the company ran its multi-year NextGen cost-optimisation programme to reduce corporate overhead, consolidate office real estate, and tighten bench utilisation across its India delivery network. With tens of thousands of staff based in Chennai (SIPCOT Siruseri, MEPZ Tambaram, Sholinganallur, and DLF IT Park) and Coimbatore (CHIL SEZ IT Park at Keeranatham/Saravanampatti), every US healthcare, insurance, or BFSI account ramp-down ripples rapidly through Tamil Nadu's IT market.\n\n"
                    "Bench timelines are role-based — typically around 35 days for Associates and Senior Associates and up to 60 days for Programmer Analysts, paired with strict return-to-office attendance tracking and mandatory upskilling on the internal Talent Marketplace. Because dozens of engineers from the same account often enter the bench in the same month, waiting until the final week leaves you competing in a crowded queue."
                ),
                "p_ta": (
                    "Cognizant-இன் காலாண்டு SEC அறிக்கைகள், Business Standard மற்றும் The Economic Times செய்திகளின்படி, அலுவலகச் செலவுகளைக் குறைக்கவும் பெஞ்ச் பயன்பாட்டைக் கட்டுப்படுத்தவும் நிறுவனம் NextGen மறுசீரமைப்புத் திட்டத்தைச் செயல்படுத்தியது. சென்னை (சிறுசேரி SIPCOT, தாம்பரம் MEPZ, சோழிங்கநல்லூர், DLF IT பார்க்) மற்றும் கோவை (கீரணத்தம் / சரவணம்பட்டி CHIL SEZ) வளாகங்களில் பல்லாயிரக்கணக்கானோர் பணிபுரிவதால், அமெரிக்க ஹெல்த்கேர் மற்றும் BFSI ப்ராஜெக்டுகள் குறையும்போது தமிழ்நாடு IT சந்தையில் உடனடி தாக்கம் தெரிகிறது.\n\n"
                    "பெஞ்ச் கால அளவு பதவிக்கு ஏற்ப மாறுபடும் — பொதுவாக Associate / Senior Associate பதவிகளுக்கு சுமார் 35 நாட்களும், Programmer Analyst பதவிகளுக்கு 60 நாட்கள் வரையும் வழங்கப்படுகிறது; இதனுடன் கடுமையான அலுவலக வருகையும் Talent Marketplace திறன் பயிற்சியும் கட்டாயமாக்கப்பட்டுள்ளன. கடைசி வாரம் வரை காத்திருக்காமல் முதல் வாரத்திலேயே செயல்படுவது அவசியம்."
                ),
            },
            {
                "h_en": "What to verify before signing a mutual separation",
                "h_ta": "வெளியேற்றக் கடிதத்தில் கையெழுத்திடும் முன் சரிபார்க்க வேண்டியவை",
                "p_en": (
                    "If HR proposes a mutual separation after an unbilled cycle, pause and read every clause carefully. Confirm your exact Last Working Day, whether full notice period salary (typically 60 or 90 days depending on grade) will be paid in lieu, your unused earned leave cash, and the settlement credit timeline.\n\n"
                    "Request written confirmation by email that your Experience and Relieving Letter will state standard separation with zero negative performance wording — a crucial detail for background checks at future employers."
                ),
                "p_ta": (
                    "பெஞ்ச் காலத்திற்குப் பின் HR பரஸ்பர வெளியேற்றம் (Mutual Separation) குறித்துப் பேசினால் ஒவ்வொரு வரியையும் நிதானமாகப் படியுங்கள். கடைசி வேலை நாள் (LWD), பதவிக்கு ஏற்ப 60 அல்லது 90 நாள் முழு நோட்டீஸ் சம்பளம், மீதி விடுப்புப் பணம் மற்றும் பணம் வரவு வைக்கப்படும் தேதி ஆகியவற்றை மெயிலில் உறுதிப்படுத்துங்கள்.\n\n"
                    "அடுத்த நிறுவனத்தின் பின்னணி சரிபார்ப்பு (BGV) சுமூகமாக நடக்க, எதிர்மறைக் குறிப்பு இல்லாத அனுபவ மற்றும் ரிலீவிங் கடிதம் வழங்கப்படும் என்பதையும் எழுத்துப்பூர்வமாகப் பெறுங்கள்."
                ),
            },
            {
                "h_en": "Beware of fake 'immediate placement' WhatsApp scams",
                "h_ta": "பெஞ்ச் செய்திகளுக்குப் பின் வரும் போலி WhatsApp வேலை மோசடிகள்",
                "p_en": (
                    "Whenever bench or restructuring news trends in Chennai or Coimbatore tech groups, scam recruiters immediately target laid-off engineers on WhatsApp and Telegram — demanding ₹999 to ₹5,000 for 'ATS resume rebuilding', 'direct HR interview slots', or 'refundable laptop deposits'.\n\n"
                    "No legitimate MNC, GCC, or hiring partner charges candidates a single rupee. Always check suspicious messages using our Fake Job / HR Check tool before replying or sharing Aadhaar/PAN copies."
                ),
                "p_ta": (
                    "சென்னை, கோவை IT வட்டாரங்களில் பெஞ்ச் செய்திகள் பரவும்போதெல்லாம், போலி முகவர்கள் WhatsApp-இல் தொடர்புகொண்டு 'ATS ரெஸ்யூம் மாற்றம்', 'நேரடி நேர்காணல் ஸ்லாட்' அல்லது 'லேப்டாப் டெபாசிட்' என ₹999 முதல் ₹5,000 வரை கேட்பார்கள்.\n\n"
                    "எந்த உண்மையான நிறுவனமும் வேலைக்குப் பணம் கேட்காது. சந்தேகமான HR செய்தி வந்தால் பதில் அனுப்பும் முன் எங்கள் போலி வேலை / HR சோதனை கருவியில் சரிபாருங்கள்."
                ),
            },
        ),
        "checklist_en": (
            "Apply actively on the internal talent marketplace from Day 1 of bench and save email confirmations.",
            "Verify your grade's exact notice period (60 vs 90 days) in your offer letter before any HR exit call.",
            "Collect an official IT asset return receipt when handing back your laptop and ID badge.",
            "Target Chennai healthcare analytics, BFSI GCCs, and Coimbatore product engineering firms while your domain experience is current.",
        ),
        "checklist_ta": (
            "பெஞ்ச் முதல் நாளிலிருந்தே உள் வாய்ப்புகளுக்கு விண்ணப்பித்து மெயில் ஆதாரங்களைச் சேமித்து வையுங்கள்.",
            "HR அழைப்பிற்கு முன்பே உங்கள் ஆஃபர் கடிதத்தில் உள்ள நோட்டீஸ் காலத்தை (60 அல்லது 90 நாட்கள்) சரிபாருங்கள்.",
            "லேப்டாப் மற்றும் அடையாள அட்டையை ஒப்படைக்கும்போது அதிகாரப்பூர்வ ரசீதை மெயிலில் பெறுங்கள்.",
            "சென்னை ஹெல்த்கேர்/வங்கி GCC நிறுவனங்களிலும் கோவை மென்பொருள் நிறுவனங்களிலும் உடனடியாக விண்ணப்பியுங்கள்.",
        ),
        "sources": (
            {
                "name_en": "The Hindu BusinessLine — IT Services & Global Tech",
                "name_ta": "The Hindu BusinessLine — உலகளாவிய டெக் & IT சேவைச் செய்திகள்",
                "note_en": "Reporting on Cognizant's NextGen restructuring plan, real-estate consolidation, and workforce updates.",
                "note_ta": "Cognizant-இன் NextGen மறுசீரமைப்புத் திட்டம் மற்றும் ஊழியர் மாற்றங்கள் குறித்த செய்திகள்.",
                "url": "https://www.thehindubusinessline.com/info-tech/",
                "official": False,
            },
            {
                "name_en": "The Economic Times — IT & Chennai Tech Corridor",
                "name_ta": "The Economic Times — IT & சென்னை டெக் செய்திகள்",
                "note_en": "Coverage of Cognizant India bench cycles, campus shifts, and Tamil Nadu hiring trends.",
                "note_ta": "Cognizant இந்தியா பெஞ்ச் மாற்றங்கள் மற்றும் தமிழ்நாடு IT வேலை நிலவரம்.",
                "url": "https://economictimes.indiatimes.com/tech/information-tech",
                "official": False,
            },
            {
                "name_en": "EPFO Official Website & Member Services",
                "name_ta": "EPFO அதிகாரப்பூர்வ இணையதளம்",
                "note_en": "Official Government of India portal to check PF credits, UAN passbook, and Date of Exit after separation.",
                "note_ta": "பணிநீக்கத்திற்குப் பின் PF இருப்பு மற்றும் Date of Exit சரிபார்க்கும் அதிகாரப்பூர்வ தளம்.",
                "url": "https://www.epfo.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "hcltech-techm-accenture-it-restructuring-news",
        "category": "it-services",
        "cat_en": "IT Services & MNCs",
        "cat_ta": "IT நிறுவனங்கள்",
        "company": "HCLTech · TechM · Accenture",
        "dateline_en": "Chennai / Madurai",
        "dateline_ta": "சென்னை / மதுரை",
        "published": "2026-12-09",
        "read_mins": 5,
        "title_en": "Why HCLTech, Tech Mahindra and Accenture teams in Chennai and Madurai are seeing role shifts",
        "title_ta": "சென்னை, மதுரை HCLTech, Tech Mahindra, Accenture அணிகளில் ஏன் பணி மாற்றங்கள் நடக்கின்றன?",
        "summary_en": "Tech Mahindra's Project Fortius turnaround, Accenture's global GenAI realignment, and overseas telecom/BPO contract renewals are reshaping operations across Chennai, Madurai, and Coimbatore. Here is how to prepare early.",
        "summary_ta": "Tech Mahindra-வின் Project Fortius சீரமைப்பு, Accenture-இன் AI மாற்றம் மற்றும் வெளிநாட்டு டெலிகாம்/BPO ஒப்பந்தப் புதுப்பிப்புகள் சென்னை, மதுரை, கோவை வளாகங்களில் தாக்கத்தை ஏற்படுத்துகின்றன.",
        "takeaway_en": "Do not wait for a client contract end date to test the job market. Spot early project sunset signs, build a six-month family savings cushion, and keep your local Tamil Nadu network active.",
        "takeaway_ta": "வாடிக்கையாளர் ஒப்பந்தம் முடியும் தேதி வரை காத்திருக்காமல், ப்ராஜெக்ட் குறையும் அறிகுறிகளை முன்கூட்டியே கவனித்து 6 மாத குடும்பச் சேமிப்பை உருவாக்குங்கள்.",
        "sections": (
            {
                "h_en": "What happened: Global turnaround plans and BPO automation",
                "h_ta": "என்ன நடந்தது: நிறுவன மறுசீரமைப்புத் திட்டங்களும் BPO ஆட்டோமேஷனும்",
                "p_en": (
                    "Across recent earnings reports and coverage in Mint and The Economic Times, three major employers with deep Tamil Nadu footprints have been executing multi-year efficiency plans: Accenture's global workforce optimisation and pivot toward AI/cloud services, Tech Mahindra's three-year 'Project Fortius' turnaround aimed at recovering operating margins amid telecom-sector softness, and HCLTech's selective project transitions across managed IT and engineering services.\n\n"
                    "With major campuses in Chennai (Sholinganallur, Ambattur), Madurai (ELCOT IT Park, Vadapalanji), and Coimbatore, overseas contract renewals now routinely demand 20–30% automation gains — steadily compressing Tier-1 helpdesk, voice BPO, and routine infrastructure monitoring seats."
                ),
                "p_ta": (
                    "சமீபத்திய நிதி அறிக்கைகள் மற்றும் Mint, The Economic Times செய்திகளின்படி, தமிழ்நாட்டில் பெரிய வளாகங்களைக் கொண்ட மூன்று முக்கிய நிறுவனங்கள் செலவுக் கட்டுப்பாட்டு மாற்றங்களைச் செயல்படுத்தியுள்ளன: Accenture-இன் உலகளாவிய AI/Cloud மாற்றம், டெலிகாம் மந்தநிலையைச் சமாளிக்க Tech Mahindra அறிவித்த 'Project Fortius' லாப மீட்புத் திட்டம் மற்றும் HCLTech-இன் ப்ராஜெக்ட் மறுசீரமைப்புகள்.\n\n"
                    "சென்னை (சோழிங்கநல்லூர், அம்பத்தூர்), மதுரை (வடபழஞ்சி ELCOT IT பார்க்) மற்றும் கோவை வளாகங்களில் வெளிநாட்டு ஒப்பந்தங்கள் புதுப்பிக்கப்படும்போது 20–30% ஆட்டோமேஷன் கோரப்படுவதால், L1 சப்போர்ட் மற்றும் வாய்ஸ் BPO பணியிடங்கள் குறைந்து வருகின்றன."
                ),
            },
            {
                "h_en": "Protecting your EMI and household cash flow early",
                "h_ta": "வீட்டு EMI மற்றும் மாதச் செலவை முன்கூட்டியே காப்பது எப்படி?",
                "p_en": (
                    "Watch for practical warning signs before any HR call arrives: no replacement hiring when teammates leave, cancelled shift allowances, or sudden 'knowledge transfer' requests to automated workflows. The moment a client account enters wind-down mode, calculate how many months your savings plus estimated final settlement will cover rent, groceries, and EMIs.\n\n"
                    "Trimming non-essential spending early keeps you away from high-interest personal loans or credit-card debt if a job search takes 60 to 90 days."
                ),
                "p_ta": (
                    "காலியான இடங்களுக்குப் புதிய ஆள் எடுக்காமல் இருப்பது, ஷிப்ட் படி குறைவது அல்லது திடீரென Knowledge Transfer கேட்பது போன்ற அறிகுறிகளை முன்கூட்டியே கவனியுங்கள். ப்ராஜெக்ட் முடியும் நிலை தெரிந்தவுடன் உங்கள் சேமிப்பும் இறுதி செட்டில்மென்ட்டும் எத்தனை மாதம் வாடகை மற்றும் EMI-யைத் தாங்கும் எனக் கணக்கிடுங்கள்.\n\n"
                    "தேவையற்ற செலவுகளை முன்கூட்டியே குறைப்பது, வேலை தேடும் 2–3 மாதங்களில் அதிக வட்டி தனிநபர் கடனில் சிக்குவதைத் தடுக்கும்."
                ),
            },
            {
                "h_en": "Turning local availability into an advantage in Madurai, Coimbatore and Chennai",
                "h_ta": "மதுரை, கோவை, சென்னையில் உள்ளூர் ஊழியர்களுக்கான சாதகம்",
                "p_en": (
                    "Hiring managers in tier-2 hubs like Madurai and Coimbatore — and hybrid teams across Chennai — increasingly favour immediate joiners who already live locally and will not drop out over relocation. Post your exact domain, shift readiness, and district on வேலைPechu so local leads and peers can reply publicly."
                ),
                "p_ta": (
                    "மதுரை, கோவை போன்ற நகரங்களிலும் சென்னை ஹைப்ரிட் அணிகளிலும் இடமாற்றச் சிக்கல் இன்றி உடனே சேரக்கூடிய உள்ளூர் ஊழியர்களுக்கு நிறுவனங்கள் முன்னுரிமை அளிக்கின்றன. உங்கள் திறன், அனுபவம் மற்றும் மாவட்டத்தை வேலைPechu-இல் பொதுவாகப் பதிவிட்டு வாய்ப்புகளைப் பெறுங்கள்."
                ),
            },
        ),
        "checklist_en": (
            "If you work in L1 IT support or voice BPO, add one adjacent skill — cloud ops, ServiceNow, SQL reporting, or healthcare RCM.",
            "Save copies of shift-allowance payslips and attendance logs before a project transition closes portal access.",
            "Use our Settlement & Savings Calculator to check how many months your savings will cover rent and EMIs.",
            "State your district and immediate availability clearly on your resume and public job requests.",
        ),
        "checklist_ta": (
            "L1 சப்போர்ட் அல்லது வாய்ஸ் BPO-இல் இருப்பவர்கள் Cloud Ops, ServiceNow, SQL அல்லது ஹெல்த்கேர் RCM போன்ற துணைத் திறனை வளர்த்துக்கொள்ளுங்கள்.",
            "ப்ராஜெக்ட் மாற்றத்திற்கு முன்பே ஷிப்ட் அலவன்ஸ் ரசீதுகள் மற்றும் சம்பள விவரங்களைச் சேமித்து வையுங்கள்.",
            "எங்கள் செட்டில்மென்ட் & சேமிப்புக் கருவியில் உங்கள் மாதச் செலவு எத்தனை மாதம் தாங்கும் என்பதைக் கணக்கிடுங்கள்.",
            "உடனே சேரத் தயார் என்பதையும் உங்கள் மாவட்டத்தையும் ரெஸ்யூம் மற்றும் வேலைPechu பதிவில் தெளிவாகக் குறிப்பிடுங்கள்.",
        ),
        "sources": (
            {
                "name_en": "Mint — Indian IT Turnaround & BPO Coverage",
                "name_ta": "Mint — இந்திய IT & BPO செய்திகள்",
                "note_en": "Reporting on Tech Mahindra's Project Fortius, Accenture global workforce shifts, and HCLTech updates.",
                "note_ta": "Tech Mahindra Project Fortius, Accenture மாற்றங்கள் மற்றும் HCLTech காலாண்டு செய்திகள்.",
                "url": "https://www.livemint.com/technology",
                "official": False,
            },
            {
                "name_en": "The Economic Times — Tech & IT Services",
                "name_ta": "The Economic Times — டெக் & IT சேவைகள்",
                "note_en": "Coverage of telecom IT contract renewals, AI automation impact on BPO, and tier-2 city IT parks.",
                "note_ta": "டெலிகாம் IT ஒப்பந்தங்கள், BPO ஆட்டோமேஷன் தாக்கம் மற்றும் மதுரை/கோவை IT பூங்கா செய்திகள்.",
                "url": "https://economictimes.indiatimes.com/tech/information-tech",
                "official": False,
            },
            {
                "name_en": "Ministry of Labour & Employment, Govt. of India",
                "name_ta": "இந்திய அரசு — தொழிலாளர் நல அமைச்சகம்",
                "note_en": "Official reference for Indian wage settlement and employee separation rights.",
                "note_ta": "ஊதிய செட்டில்மென்ட் மற்றும் ஊழியர் உரிமைக்கான அதிகாரப்பூர்வ அரசு தளம்.",
                "url": "https://www.labour.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "amazon-india-corporate-operations-layoffs-news",
        "category": "tech-startups",
        "cat_en": "Tech & Startups",
        "cat_ta": "டெக் & ஸ்டார்ட்அப்",
        "company": "Amazon India",
        "dateline_en": "Chennai / Bengaluru",
        "dateline_ta": "சென்னை / பெங்களூரு",
        "published": "2026-12-06",
        "read_mins": 5,
        "title_en": "Amazon India corporate and ops cuts: What happened and what to verify in your severance package",
        "title_ta": "Amazon India கார்ப்பரேட் & செயல்பாட்டுப் பணிநீக்கங்கள்: என்ன நடந்தது & செவரன்ஸ் சரிபார்ப்பு",
        "summary_en": "Successive global efficiency rounds at Amazon — spanning AWS, devices, retail seller services, and HR/recruiting — have periodically reached Chennai Perungudi and Bengaluru teams. Here is every severance, RSU, and insurance clause to check.",
        "summary_ta": "AWS, டிவைசஸ், விற்பனையாளர் சேவை மற்றும் ஆளெடுப்புப் பிரிவுகளில் Amazon நடத்திய உலகளாவிய செலவுக் குறைப்பு நடவடிக்கைகள் சென்னை பெருங்குடி மற்றும் பெங்களூரு அணிகளையும் தொட்டுள்ளன. செவரன்ஸ், RSU சரிபார்ப்பு இங்கே.",
        "takeaway_en": "Global tech severance packages usually include notice pay plus additional severance weeks and extended health cover — verify TDS tax treatment, RSU vesting cut-offs, and EPFO exit dates carefully.",
        "takeaway_ta": "பெரிய டெக் நிறுவன செட்டில்மென்ட்டில் நோட்டீஸ் சம்பளத்துடன் கூடுதல் வார செவரன்ஸ் மற்றும் மருத்துவக் காப்பீடு நீட்டிப்பு இருக்கும்; TDS வரி, RSU தேதி மற்றும் PF வெளியேற்றத் தேதியைச் சரிபாருங்கள்.",
        "sections": (
            {
                "h_en": "What happened: Global corporate streamlining reaches India hubs",
                "h_ta": "என்ன நடந்தது: உலகளாவிய செலவுக் குறைப்பு இந்திய மையங்களை எட்டியது",
                "p_en": (
                    "As widely documented by The Economic Times, The Hindu, and Business Standard across 2023–2026, Amazon has conducted periodic targeted restructurings across corporate functions — including People Experience & Technology (HR/recruiting), Devices & Services, Kindle, Stores/retail seller operations, and selected AWS sub-teams — alongside leadership directives to flatten manager-to-contributor ratios and adopt AI-driven workflows.\n\n"
                    "Because Amazon operates major corporate offices in Chennai (Perungudi SP Infocity and World Trade Center), Bengaluru, and Hyderabad, global unit reorganisations directly impact Indian corporate and support staff — even while cloud, data-centre, and seasonal warehouse investments continue in parallel."
                ),
                "p_ta": (
                    "The Economic Times, The Hindu மற்றும் Business Standard ஊடகங்களில் 2023–2026 காலத்தில் தொடர்ந்து பதிவானபடி, நிர்வாக அடுக்குகளைக் குறைக்கவும் AI கருவிகளைப் பயன்படுத்தவும் Amazon நிறுவனம் HR/ஆளெடுப்பு (PXT), டிவைசஸ், Kindle, ரீடெய்ல் விற்பனையாளர் சேவை மற்றும் சில AWS துணைப் பிரிவுகளில் பல கட்ட மறுசீரமைப்புகளை நடத்தியுள்ளது.\n\n"
                    "சென்னை (பெருங்குடி SP Infocity, WTC), பெங்களூரு மற்றும் ஹைதராபாத் அலுவலகங்களில் பெரிய கார்ப்பரேட் அணிகள் உள்ளதால், கிளவுட்/டேட்டா சென்டர் முதலீடுகள் தொடர்ந்தாலும் உலகளாவிய பிரிவு மாற்றங்கள் இந்திய ஊழியர்களை நேரடியாகப் பாதிக்கின்றன."
                ),
            },
            {
                "h_en": "Four critical lines to check in any MNC severance letter",
                "h_ta": "பன்னாட்டு நிறுவன செவரன்ஸ் கடிதத்தில் பார்க்க வேண்டிய 4 முக்கிய வரிகள்",
                "p_en": (
                    "Unlike cash-strapped startups, global tech multinationals generally offer structured severance agreements — yet employees still lose substantial money if they overlook the fine print. Check four lines first: (1) confirm that full notice pay is paid in addition to extra ex-gratia severance weeks rather than folded together; (2) check your exact RSU (Restricted Stock Unit) vesting calendar — if a major vest falls days after your proposed exit date, ask HR politely whether the separation date can align.\n\n"
                    "(3) Note the exact expiry date of extended corporate medical cover for parents and dependents; and (4) save your final settlement tax breakdown so your chartered accountant or ITR filing claims eligible leave-encashment and gratuity exemptions."
                ),
                "p_ta": (
                    "பன்னாட்டு நிறுவனங்கள் முறையான செவரன்ஸ் கடிதம் வழங்கினாலும், நுணுக்கமான விவரங்களைப் படிக்காமல் விட்டால் பெரிய பண இழப்பு ஏற்படும். நான்கு வரிகளைக் கட்டாயம் பாருங்கள்: (1) நோட்டீஸ் கால சம்பளம் கூடுதல் செவரன்ஸ் வாரங்களுடன் தனித்தனியாக வழங்கப்படுகிறதா; (2) உங்களிடம் RSU பங்குகள் இருந்தால் அவை கைக்கு வரும் (Vesting) தேதி வெளியேற்றத் தேதிக்கு மிக அருகில் உள்ளதா.\n\n"
                    "(3) பெற்றோர் மற்றும் குடும்பத்தினருக்கான நீட்டிக்கப்பட்ட மருத்துவக் காப்பீடு எப்போது முடிகிறது; (4) வருமான வரித் தாக்கலுக்கு (ITR) இறுதி செட்டில்மென்ட் வரி பிடித்த அறிக்கையைப் பாதுகாப்பாகச் சேமித்து வையுங்கள்."
                ),
            },
            {
                "h_en": "How to discuss a global reorganisation calmly in your next interview",
                "h_ta": "அடுத்த நேர்காணலில் பணிநீக்கத்தைப் பற்றி அமைதியாகப் பேசுவது எப்படி?",
                "p_en": (
                    "Recruiters across Chennai, Bengaluru, and Hyderabad recognise global tech reorganisations immediately and do not treat them as individual performance failure. Keep your summary crisp: 'Our regional unit was restructured as part of a global reorganisation and my role was impacted along with the team. I can join immediately and focus on results from week one.'\n\n"
                    "Avoid criticising your former employer — calm clarity earns trust and speeds up offer rollouts."
                ),
                "p_ta": (
                    "உலகளாவிய டெக் மறுசீரமைப்புகளை இந்திய நேர்காணலாளர்கள் நன்கு புரிந்து வைத்திருக்கிறார்கள். சுருக்கமாக, 'உலகளாவிய மறுசீரமைப்பில் எங்கள் பிரிவு மாற்றியமைக்கப்பட்டதால் பலருடன் என் பதவியும் பாதிக்கப்பட்டது; இப்போது உடனே சேர்ந்து பணியாற்றத் தயாராக உள்ளேன்' எனச் சொல்லுங்கள்.\n\n"
                    "பழைய நிறுவனத்தைக் குறை கூறாமல் அமைதியாகப் பேசுவது உங்கள் மீதான நம்பிக்கையை அதிகரிக்கும்."
                ),
            },
        ),
        "checklist_en": (
            "Confirm notice pay and severance weeks are itemised separately, plus gratuity if tenure crosses 4.5–5 years.",
            "Download RSU broker statements and check vesting dates before internal SSO login ends.",
            "Record the exact end date of extended corporate family/parent health insurance and arrange backup cover.",
            "Verify your EPFO Date of Exit and keep your full settlement payslip ready for ITR filing.",
        ),
        "checklist_ta": (
            "நோட்டீஸ் சம்பளமும் கூடுதல் செவரன்ஸ் தொகையும் தனித்தனியாக உள்ளதா மற்றும் கிராஜுவிட்டி விவரத்தைச் சரிபாருங்கள்.",
            "அலுவலக லாகின் முடிவதற்குள் RSU பங்கு அறிக்கைகளையும் Vesting தேதிகளையும் பதிவிறக்கம் செய்து வையுங்கள்.",
            "குடும்ப மருத்துவக் காப்பீடு முடியும் தேதியைக் குறித்து வைத்து, முன்கூட்டியே மாற்றுக் காப்பீடு ஏற்பாடு செய்யுங்கள்.",
            "EPFO வெளியேற்றத் தேதியையும் வருமான வரித் தாக்கலுக்கான இறுதி சம்பள ரசீதையும் பாதுகாப்பாக வையுங்கள்.",
        ),
        "sources": (
            {
                "name_en": "The Economic Times — Big Tech & India GCC Coverage",
                "name_ta": "The Economic Times — உலகளாவிய டெக் & இந்திய அலுவலகச் செய்திகள்",
                "note_en": "Reporting on Amazon's global corporate, devices, retail, and manager-layer streamlining in India.",
                "note_ta": "Amazon-இன் கார்ப்பரேட், டிவைசஸ் மற்றும் நிர்வாக அடுக்கு மாற்றங்கள் குறித்த செய்திகள்.",
                "url": "https://economictimes.indiatimes.com/tech/information-tech",
                "official": False,
            },
            {
                "name_en": "The Hindu — Business & Technology Desk",
                "name_ta": "The Hindu — வணிகம் & தொழில்நுட்பச் செய்திகள்",
                "note_en": "Coverage of Amazon India corporate team reorganisations and Indian tech workplace policies.",
                "note_ta": "Amazon India கார்ப்பரேட் அணி மாற்றங்கள் மற்றும் இந்திய டெக் பணிச்சூழல் செய்திகள்.",
                "url": "https://www.thehindu.com/business/",
                "official": False,
            },
            {
                "name_en": "Income Tax India Portal (Form 26AS / AIS)",
                "name_ta": "இந்திய வருமான வரித் துறை தளம்",
                "note_en": "Official portal to verify TDS deposits on severance and leave encashment payouts.",
                "note_ta": "செவரன்ஸ் மற்றும் விடுப்புப் பண TDS வரி விவரங்களைச் சரிபார்க்கும் அதிகாரப்பூர்வ தளம்.",
                "url": "https://www.incometax.gov.in/iec/foportal/",
                "official": True,
            },
        ),
    },
    {
        "slug": "flipkart-swiggy-paytm-indian-startup-layoffs",
        "category": "tech-startups",
        "cat_en": "Tech & Startups",
        "cat_ta": "டெக் & ஸ்டார்ட்அப்",
        "company": "Flipkart · Paytm · Swiggy",
        "dateline_en": "Bengaluru / Chennai",
        "dateline_ta": "பெங்களூரு / சென்னை",
        "published": "2026-12-03",
        "read_mins": 5,
        "title_en": "Inside the hiring and layoff cycle at Flipkart, Swiggy and Paytm",
        "title_ta": "Flipkart, Swiggy, Paytm ஸ்டார்ட்அப் பணிநீக்கங்கள்: என்ன நடந்தது & ஊழியர் வழிகாட்டி",
        "summary_en": "Annual performance trims at Flipkart, post-RBI restructuring at Paytm, and profitability discipline at Swiggy show how India's consumer internet sector has changed — impacting both Bengaluru tech teams and Tamil Nadu city ops.",
        "summary_ta": "Flipkart-இன் வருடாந்திர மதிப்பாய்வுக் குறைப்புகள், RBI கட்டுப்பாட்டுக்குப் பிந்தைய Paytm மறுசீரமைப்பு மற்றும் Swiggy-இன் லாப இலக்கு மாற்றங்கள் ஊழியர்களை எப்படிப் பாதிக்கின்றன எனப் பார்ப்போம்.",
        "takeaway_en": "Before returning your company laptop, get written confirmation on your personal email covering pending sales incentives, notice pay, ESOP exercise windows, and your relieving letter date.",
        "takeaway_ta": "நிறுவன லேப்டாப்பை ஒப்படைக்கும் முன்பே நிலுவை ஊக்கத்தொகை, நோட்டீஸ் சம்பளம், ESOP கால அவகாசம் மற்றும் ரிலீவிங் கடிதம் வரும் தேதியைத் தனிப்பட்ட மெயிலில் எழுத்துப்பூர்வமாகப் பெறுங்கள்.",
        "sections": (
            {
                "h_en": "What happened: From growth spending to quarterly profitability",
                "h_ta": "என்ன நடந்தது: வேகமான விரிவாக்கத்திலிருந்து லாப இலக்கிற்கு மாற்றம்",
                "p_en": (
                    "Indian consumer internet leaders have moved firmly into a profitability-first phase, as widely tracked by The Economic Times, The Hindu, and Business Standard. Flipkart has tied annual performance reviews to tighter bottom-tier exits across departments (including rounds of 250–300+ roles) while balancing rivalry in quick commerce and IPO preparation. Paytm undertook major restructuring across sales, merchant operations, and support following RBI restrictions on Paytm Payments Bank, leaning heavily on AI-assisted customer service. Swiggy similarly streamlined corporate and Instamart quick-commerce functions (cutting 340+ roles in recent restructuring) amid intense competition.\n\n"
                    "Across Tamil Nadu — from Chennai and Coimbatore to Madurai and Trichy — these shifts touch city-operations executives, merchant onboarding staff, territory sales leads, and support specialists just as much as Bengaluru engineers."
                ),
                "p_ta": (
                    "The Economic Times, The Hindu மற்றும் Business Standard செய்திகளின்படி, இந்திய முன்னணி ஆன்லைன் நிறுவனங்கள் இப்போது லாபத்தை முதன்மைப்படுத்தும் கட்டத்திற்கு மாறியுள்ளன. Flipkart வருடாந்திர மதிப்பாய்வில் கீழ் நிலை செயல்திறன் மதிப்பீடுகள் வழியாகப் பல பிரிவுகளில் (சுமார் 250–300+ பணியிடங்கள்) ஆள்குறைப்பு செய்து வருகிறது. Paytm Payments Bank மீதான RBI கட்டுப்பாடுகளுக்குப் பிறகு Paytm நிறுவனம் சேல்ஸ், மெர்ச்சன்ட் ஆபரேஷன்ஸ் மற்றும் சப்போர்ட் பிரிவுகளில் பெரிய அளவிலான ஆள்குறைப்பை நடத்தி AI சேவைக்கு மாறியது. Swiggy-யும் Instamart மற்றும் கார்ப்பரேட் பிரிவுகளில் கடும் போட்டிக்கு இடையே சுமார் 340+ பணியிடங்களைக் குறைத்து செலவுக் கட்டுப்பாட்டைத் தீவிரப்படுத்தியது.\n\n"
                    "பெங்களூரு டெக் ஊழியர்கள் மட்டுமல்லாது சென்னை, கோவை, மதுரை, திருச்சியில் பணியாற்றும் சேல்ஸ், மெர்ச்சன்ட் ஆன்போர்டிங் மற்றும் நகர செயல்பாட்டு ஊழியர்களும் இதனால் பாதிக்கப்படுகின்றனர்."
                ),
            },
            {
                "h_en": "Check vested ESOPs, accrued incentives and IT asset receipts",
                "h_ta": "ESOP பங்குகள், சேல்ஸ் இன்சென்டிவ் மற்றும் லேப்டாப் ஒப்படைப்பு ரசீது",
                "p_en": (
                    "Two areas cause the most friction after a consumer-tech exit: pending sales/ops incentives and vested ESOPs. If you met monthly or quarterly targets before leaving, email HR and your reporting manager immediately (CC'ing your personal email) requesting written confirmation of eligible payouts.\n\n"
                    "If you hold vested ESOPs, check your grant letter's post-termination exercise window — many startups allow only 30 to 90 days after exit before unexercised options lapse. Always take a signed or emailed IT handover receipt listing serial numbers when returning laptops, SIM cards, or field tablets so payroll cannot hold your settlement over 'unreturned assets'."
                ),
                "p_ta": (
                    "ஸ்டார்ட்அப் வெளியேற்றத்திற்குப் பின் அதிக சிக்கல் வருவது சேல்ஸ் இன்சென்டிவ் மற்றும் ESOP பங்குகளில்தான். வெளியேறும் முன் நீங்கள் எட்டிய விற்பனை இலக்குகளுக்கான ஊக்கத்தொகை கிடைக்குமா என்பதை HR மற்றும் மேலாளரிடம் (தனிப்பட்ட மெயிலை CC செய்து) எழுத்துப்பூர்வமாக உறுதிப்படுத்துங்கள்.\n\n"
                    "ESOP பங்குகள் இருந்தால் வெளியேறிய எத்தனை நாட்களுக்குள் (பல நிறுவனங்களில் 30–90 நாட்கள்) அவற்றைப் பயன்படுத்த வேண்டும் என்பதைக் கடிதத்தில் சரிபாருங்கள். லேப்டாப், சிம் கார்டு, டேப்லெட் ஒப்படைக்கும்போது சீரியல் எண்ணுடன் கூடிய ரசீதைக் கட்டாயம் பெறுங்கள்."
                ),
            },
            {
                "h_en": "Moving from high-churn startups to steadier employers",
                "h_ta": "ஸ்டார்ட்அப்பிலிருந்து நிலையான நிறுவனங்களுக்கு மாறுவது எப்படி?",
                "p_en": (
                    "Fast-paced startup execution is genuinely valued outside consumer internet. Established Tamil Nadu retail chains, private banks and NBFCs, hospital networks, organised logistics operators, and Chennai GCCs actively hire ex-startup operations leads, analysts, and engineers.\n\n"
                    "Convert startup buzzwords into solid business numbers — monthly sales or order volume handled, merchant retention improved, or customer turnaround time cut."
                ),
                "p_ta": (
                    "ஸ்டார்ட்அப் வேகத்தில் பணியாற்றிய அனுபவம் வங்கி, NBFC, ரீடெய்ல் நிறுவனங்கள், மருத்துவமனை குழுமங்கள், லாஜிஸ்டிக்ஸ் மற்றும் சென்னை GCC நிறுவனங்களில் பெரிதும் மதிக்கப்படுகிறது.\n\n"
                    "நீங்கள் சாதித்த வளர்ச்சி, வாடிக்கையாளர் தக்கவைப்பு, விரைவுபடுத்திய சேவை ஆகியவற்றை எளிய எண்களாக ரெஸ்யூமில் குறிப்பிடுங்கள்."
                ),
            },
        ),
        "checklist_en": (
            "CC your personal email on every separation, incentive, and relieving-letter confirmation before work email closes.",
            "Check your ESOP grant agreement for the post-exit exercise window (often 30–90 days).",
            "Collect an IT asset handover receipt showing serial numbers when returning laptops or field devices.",
            "Pitch your operational numbers cleanly to stable BFSI, retail, logistics, and GCC employers across Tamil Nadu.",
        ),
        "checklist_ta": (
            "அலுவலக மெயில் மூடப்படுவதற்குள் வெளியேற்றம், இன்சென்டிவ் மற்றும் ரிலீவிங் கடித விவரங்களைத் தனிப்பட்ட மெயிலுக்கு CC செய்து உறுதிப்படுத்துங்கள்.",
            "ESOP பங்குகள் இருந்தால் வெளியேறிய பின் பயன்படுத்தும் கால அவகாசத்தை (30–90 நாட்கள்) சரிபாருங்கள்.",
            "லேப்டாப் அல்லது அலுவலகச் சாதனங்களை ஒப்படைக்கும்போது சீரியல் எண்ணுடன் கூடிய ரசீதைப் பெறுங்கள்.",
            "வங்கி, ரீடெய்ல், லாஜிஸ்டிக்ஸ் மற்றும் GCC நிறுவனங்களுக்கு உங்கள் சாதனை எண்களைத் தெளிவாகக் குறிப்பிட்டு விண்ணப்பியுங்கள்.",
        ),
        "sources": (
            {
                "name_en": "The Economic Times — Startups & Consumer Internet",
                "name_ta": "The Economic Times — ஸ்டார்ட்அப் & ஆன்லைன் வணிகம்",
                "note_en": "Reporting on Flipkart annual appraisal cuts, Swiggy restructuring, and Paytm workforce changes.",
                "note_ta": "Flipkart மதிப்பாய்வு மாற்றங்கள், Swiggy மற்றும் Paytm ஆள்குறைப்புச் செய்திகள்.",
                "url": "https://economictimes.indiatimes.com/tech/startups",
                "official": False,
            },
            {
                "name_en": "The Financial Express — Startups & E-Commerce Desk",
                "name_ta": "The Financial Express — ஸ்டார்ட்அப் & ஆன்லைன் வணிகச் செய்திகள்",
                "note_en": "Coverage of post-RBI Paytm restructuring and Indian consumer-tech profitability shifts.",
                "note_ta": "RBI கட்டுப்பாட்டுக்குப் பிந்தைய Paytm மாற்றங்கள் மற்றும் ஸ்டார்ட்அப் லாப இலக்கு அறிக்கைகள்.",
                "url": "https://www.financialexpress.com/business/start-ups/",
                "official": False,
            },
            {
                "name_en": "Samadhan Portal — Ministry of Labour & Employment",
                "name_ta": "சமாதான் தளம் — மத்திய தொழிலாளர் நல அமைச்சகம்",
                "note_en": "Official free government portal for unpaid wage, notice pay, and separation grievances.",
                "note_ta": "நிலுவை சம்பளம் மற்றும் பணி வெளியேற்றப் புகார்களுக்கான அதிகாரப்பூர்வ இலவச அரசு தளம்.",
                "url": "https://samadhan.labour.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "ola-edtech-byjus-startup-layoff-lessons",
        "category": "tech-startups",
        "cat_en": "Tech & Startups",
        "cat_ta": "டெக் & ஸ்டார்ட்அப்",
        "company": "Ola · EdTech Startups",
        "dateline_en": "Bengaluru / Krishnagiri",
        "dateline_ta": "பெங்களூரு / கிருஷ்ணகிரி",
        "published": "2026-11-28",
        "read_mins": 5,
        "title_en": "When a startup delays your salary or PF: Lessons from Ola and EdTech layoffs",
        "title_ta": "ஸ்டார்ட்அப் சம்பளம் அல்லது PF தாமதமானால் என்ன செய்வது? Ola, EdTech பணிநீக்கப் பாடங்கள்",
        "summary_en": "Insolvency turmoil in Indian edtech (such as Byju's) and cost-restructuring rounds across mobility/EV firms left many workers facing delayed final settlements and missing PF credits. Here is the exact free government grievance path.",
        "summary_ta": "Byju's உள்ளிட்ட EdTech நெருக்கடியும் EV/மொபிலிட்டி நிறுவனங்களின் ஆள்குறைப்புகளும் பல ஊழியர்களுக்கு இறுதி சம்பளத் தாமதம் மற்றும் PF வரவு சிக்கலை ஏற்படுத்தின. இதற்கான இலவச அரசு புகார் வழிகள் இங்கே.",
        "takeaway_en": "Check your EPFO Member Passbook every month — not only after losing a job. If PF was deducted on your payslip but never deposited, you can file a free online grievance on EPFiGMS.",
        "takeaway_ta": "வேலை போன பிறகு மட்டுமல்ல, மாதந்தோறும் உங்கள் EPFO பாஸ்புக்கைச் சரிபாருங்கள். சம்பளத்தில் பிடித்த PF கணக்கில் வரவு வைக்கப்படாவிட்டால் EPFiGMS தளத்தில் இலவசப் புகார் அளிக்கலாம்.",
        "sections": (
            {
                "h_en": "What happened: EdTech collapse, EV restructuring and statutory defaults",
                "h_ta": "என்ன நடந்தது: EdTech நெருக்கடி, EV மறுசீரமைப்பு & PF/சம்பளத் தாமதம்",
                "p_en": (
                    "Reporting across The Hindu, The Economic Times, and Business Standard over 2024–2026 highlighted two distinct startup risks every employee should understand. First, during severe insolvency crises like Byju's and wider cuts across test-prep edtech firms, thousands of sales, academic, and support staff faced delayed salaries, stalled final settlements, and cases where PF or TDS shown on payslips had not been deposited with authorities on time.\n\n"
                    "Second, even listed or high-profile EV and mobility companies can run repeated cost-cutting rounds: Ola Electric executed major workforce trims across 2025 (over 1,000 roles across departments) and a further ~5% reduction (~620 roles) in January 2026 focused on front-end automation — impacting support and operations roles connected to its Krishnagiri Futurefactory and regional service network. Both cases show why checking PF and TDS deposits every single month is essential."
                ),
                "p_ta": (
                    "2024–2026 காலத்தில் The Hindu, The Economic Times மற்றும் Business Standard ஊடகங்களில் வெளியான செய்திகள் ஸ்டார்ட்அப் ஊழியர்கள் அறிய வேண்டிய இரண்டு முக்கிய ஆபத்துகளைக் காட்டுகின்றன. முதலாவதாக, Byju's போன்ற கடுமையான EdTech திவால் நெருக்கடிகளின்போது ஆயிரக்கணக்கான விற்பனை, கல்வி மற்றும் சப்போர்ட் ஊழியர்களுக்கு சம்பளத் தாமதம், இறுதி செட்டில்மென்ட் நிலுவை மற்றும் சம்பள ரசீதில் பிடித்த PF/TDS அரசு கணக்கில் செலுத்தப்படாத சிக்கல்கள் ஏற்பட்டன.\n\n"
                    "இரண்டாவதாக, பெரிய EV மற்றும் மொபிலிட்டி நிறுவனங்களிலும் பல கட்ட ஆள்குறைப்பு நடக்கலாம்: Ola Electric 2025-இல் 1,000-க்கும் மேற்பட்ட பணியிடங்களையும், ஜனவரி 2026-இல் மேலும் சுமார் 5% (~620 பணியிடங்கள்) ஆட்டோமேஷன் சார்ந்த குறைப்பையும் அறிவித்தது — இது கிருஷ்ணகிரி Futurefactory மற்றும் சேவை அணிகளை ஒட்டிய பிரிவுகளிலும் தாக்கத்தை ஏற்படுத்தியது. எனவே மாதந்தோறும் உங்கள் PF மற்றும் TDS வரவுகளைச் சரிபார்ப்பது அவசியம்."
                ),
            },
            {
                "h_en": "Build a clean paper trail before portal access disappears",
                "h_ta": "போர்டல் அணுகல் முடிவதற்குள் ஆதாரங்களைச் சேமித்து வையுங்கள்",
                "p_en": (
                    "The moment you notice funding delays, vendor payment holds, or restructuring rumours at a startup, download your offer letter, every monthly payslip, Form 16, bank salary statements, and EPFO passbook PDF to personal storage.\n\n"
                    "If final settlement crosses 30 days, skip angry phone calls. Send calm, dated follow-up emails every 10 days to official HR, payroll, and finance addresses attaching your relieving proof and exact pending calculation."
                ),
                "p_ta": (
                    "நிறுவனத்தில் நிதி நெருக்கடி அல்லது சம்பளத் தாமத அறிகுறிகள் தெரிந்தவுடனே ஆஃபர் கடிதம், அனைத்து மாத சம்பள ரசீதுகள், Form 16, வங்கி அறிக்கை மற்றும் EPFO பாஸ்புக்கைத் தனிப்பட்ட சேமிப்பில் எடுத்து வையுங்கள்.\n\n"
                    "இறுதி செட்டில்மென்ட் 30 நாட்களைத் தாண்டினால் போனில் வாதிடாமல், ஒவ்வொரு 10 நாட்களுக்கும் HR மற்றும் Finance மெயிலுக்கு அமைதியாகத் தேதியுடன் நினைவூட்டல் அனுப்புங்கள்."
                ),
            },
            {
                "h_en": "Official, free government grievance channels in India",
                "h_ta": "இந்தியாவில் உள்ள அதிகாரப்பூர்வ இலவச அரசு புகார் தளங்கள்",
                "p_en": (
                    "Never pay middlemen or 'recovery agents' to chase statutory dues. If PF was deducted on your payslip but missing from your passbook, file a free complaint on EPFiGMS (epfigms.gov.in) attaching your payslips and UAN — EPFO has statutory powers to inspect employers and recover defaults with penalties.\n\n"
                    "For unpaid earned wages, non-managerial employees can file a free claim on the Ministry of Labour's Samadhan portal (samadhan.labour.gov.in) or approach the Assistant Commissioner of Labour in their Tamil Nadu district."
                ),
                "p_ta": (
                    "உங்கள் உரிமையைப் பெற இடைத்தரகர்களுக்குப் பணம் தர வேண்டாம். சம்பளத்தில் பிடித்த PF வரவு வைக்கப்படாவிட்டால் சம்பள ரசீதுகளுடன் epfigms.gov.in தளத்தில் இலவசப் புகார் பதிவு செய்யலாம் — அபராதத்துடன் வசூலிக்க EPFO-வுக்கு அதிகாரம் உள்ளது.\n\n"
                    "உழைத்த சம்பளம் தரப்படாவிட்டால் samadhan.labour.gov.in தளத்திலோ உங்கள் மாவட்டத் தமிழ்நாடு தொழிலாளர் நலத்துறை அலுவலகத்திலோ இலவசமாகப் புகார் அளிக்கலாம்."
                ),
            },
        ),
        "checklist_en": (
            "Check the EPFO Member Passbook once a month to verify employer PF deposits match your payslip.",
            "Check Form 26AS / AIS on incometax.gov.in to confirm deducted TDS is actually remitted.",
            "Keep every HR and Finance follow-up in calm, dated emails from your personal inbox.",
            "Use official free portals — epfigms.gov.in for PF defaults and samadhan.labour.gov.in for unpaid wages.",
        ),
        "checklist_ta": (
            "மாதம் ஒருமுறை EPFO Member Passbook-இல் சம்பளத்தில் பிடித்த PF வரவு வைக்கப்பட்டுள்ளதா எனச் சரிபாருங்கள்.",
            "incometax.gov.in தளத்தில் Form 26AS / AIS மூலம் பிடித்த TDS செலுத்தப்பட்டுள்ளதா என்பதை உறுதிப்படுத்துங்கள்.",
            "HR மற்றும் Finance-க்கு அனுப்பும் அனைத்து நினைவூட்டல்களையும் தனிப்பட்ட மெயிலில் அமைதியாகப் பதிவு செய்யுங்கள்.",
            "PF சிக்கலுக்கு epfigms.gov.in மற்றும் சம்பள நிலுவைக்கு samadhan.labour.gov.in ஆகிய இலவச அரசு தளங்களைப் பயன்படுத்துங்கள்.",
        ),
        "sources": (
            {
                "name_en": "EPFiGMS — Official EPFO Grievance Portal",
                "name_ta": "EPFiGMS — அதிகாரப்பூர்வ EPFO புகார் தளம்",
                "note_en": "Official Government of India portal to report non-deposited PF deductions and claim delays.",
                "note_ta": "வரவு வைக்கப்படாத PF பிடித்தங்கள் மற்றும் தாமதங்களுக்குப் புகார் அளிக்கும் அரசு தளம்.",
                "url": "https://epfigms.gov.in/",
                "official": True,
            },
            {
                "name_en": "Samadhan Portal — Ministry of Labour & Employment",
                "name_ta": "சமாதான் தளம் — மத்திய தொழிலாளர் நல அமைச்சகம்",
                "note_en": "Official portal for filing free industrial and unpaid-wage disputes.",
                "note_ta": "சம்பள நிலுவை மற்றும் பணி உரிமைப் புகார்களுக்கான அதிகாரப்பூர்வ தளம்.",
                "url": "https://samadhan.labour.gov.in/",
                "official": True,
            },
            {
                "name_en": "The Economic Times — Startup & EV Restructuring Reports",
                "name_ta": "The Economic Times — ஸ்டார்ட்அப் & EV செய்திகள்",
                "note_en": "Reporting on Indian edtech insolvency settlements and Ola Electric/Consumer restructuring rounds.",
                "note_ta": "EdTech நிதி நெருக்கடி மற்றும் Ola மறுசீரமைப்பு குறித்த செய்திகள்.",
                "url": "https://economictimes.indiatimes.com/tech/startups",
                "official": False,
            },
        ),
    },
    {
        "slug": "global-tech-ai-automation-layoffs-india-impact",
        "category": "tech-startups",
        "cat_en": "Tech & Startups",
        "cat_ta": "டெக் & ஸ்டார்ட்அப்",
        "company": "Global Tech & AI Shift",
        "dateline_en": "Chennai / Hyderabad",
        "dateline_ta": "சென்னை / ஹைதராபாத்",
        "published": "2026-11-24",
        "read_mins": 5,
        "title_en": "How AI automation is reshaping global tech jobs in Chennai and Bengaluru",
        "title_ta": "AI ஆட்டோமேஷன் மாற்றம்: உலகளாவிய டெக் பணிநீக்கங்களும் சென்னை, பெங்களூரு வாய்ப்புகளும்",
        "summary_en": "Tracked by Layoffs.fyi, NASSCOM GCC reports, and Indian business dailies, global tech giants are shifting budgets toward AI tools and data centres while trimming routine support and manual QA — creating layoffs and GCC hiring in the exact same cities.",
        "summary_ta": "Layoffs.fyi, NASSCOM GCC அறிக்கைகள் மற்றும் இந்திய வணிக ஊடகங்களின்படி, உலகளாவிய டெக் நிறுவனங்கள் AI கருவிகள் மற்றும் டேட்டா சென்டர்களுக்கு முதலீட்டை நகர்த்தி வழக்கமான சப்போர்ட் பணிகளைக் குறைக்கும் அதேநேரத்தில் இந்திய GCC மையங்களில் புதிய ஆளெடுப்பும் நடக்கிறது.",
        "takeaway_en": "AI rarely wipes out whole departments overnight — it compresses repetitive entry-level tasks while raising demand for engineers and analysts who review, integrate, and debug production systems.",
        "takeaway_ta": "AI ஒரே இரவில் முழுத் துறையையும் ஒழிப்பதில்லை; திரும்பத் திரும்பச் செய்யும் வேலைகளைக் குறைத்து, AI கருவிகளை மேற்பார்வையிட்டு சிக்கல்களைத் தீர்க்கும் ஊழியர்களுக்கான தேவையை அதிகரிக்கிறது.",
        "sections": (
            {
                "h_en": "What happened: Global Big Tech cuts alongside India GCC expansion",
                "h_ta": "என்ன நடந்தது: உலகளாவிய ஆள்குறைப்பும் இந்திய GCC விரிவாக்கமும்",
                "p_en": (
                    "Industry layoff trackers such as Layoffs.fyi alongside Reuters reporting on Google, Microsoft, Meta, Intel, and Cisco show a clear structural shift: global tech companies are pouring billions into AI compute and model infrastructure while trimming overlapping corporate teams, legacy hardware/software maintenance, and routine customer support.\n\n"
                    "Yet NASSCOM and Zinnov India GCC reports show the flip side directly visible in Chennai, Bengaluru, and Hyderabad — multinational banks, retailers, automakers, and software vendors are simultaneously expanding Indian Global Capability Centres for cloud engineering, cybersecurity, data platforms, and AI-enabled operations."
                ),
                "p_ta": (
                    "Layoffs.fyi மற்றும் Reuters செய்திகளில் பதிவான Google, Microsoft, Meta, Intel, Cisco உள்ளிட்ட உலகளாவிய டெக் நிறுவனங்களின் நடவடிக்கைகளில் ஒரு தெளிவான போக்கு தெரிகிறது: AI கட்டமைப்பில் பெரும் முதலீடு செய்யும் அதே வேளையில் வழக்கமான சப்போர்ட், பழைய பராமரிப்பு மற்றும் நிர்வாக அடுக்குகளைக் குறைக்கின்றன.\n\n"
                    "ஆனால் இதன் மறுபக்கமாக NASSCOM அறிக்கைகளின்படி, சென்னை, பெங்களூரு, ஹைதராபாத் நகரங்களில் பன்னாட்டு வங்கிகள், ஆட்டோமொபைல் மற்றும் மென்பொருள் நிறுவனங்கள் Cloud, சைபர் செக்யூரிட்டி, டேட்டா மற்றும் AI பணிகளுக்காக இந்திய GCC மையங்களை விரிவுபடுத்தி வருகின்றன."
                ),
            },
            {
                "h_en": "Roles under pressure vs roles staying resilient",
                "h_ta": "அழுத்தத்தில் உள்ள பணிகள் vs வலுவாக நிற்கும் பணிகள்",
                "p_en": (
                    "The fastest contraction is hitting repetitive basic L1 support tickets, copy-paste data entry, script-based voice support, basic manual UI testing, and template-based content editing.\n\n"
                    "By contrast, resilient hiring continues in cloud reliability (DevOps/SRE), cybersecurity, embedded and automotive software, SAP/ERP functional consulting, data engineering, Playwright/API test automation, and customer-facing technical solutions."
                ),
                "p_ta": (
                    "அடிப்படை L1 டிக்கெட் சப்போர்ட், சாதாரண டேட்டா என்ட்ரி, ஸ்கிரிப்ட் அடிப்படையிலான வாய்ஸ் சப்போர்ட் மற்றும் மேனுவல் UI டெஸ்டிங் ஆகியவை வேகமாகக் குறைந்து வருகின்றன.\n\n"
                    "அதேசமயம் Cloud/DevOps, சைபர் செக்யூரிட்டி, ஆட்டோமொபைல் Embedded மென்பொருள், SAP/ERP, டேட்டா இன்ஜினியரிங் மற்றும் API டெஸ்ட் ஆட்டோமேஷன் பணிகளில் நிலையான தேவை நீடிக்கிறது."
                ),
            },
            {
                "h_en": "A realistic 30-day upskilling habit — without ₹1 lakh bootcamp traps",
                "h_ta": "₹1 லட்சம் போலி பயிற்சி வலையில் விழாமல் 30 நாள் திறன் மேம்பாடு",
                "p_en": (
                    "Anxiety over AI layoffs has fuelled aggressive ads promising 'guaranteed AI jobs' for ₹50,000 to ₹1.5 lakh. Skip high-pressure sales calls — no private coaching institute can guarantee a job.\n\n"
                    "Instead, spend 30 focused days using free official vendor docs (AWS Skill Builder, Microsoft Learn, Google Cloud Skills Boost, Python/SQL) to build two working mini-projects tied to your real past domain — and be ready to walk through your decisions honestly in an interview."
                ),
                "p_ta": (
                    "AI பயத்தைப் பயன்படுத்தி ₹50,000 முதல் ₹1.5 லட்சம் வரை வசூலித்து '100% வேலை உத்தரவாதம்' என விளம்பரப்படுத்தும் பயிற்சி நிலையங்களைத் தவிர்த்துவிடுங்கள். எந்தப் பயிற்சி மையமும் வேலைக்கு உத்தரவாதம் தர முடியாது.\n\n"
                    "அதற்குப் பதில் AWS, Microsoft Learn, Google Cloud, Python/SQL ஆகியவற்றின் இலவச அதிகாரப்பூர்வ ஆவணங்களைப் படித்து, உங்கள் துறையோடு தொடர்புடைய 2 சிறிய நடைமுறைப் ப்ராஜெக்டுகளை 30 நாட்களில் உருவாக்குங்கள்."
                ),
            },
        ),
        "checklist_en": (
            "Audit your daily job tasks: spot what is repetitive and pair it with one automation, SQL, or cloud skill.",
            "Skip paid 'guaranteed placement' bootcamps — rely on free official vendor documentation instead.",
            "Build 2 small, honest portfolio projects you can demo and explain live in technical interviews.",
            "Track GCC openings across Chennai (OMR, Guindy, Porur) and Coimbatore where cloud and data teams keep hiring.",
        ),
        "checklist_ta": (
            "உங்கள் தற்போதைய வேலையில் திரும்பத் திரும்பச் செய்யும் பகுதிகளைக் கண்டறிந்து, அதனுடன் ஒரு ஆட்டோமேஷன், SQL அல்லது Cloud திறனை இணைத்துக்கொள்ளுங்கள்.",
            "பணம் வாங்கி 'வேலை உத்தரவாதம்' சொல்லும் பயிற்சி நிலையங்களைத் தவிர்த்து இலவச அதிகாரப்பூர்வ பாடங்களைப் பயன்படுத்துங்கள்.",
            "நேர்காணலில் நேரடியாக விளக்கக் கூடிய 2 சிறிய நடைமுறைப் ப்ராஜெக்டுகளை உருவாக்குங்கள்.",
            "சென்னை (OMR, கிண்டி, போரூர்) மற்றும் கோவை GCC நிறுவனங்களின் புதிய வேலை வாய்ப்புகளைத் தொடர்ந்து கவனியுங்கள்.",
        ),
        "sources": (
            {
                "name_en": "NASSCOM — India Technology & GCC Research",
                "name_ta": "NASSCOM — இந்திய டெக் & GCC ஆய்வுகள்",
                "note_en": "Official Indian IT industry body reporting on AI skilling and GCC expansion across Chennai, Bengaluru, and Hyderabad.",
                "note_ta": "சென்னை, பெங்களூரு, ஹைதராபாத் GCC விரிவாக்கம் மற்றும் AI திறன் மாற்றம் குறித்த NASSCOM ஆய்வுகள்.",
                "url": "https://www.nasscom.in/",
                "official": True,
            },
            {
                "name_en": "Layoffs.fyi — Global Tech Layoff Tracker",
                "name_ta": "Layoffs.fyi — உலகளாவிய டெக் பணிநீக்கத் தரவு தளம்",
                "note_en": "Publicly compiled tracker of announced technology-sector workforce reductions.",
                "note_ta": "அறிவிக்கப்பட்ட உலகளாவிய டெக் நிறுவனப் பணிநீக்கங்களின் பொதுத் தரவுத் தொகுப்பு.",
                "url": "https://layoffs.fyi/",
                "official": False,
            },
            {
                "name_en": "The Economic Times — India GCC Growth Coverage",
                "name_ta": "The Economic Times — இந்திய GCC வளர்ச்சிச் செய்திகள்",
                "note_en": "Coverage of multinational GCC hiring in Chennai, Bengaluru, and Hyderabad alongside AI workforce shifts.",
                "note_ta": "சென்னை, பெங்களூரு, ஹைதராபாத் GCC விரிவாக்கம் மற்றும் AI பணி மாற்றச் செய்திகள்.",
                "url": "https://economictimes.indiatimes.com/tech/information-tech",
                "official": False,
            },
        ),
    },
    {
        "slug": "chennai-omr-siruseri-it-park-layoff-hiring-shift",
        "category": "tn-local",
        "cat_en": "Tamil Nadu Local",
        "cat_ta": "தமிழ்நாடு உள்ளூர்",
        "company": "Chennai OMR & GCCs",
        "dateline_en": "Chennai",
        "dateline_ta": "சென்னை",
        "published": "2026-11-20",
        "read_mins": 4,
        "title_en": "Chennai OMR, Guindy and Siruseri: Where layoffs are biting — and which sectors are still hiring",
        "title_ta": "சென்னை OMR, கிண்டி, சிறுசேரி: பணிநீக்கம் எங்கே, தொடர்ந்து ஆள் எடுக்கும் துறைகள் எவை?",
        "summary_en": "A ground-level briefing for Chennai tech, BPO, finance, and SaaS professionals navigating bench pressure along OMR, Taramani, Ambattur, and Porur — and where immediate joiners are landing offers.",
        "summary_ta": "சென்னை OMR, தரமணி, அம்பத்தூர், போரூர் பகுதிகளில் பணிநீக்க அழுத்தத்தைச் சந்திக்கும் IT, BPO, நிதி மற்றும் SaaS ஊழியர்களுக்கான கள நிலவர வழிகாட்டி.",
        "takeaway_en": "Do not apply only to the top five IT services brands. Chennai's real hiring depth sits in banking GCCs, B2B SaaS firms, automotive R&D centres, and healthcare operations.",
        "takeaway_ta": "முதல் 5 பெரிய IT நிறுவனங்களை மட்டும் நம்பாமல் சென்னையின் வங்கி GCC மையங்கள், SaaS நிறுவனங்கள், ஆட்டோமொபைல் R&D மற்றும் ஹெல்த்கேர் பிரிவுகளில் விண்ணப்பியுங்கள்.",
        "sections": (
            {
                "h_en": "What is happening along Chennai's OMR and Guindy corridors",
                "h_ta": "சென்னை OMR மற்றும் கிண்டி வழித்தடங்களின் தற்போதைய கள நிலவரம்",
                "p_en": (
                    "Industry reports from Guidance Tamil Nadu, NASSCOM, and The Hindu paint a clear two-speed picture across Chennai's white-collar job market. Along the Old Mahabalipuram Road (OMR) stretch from Taramani and Perungudi to Sholinganallur and SIPCOT Siruseri, the tightest pressure is hitting legacy IT application maintenance, voice BPO queues migrating to automated chat, and inside-sales teams at funded startups.\n\n"
                    "Yet many affected professionals spend weeks refreshing the exact same five IT services portals while overlooking hundreds of mid-sized Chennai companies actively recruiting."
                ),
                "p_ta": (
                    "Guidance Tamil Nadu, NASSCOM மற்றும் The Hindu செய்திகளின்படி சென்னை வேலைவாய்ப்புச் சந்தை இரு வேறு போக்குகளைக் கொண்டுள்ளது. தரமணி, பெருங்குடி முதல் சோழிங்கநல்லூர், சிறுசேரி SIPCOT வரையிலான OMR வழித்தடத்தில் பழைய IT பராமரிப்பு, சாட்பாட்-க்கு மாறும் வாய்ஸ் BPO மற்றும் சில ஸ்டார்ட்அப் விற்பனை அணிகளில் ஆள்குறைப்பு அழுத்தம் அதிகமாக உள்ளது.\n\n"
                    "ஆனால் பாதிக்கப்படும் பலரும் அதே ஐந்து பெரிய IT நிறுவன தளங்களை மட்டுமே பார்ப்பதால், சென்னையில் அமைதியாக ஆள் எடுக்கும் நூற்றுக்கணக்கான நடுத்தர நிறுவனங்களைத் தவறவிடுகிறார்கள்."
                ),
            },
            {
                "h_en": "Chennai sectors steadily recruiting immediate joiners",
                "h_ta": "சென்னையில் தொடர்ந்து ஆள் எடுக்கும் பகுதிகள் மற்றும் துறைகள்",
                "p_en": (
                    "Chennai's biggest advantage is sector diversity. Steady hiring continues across global banking and insurance GCCs in Taramani, Perungudi, and DLF Porur; Chennai's deep B2B SaaS cluster across Guindy, Adyar, and OMR; automotive embedded, ADAS, and EV software hubs in Guindy and Mahindra World City; and healthcare Revenue Cycle Management (RCM) and medical coding centres in Ambattur and Velachery."
                ),
                "p_ta": (
                    "IT அவுட்சோர்சிங்கை மட்டுமே நம்பியிராமல் பல துறைகளைக் கொண்டிருப்பதே சென்னையின் பலம். தரமணி, பெருங்குடி, போரூர் DLF வங்கி மற்றும் இன்சூரன்ஸ் GCC மையங்கள், கிண்டி–அடையாறு–OMR பகுதி B2B SaaS நிறுவனங்கள், மஹிந்திரா வேர்ல்ட் சிட்டி ஆட்டோமொபைல் Embedded மையங்கள் மற்றும் அம்பத்தூர்–வேளச்சேரி ஹெல்த்கேர் RCM நிறுவனங்கள் தொடர்ந்து ஆள் எடுக்கின்றன."
                ),
            },
            {
                "h_en": "How local Chennai candidates stand out fast",
                "h_ta": "சென்னை நேர்காணல்களில் விரைவாகத் தேர்வாக எளிய வழிகள்",
                "p_en": (
                    "Because most Chennai GCCs and product firms run three-day hybrid weeks, recruiters strongly favour candidates already living in Chennai who can attend an in-person technical round at short notice.\n\n"
                    "State 'Immediate Joiner — Chennai' and your core role cleanly at the top of your resume and on your வேலைPechu job request."
                ),
                "p_ta": (
                    "சென்னையின் பெரும்பாலான GCC மற்றும் மென்பொருள் அலுவலகங்கள் வாரத்திற்கு 3 நாட்கள் அலுவலக வருகையை (Hybrid) கடைப்பிடிப்பதால், ஏற்கனவே சென்னையில் வசித்து நேரடி நேர்காணலுக்கு உடனே வரக்கூடியவர்களுக்கு அதிக முன்னுரிமை கிடைக்கிறது.\n\n"
                    "ரெஸ்யூம் தலைப்பிலும் வேலைPechu பதிவிலும் 'Chennai · Immediate Joiner' என்பதையும் உங்கள் முக்கிய திறன்களையும் தெளிவாகக் குறிப்பிடுங்கள்."
                ),
            },
        ),
        "checklist_en": (
            "Build a target list of 25 Chennai banking GCCs, B2B SaaS firms, and automotive R&D centres beyond top-5 IT firms.",
            "Put 'Chennai — Immediate Joiner' clearly in your resume header and LinkedIn headline.",
            "Keep one neat PDF resume focused on your core role rather than listing every tool ever touched.",
            "Post a public job request tagged Chennai + Immediate Joiner on வேலைPechu so local leads can reply.",
        ),
        "checklist_ta": (
            "முதல் 5 IT நிறுவனங்களைத் தாண்டி சென்னையில் உள்ள 25 வங்கி GCC, SaaS மற்றும் ஆட்டோமொபைல் R&D நிறுவனங்களின் பட்டியலைத் தயாரியுங்கள்.",
            "ரெஸ்யூம் மற்றும் LinkedIn தலைப்பில் 'Chennai — Immediate Joiner' எனத் தெளிவாகக் குறிப்பிடுங்கள்.",
            "அனைத்துத் திறன்களையும் கலக்காமல் நீங்கள் தேடும் முக்கிய பதவிக்கேற்ற தெளிவான ரெஸ்யூம் தயாரியுங்கள்.",
            "வேலைPechu-இல் சென்னை + உடனே சேரத் தயார் எனப் பொதுப் பதிவு போடுங்கள்.",
        ),
        "sources": (
            {
                "name_en": "Guidance Tamil Nadu — Official Investment & GCC Portal",
                "name_ta": "Guidance Tamil Nadu — தமிழ்நாடு அரசு முதலீட்டுத் தளம்",
                "note_en": "Official Tamil Nadu Government agency data on Chennai's 370+ GCC units, SaaS, and IT corridors.",
                "note_ta": "சென்னையின் 370+ GCC மையங்கள் மற்றும் தமிழ்நாடு தொழில்துறை வளர்ச்சிக்கான அதிகாரப்பூர்வ மாநில அரசு தளம்.",
                "url": "https://investingintamilnadu.com/",
                "official": True,
            },
            {
                "name_en": "The Hindu — Chennai & Tamil Nadu Business Desk",
                "name_ta": "The Hindu — சென்னை & தமிழ்நாடு வணிகச் செய்திகள்",
                "note_en": "Local reporting on Chennai OMR GCC expansions, SaaS growth, and IT/BPO employment shifts.",
                "note_ta": "சென்னை OMR GCC விரிவாக்கம், SaaS வளர்ச்சி மற்றும் IT/BPO வேலை நிலவரச் செய்திகள்.",
                "url": "https://www.thehindu.com/business/",
                "official": False,
            },
            {
                "name_en": "Tamil Nadu Labour Department",
                "name_ta": "தமிழ்நாடு தொழிலாளர் நலத்துறை",
                "note_en": "Official state portal for Tamil Nadu Shops & Establishments employee protections and helpdesks.",
                "note_ta": "தமிழ்நாடு நிறுவன ஊழியர் பாதுகாப்பு மற்றும் உதவிக்கான அதிகாரப்பூர்வ மாநில அரசு தளம்.",
                "url": "https://labour.tn.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "coimbatore-hosur-auto-ev-manufacturing-shift",
        "category": "tn-local",
        "cat_en": "Tamil Nadu Local",
        "cat_ta": "தமிழ்நாடு உள்ளூர்",
        "company": "Coimbatore & Hosur",
        "dateline_en": "Coimbatore / Hosur",
        "dateline_ta": "கோவை / ஓசூர்",
        "published": "2026-11-16",
        "read_mins": 5,
        "title_en": "Coimbatore and Hosur factories face EV and export shifts: Know your retrenchment rights",
        "title_ta": "கோவை & ஓசூர் தொழிற்சாலைகளில் EV, ஏற்றுமதி மாற்றம்: என்ன நடந்தது & சட்ட உரிமைகள்",
        "summary_en": "Export swings and the transition from petrol-diesel auto parts to EV and electronics assembly affect permanent and contract staff across Coimbatore, Hosur SIPCOT, and Sriperumbudur. Know your Industrial Relations Code (Section 70 & 83) and ESIC ABVKY rights.",
        "summary_ta": "ஏற்றுமதி ஆர்டர் மாற்றங்களும் EV–எலக்ட்ரானிக்ஸ் மாற்றமும் கோவை, ஓசூர் SIPCOT, ஸ்ரீபெரும்புதூர் ஆலை ஊழியர்களைப் பாதிக்கின்றன. தொழில்துறை உறவுகள் சட்டம் (பிரிவு 70 & 83) மற்றும் ESIC ABVKY உரிமைகள் இங்கே.",
        "takeaway_en": "Non-managerial factory workmen with one or more years of continuous service have statutory rights to notice and retrenchment pay (15 days' average pay per completed year) — and strong hiring awaits in nearby electronics and EV assembly.",
        "takeaway_ta": "1 ஆண்டுக்கு மேல் பணி செய்த தொழிற்சாலை ஊழியர்களுக்கு சட்டப்பூர்வ நோட்டீஸ் மற்றும் ஒவ்வொரு ஆண்டிற்கும் 15 நாள் சம்பளம் இழப்பீடாகப் பெறும் உரிமை உண்டு; அருகிலுள்ள எலக்ட்ரானிக்ஸ், EV ஆலைகளில் நல்ல வாய்ப்புகள் உள்ளன.",
        "sections": (
            {
                "h_en": "What is happening across Tamil Nadu's manufacturing corridors",
                "h_ta": "தமிழ்நாடு தொழிற்சாலை வழித்தடங்களில் என்ன நடக்கிறது?",
                "p_en": (
                    "Reporting in The Hindu and Business Standard across Tamil Nadu's industrial clusters highlights an ongoing structural shift: while Hosur (Krishnagiri) and Sriperumbudur–Oragadam are attracting major electronics assembly and EV investments, traditional Tier-2 and Tier-3 petrol-engine component suppliers and foundries in Coimbatore (Peelamedu, Kurichi, SIDCO) and Hosur SIPCOT face periodic export dips from European and US buyers.\n\n"
                    "When export batches slow or OEMs redesign parts for electric vehicles, smaller supplier plants typically reduce night-shift contract rolls first, followed by line restructuring on older machinery."
                ),
                "p_ta": (
                    "The Hindu மற்றும் Business Standard செய்திகளின்படி, தமிழ்நாடு தொழிற்துறைப் பகுதிகளில் பெரிய கட்டமைப்பு மாற்றம் நடந்து வருகிறது. ஓசூர் (கிருஷ்ணகிரி) மற்றும் ஸ்ரீபெரும்புதூர்–ஒரகடம் பகுதிகளில் எலக்ட்ரானிக்ஸ் மற்றும் EV முதலீடுகள் பெருகும் அதேநேரத்தில், கோவை (பீளமேடு, குறிச்சி, SIDCO) மற்றும் ஓசூர் SIPCOT-இன் பழைய பெட்ரோல் வாகன உதிரிபாக ஆலைகள் வெளிநாட்டு ஏற்றுமதி ஏற்ற இறக்கங்களைச் சந்திக்கின்றன.\n\n"
                    "ஏற்றுமதி ஆர்டர் குறையும்போது துணை ஆலைகளில் முதலில் ஒப்பந்த ஊழியர்களின் இரவு ஷிப்ட் குறைக்கப்படும்; சில சமயம் பழைய உற்பத்திப் பிரிவுகளில் ஆள்குறைப்பும் நடக்கும்."
                ),
            },
            {
                "h_en": "Statutory rights for permanent and fixed-term factory staff (2025–2026 Codes)",
                "h_ta": "நிரந்தர மற்றும் ஒப்பந்த ஆலை ஊழியர்களின் சட்ட உரிமைகள் (புதிய தொழிலாளர் சட்டங்கள்)",
                "p_en": (
                    "Under Section 70 of India's Industrial Relations Code, 2020 (enforced November 21, 2025, replacing the old Industrial Disputes Act, 1947), a non-managerial worker with at least one year of continuous service cannot be retrenched without 1 month's written notice (or pay in lieu; 3 months' notice and prior government permission in factories with 300+ workers under Chapter X) plus retrenchment compensation equal to 15 days' average pay per completed year of service. Under Section 83, the employer must also contribute 15 days' last-drawn wages into the Worker Re-skilling Fund.\n\n"
                    "Under Section 53 of the Code on Social Security, 2020, fixed-term contract staff also qualify for pro-rata gratuity after completing one year of service, and effective September 17, 2026 (Gazette S.O. 5109(E)), mandatory EPF/EPS coverage expanded to monthly wages up to ₹25,000. Eligible ESI-insured workers who lose employment can also claim 50% of average daily wages for up to 90 days via Direct Benefit Transfer under ESIC's actively extended Atal Beemit Vyakti Kalyan Yojana (ABVKY). Always keep copies of your ESI card, EPF UAN passbook, monthly payslips, and attendance records."
                ),
                "p_ta": (
                    "நவம்பர் 21, 2025 முதல் அமலான தொழில்துறை உறவுகள் சட்டம், 2020 (Industrial Relations Code, 2020, பிரிவு 70) விதிப்படி, குறைந்தது 1 ஆண்டு தொடர்ந்து பணிபுரிந்த தொழிலாளியை 1 மாத எழுத்துப்பூர்வ நோட்டீஸ் (அல்லது நோட்டீஸ் சம்பளம்; 300+ தொழிலாளர் உள்ள ஆலைகளில் 3 மாத நோட்டீஸ் & அரசு அனுமதி) மற்றும் ஒவ்வொரு முழு பணி ஆண்டிற்கும் 15 நாள் சராசரி சம்பளம் இழப்பீடு வழங்காமல் பணிநீக்கம் செய்ய முடியாது. பிரிவு 83-இன் கீழ் தொழிலாளர் திறன் மேம்பாட்டு நிதியாக (Worker Re-skilling Fund) 15 நாள் கடைசி ஊதியமும் சேர்க்கப்பட வேண்டும்.\n\n"
                    "சமூகப் பாதுகாப்புச் சட்டம், 2020 (பிரிவு 53) படி நிலையான கால ஒப்பந்த (Fixed-term) ஊழியர்களுக்கு 1 ஆண்டு முடித்தாலே கிராஜுவிட்டி உண்டு; செப்டம்பர் 17, 2026 முதல் (S.O. 5109(E)) கட்டாய EPFO வரம்பு ₹25,000 ஆக உயர்த்தப்பட்டுள்ளது. மேலும் தகுதியான ESI ஊழியர்கள் வேலையின்றி இருக்கும்போது ESIC-இன் அடல் பீமித் வ்யக்தி கல்யாண் யோஜனா (ABVKY) மூலம் 90 நாட்கள் வரை 50% தினசரி சம்பள உதவித்தொகை (DBT) பெறலாம். உங்கள் ESI அட்டை, PF UAN, சம்பள ரசீது மற்றும் வருகைப் பதிவின் நகல்களை எப்போதும் பாதுகாப்பாக வையுங்கள்."
                ),
            },
            {
                "h_en": "Expanding plants hiring across Hosur, Coimbatore and Kanchipuram",
                "h_ta": "ஓசூர், கோவை, காஞ்சிபுரத்தில் வளர்ந்து வரும் மாற்று ஆலைகள்",
                "p_en": (
                    "Workers leaving older machining or foundry units have strong adjacent openings right inside the same districts. Precision electronics assembly in Hosur and Sriperumbudur, EV battery-pack and wiring-harness plants, CNC quality inspection, electrical/PLC maintenance, and SAP/Tally store-inventory roles remain in steady demand."
                ),
                "p_ta": (
                    "பழைய உதிரிபாக ஆலைகளிலிருந்து வெளியேறும் ஊழியர்களுக்கு அதே மாவட்டங்களிலேயே சிறந்த மாற்று வாய்ப்புகள் உள்ளன. ஓசூர், ஸ்ரீபெரும்புதூர் எலக்ட்ரானிக்ஸ் அசெம்பிளி, EV பேட்டரி மற்றும் வயரிங் ஹார்னஸ் ஆலைகள், CNC தரச் சோதனை, PLC/எலக்ட்ரிக்கல் பராமரிப்பு மற்றும் கிடங்கு (Store/Inventory) பணிகளில் தொடர்ந்து ஆளெடுப்பு நடக்கிறது."
                ),
            },
        ),
        "checklist_en": (
            "Save copies of your ESI card, UAN passbook, monthly payslips, and attendance/shift proofs.",
            "If you are a non-managerial workman with 1+ year of service, check your 15-days-per-year retrenchment pay.",
            "Check your ESI portal/dispensary eligibility so family medical coverage continues through your valid benefit period.",
            "Apply to nearby electronics assembly, EV component, CNC QA, and industrial maintenance roles in Hosur, Coimbatore, and Oragadam.",
        ),
        "checklist_ta": (
            "ESI அட்டை, UAN பாஸ்புக், சம்பள ரசீது மற்றும் வருகைப் பதிவு ஆதாரங்களைப் பாதுகாப்பாக வையுங்கள்.",
            "1 ஆண்டுக்கு மேல் பணி செய்த தொழிலாளர்கள் ஒவ்வொரு ஆண்டிற்கும் 15 நாள் இழப்பீட்டுத் தொகையைச் சரிபாருங்கள்.",
            "குடும்ப மருத்துவத் தேவைகளுக்கு உங்கள் ESI பலன் காலம் எவ்வளவு நாள் நீடிக்கும் என்பதை உறுதி செய்யுங்கள்.",
            "ஓசூர், கோவை, ஒரகடத்தில் உள்ள எலக்ட்ரானிக்ஸ், EV ஆலைகள், CNC தரம் சோதனை மற்றும் பராமரிப்புப் பணிகளில் விண்ணப்பியுங்கள்.",
        ),
        "sources": (
            {
                "name_en": "The Hindu — Tamil Nadu Auto, EV & Manufacturing Desk",
                "name_ta": "The Hindu — தமிழ்நாடு ஆட்டோ, EV & தொழிற்சாலைச் செய்திகள்",
                "note_en": "Coverage of Hosur SIPCOT electronics/EV expansion and Coimbatore engineering cluster order cycles.",
                "note_ta": "ஓசூர் SIPCOT எலக்ட்ரானிக்ஸ்/EV விரிவாக்கம் மற்றும் கோவை தொழிற்சாலை ஆர்டர் நிலவரங்கள்.",
                "url": "https://www.thehindu.com/business/",
                "official": False,
            },
            {
                "name_en": "Tamil Nadu Labour Department",
                "name_ta": "தமிழ்நாடு தொழிலாளர் நலத்துறை",
                "note_en": "Official state portal for factory workman retrenchment rights and district labour offices.",
                "note_ta": "தொழிற்சாலை தொழிலாளர் இழப்பீட்டு உரிமைகள் மற்றும் மாவட்டத் தொழிலாளர் அலுவலக விவரங்கள்.",
                "url": "https://labour.tn.gov.in/",
                "official": True,
            },
            {
                "name_en": "ESIC — Employees' State Insurance Corporation",
                "name_ta": "ESIC — ஊழியர் மாநிலக் காப்பீட்டுக் கழகம்",
                "note_en": "Official portal for ESI medical benefit periods and unemployment allowance eligibility (ABVKY).",
                "note_ta": "ESI மருத்துவப் பலன் காலம் மற்றும் வேலையின்மை உதவித் தகுதிக்கான அதிகாரப்பூர்வ தளம்.",
                "url": "https://esic.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "tiruppur-salem-erode-textile-msme-job-shifts",
        "category": "tn-local",
        "cat_en": "Tamil Nadu Local",
        "cat_ta": "தமிழ்நாடு உள்ளூர்",
        "company": "Tiruppur · Salem · Erode",
        "dateline_en": "Tiruppur / Salem",
        "dateline_ta": "திருப்பூர் / சேலம்",
        "published": "2026-11-12",
        "read_mins": 4,
        "title_en": "Tiruppur, Salem and Erode MSME slowdowns: Protecting earned wages during lean quarters",
        "title_ta": "திருப்பூர், சேலம், ஈரோடு ஜவுளி & MSME மந்தநிலை: என்ன நடந்தது & ஊதியப் பாதுகாப்பு",
        "summary_en": "Export order swings and yarn-cost pressure across western Tamil Nadu's knitwear, spinning, and trading clusters can leave MSME staff suddenly without work. Practical steps for accounts, merchandisers, and floor staff.",
        "summary_ta": "மேற்குத் தமிழ்நாட்டின் பின்னலாடை, நூற்பாலை மற்றும் சிறு நிறுவனங்களில் ஏற்றுமதி ஏற்ற இறக்கங்களால் முறையான HR கடிதம் இன்றி வேலை போகலாம். ஊழியர்கள் கவனிக்க வேண்டிய நடைமுறை வழிகள் இங்கே.",
        "takeaway_en": "When joining your next small or mid-sized business, ask for bank-transfer salary credits and PF/ESI registration — clean records protect you during slow quarters and support future bank loans.",
        "takeaway_ta": "அடுத்த சிறு அல்லது நடுத்தர நிறுவனத்தில் சேரும்போது வங்கி மூலம் சம்பளம் மற்றும் PF/ESI பதிவு உள்ளதா எனச் சரிபாருங்கள் — அது மந்தகாலப் பாதுகாப்பிற்கும் வங்கிக் கடனுக்கும் உதவும்.",
        "sections": (
            {
                "h_en": "What happened: Export order volatility across western Tamil Nadu",
                "h_ta": "என்ன நடந்தது: மேற்குத் தமிழ்நாட்டில் ஏற்றுமதி ஆர்டர் ஏற்ற இறக்கங்கள்",
                "p_en": (
                    "Reports from The Hindu and western Tamil Nadu textile trade bodies (including the Tiruppur Exporters' Association) reflect how tightly local MSME employment tracks US and European retail buying seasons, shipping freight rates, and cotton/yarn pricing. While large export houses recover quickly when overseas orders rebound, smaller job-work units in Tiruppur, Erode powerloom clusters, and Salem trading firms periodically scale back shifts during lean quarters.\n\n"
                    "Unlike corporate IT offices, smaller businesses rarely send formal HR emails — staff are often informed verbally at the end of a week not to report on Monday, making documented proof of pending wages essential."
                ),
                "p_ta": (
                    "The Hindu மற்றும் திருப்பூர் ஏற்றுமதியாளர்கள் சங்கம் (TEA) வெளியிடும் செய்திகளின்படி, அமெரிக்க மற்றும் ஐரோப்பிய வாங்குதல் பருவங்கள், கப்பல் போக்குவரத்துச் செலவு மற்றும் நூல் விலை மாற்றங்கள் மேற்குத் தமிழ்நாட்டு ஜவுளி மற்றும் சிறு நிறுவன வேலைவாய்ப்பை நேரடியாகப் பாதிக்கின்றன. மந்தமான காலாண்டுகளில் திருப்பூர், ஈரோடு, சேலம் சிறு நிறுவனங்கள் தற்காலிகமாக ஷிப்டுகளைக் குறைக்கின்றன.\n\n"
                    "கார்ப்பரேட் நிறுவனங்கள் போல முறையான HR மெயில் வராமல் வாய்மொழியாகவே வேலை நிறுத்தம் சொல்லப்படுவதால், உழைத்த நாட்களுக்கான எழுத்துப் பதிவு மிக அவசியமாகிறது."
                ),
            },
            {
                "h_en": "Polite, practical ways to settle earned dues smoothly",
                "h_ta": "உழைத்த சம்பளத்தைச் சுமூகமாகப் பெறுவதற்கான எளிய வழி",
                "p_en": (
                    "Before leaving on your last day, send a short, respectful WhatsApp or SMS message to your owner or accounts supervisor confirming your exact worked days and pending amount — for example, 'Sir, as discussed today is my last working day; confirming 18 days salary pending for this month.'\n\n"
                    "A polite written record prevents genuine miscounts and gives you clear proof if earned wages are withheld unfairly."
                ),
                "p_ta": (
                    "கடைசி நாளில் வெளியேறும் முன் உரிமையாளர் அல்லது கணக்காளருக்கு மரியாதையாக ஒரு WhatsApp/SMS செய்தி அனுப்பி, நீங்கள் வேலை செய்த நாட்கள் மற்றும் வர வேண்டிய சம்பள விவரத்தைப் பதிவு செய்யுங்கள்.\n\n"
                    "இத்தகைய அமைதியான எழுத்துப் பதிவு தவறான கணக்கீட்டைத் தவிர்த்து, தாமதம் ஏற்பட்டால் ஆதாரமாகவும் பயன்படும்."
                ),
            },
            {
                "h_en": "Where western Tamil Nadu skills transfer quickly",
                "h_ta": "மேற்குத் தமிழ்நாட்டில் எளிதில் மாறக்கூடிய மாற்றுப் பணிகள்",
                "p_en": (
                    "Skills built in export houses and MSMEs transfer smoothly across industries. Tally and GST billing accountants, garment quality checkers, export documentation executives, and dispatch supervisors regularly move into multi-speciality hospital administration, organised retail chains, cold-chain logistics hubs, and food-processing units across Salem, Erode, Tiruppur, and Coimbatore."
                ),
                "p_ta": (
                    "உங்கள் திறமை ஒரு துறைக்கு மட்டும் உரியதல்ல. Tally/GST கணக்காளர்கள், தரக் கட்டுப்பாட்டு ஊழியர்கள், ஏற்றுமதி ஆவணப் பணியாளர்கள் மற்றும் டிஸ்பேட்ச் மேற்பார்வையாளர்கள் சேலம், ஈரோடு, திருப்பூர், கோவை பகுதிகளில் உள்ள மருத்துவமனைகள், ரீடெய்ல் நிறுவனங்கள், லாஜிஸ்டிக்ஸ் மற்றும் உணவுப் பதப்படுத்தும் ஆலைகளுக்கு எளிதில் மாறலாம்."
                ),
            },
        ),
        "checklist_en": (
            "Send a polite WhatsApp/SMS note confirming your final worked days and pending wage total on your last day.",
            "Prefer employers offering direct bank-account salary credit and PF/ESI coverage in your next role.",
            "Highlight transferable skills like Tally/GST, inventory dispatch, quality inspection, and billing accuracy.",
            "Post your district and trade publicly on வேலைPechu to connect with local business owners and supervisors directly.",
        ),
        "checklist_ta": (
            "கடைசி நாளிலேயே வேலை செய்த நாட்கள் மற்றும் மீதி சம்பள விவரத்தை மரியாதையாக WhatsApp/SMS மூலம் உறுதிப்படுத்துங்கள்.",
            "அடுத்த வேலையில் வங்கி மூலம் சம்பளம் மற்றும் PF/ESI உள்ள நிறுவனங்களுக்கு முன்னுரிமை அளியுங்கள்.",
            "Tally/GST, கிடங்கு டிஸ்பேட்ச், தரச் சோதனை போன்ற பல துறைகளுக்குப் பொருந்தும் திறன்களை முன்னிலைப்படுத்துங்கள்.",
            "உள்ளூர் நிறுவனங்கள் நேரடியாகத் தொடர்பு கொள்ள வேலைPechu-இல் உங்கள் மாவட்டத்துடன் பதிவிடுங்கள்.",
        ),
        "sources": (
            {
                "name_en": "The Hindu — Tiruppur & Western Tamil Nadu Textile Reports",
                "name_ta": "The Hindu — திருப்பூர் & மேற்குத் தமிழ்நாடு ஜவுளிச் செய்திகள்",
                "note_en": "Coverage of knitwear export order cycles, spinning mill shifts, and MSME employment in Tiruppur, Erode, and Salem.",
                "note_ta": "திருப்பூர், ஈரோடு, சேலம் பின்னலாடை ஏற்றுமதி, நூற்பாலை மற்றும் MSME வேலை நிலவரச் செய்திகள்.",
                "url": "https://www.thehindu.com/business/",
                "official": False,
            },
            {
                "name_en": "Tamil Nadu Labour Department",
                "name_ta": "தமிழ்நாடு தொழிலாளர் நலத்துறை",
                "note_en": "Official state portal for minimum wages, earned-wage grievances, and district labour commissioners.",
                "note_ta": "உழைத்த சம்பளப் பாதுகாப்பு மற்றும் மாவட்டத் தொழிலாளர் ஆணையர் உதவிக்கான அதிகாரப்பூர்வ தளம்.",
                "url": "https://labour.tn.gov.in/",
                "official": True,
            },
            {
                "name_en": "ESIC — Employees' State Insurance Corporation",
                "name_ta": "ESIC — ஊழியர் மாநிலக் காப்பீட்டுக் கழகம்",
                "note_en": "Official portal for ESI medical coverage and ABVKY unemployment relief for insured textile and MSME workers.",
                "note_ta": "ஜவுளி மற்றும் MSME ESI ஊழியர்களுக்கான மருத்துவப் பலன் மற்றும் ABVKY வேலையின்மை உதவித் தளம்.",
                "url": "https://esic.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "india-final-settlement-2-day-rule-gratuity-news",
        "category": "rights-policy",
        "cat_en": "Labour & PF Rules",
        "cat_ta": "சட்டம் & PF விதிகள்",
        "company": "India Wage Rules",
        "dateline_en": "New Delhi / Chennai",
        "dateline_ta": "புதுடெல்லி / சென்னை",
        "published": "2026-11-08",
        "read_mins": 5,
        "title_en": "India's final settlement rules explained: The 2-working-day wage rule and gratuity timelines",
        "title_ta": "இந்திய இறுதி செட்டில்மென்ட் விதிகள் விளக்கம்: 2 வேலை நாள் சம்பளம் & 30 நாள் கிராஜுவிட்டி",
        "summary_en": "Many Indian employees wait 45 to 60 days in silence without knowing what statutory wage and gratuity laws actually require. Here is an accurate, statute-backed breakdown of timelines and formulas.",
        "summary_ta": "வேலை போன பிறகு 45–60 நாட்கள் அமைதியாகக் காத்திருக்கும் பலருக்கும் இந்திய ஊதிய மற்றும் கிராஜுவிட்டி சட்டங்களின் கால வரம்புகள் தெரிவதில்லை. சட்ட ஆதாரங்களுடன் துல்லியமான விவரங்கள் இங்கே.",
        "takeaway_en": "Even when an employer's HR policy says '45 days for final settlement', politely citing statutory earned-wage and 30-day gratuity timelines in writing often accelerates your payout and relieving letter.",
        "takeaway_ta": "நிறுவன விதி 'இறுதி செட்டில்மென்ட்டுக்கு 45 நாட்கள் ஆகும்' எனச் சொன்னாலும், இந்திய ஊதிய மற்றும் 30 நாள் கிராஜுவிட்டி விதிகளை அமைதியாக மெயிலில் குறிப்பிட்டுக் கேட்டால் பணம் விரைவாகக் கிடைக்கும்.",
        "sections": (
            {
                "h_en": "The 2-working-day wage rule & 50% basic wage structure (Four Labour Codes in force)",
                "h_ta": "2 வேலை நாள் சம்பள விதி & 50% அடிப்படை சம்பள விதி (4 தொழிலாளர் சட்டங்கள் அமலில்)",
                "p_en": (
                    "The Government of India formally enforced all four Labour Codes effective November 21, 2025 — replacing 29 central labour laws — and notified the final Central Rules on May 8, 2026 (with states progressively rolling out state-level rules). Under Section 17(2) of the Code on Wages, 2019, when an employee is removed, dismissed, retrenched, or resigns, earned wages payable must be settled within two working days of separation.\n\n"
                    "The Code on Wages also establishes the 50% wage definition (if basic pay + DA is structured below 50% of total pay, excess allowances are added back when computing statutory PF and gratuity). While many private corporate payroll teams still quote 30 to 45 days for full separation paperwork, citing the 2-working-day wage rule under the Code on Wages calmly by email often speeds up earned salary release."
                ),
                "p_ta": (
                    "இந்திய அரசு 29 பழைய சட்டங்களை மாற்றி 4 புதிய தொழிலாளர் சட்டத் தொகுப்புகளையும் நவம்பர் 21, 2025 முதல் அமல்படுத்தியது; இறுதி மத்திய விதிகள் மே 8, 2026 அன்று அறிவிக்கப்பட்டன (மாநில விதிகள் படிப்படியாக அறிவிக்கப்பட்டு வருகின்றன). ஊதியச் சட்டத் தொகுப்பு (Code on Wages, 2019, பிரிவு 17(2)) விதிப்படி ஊழியர் பணிநீக்கம் செய்யப்பட்டாலோ ராஜினாமா செய்தாலோ 2 வேலை நாட்களுக்குள் உழைத்த சம்பளம் வழங்கப்பட வேண்டும்.\n\n"
                    "மேலும் அடிப்படை சம்பளம் (Basic + DA) மொத்த ஊதியத்தில் குறைந்தது 50% இருக்க வேண்டும் என்ற விதி PF மற்றும் கிராஜுவிட்டி கணக்கீட்டைப் பாதிக்கிறது. நடைமுறையில் பல தனியார் நிறுவனங்கள் 30–45 நாட்கள் எனக் கூறினாலும், அமலில் உள்ள இந்தச் சட்ட விதியை அமைதியாக மெயிலில் சுட்டிக்காட்டுவது விரைவான தீர்வுக்கு உதவும்."
                ),
            },
            {
                "h_en": "Gratuity under Code on Social Security: ₹20L cap, 1-year fixed-term & 30-day payout",
                "h_ta": "சமூகப் பாதுகாப்புச் சட்ட கிராஜுவிட்டி: ₹20 லட்சம் வரம்பு, ஒப்பந்தப் பணி 1 ஆண்டு & 30 நாள் விதி",
                "p_en": (
                    "Gratuity is now governed by the Code on Social Security, 2020 (Section 53, replacing the Payment of Gratuity Act, 1972) for establishments with 10 or more employees. Permanent staff completing five years earn gratuity calculated as: (15 / 26) × last drawn (Basic + DA) × completed years, capped at the ₹20 lakh statutory tax-free ceiling for private-sector employees. Established High Court rulings — including the Madras High Court's Mettur Beardsell precedent — have frequently held staff completing 4 years and 240 days (190 days in 5-day-week firms) eligible.\n\n"
                    "Fixed-term contract employees are now legally eligible for pro-rata gratuity after completing just one year of continuous service. Gratuity must be paid within 30 days of becoming payable, failing which the employer owes simple interest unless the delay is the employee's fault."
                ),
                "p_ta": (
                    "10 அல்லது அதற்கு மேற்பட்ட ஊழியர்கள் பணிபுரியும் நிறுவனங்களில் கிராஜுவிட்டி இப்போது சமூகப் பாதுகாப்புச் சட்டம், 2020 (பிரிவு 53) கீழ் வருகிறது. 5 ஆண்டுகள் முடித்த நிரந்தர ஊழியர்களுக்கு: (15 / 26) × கடைசி (Basic + DA) × பணி ஆண்டுகள் (தனியார் ஊழியர்களுக்கு வரி விலக்கு உச்சவரம்பு ₹20 லட்சம்). சென்னை உயர்நீதிமன்ற முக்கிய தீர்ப்பு உட்பட பல தீர்ப்புகளில் 4 ஆண்டு 240 நாட்கள் (5 நாள் வேலை நிறுவனங்களில் 190 நாட்கள்) முடித்தவர்களும் தகுதி பெற்றவர்களாகக் கருதப்பட்டுள்ளனர்.\n\n"
                    "நிலையான கால ஒப்பந்த (Fixed-term) ஊழியர்களுக்கு 1 ஆண்டு முடித்தாலே கிராஜுவிட்டி சட்டப்பூர்வமாகக் கிடைக்கும். 30 நாட்களுக்குள் வழங்காவிட்டால் நிறுவனம் வட்டியுடன் செலுத்த வேண்டும்."
                ),
            },
            {
                "h_en": "Check your estimate independently before replying to HR",
                "h_ta": "HR-க்கு பதில் அனுப்பும் முன் உங்கள் கணக்கைச் சரிபாருங்கள்",
                "p_en": (
                    "Before accepting any final settlement worksheet, verify the Basic + DA figure, exact unused earned leave count, and notice pay days independently. Use our free Final Settlement & Gratuity Calculator to cross-check the math, and use our HR Sample Emails page if your payout crosses 30 days."
                ),
                "p_ta": (
                    "HR அனுப்பும் இறுதி செட்டில்மென்ட் கணக்கை ஏற்றுக்கொள்ளும் முன் Basic + DA தொகை, மீதி விடுப்பு நாட்கள் மற்றும் நோட்டீஸ் சம்பளத்தை நீங்களே சரிபாருங்கள். எங்கள் இலவச செட்டில்மென்ட் கணக்கீட்டுக் கருவியையும், 30 நாட்கள் தாண்டினால் எங்கள் மாதிரி HR மின்னஞ்சல்களையும் பயன்படுத்தலாம்."
                ),
            },
        ),
        "checklist_en": (
            "Cross-check your final settlement sheet line by line: earned salary, notice pay, leave cash, gratuity, and TDS.",
            "Remember the gratuity formula uses (Basic + DA), not just Basic if Dearness Allowance is paid.",
            "If you completed 4 years and 240 days (or 1 year on a fixed-term contract), ask HR in writing about gratuity.",
            "Send a calm written follow-up on Day 31 citing Section 56(3)–(4) of the Code on Social Security, 2020 (30-day gratuity rule & interest) if payment is still pending.",
        ),
        "checklist_ta": (
            "இறுதி செட்டில்மென்ட் அறிக்கையில் உழைத்த சம்பளம், நோட்டீஸ் சம்பளம், விடுப்புப் பணம், கிராஜுவிட்டி, TDS ஆகியவற்றை வரிக்கு வரி சரிபாருங்கள்.",
            "கிராஜுவிட்டி கணக்கீடு (Basic + DA) அடிப்படையில் செய்யப்படுகிறதா என்பதை உறுதி செய்யுங்கள்.",
            "4 ஆண்டு 240 நாட்கள் முடித்திருந்தாலோ 1 ஆண்டு Fixed-term ஒப்பந்தத்தில் இருந்தாலோ கிராஜுவிட்டி குறித்து HR-இடம் மெயிலில் கேளுங்கள்.",
            "30 நாட்கள் தாண்டியும் பணம் வரவில்லை என்றால் 31-வது நாளில் சமூகப் பாதுகாப்புச் சட்டம், 2020 பிரிவு 56(3)–(4) (30 நாள் கிராஜுவிட்டி & வட்டி விதி) குறிப்பிட்டு அமைதியாக எழுத்துப்பூர்வ நினைவூட்டல் அனுப்புங்கள்.",
        ),
        "sources": (
            {
                "name_en": "India Code — Code on Wages, 2019 & Code on Social Security, 2020",
                "name_ta": "India Code — ஊதியச் சட்டம் 2019 & சமூகப் பாதுகாப்புச் சட்டம் 2020",
                "note_en": "Official Government of India statute repository for Section 17(2) (2-day wage rule), Section 53 (gratuity), and Section 56(3)–(4) (30-day payout & interest).",
                "note_ta": "2 வேலை நாள் சம்பள விதி (பிரிவு 17(2)), கிராஜுவிட்டி (பிரிவு 53) மற்றும் 30 நாள் வழங்கல் விதிக்கான (பிரிவு 56) அதிகாரப்பூர்வ சட்டத் தளம்.",
                "url": "https://indiacode.gov.in/",
                "official": True,
            },
            {
                "name_en": "Samadhan Portal — Central Labour Grievance System",
                "name_ta": "சமாதான் தளம் — மத்திய தொழிலாளர் புகார் மையம்",
                "note_en": "Official free government portal for unpaid wage and gratuity delay complaints.",
                "note_ta": "சம்பளம் மற்றும் கிராஜுவிட்டி தாமதப் புகார்களுக்கான அதிகாரப்பூர்வ இலவசத் தளம்.",
                "url": "https://samadhan.labour.gov.in/",
                "official": True,
            },
            {
                "name_en": "Tamil Nadu Labour Department",
                "name_ta": "தமிழ்நாடு தொழிலாளர் நலத்துறை",
                "note_en": "State labour enforcement and Controlling Authority contacts for gratuity claims in Tamil Nadu.",
                "note_ta": "தமிழ்நாட்டில் கிராஜுவிட்டி மற்றும் சம்பளப் புகார்களுக்கான மாநில அரசு தளம்.",
                "url": "https://labour.tn.gov.in/",
                "official": True,
            },
        ),
    },
    {
        "slug": "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
        "category": "rights-policy",
        "cat_en": "Labour & PF Rules",
        "cat_ta": "சட்டம் & PF விதிகள்",
        "company": "EPFO · PF Rules",
        "dateline_en": "Chennai / New Delhi",
        "dateline_ta": "சென்னை / புதுடெல்லி",
        "published": "2026-11-04",
        "read_mins": 5,
        "title_en": "EPFO PF withdrawal rules (2026): 75% advance vs 12-month full claim, ₹25,000 ceiling & TDS",
        "title_ta": "2026 EPFO PF விதிகள்: 75% முன்பணம் vs 12 மாத முழு எடுப்பு, ₹25,000 வரம்பு & 10%/20% TDS",
        "summary_en": "EPFO overhauled PF withdrawal rules under the EPF Scheme, 2026 and hiked the mandatory wage ceiling to ₹25,000/month in September 2026. Learn what is legally active on the portal today, what the late-2026 Board rollback means, and how Section 192A TDS works.",
        "summary_ta": "EPF Scheme, 2026-இன் புதிய எடுப்பு விதிகள், செப்டம்பர் 2026-இல் ₹25,000 ஆக உயர்ந்த EPFO ஊதிய வரம்பு, 8.25% வட்டி மற்றும் பிரிவு 192A (10%/20%) TDS விவரங்களைத் தெளிவாகப் பார்ப்போம்.",
        "takeaway_en": "Only withdraw PF if you genuinely need emergency cash for rent or EMIs. Transferring PF to your next employer keeps 8.25% tax-free compounding intact and avoids Section 192A TDS if combined service is under five years.",
        "takeaway_ta": "வாடகை அல்லது EMI அவசரத் தேவை இருந்தால் மட்டுமே PF பணத்தை எடுங்கள்; அடுத்த நிறுவனத்திற்கு மாற்றினால் 8.25% வரி இல்லா வட்டி தொடர்ந்து வளரும்.",
        "sections": (
            {
                "h_en": "2026 EPFO unemployment rules: 75% advance (Form 31) vs 12-month full settlement (Form 19)",
                "h_ta": "2026 EPFO வேலையின்மை விதிகள்: 75% முன்பணம் (Form 31) vs 12 மாத முழு எடுப்பு (Form 19)",
                "p_en": (
                    "Under the EPF Scheme, 2026 (following EPFO's October 2025 Central Board overhaul), after completing one full month of unemployment you can apply online via Form 31 for a non-refundable advance of up to 75% of your PF balance, while retaining a 25% minimum balance so your membership and 8.25% interest accrual stay active.\n\n"
                    "Full 100% final PF settlement (Form 19) was extended to 12 continuous months of unemployment under the 2026 Scheme, and final EPS pension withdrawal (Form 10C for under 10 years of service) carries a 36-month waiting period. Note: following subscriber feedback in late 2026, the EPFO Central Board approved rolling full PF settlement back to 2 months and minimum balance to 10%, but portal rules follow the active 12-month / 25% scheme until the Ministry publishes the formal Gazette amendment."
                ),
                "p_ta": (
                    "EPF Scheme, 2026 விதிப்படி தொடர்ந்து 1 மாதம் வேலையின்றி இருந்தால் Form 31 மூலம் உங்கள் PF இருப்பில் 75% வரை முன்பணமாக எடுக்கலாம்; 25% குறைந்தபட்ச இருப்பு கணக்கில் தங்கும், இதனால் உறுப்பினர் நிலையும் 8.25% வட்டியும் தொடர்ந்து செயல்படும்.\n\n"
                    "முழு 100% PF எடுப்பிற்கான (Form 19) காத்திருப்பு 12 மாதங்களாகவும், EPS பென்ஷன் எடுப்பிற்கான (Form 10C) காத்திருப்பு 36 மாதங்களாகவும் மாற்றப்பட்டுள்ளது. (குறிப்பு: 2026 இறுதியில் முழு PF காத்திருப்பை மீண்டும் 2 மாதமாகவும் குறைந்தபட்ச இருப்பை 10%-ஆகவும் குறைக்க EPFO வாரியம் ஒப்புதல் அளித்துள்ளது — அரசிதழ் அறிவிப்பு வெளியான பிறகே போர்டலில் அமலாகும்.)"
                ),
            },
            {
                "h_en": "September 2026 ₹25,000 wage ceiling (S.O. 5109(E)) & marking Date of Exit",
                "h_ta": "செப்டம்பர் 2026 ₹25,000 EPFO ஊதிய வரம்பு & Date of Exit சேர்ப்பது",
                "p_en": (
                    "In a major social-security milestone, Ministry of Labour Gazette Notification S.O. 5109(E) (effective September 17, 2026 under the Code on Social Security, 2020) hiked the statutory EPF/EPS/EDLI wage ceiling from ₹15,000 to ₹25,000 per month — raising maximum mandatory monthly employee PF contribution from ₹1,800 to ₹3,000 (at 12%) and bringing millions more Tamil Nadu salaried workers under formal PF coverage. EPFO's notified interest rate stands at 8.25% p.a. for both FY 2024–25 and FY 2025–26.\n\n"
                    "To claim or transfer PF smoothly after a layoff, your Date of Exit must be recorded. If a former HR stops responding, once two months pass after your employer's last PF contribution you can log into unifiedportal-mem.epfindia.gov.in → Manage → Mark Exit and update it yourself using Aadhaar OTP."
                ),
                "p_ta": (
                    "செப்டம்பர் 17, 2026 முதல் அமலான மத்திய அரசிதழ் அறிவிப்பு S.O. 5109(E) படி கட்டாய EPF/EPS/EDLI ஊதிய வரம்பு ₹15,000-லிருந்து ₹25,000 ஆக உயர்த்தப்பட்டுள்ளது — இதனால் மாத அதிகபட்ச கட்டாய ஊழியர் PF பங்களிப்பு ₹1,800-லிருந்து ₹3,000 ஆக (12%) உயர்ந்து, தமிழ்நாட்டில் மேலும் பல லட்சம் ஊழியர்கள் கட்டாய PF பாதுகாப்பில் சேர்கிறார்கள். FY 2024–25 மற்றும் FY 2025–26 ஆண்டுகளுக்கான EPFO வட்டி விகிதம் 8.25% ஆகும்.\n\n"
                    "PF பணத்தை எடுக்கவோ மாற்றவோ முந்தைய நிறுவனத்தின் Date of Exit அவசியம். பழைய HR தாமதித்தால் கடைசி PF பங்களிப்பு முடிந்து 2 மாதங்கள் கழித்து unifiedportal-mem.epfindia.gov.in → Manage → Mark Exit சென்று ஆதார் OTP மூலம் நீங்களே சேர்க்கலாம்."
                ),
            },
            {
                "h_en": "Avoiding Section 192A TDS (10% with PAN / 20% without PAN) & claim rejections",
                "h_ta": "பிரிவு 192A TDS (10% / 20%) மற்றும் PF நிராகரிப்பைத் தவிர்க்கும் வழிகள்",
                "p_en": (
                    "First, check the 5-year continuous service rule under Section 192A of the Income Tax Act: it counts combined continuous service across ALL transferred PF accounts under your UAN, not just your last employer. If combined continuous service is under five years and withdrawal exceeds ₹50,000, EPFO deducts 10% TDS when PAN is linked — or 20% TDS if PAN is not linked (reduced from the older 30%/MMR rate by Finance Act 2023). If your total annual income stays below the basic exemption limit, upload Form 15G with linked PAN for ₹0 TDS.\n\n"
                    "Second, prevent automatic claim rejections by ensuring your name, father's name, and Date of Birth match identically across UAN, Aadhaar, and PAN, and that your active bank account and IFSC are KYC-verified under Manage → KYC."
                ),
                "p_ta": (
                    "முதலாவதாக, வருமான வரிச் சட்டம் பிரிவு 192A-இன் படி 5 ஆண்டு தொடர் பணிக்காலம் என்பது ஒரே UAN-இல் மாற்றப்பட்ட அனைத்து முந்தைய PF கணக்குகளையும் சேர்த்துக் கணக்கிடப்படும். மொத்த சேவை 5 ஆண்டுகளுக்குள் இருந்து ₹50,000-க்கு மேல் எடுத்தால் PAN இணைத்திருந்தால் 10% TDS, PAN இணைக்காவிட்டால் 20% TDS (Finance Act 2023-இன் கீழ் பழைய 30%-லிருந்து குறைக்கப்பட்டது) பிடிக்கப்படும். மொத்த ஆண்டு வருமானம் வரி வரம்புக்குக் கீழ் இருந்தால் Form 15G இணைத்து TDS-ஐத் தவிர்க்கலாம்.\n\n"
                    "இரண்டாவதாக, UAN, ஆதார், PAN ஆகியவற்றில் பெயர் மற்றும் பிறந்த தேதி ஒரே மாதிரியாகவும், வங்கி கணக்கு–IFSC KYC அங்கீகரிக்கப்பட்டதாகவும் உள்ளதா எனச் சரிபாருங்கள்."
                ),
            },
        ),
        "checklist_en": (
            "Transfer older PF accounts into your latest UAN before withdrawing so combined 5-year service counts accurately.",
            "After 1 month unemployed, use Form 31 (up to 75% advance) rather than closing your account — check if the CBT 2-month full-claim rollback has been Gazette-notified before filing Form 19.",
            "Mark Date of Exit yourself via unifiedportal-mem.epfindia.gov.in if 2 months pass after the last employer contribution.",
            "Link PAN KYC (avoids 20% non-PAN TDS) and verify Aadhaar/bank IFSC alignment — attach Form 15G if eligible.",
        ),
        "checklist_ta": (
            "பழைய நிறுவன PF கணக்குகளை ஒரே UAN-இல் இணைத்த பின்னரே விண்ணப்பியுங்கள்; அப்போதுதான் 5 ஆண்டு தொடர் சேவை கணக்கில் வரும்.",
            "1 மாத வேலையின்மைக்குப் பின் Form 31 மூலம் 75% முன்பணம் எடுக்கலாம்; Form 19 முழு எடுப்பிற்கு 2 மாத மாற்றம் அரசிதழில் அறிவிக்கப்பட்டுள்ளதா எனச் சரிபாருங்கள்.",
            "கடைசி PF பங்களிப்பு முடிந்து 2 மாதங்கள் ஆன பின்னும் HR சேர்க்காவிட்டால் EPFO தளத்தில் நீங்களே Mark Exit செய்யுங்கள்.",
            "20% வரி பிடித்தத்தைத் தவிர்க்க PAN KYC மற்றும் ஆதார்–வங்கி IFSC பொருத்தத்தை உறுதி செய்து, தகுதி இருந்தால் Form 15G இணைக்கவும்.",
        ),
        "sources": (
            {
                "name_en": "EPFO Official Portal — EPF Scheme 2026 & Circulars",
                "name_ta": "EPFO அதிகாரப்பூர்வ இணையதளம் — 2026 விதிகள் & சுற்றறிக்கைகள்",
                "note_en": "Official Employees' Provident Fund Organisation portal for EPF Scheme 2026, interest rate, and ₹25,000 wage ceiling updates.",
                "note_ta": "2026 EPFO விதிகள், 8.25% வட்டி மற்றும் ₹25,000 ஊதிய வரம்பு அறிவிப்புகளுக்கான அதிகாரப்பூர்வ தளம்.",
                "url": "https://www.epfo.gov.in/",
                "official": True,
            },
            {
                "name_en": "EPFO Unified Member Portal",
                "name_ta": "EPFO அதிகாரப்பூர்வ உறுப்பினர் தளம்",
                "note_en": "Official Government of India portal for Form 31, Form 19, Form 10C, KYC, and self Mark Exit.",
                "note_ta": "Form 31, Form 19, Form 10C, KYC மற்றும் Mark Exit செய்வதற்கான அதிகாரப்பூர்வ அரசு தளம்.",
                "url": "https://unifiedportal-mem.epfindia.gov.in/memberinterface/",
                "official": True,
            },
            {
                "name_en": "EPFiGMS — EPFO Official Grievance Portal",
                "name_ta": "EPFiGMS — அதிகாரப்பூர்வ EPFO புகார் தளம்",
                "note_en": "File free complaints for claim delays, missing employer deposits, or KYC approval holds.",
                "note_ta": "PF விண்ணப்பத் தாமதம், வரவு வைக்கப்படாத PF அல்லது KYC தாமதங்களுக்குப் புகார் அளிக்கும் தளம்.",
                "url": "https://epfigms.gov.in/",
                "official": True,
            },
            {
                "name_en": "Income Tax India Portal (Section 192A / Form 15G)",
                "name_ta": "இந்திய வருமான வரித் துறை தளம்",
                "note_en": "Official portal to verify PF TDS credits in Form 26AS / AIS and file ITR refunds if deducted.",
                "note_ta": "PF வரி பிடித்தத்தை (Form 26AS / AIS) சரிபார்க்க மற்றும் ITR ரீஃபண்ட் கோர அதிகாரப்பூர்வ தளம்.",
                "url": "https://www.incometax.gov.in/iec/foportal/",
                "official": True,
            },
        ),
    },
)


_SEO_TITLES: dict[str, tuple[str, str]] = {
    "india-startup-layoffs-2026-recap-ai-restructuring": (
        "2026 India Startup Layoffs: 6,400 Cuts & AI Shift",
        "2026 இந்திய ஸ்டார்ட்அப் பணிநீக்கம்: 6,400 வெட்டு",
    ),
    "epfo-3-0-auto-claim-5-lakh-upi-atm-withdrawal-status": (
        "EPFO 3.0 ₹5 Lakh Auto-Claim & UPI PF Status 2026",
        "EPFO 3.0 ₹5 லட்சம் PF & UPI எடுப்பு நிலை 2026",
    ),
    "chennai-coimbatore-gcc-hiring-vs-it-services-shift": (
        "Chennai & Coimbatore GCC Hiring vs IT Services Shift",
        "சென்னை & கோவை GCC ஆளெடுப்பு vs IT மாற்றம்",
    ),
    "tcs-bench-restructuring-employee-guide": (
        "TCS 35-Day Bench Policy: Guide for Chennai IT Staff",
        "TCS 35-நாள் பெஞ்ச் விதி: தமிழ்நாடு IT வழிகாட்டி",
    ),
    "infosys-pip-freshers-appraisal-layoff-news": (
        "Infosys PIP, Freshers & Appraisal Rules: Staff Guide",
        "Infosys PIP & மதிப்பீட்டு விதிகள்: ஊழியர் வழிகாட்டி",
    ),
    "wipro-restructuring-mid-level-managers-news": (
        "Wipro Mid-Level Restructuring: Rights & Next Steps",
        "Wipro நடுத்தரப் பணி மாற்றம்: ஊழியர் உரிமைகள்",
    ),
    "cognizant-chennai-project-rampdowns-layoff-news": (
        "Cognizant Chennai Ramp-Downs: Bench & Exit Guide",
        "Cognizant சென்னை பெஞ்ச் & வெளியேற்ற வழிகாட்டி",
    ),
    "hcltech-techm-accenture-it-restructuring-news": (
        "HCLTech, TechM & Accenture Shifts: TN Staff Guide",
        "HCLTech, TechM, Accenture மாற்றங்கள்: TN வழிகாட்டி",
    ),
    "amazon-india-corporate-operations-layoffs-news": (
        "Amazon India Corporate Cuts: Severance & Exit Guide",
        "Amazon இந்தியா பணிநீக்கம்: செட்டில்மென்ட் வழிகாட்டி",
    ),
    "flipkart-swiggy-paytm-indian-startup-layoffs": (
        "Flipkart, Swiggy & Paytm Cuts: Exit Rights Guide",
        "Flipkart, Swiggy, Paytm பணிநீக்கம்: உரிமைகள்",
    ),
    "ola-edtech-byjus-startup-layoff-lessons": (
        "Ola & EdTech Layoffs: Protecting Dues & PF Guide",
        "Ola & எட்டெக் பணிநீக்கம்: சம்பளம் & PF பாதுகாப்பு",
    ),
    "global-tech-ai-automation-layoffs-india-impact": (
        "Global AI Tech Layoffs: Impact on Tamil Nadu Jobs",
        "AI தொழில்நுட்ப பணிநீக்கம்: தமிழ்நாடு தாக்கம்",
    ),
    "chennai-omr-siruseri-it-park-layoff-hiring-shift": (
        "Chennai OMR & Siruseri IT Park Hiring Shift 2026",
        "சென்னை OMR & சிறுசேரி IT ஆளெடுப்பு மாற்றம்",
    ),
    "coimbatore-hosur-auto-ev-manufacturing-shift": (
        "Coimbatore & Hosur Auto-EV Hiring & Shift Guide",
        "கோவை & ஓசூர் ஆட்டோ–EV ஆளெடுப்பு வழிகாட்டி",
    ),
    "tiruppur-salem-erode-textile-msme-job-shifts": (
        "Tiruppur, Salem & Erode Textile MSME Job Shifts",
        "திருப்பூர், சேலம், ஈரோடு ஜவுளி வேலை மாற்றம்",
    ),
    "india-final-settlement-2-day-rule-gratuity-news": (
        "India 2-Day Final Pay & 30-Day Gratuity Law 2026",
        "2 நாள் இறுதி சம்பளம் & 30 நாள் கிராஜுவிட்டி விதி",
    ),
    "epfo-pf-withdrawal-date-of-exit-after-layoff-news": (
        "EPFO PF Withdrawal & Date of Exit After Layoff",
        "பணிநீக்கத்திற்குப் பின் EPFO PF & Date of Exit",
    ),
}


def news_seo_title(item: dict, lang: str = "en", max_len: int = 54) -> str:
    """Return a concise <=54-char SERP <title> prefix (before ' — வேலைPechu')."""
    pair = _SEO_TITLES.get(item["slug"])
    if pair:
        return pair[1] if lang == "ta" else pair[0]
    raw = (item["title_ta"] if lang == "ta" else item["title_en"]).strip()
    if len(raw) <= max_len:
        return raw
    return raw[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:—–-")


def news_meta_desc(item: dict, lang: str = "en", max_len: int = 160) -> str:
    """Return a clean <=160-char SERP meta description without cutting mid-word."""
    raw = (item["summary_ta"] if lang == "ta" else item["summary_en"]).strip()
    if len(raw) <= max_len:
        return raw
    # Prefer ending at the first complete sentence if it fits cleanly (and is rich enough)
    for sep in (". ", "? ", "! "):
        cut = raw.find(sep)
        if 70 <= cut + 1 <= max_len:
            return raw[: cut + 1].strip()
    trimmed = raw[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:—–-")
    return f"{trimmed}…"


def get_layoff_news(slug):
    for item in LAYOFF_NEWS:
        if item["slug"] == slug:
            return item
    return None
