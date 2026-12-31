"""India & Tamil Nadu Layoff & Hiring Shift Tracker + District-to-News cross-linking."""

from pages.layoff_news_data import LAYOFF_NEWS, format_news_date

TRACKER_FILTERS = (
    ("all", "All Employers & Hubs", "அனைத்து நிறுவனங்கள்"),
    ("it-services", "IT Services", "IT நிறுவனங்கள்"),
    ("tech-startups", "Tech & Startups", "டெக் & ஸ்டார்ட்அப்"),
    ("manufacturing", "Manufacturing & Local", "தொழிற்சாலை & உள்ளூர்"),
    ("hiring", "Actively Hiring Hubs", "ஆளெடுக்கும் துறைகள்"),
)

# Status codes: bench, restructuring, slowdown, hiring
TRACKER_ROWS = (
    {
        "company": "TCS",
        "group": "it-services",
        "status": "bench",
        "status_en": "Bench Tightening",
        "status_ta": "பெஞ்ச் கெடு கடுமை",
        "tn_hubs_en": "Chennai (Siruseri, Sholinganallur, Velachery)",
        "tn_hubs_ta": "சென்னை (சிறுசேரி, சோழிங்கநல்லூர், வேளச்சேரி)",
        "impact_en": "35-day unbilled tracking, stricter RMG redeployment, legacy support & manual QA scrutiny.",
        "impact_ta": "35 நாள் பெஞ்ச் கண்காணிப்பு, RMG பணி மாற்றம், பழைய சப்போர்ட் & மேனுவல் QA அழுத்தம்.",
        "news_slug": "tcs-bench-restructuring-employee-guide",
        "district_slug": "chennai",
    },
    {
        "company": "Infosys",
        "group": "it-services",
        "status": "restructuring",
        "status_en": "Assessment & PIP Exits",
        "status_ta": "தேர்வு & PIP வெளியேற்றம்",
        "tn_hubs_en": "Chennai (Mahindra World City, Sholinganallur)",
        "tn_hubs_ta": "சென்னை (மஹிந்திரா சிட்டி, சோழிங்கநல்லூர்)",
        "impact_en": "Strict campus training clearance benchmarks and tighter annual appraisal PIP bands.",
        "impact_ta": "பயிற்சித் தேர்வு மதிப்பெண் வரம்புகள் & வருடாந்திர மதிப்பாய்வு PIP கடுமையாக்கம்.",
        "news_slug": "infosys-pip-freshers-appraisal-layoff-news",
        "district_slug": "chennai",
    },
    {
        "company": "Wipro",
        "group": "it-services",
        "status": "restructuring",
        "status_en": "Mid-Level Consolidation",
        "status_ta": "நடுத்தர மேலாளர் குறைப்பு",
        "tn_hubs_en": "Chennai (Sholinganallur ELCOT SEZ, Guindy)",
        "tn_hubs_ta": "சென்னை (சோழிங்கநல்லூர் ELCOT SEZ, கிண்டி)",
        "impact_en": "Flatter delivery hierarchies; 8–15 yr non-technical management roles folded into tech leads.",
        "impact_ta": "நிர்வாக அடுக்குக் குறைப்பு; 8–15 ஆண்டு மேலாளர் பதவிகள் டெக் லீட் பணிகளுடன் இணைப்பு.",
        "news_slug": "wipro-restructuring-mid-level-managers-news",
        "district_slug": "chennai",
    },
    {
        "company": "Cognizant",
        "group": "it-services",
        "status": "bench",
        "status_en": "Account Ramp-Downs",
        "status_ta": "ப்ராஜெக்ட் குறைப்பு",
        "tn_hubs_en": "Chennai (SIPCOT, MEPZ) · Coimbatore (CHIL SEZ)",
        "tn_hubs_ta": "சென்னை (SIPCOT, MEPZ) · கோவை (CHIL SEZ)",
        "impact_en": "NextGen optimisation & US healthcare/BFSI account shifts with role-based 35–60 day bench reviews.",
        "impact_ta": "NextGen செலவுக் குறைப்பு, அமெரிக்க ஹெல்த்கேர்/BFSI மாற்றம் மற்றும் 35–60 நாள் பெஞ்ச் கண்காணிப்பு.",
        "news_slug": "cognizant-chennai-project-rampdowns-layoff-news",
        "district_slug": "coimbatore",
    },
    {
        "company": "HCLTech · TechM · Accenture",
        "group": "it-services",
        "status": "restructuring",
        "status_en": "BPO & Margin Shifts",
        "status_ta": "BPO & லாப சீரமைப்பு",
        "tn_hubs_en": "Chennai · Madurai (ELCOT) · Coimbatore",
        "tn_hubs_ta": "சென்னை · மதுரை (ELCOT) · கோவை",
        "impact_en": "Project Fortius turnaround, GenAI realignment, and automation across L1 support & voice BPO.",
        "impact_ta": "Project Fortius, AI மாற்றம் மற்றும் L1 சப்போர்ட்/வாய்ஸ் BPO ஆட்டோமேஷன்.",
        "news_slug": "hcltech-techm-accenture-it-restructuring-news",
        "district_slug": "madurai",
    },
    {
        "company": "Amazon India",
        "group": "tech-startups",
        "status": "restructuring",
        "status_en": "Corporate Unit Cuts",
        "status_ta": "கார்ப்பரேட் பிரிவு குறைப்பு",
        "tn_hubs_en": "Chennai (Perungudi SP Infocity, WTC)",
        "tn_hubs_ta": "சென்னை (பெருங்குடி SP Infocity, WTC)",
        "impact_en": "Periodic global efficiency trims across corporate support, devices, HR/PXT, and retail services.",
        "impact_ta": "கார்ப்பரேட் சப்போர்ட், டிவைசஸ், ஆளெடுப்பு மற்றும் விற்பனையாளர் சேவைகளில் மறுசீரமைப்பு.",
        "news_slug": "amazon-india-corporate-operations-layoffs-news",
        "district_slug": "chennai",
    },
    {
        "company": "Flipkart · Paytm · Swiggy",
        "group": "tech-startups",
        "status": "restructuring",
        "status_en": "Profitability Resets",
        "status_ta": "லாப இலக்கு ஆள்குறைப்பு",
        "tn_hubs_en": "Chennai · Coimbatore · Madurai · Trichy Ops",
        "tn_hubs_ta": "சென்னை · கோவை · மதுரை · திருச்சி அணிகள்",
        "impact_en": "Annual performance trims, post-RBI Paytm realignment, and AI customer support shifts.",
        "impact_ta": "வருடாந்திர மதிப்பாய்வு குறைப்பு, Paytm மறுசீரமைப்பு மற்றும் AI வாடிக்கையாளர் சேவை.",
        "news_slug": "flipkart-swiggy-paytm-indian-startup-layoffs",
        "district_slug": "chennai",
    },
    {
        "company": "Ola · EdTech (Byju's & peers)",
        "group": "tech-startups",
        "status": "restructuring",
        "status_en": "High-Burn Cuts & PF Watch",
        "status_ta": "ஸ்டார்ட்அப் குறைப்பு & PF கவனம்",
        "tn_hubs_en": "Krishnagiri / Hosur · Chennai Sales & Service",
        "tn_hubs_ta": "கிருஷ்ணகிரி / ஓசூர் · சென்னை விற்பனை/சேவை",
        "impact_en": "Cost restructuring and edtech insolvency lessons — monitor monthly EPFO & TDS deposits.",
        "impact_ta": "செலவுக் குறைப்பு மற்றும் EdTech நெருக்கடி — மாதாந்திர PF/TDS வரவு சரிபார்ப்பு அவசியம்.",
        "news_slug": "ola-edtech-byjus-startup-layoff-lessons",
        "district_slug": "krishnagiri",
    },
    {
        "company": "Global Tech (AI Reallocation)",
        "group": "tech-startups",
        "status": "restructuring",
        "status_en": "AI Role Shift",
        "status_ta": "AI பணி மாற்றம்",
        "tn_hubs_en": "Chennai · Bengaluru · Hyderabad GCCs",
        "tn_hubs_ta": "சென்னை · பெங்களூரு · ஹைதராபாத் GCC",
        "impact_en": "Routine L1/manual testing shrinking while cloud reliability, cybersecurity & data engineering grow.",
        "impact_ta": "வழக்கமான L1/மேனுவல் டெஸ்டிங் குறைந்து Cloud, சைபர் செக்யூரிட்டி, டேட்டா வளர்ச்சி.",
        "news_slug": "global-tech-ai-automation-layoffs-india-impact",
        "district_slug": "chennai",
    },
    {
        "company": "Auto & Foundry Suppliers",
        "group": "manufacturing",
        "status": "slowdown",
        "status_en": "Export & EV Transition",
        "status_ta": "ஏற்றுமதி & EV மாற்றம்",
        "tn_hubs_en": "Coimbatore (Peelamedu, Kurichi) · Hosur SIPCOT · Oragadam",
        "tn_hubs_ta": "கோவை (பீளமேடு, குறிச்சி) · ஓசூர் SIPCOT · ஒரகடம்",
        "impact_en": "Periodic contract shift cuts on older ICE part lines; check Section 70 & 83 rights (Industrial Relations Code, 2020).",
        "impact_ta": "பழைய பெட்ரோல் வாகன உதிரிபாக ஆலைகளில் ஷிப்ட் குறைப்பு; தொழில்துறை உறவுகள் சட்டம் (பிரிவு 70 & 83) உரிமைகளை அறியுங்கள்.",
        "news_slug": "coimbatore-hosur-auto-ev-manufacturing-shift",
        "district_slug": "coimbatore",
    },
    {
        "company": "Textile & Knitwear MSMEs",
        "group": "manufacturing",
        "status": "slowdown",
        "status_en": "Seasonal Export Dips",
        "status_ta": "பருவகால ஏற்றுமதி மந்தம்",
        "tn_hubs_en": "Tiruppur · Erode · Salem",
        "tn_hubs_ta": "திருப்பூர் · ஈரோடு · சேலம்",
        "impact_en": "Informal shift reductions during lean US/EU buying seasons; keep written wage confirmations.",
        "impact_ta": "ஏற்றுமதி மந்தகாலங்களில் தற்காலிக ஷிப்ட் குறைப்பு; உழைத்த சம்பளத்திற்கு எழுத்து ஆதாரம் வையுங்கள்.",
        "news_slug": "tiruppur-salem-erode-textile-msme-job-shifts",
        "district_slug": "tiruppur",
    },
    {
        "company": "Chennai Banking & Insurance GCCs",
        "group": "hiring",
        "status": "hiring",
        "status_en": "Actively Hiring",
        "status_ta": "தொடர்ந்து ஆளெடுப்பு",
        "tn_hubs_en": "Taramani · Perungudi · DLF Porur · Guindy",
        "tn_hubs_ta": "தரமணி · பெருங்குடி · போரூர் DLF · கிண்டி",
        "impact_en": "Strong demand for immediate joiners in Java/Python, Cloud Ops, Risk Analytics, SAP, and QA Automation.",
        "impact_ta": "Java/Python, Cloud Ops, Risk Analytics, SAP, QA Automation உடனடி பணியாளர்களுக்கு நல்ல தேவை.",
        "news_slug": "chennai-omr-siruseri-it-park-layoff-hiring-shift",
        "district_slug": "chennai",
    },
    {
        "company": "Chennai B2B SaaS & Auto Embedded R&D",
        "group": "hiring",
        "status": "hiring",
        "status_en": "Actively Hiring",
        "status_ta": "தொடர்ந்து ஆளெடுப்பு",
        "tn_hubs_en": "Guindy · Adyar · OMR · Mahindra World City",
        "tn_hubs_ta": "கிண்டி · அடையாறு · OMR · மஹிந்திரா சிட்டி",
        "impact_en": "Hands-on product engineering, ADAS/EV embedded software, technical support, and customer success.",
        "impact_ta": "மென்பொருள் பொறியியல், ADAS/EV Embedded, தொழில்நுட்ப சப்போர்ட் பிரிவுகளில் ஆளெடுப்பு.",
        "news_slug": "chennai-omr-siruseri-it-park-layoff-hiring-shift",
        "district_slug": "chennai",
    },
    {
        "company": "Hosur & Sriperumbudur Electronics / EV Plants",
        "group": "hiring",
        "status": "hiring",
        "status_en": "Actively Hiring",
        "status_ta": "தொடர்ந்து ஆளெடுப்பு",
        "tn_hubs_en": "Hosur (Krishnagiri) · Sriperumbudur · Kanchipuram",
        "tn_hubs_ta": "ஓசூர் (கிருஷ்ணகிரி) · ஸ்ரீபெரும்புதூர் · காஞ்சிபுரம்",
        "impact_en": "Precision electronics assembly, EV battery/harness lines, CNC quality, PLC maintenance & SAP store roles.",
        "impact_ta": "எலக்ட்ரானிக்ஸ் அசெம்பிளி, EV பேட்டரி, CNC தரம் சோதனை, PLC பராமரிப்பு & கிடங்குப் பணிகள்.",
        "news_slug": "coimbatore-hosur-auto-ev-manufacturing-shift",
        "district_slug": "krishnagiri",
    },
    {
        "company": "Coimbatore & Tier-2 TN Engineering GCCs",
        "group": "hiring",
        "status": "hiring",
        "status_en": "Actively Hiring",
        "status_ta": "தொடர்ந்து ஆளெடுப்பு",
        "tn_hubs_en": "Coimbatore (Saravanampatti, Tidel Park) · Madurai & Trichy ELCOT",
        "tn_hubs_ta": "கோவை (சரவணம்பட்டி, டைடல் பார்க்) · மதுரை & திருச்சி ELCOT",
        "impact_en": "Steady local hiring in embedded C/C++, product QA automation, cloud support, CAD/CAM engineering & BFSI ops.",
        "impact_ta": "Embedded C/C++, QA ஆட்டோமேஷன், கிளவுட் சப்போர்ட், CAD/CAM பொறியியல் & வங்கிச் சேவைப் பணிகளில் ஆளெடுப்பு.",
        "news_slug": "chennai-coimbatore-gcc-hiring-vs-it-services-shift",
        "district_slug": "coimbatore",
    },
)

# District slug -> curated relevant layoff news slugs (always topped up with Labour & PF rules)
_DISTRICT_NEWS_MAP = {
    "chennai": (
        "chennai-coimbatore-gcc-hiring-vs-it-services-shift",
        "tcs-bench-restructuring-employee-guide",
        "epfo-3-0-auto-claim-5-lakh-upi-atm-withdrawal-status",
    ),
    "chengalpattu": (
        "chennai-coimbatore-gcc-hiring-vs-it-services-shift",
        "chennai-omr-siruseri-it-park-layoff-hiring-shift",
        "tcs-bench-restructuring-employee-guide",
    ),
    "kanchipuram": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "chennai-omr-siruseri-it-park-layoff-hiring-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "tiruvallur": (
        "chennai-omr-siruseri-it-park-layoff-hiring-shift",
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "coimbatore": (
        "chennai-coimbatore-gcc-hiring-vs-it-services-shift",
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "epfo-3-0-auto-claim-5-lakh-upi-atm-withdrawal-status",
    ),
    "krishnagiri": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-startup-layoffs-2026-recap-ai-restructuring",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "madurai": (
        "chennai-coimbatore-gcc-hiring-vs-it-services-shift",
        "epfo-3-0-auto-claim-5-lakh-upi-atm-withdrawal-status",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "tiruppur": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "salem": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "erode": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "tiruchirappalli": (
        "chennai-coimbatore-gcc-hiring-vs-it-services-shift",
        "infosys-pip-freshers-appraisal-layoff-news",
        "epfo-3-0-auto-claim-5-lakh-upi-atm-withdrawal-status",
    ),
    "vellore": (
        "chennai-omr-siruseri-it-park-layoff-hiring-shift",
        "india-startup-layoffs-2026-recap-ai-restructuring",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "tirunelveli": (
        "hcltech-techm-accenture-it-restructuring-news",
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "thoothukudi": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "ranipet": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "tirupathur": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "dharmapuri": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "ola-edtech-byjus-startup-layoff-lessons",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "tiruvannamalai": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "cuddalore": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "ariyalur": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "viluppuram": (
        "chennai-omr-siruseri-it-park-layoff-hiring-shift",
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "karur": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "namakkal": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "dindigul": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "virudhunagar": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "theni": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "tenkasi": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "pudukkottai": (
        "coimbatore-hosur-auto-ev-manufacturing-shift",
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
    ),
    "perambalur": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "kallakurichi": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "kanniyakumari": (
        "global-tech-ai-automation-layoffs-india-impact",
        "chennai-omr-siruseri-it-park-layoff-hiring-shift",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "thanjavur": (
        "infosys-pip-freshers-appraisal-layoff-news",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "sivaganga": (
        "hcltech-techm-accenture-it-restructuring-news",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "mayiladuthurai": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "nagapattinam": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "nilgiris": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "ramanathapuram": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
    "tiruvarur": (
        "tiruppur-salem-erode-textile-msme-job-shifts",
        "india-final-settlement-2-day-rule-gratuity-news",
        "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    ),
}

_DEFAULT_DISTRICT_NEWS = (
    "india-final-settlement-2-day-rule-gratuity-news",
    "epfo-pf-withdrawal-date-of-exit-after-layoff-news",
    "chennai-omr-siruseri-it-park-layoff-hiring-shift",
)


def news_for_district(district_slug: str, lang: str = "en") -> list[dict]:
    """Return 3 curated Layoff News cards relevant to a Tamil Nadu district."""
    slugs = _DISTRICT_NEWS_MAP.get(district_slug, _DEFAULT_DISTRICT_NEWS)
    by_slug = {item["slug"]: item for item in LAYOFF_NEWS}
    out = []
    for slug in slugs:
        item = by_slug.get(slug)
        if not item:
            continue
        out.append(
            {
                "slug": item["slug"],
                "company": item["company"],
                "cat": item["cat_ta"] if lang == "ta" else item["cat_en"],
                "title": item["title_ta"] if lang == "ta" else item["title_en"],
                "summary": item["summary_ta"] if lang == "ta" else item["summary_en"],
                "published_display": format_news_date(item["published"], lang),
                "read_mins": item["read_mins"],
            }
        )
    return out
