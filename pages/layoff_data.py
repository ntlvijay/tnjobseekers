"""Plain Indian English + Tamil layoff help content, HR words explained, sample emails, and guides.

General information and checklists only — not legal, tax, or HR advice.
"""

LAYOFF_LASTMOD = "2026-12-30"

CHECKLIST_PHASES = (
    {
        "id": "phase-48h",
        "step": "01",
        "title_en": "First 48 hours (before office login stops)",
        "title_ta": "முதல் 48 மணி நேரம் (அலுவலக லாகின் முடியும் முன்)",
        "items": (
            {
                "id": "c-pause",
                "en": "Do not sign a resignation or exit paper on the spot. Politely ask for 48 hours to read it.",
                "ta": "உடனே ராஜினாமா அல்லது எந்தக் கடிதத்திலும் கையெழுத்து போட வேண்டாம். படிக்க 48 மணி நேரம் கேளுங்கள்.",
            },
            {
                "id": "c-docs",
                "en": "Save your own copies of last 12–24 payslips, Form 16, offer/hike letters, and praise emails (do not copy client/company files).",
                "ta": "உங்கள் கடந்த 12–24 மாத சம்பள சீட்டு, Form 16, ஆஃபர்/சம்பள உயர்வு கடிதம், பாராட்டு மின்னஞ்சல்களைச் சேமித்து வையுங்கள் (நிறுவன கோப்புகள் வேண்டாம்).",
            },
            {
                "id": "c-reason",
                "en": "Ask HR to email the reason for leaving (job cut / restructuring) and your exact last working day.",
                "ta": "வேலையில் இருந்து நீக்கப்படும் காரணம் மற்றும் கடைசி வேலை நாளை மின்னஞ்சலில் அனுப்பச் சொல்லுங்கள்.",
            },
        ),
    },
    {
        "id": "phase-money",
        "step": "02",
        "title_en": "Salary dues, gratuity & health insurance",
        "title_ta": "மீதி சம்பளம், கிராஜுவிட்டி & மருத்துவக் காப்பீடு",
        "items": (
            {
                "id": "c-fnf",
                "en": "Ask for a clear final settlement breakup: last month salary, notice period pay, cash for unused leave, and gratuity (if eligible).",
                "ta": "இறுதி செட்டில்மென்ட் விவரம் கேளுங்கள்: கடைசி மாத சம்பளம், நோட்டீஸ் சம்பளம், விடுப்புப் பணம், மற்றும் கிராஜுவிட்டி (தகுதி இருந்தால்).",
            },
            {
                "id": "c-insurance",
                "en": "Check when your office health insurance ends. Before your last day, ask if you can convert it to a personal policy.",
                "ta": "அலுவலக மருத்துவக் காப்பீடு எப்போது முடியும் என்று பாருங்கள். கடைசி நாளுக்கு முன் தனிப்பட்ட பாலிசியாக மாற்ற முடியுமா என்று கேளுங்கள்.",
            },
            {
                "id": "c-epf",
                "en": "Log in to the EPFO site and check that your UAN, Aadhaar, and PAN are linked properly so PF exit date updates smoothly.",
                "ta": "EPFO தளத்தில் உங்கள் UAN, ஆதார், PAN சரியாக இணைக்கப்பட்டுள்ளதா எனப் பாருங்கள் — PF தேதி தாமதமாகாமல் இருக்க இது உதவும்.",
            },
        ),
    },
    {
        "id": "phase-papers",
        "step": "03",
        "title_en": "Relieving letters & payout timelines",
        "title_ta": "விடுவிப்புக் கடிதம் & பணம் வரும் நாட்கள்",
        "items": (
            {
                "id": "c-letters",
                "en": "Collect your Relieving Letter, Experience Certificate, laptop/ID return receipt, and final payslip.",
                "ta": "Relieving Letter, Experience Certificate, லேப்டாப்/ID திருப்பிய ரசீது மற்றும் கடைசி சம்பள சீட்டை வாங்கி வையுங்கள்.",
            },
            {
                "id": "c-timeline",
                "en": "Keep all HR emails safely. By Indian wage rules, pending salary is due in 2 working days and gratuity within 30 days.",
                "ta": "அனைத்து HR மின்னஞ்சல்களையும் சேமிக்கவும். இந்திய விதிப்படி மீதி சம்பளம் 2 வேலை நாட்களிலும், கிராஜுவிட்டி 30 நாட்களிலும் வர வேண்டும்.",
            },
        ),
    },
    {
        "id": "phase-next",
        "step": "04",
        "title_en": "Avoid fake job scams & start fresh",
        "title_ta": "போலி வேலை மோசடி தவிர்த்து புதிய தேடல்",
        "items": (
            {
                "id": "c-scam",
                "en": "Never pay money for 'immediate joining', 'backdoor IT job', 'resume fee', or WhatsApp interview passes.",
                "ta": "'உடனடி வேலை', 'பின்வாசல் IT வேலை', 'ரெஸ்யூம் கட்டணம்' அல்லது WhatsApp நேர்காணல் பாஸுக்கு ஒருபோதும் பணம் கட்ட வேண்டாம்.",
            },
            {
                "id": "c-post",
                "en": "Post on வேலைPechu as 'Can join immediately' (write your district and skills — skip your phone number and home address) and share your link in WhatsApp groups.",
                "ta": "வேலைPechu-இல் 'உடனே சேரத் தயார்' எனப் பதிவிட்டு (மாவட்டம் + திறன் மட்டும்; எண்/முகவரி வேண்டாம்) உங்கள் இணைப்பை நண்பர்கள் குழுவில் பகிருங்கள்.",
            },
        ),
    },
)


HR_DECODER_ITEMS = (
    {
        "id": "voluntary-resignation",
        "tag": "meeting",
        "tag_en": "HR call",
        "tag_ta": "HR சந்திப்பு",
        "phrase_en": "“Please resign yourself so your record looks clean.”",
        "phrase_ta": "“நீங்களே ராஜினாமா செய்தால் உங்கள் ரெக்கார்டு சுத்தமாக இருக்கும்.”",
        "meaning_en": "The company wants to avoid showing a layoff on paper and reduce what they have to pay you.",
        "meaning_ta": "பணிநீக்கம் எனப் பதிவு செய்வதையும், கூடுதல் இழப்பீடு கொடுப்பதையும் தவிர்க்க நிறுவனம் இப்படிச் சொல்கிறது.",
        "trap_en": "If you send a plain resignation email without written payout terms, you can lose notice pay or layoff compensation.",
        "trap_ta": "பண விவரம் எழுத்துப்பூர்வமாக இல்லாமல் நீங்களே ராஜினாமா அனுப்பினால் நோட்டீஸ் சம்பளம் அல்லது இழப்பீட்டை இழக்கலாம்.",
        "ask_en": "Ask for 48 hours. Ask HR to email the notice pay, settlement amount, and neutral relieving letter promise first.",
        "ask_ta": "48 மணி நேரம் கேளுங்கள். நோட்டீஸ் சம்பளம், இறுதித் தொகை மற்றும் சாதாரண Relieving Letter தருவதை மின்னஞ்சலில் உறுதிப்படுத்துங்கள்.",
    },
    {
        "id": "short-pip",
        "tag": "pip",
        "tag_en": "PIP",
        "tag_ta": "PIP எச்சரிக்கை",
        "phrase_en": "“We are putting you on a 14-day PIP (Performance Improvement Plan).”",
        "phrase_ta": "“உங்களை 14 நாள் செயல்திறன் மேம்பாட்டுத் திட்டத்தில் (PIP) சேர்க்கிறோம்.”",
        "meaning_en": "A very short PIP (10–21 days) with unclear targets is often a quiet way to push someone out.",
        "meaning_ta": "தெளிவில்லாத இலக்குகளுடன் 10–21 நாள் குறுகிய PIP என்பது பல நேரங்களில் அமைதியாக வேலையிலிருந்து நீக்கும் வழி.",
        "trap_en": "Agreeing to impossible targets without saving your old good appraisal emails leaves you with no proof.",
        "trap_ta": "முடியாத இலக்குகளுக்கு சம்மதிப்பதும், பழைய நல்ல மதிப்பீடுகளைச் சேமிக்காததும் உங்கள் தரப்பைப் பலவீனமாக்கும்.",
        "ask_en": "Reply politely by email asking for clear weekly targets, save past appraisals, and start applying outside immediately.",
        "ask_ta": "வாராந்திர தெளிவான இலக்குகளை மின்னஞ்சலில் கேட்டுவிட்டு, உடனடியாக வெளியே புதிய வேலை தேடத் தொடங்குங்கள்.",
    },
    {
        "id": "role-redundancy",
        "tag": "meeting",
        "tag_en": "HR call",
        "tag_ta": "HR சந்திப்பு",
        "phrase_en": "“Your role is being removed due to restructuring / cost cutting.”",
        "phrase_ta": "“செலவுக் குறைப்பு / மறுசீரமைப்பு காரணமாக உங்கள் பதவி நீக்கப்படுகிறது.”",
        "meaning_en": "This is a company business cut (layoff), NOT a mistake or bad behaviour by you.",
        "meaning_ta": "இது நிறுவனத்தின் செலவுக் குறைப்பு முடிவு; உங்கள் தவறு அல்ல.",
        "trap_en": "Trusting spoken promises about notice pay or bonus without getting them on email.",
        "trap_ta": "நோட்டீஸ் பணம் அல்லது போனஸ் பற்றி வாய்வழி சொன்னதை மட்டும் நம்புவது.",
        "ask_en": "Ask for the official letter by email confirming your last day, notice period pay, and clean relieving letter.",
        "ask_ta": "கடைசி நாள், நோட்டீஸ் சம்பளம் மற்றும் சாதாரண Relieving Letter விவரங்களை மின்னஞ்சலில் கேளுங்கள்.",
    },
    {
        "id": "mutual-separation",
        "tag": "exit",
        "tag_en": "Exit letter",
        "tag_ta": "வெளியேற்றக் கடிதம்",
        "phrase_en": "“Sign this Mutual Separation / Full Release paper today.”",
        "phrase_ta": "“இந்தப் பிரிவு ஒப்பந்தத்தில் இன்றே கையெழுத்திடுங்கள்.”",
        "meaning_en": "You agree to take the offered money and promise not to raise any future legal claim against the company.",
        "meaning_ta": "நிறுவனம் தரும் தொகையை ஏற்றுக்கொண்டு, பின்னர் எந்தச் சட்டக் கோரிக்கையும் வைக்க மாட்டேன் எனக் கையெழுத்திடும் கடிதம்.",
        "trap_en": "Once signed, you cannot easily ask for missing leave cash, gratuity, or wrong deductions later.",
        "trap_ta": "கணக்கைச் சரிபார்க்காமல் கையெழுத்திட்டால், விடுபட்ட விடுப்புப் பணம் அல்லது கிராஜுவிட்டியைப் பின்னர் கேட்பது கடினம்.",
        "ask_en": "Check every rupee line and payment date before signing. If a large sum is disputed, show it to a labour advocate first.",
        "ask_ta": "ஒவ்வொரு தொகையும் பணம் வரும் தேதியும் சரியாக உள்ளதா எனப் பாருங்கள். பெரிய தொகை முரண்பாடு இருந்தால் வழக்கறிஞரிடம் காட்டிப் பின் கையெழுத்திடுங்கள்.",
    },
    {
        "id": "garden-leave",
        "tag": "exit",
        "tag_en": "Exit letter",
        "tag_ta": "வெளியேற்றக் கடிதம்",
        "phrase_en": "“You will be on Garden Leave (paid notice at home) for 30–60 days.”",
        "phrase_ta": "“அடுத்த 30–60 நாட்களுக்கு வீட்டில் இருந்தபடியே நோட்டீஸ் சம்பளம் (Garden Leave) பெறுவீர்கள்.”",
        "meaning_en": "Your office login is stopped, but you stay on company payroll and get monthly salary until your official last day.",
        "meaning_ta": "அலுவலக லாகின் நிறுத்தப்படும்; ஆனால் அதிகாரப்பூர்வ கடைசி நாள் வரை சம்பளம் வழக்கம்போல் வரும்.",
        "trap_en": "Joining a new company BEFORE this period ends causes overlapping PF dates (background verification problem).",
        "trap_ta": "இந்தக் காலம் முடியும் முன் புதிய நிறுவனத்தில் சேர்ந்தால் PF தேதிகள் மோதும் (Background check சிக்கல் வரும்).",
        "ask_en": "Attend interviews freely, and either join after the official last day or get written early-release approval from HR.",
        "ask_ta": "நேர்காணல்களில் கலந்துகொள்ளுங்கள்; அதிகாரப்பூர்வ கடைசி நாளுக்குப் பின் சேருங்கள் அல்லது முன்கூட்டியே விடுவிக்க HR மின்னஞ்சல் வாங்குங்கள்.",
    },
    {
        "id": "bench-release",
        "tag": "pip",
        "tag_en": "PIP & Bench",
        "tag_ta": "PIP & பெஞ்ச்",
        "phrase_en": "“You are moved to bench; find an internal project within 30 days.”",
        "phrase_ta": "“பெஞ்சுக்கு மாற்றப்படுகிறீர்கள்; 30 நாட்களில் புதிய Project தேடுங்கள்.”",
        "meaning_en": "In IT companies, a strict 30–45 day bench limit is an early warning that you may be asked to leave if no project opens.",
        "meaning_ta": "IT நிறுவனங்களில் 30–45 நாள் பெஞ்ச் கெடு என்பது புதிய Project கிடைக்காவிட்டால் பணிநீக்கம் வரலாம் என்பதற்கான முன்னெச்சரிக்கை.",
        "trap_en": "Waiting 3 weeks for internal HR calls and starting outside job search only in the last week.",
        "trap_ta": "உள் நிறுவன அழைப்புக்காக 3 வாரம் காத்திருந்துவிட்டு கடைசி வாரத்தில் மட்டும் வெளியே வேலை தேடுவது.",
        "ask_en": "Apply inside AND outside from Day 1, save your appraisal copies, and keep your job search ready.",
        "ask_ta": "முதல் நாளிலிருந்தே உள்ளேயும் வெளியேயும் விண்ணப்பியுங்கள்; ஆவணங்களைச் சேமித்து வையுங்கள்.",
    },
    {
        "id": "fnf-delay",
        "tag": "money",
        "tag_en": "Money & Dues",
        "tag_ta": "பணம் & கணக்கு",
        "phrase_en": "“Final settlement takes 60 to 90 days after your last day.”",
        "phrase_ta": "“இறுதி செட்டில்மென்ட் பணம் வர 60 முதல் 90 நாட்கள் ஆகும்.”",
        "meaning_en": "Many offices still repeat this old habit, even though Indian wage rules say final salary should be cleared in 2 working days.",
        "meaning_ta": "இந்திய ஊதிய விதிப்படி கடைசி சம்பளம் 2 வேலை நாட்களில் வர வேண்டும்; ஆனாலும் பல நிறுவனங்கள் பழைய 60–90 நாள் வழக்கத்தைச் சொல்கின்றன.",
        "trap_en": "Returning your laptop/ID without a receipt makes it hard to prove clearance if HR delays payment.",
        "trap_ta": "லேப்டாப்/ID திருப்பிய ரசீது வாங்காமல் சென்றால் பணம் தாமதமாகும்போது நிரூபிப்பது கடினம்.",
        "ask_en": "Get a signed or emailed asset-return confirmation and a clear settlement credit date before leaving.",
        "ask_ta": "லேப்டாப்/ID திருப்பிய ரசீதையும், பணம் வரும் தேதியையும் மின்னஞ்சலில் பெற்றுக்கொள்ளுங்கள்.",
    },
    {
        "id": "pay-in-lieu",
        "tag": "money",
        "tag_en": "Money & Dues",
        "tag_ta": "பணம் & கணக்கு",
        "phrase_en": "“Today is your last day; we will pay your notice period salary.”",
        "phrase_ta": "“இன்றே கடைசி நாள்; நோட்டீஸ் கால சம்பளத்தைப் பணமாகத் தருகிறோம்.”",
        "meaning_en": "Immediate exit where the company pays money equal to your notice period (30, 60, or 90 days).",
        "meaning_ta": "உடனே விடுவிக்கப்படும்போது ஒப்பந்தத்தில் உள்ள நோட்டீஸ் நாட்களுக்கு (30/60/90 நாட்கள்) ஈடான சம்பளம் வழங்கப்படும்.",
        "trap_en": "Some companies try to calculate notice pay only on Basic salary instead of full monthly Gross salary.",
        "trap_ta": "சில நிறுவனங்கள் முழு சம்பளத்திற்குப் பதில் Basic சம்பளத்தில் மட்டும் கணக்கிட முயலும்.",
        "ask_en": "Check your offer letter's notice clause (Basic or Gross) and ask HR to confirm the calculation by email.",
        "ask_ta": "உங்கள் ஆஃபர் கடிதத்தில் Basic-ஆ Gross-ஆ எனப் பார்த்து, கணக்கீட்டை மின்னஞ்சலில் உறுதிப்படுத்துங்கள்.",
    },
    {
        "id": "buyout-gst",
        "tag": "money",
        "tag_en": "Money & Dues",
        "tag_ta": "பணம் & கணக்கு",
        "phrase_en": "“You must pay 18% GST on your notice period buyout.”",
        "phrase_ta": "“நோட்டீஸ் பைஅவுட் தொகைக்கு 18% GST கட்ட வேண்டும்.”",
        "meaning_en": "Some payroll teams still add 18% GST to early-release notice recovery invoices using outdated pre-2022 templates.",
        "meaning_ta": "சில நிறுவனங்கள் பழைய 2022-க்கு முந்தைய கணக்கீட்டைப் பயன்படுத்தி நோட்டீஸ் பைஅவுட் தொகையில் 18% GST சேர்க்கின்றன.",
        "trap_en": "Paying 18% GST needlessly can add ₹10,000–₹35,000 extra out of pocket on a 60–90 day buyout.",
        "trap_ta": "தேவையின்றி 18% GST செலுத்தினால் 60–90 நாள் பைஅவுட்டில் ₹10,000–₹35,000 வரை கூடுதல் இழப்பு ஏற்படும்.",
        "ask_en": "Politely cite CBIC Circular No. 178/10/2022-GST by email — notice pay recovered from employees is NOT subject to GST.",
        "ask_ta": "CBIC சுற்றறிக்கை 178/10/2022-GST படி ஊழியர் நோட்டீஸ் பைஅவுட்டுக்கு GST இல்லை என அமைதியாக மின்னஞ்சலில் குறிப்பிட்டுத் திருத்தம் கேளுங்கள்.",
    },
    {
        "id": "fixed-term-gratuity",
        "tag": "exit",
        "tag_en": "Exit letter",
        "tag_ta": "வெளியேற்றக் கடிதம்",
        "phrase_en": "“Contract / fixed-term staff are not eligible for gratuity.”",
        "phrase_ta": "“ஒப்பந்தப் பணி (Fixed-term) ஊழியர்களுக்கு கிராஜுவிட்டி கிடையாது.”",
        "meaning_en": "HR may still repeat the old 5-year-only rule without applying India's enforced Code on Social Security, 2020.",
        "meaning_ta": "அமலான சமூகப் பாதுகாப்புச் சட்டம், 2020 விதியைக் கருத்தில் கொள்ளாமல் பழைய 5 ஆண்டு விதியை மட்டும் HR சொல்லலாம்.",
        "trap_en": "Accepting a settlement sheet without asking about pro-rata gratuity after completing 1 year on a fixed-term contract.",
        "trap_ta": "நிலையான கால ஒப்பந்தத்தில் 1 ஆண்டு முடித்திருந்தும் கிராஜுவிட்டி குறித்துக் கேட்காமல் செட்டில்மென்ட்டை ஏற்றுக்கொள்வது.",
        "ask_en": "Ask HR in writing to confirm pro-rata gratuity eligibility under Section 53 of the Code on Social Security, 2020 (1-year rule for fixed-term employees).",
        "ask_ta": "சமூகப் பாதுகாப்புச் சட்டம், 2020 பிரிவு 53 படி 1 ஆண்டு முடித்த Fixed-term ஊழியருக்கான கிராஜுவிட்டியை மின்னஞ்சலில் உறுதிப்படுத்துங்கள்.",
    },
)


COPY_SCRIPTS = (
    {
        "id": "script-48h",
        "title_en": "Ask for 48 hours before signing",
        "title_ta": "கையெழுத்திட 48 மணி நேரம் கேட்க",
        "when_en": "Send right after an unexpected layoff or resignation call.",
        "when_ta": "திடீர் பணிநீக்கம் அல்லது ராஜினாமா கேட்கப்பட்டவுடன் அனுப்பவும்.",
        "body": (
            "Subject: Following up on our call today\n\n"
            "Hi [HR / Manager Name],\n\n"
            "Thank you for speaking with me today regarding the change affecting my role. "
            "Since this is an important step, I need 48 hours to read the exit papers carefully before signing.\n\n"
            "Could you please share these details by email:\n"
            "1. Official reason for exit and last working day\n"
            "2. Final settlement breakup (pending salary, notice period pay, unused leave cash, gratuity if eligible)\n"
            "3. Office health insurance end date and personal conversion contact\n\n"
            "Regards,\n"
            "[Your Name]"
        ),
    },
    {
        "id": "script-pip",
        "title_en": "Reply calmly to a sudden/short PIP",
        "title_ta": "திடீர் PIP-க்கு அமைதியாகப் பதிலளிக்க",
        "when_en": "Keeps a polite written record if targets are unclear or rushed.",
        "when_ta": "தெளிவற்ற இலக்குகளுடன் திடீர் PIP தந்தால் எழுத்துப்பூர்வப் பதிவுக்கு உதவும்.",
        "body": (
            "Subject: Clarification on PIP goals\n\n"
            "Hi [Manager Name] and [HR Name],\n\n"
            "I received the Performance Improvement Plan shared on [Date]. "
            "I want to do my best and would appreciate written clarity on:\n"
            "1. Exact weekly targets and how they will be measured\n"
            "2. Any support or access needed from the team\n"
            "3. Short written feedback after each weekly review\n\n"
            "Please confirm so we are on the same page.\n\n"
            "Regards,\n"
            "[Your Name]"
        ),
    },
    {
        "id": "script-epf-fnf",
        "title_en": "Follow up on pending settlement, Relieving Letter, or PF exit",
        "title_ta": "தாமதமான செட்டில்மென்ட், Relieving Letter அல்லது PF தேதி கேட்க",
        "when_en": "Send from your personal email if payment or PF exit date is delayed.",
        "when_ta": "பணம், Relieving Letter அல்லது EPFO Date of Exit தாமதமானால் தனிப்பட்ட மின்னஞ்சலிலிருந்து அனுப்பவும்.",
        "body": (
            "Subject: Follow-up — Final settlement, Relieving Letter & PF Date of Exit ([Employee ID])\n\n"
            "Hi HR / Payroll Team,\n\n"
            "My last working day at [Company Name] was [Date] and I returned all company items on [Date]. "
            "Could you please share an update on:\n"
            "1. Final settlement breakup and exact bank credit date\n"
            "2. Relieving Letter and Experience Certificate\n"
            "3. Updating my Date of Exit on the EPFO portal\n\n"
            "Kindly confirm by [Date, 3 working days away].\n\n"
            "Regards,\n"
            "[Your Name]"
        ),
    },
    {
        "id": "script-open-to-work",
        "title_en": "Share in WhatsApp / LinkedIn that you are looking",
        "title_ta": "WhatsApp / LinkedIn-இல் வேலை தேடுவதை எளிமையாகப் பகிர",
        "when_en": "Short, respectful message friends and college groups can forward easily.",
        "when_ta": "நண்பர்கள் மற்றும் கல்லூரி குழுக்களில் எளிதாகப் பகிரக்கூடிய தெளிவான செய்தி.",
        "body": (
            "Hi everyone — my recent role at [Company/Field] ended due to team downsizing, so I can join a new role immediately.\n\n"
            "• Work I do: [e.g. Support / QA / Accounts / Production / Sales]\n"
            "• Experience: [X] years in [Key Skills]\n"
            "• Location: [e.g. Chennai / Coimbatore / Madurai / Remote]\n\n"
            "If your office is hiring or you know an official career link, please reply on my public post here:\n"
            "https://velaipechu.com/requests/[your-slug]/\n\n"
            "Thank you for any help or forwards."
        ),
    },
    {
        "id": "script-interview",
        "title_en": "Answer 'Why did you leave your last job?' in an interview",
        "title_ta": "நேர்காணலில் 'பழைய வேலையை ஏன் விட்டீர்கள்?' என்று கேட்டால்",
        "when_en": "Short, honest, and calm — never speak badly about your old manager.",
        "when_ta": "பழைய நிறுவனத்தைக் குறை சொல்லாமல், உண்மையைச் சுருக்கமாகச் சொல்லவும்.",
        "body": (
            "English:\n"
            "\"My previous company reduced team size in [Month/Year] due to restructuring and my role was affected. "
            "I left on good terms with all relieving documents in order. I am ready to join immediately.\"\n\n"
            "தமிழ் / Tanglish:\n"
            "\"என் பழைய கம்பெனியில் [மாதம்/ஆண்டு] team downsizing நடந்ததால எங்க பிரிவுல சில roles குறைச்சாங்க. "
            "எல்லா relieving documents-உம் சரியா இருக்கு. இப்போ உடனே join பண்ண தயாரா இருக்கேன்.\""
        ),
    },
    {
        "id": "script-insurance",
        "title_en": "Request corporate health insurance portability before leaving",
        "title_ta": "வெளியேறும் முன் அலுவலக மருத்துவக் காப்பீட்டை தனி பாலிசியாக மாற்ற",
        "when_en": "Send at least 15 days before your Last Working Day to protect parents and family waiting periods.",
        "when_ta": "கடைசி வேலை நாளுக்கு குறைந்தது 15 நாட்கள் முன்பே HR மற்றும் காப்பீட்டு குழுவிற்கு அனுப்பவும்.",
        "body": (
            "Subject: Request for Group Health Insurance portability / conversion — [Your Name, Emp ID]\n\n"
            "Hi HR / Benefits Team,\n\n"
            "My last working day with [Company Name] is [Date]. Since my corporate group medical insurance "
            "covers my family, I would like to port / convert the policy to an individual retail plan with "
            "the insurer before my coverage ends.\n\n"
            "Could you please share:\n"
            "1. Exact policy end date and insurer / TPA portability contact\n"
            "2. Policy number, member e-card copy, and No-Claim / coverage continuity certificate\n\n"
            "Thank you for your timely support.\n\n"
            "Regards,\n"
            "[Your Name]"
        ),
    },
    {
        "id": "script-gratuity-30d",
        "title_en": "Polite reminder when earned salary or gratuity crosses statutory timelines",
        "title_ta": "சம்பளம் அல்லது கிராஜுவிட்டி 30 நாட்கள் தாண்டினால் அனுப்பும் அமைதியான நினைவூட்டல்",
        "when_en": "Send from your personal email citing India's Code on Wages (2 days) & Code on Social Security (30 days).",
        "when_ta": "இறுதி சம்பளம் அல்லது கிராஜுவிட்டி தாமதமானால் இந்திய ஊதிய/சமூகப் பாதுகாப்புச் சட்ட விதியுடன் அனுப்பவும்.",
        "body": (
            "Subject: Statutory reminder — Pending final wages & gratuity ([Employee ID])\n\n"
            "Hi HR / Payroll & Finance Team,\n\n"
            "My last working day at [Company Name] was [Date], and all company assets were returned on [Date] "
            "(acknowledgement attached). My final settlement / gratuity payout is still pending.\n\n"
            "As per Section 17(2) of the Code on Wages, 2019 (2-working-day final wage timeline) and "
            "Section 56(3)–(4) of the Code on Social Security, 2020 (30-day gratuity payment timeline with "
            "statutory interest for delay), I kindly request you to share the itemised settlement statement "
            "and confirm the exact bank credit date by [Date, 3 working days away].\n\n"
            "Regards,\n"
            "[Your Name]"
        ),
    },
)


LAYOFF_GUIDES = (
    {
        "slug": "forced-resignation-and-pip",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "Forced resignation vs layoff & sudden PIP",
        "title_ta": "கட்டாய ராஜினாமா vs பணிநீக்கம் & திடீர் PIP",
        "desc_en": "What to check when HR asks you to resign or gives a 14-day PIP. General guide only — not legal advice.",
        "desc_ta": "HR ராஜினாமா கேட்கும்போதோ 14 நாள் PIP கொடுக்கும்போதோ கவனிக்க வேண்டியவை. பொது வழிகாட்டி மட்டுமே.",
        "sections": (
            {
                "h_en": "Why offices ask you to resign yourself",
                "h_ta": "நிறுவனங்கள் ஏன் நீங்களே ராஜினாமா செய்யச் சொல்கின்றன",
                "p_en": "When a company cuts jobs to save money, it is a layoff (retrenchment), not a voluntary exit. If you send a plain resignation email immediately, the company avoids showing a layoff and may avoid paying extra severance. Never send a resignation during a live phone call.",
                "p_ta": "செலவைக் குறைக்க நிறுவனம் ஆட்களைக் குறைப்பது பணிநீக்கம்; நீங்களாக விலகுவது அல்ல. அழைப்பில் இருக்கும்போதே அவசரப்பட்டு ராஜினாமா மின்னஞ்சல் அனுப்பினால் கூடுதல் பணம் கேட்கும் வாய்ப்பு குறையும்.",
            },
            {
                "h_en": "Real PIP vs quiet-layoff PIP",
                "h_ta": "உண்மையான PIP vs பணிநீக்க PIP",
                "p_en": "A genuine PIP gives 60–90 days, clear measurable targets, and coaching. A sudden 10–14 day PIP right after good past ratings is usually a quiet exit push. Ask politely for written targets, save past good appraisals, and start applying outside the same day.",
                "p_ta": "உண்மையான PIP 60–90 நாட்கள் மற்றும் தெளிவான வழிகாட்டல் கொண்டிருக்கும். முன்பு நல்ல மதிப்பீடு இருந்தும் திடீரென 10–14 நாள் PIP தந்தால் அது வெளியேற்றும் அறிகுறி. மின்னஞ்சலில் தெளிவான இலக்கு கேட்டுவிட்டு அன்றே புதிய வேலை தேடுங்கள்.",
            },
            {
                "h_en": "Ask for 48 hours first",
                "h_ta": "முதலில் 48 மணி நேரம் கேளுங்கள்",
                "p_en": "Simply say: 'I need 48 hours to read the papers carefully.' Use those two days to check your offer letter's notice period, calculate your rough final settlement and gratuity, and confirm your relieving letter wording in writing.",
                "p_ta": "'கடிதத்தைப் படிக்க 48 மணி நேரம் வேண்டும்' என்று பணிவாகக் கேளுங்கள். அந்த நேரத்தில் ஆஃபர் கடிதத்தின் நோட்டீஸ் விதி, இறுதித் தொகை மற்றும் Relieving Letter விவரங்களைச் சரிபார்க்கவும்.",
            },
            {
                "h_en": "When to talk to a labour advocate",
                "h_ta": "எப்போது வழக்கறிஞரை அணுக வேண்டும்",
                "p_en": "This page is general information only, not legal advice. If large pending wages, gratuity, or maternity leave rights are denied, speak to a labour advocate in Tamil Nadu before signing a release agreement.",
                "p_ta": "இத்தளம் பொதுத் தகவல் மட்டுமே தருகிறது; சட்ட ஆலோசனை அல்ல. பெரிய சம்பள பாக்கி, கிராஜுவிட்டி அல்லது மகப்பேறு விடுப்பு உரிமை மறுக்கப்பட்டால் கையெழுத்திடும் முன் தமிழ்நாட்டில் உள்ள தொழிலாளர் நல வழக்கறிஞரை அணுகுங்கள்.",
            },
        ),
    },
    {
        "slug": "final-settlement-pf-gratuity-insurance",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "Final settlement, gratuity, PF & office health insurance",
        "title_ta": "இறுதி செட்டில்மென்ட், கிராஜுவிட்டி, PF & மருத்துவக் காப்பீடு",
        "desc_en": "How final salary, gratuity (about 4 years 240 days / fixed-term rule), PF exit date, and health insurance conversion work.",
        "desc_ta": "கடைசி சம்பளம், கிராஜுவிட்டி, PF Date of Exit மற்றும் அலுவலக மருத்துவக் காப்பீடு பற்றிய எளிய வழிகாட்டி.",
        "sections": (
            {
                "h_en": "What should be inside your Final Settlement",
                "h_ta": "இறுதி செட்டில்மென்ட்டில் என்னவெல்லாம் இருக்க வேண்டும்",
                "p_en": "Check five parts: (1) salary for days worked in your last month, (2) notice period salary if asked to leave early, (3) cash for unused earned leave as per company rules, (4) gratuity if you finished about 4 years 240 days (or 1 year on a fixed-term contract), and (5) any promised bonus or extra layoff pay.",
                "p_ta": "ஐந்து பகுதிகளைச் சரிபார்க்கவும்: (1) கடைசி மாத வேலை நாட்கள் சம்பளம், (2) முன்கூட்டியே விடுவித்தால் நோட்டீஸ் சம்பளம், (3) மீதி விடுப்புப் பணம், (4) சுமார் 4 ஆண்டு 240 நாள் முடிந்திருந்தால் கிராஜுவிட்டி (நிலையான கால ஒப்பந்தம் என்றால் 1 ஆண்டு), (5) ஒப்புக்கொண்ட போனஸ் அல்லது கூடுதல் தொகை.",
            },
            {
                "h_en": "When the money should reach your bank",
                "h_ta": "பணம் எப்போது வங்கிக்கு வர வேண்டும்",
                "p_en": "Under India's Four Labour Codes (enforced November 21, 2025; Central Rules notified May 8, 2026), earned final wages are due within 2 working days of separation under the Code on Wages, and gratuity within 30 days under the Code on Social Security (₹20 lakh private-sector ceiling; 1-year pro-rata gratuity for fixed-term employees). Always keep email proof that you returned your laptop and ID card so HR cannot blame clearance delays.",
                "p_ta": "நவம்பர் 21, 2025 முதல் அமலான இந்தியாவின் 4 தொழிலாளர் சட்டத் தொகுப்புகளின்படி (Central Rules மே 8, 2026), கடைசி வேலை நாளிலிருந்து 2 வேலை நாட்களுக்குள் இறுதி சம்பளமும், 30 நாட்களுக்குள் கிராஜுவிட்டியும் (₹20 லட்சம் தனியார் துறை வரம்பு; நிலையான கால ஒப்பந்தப் பணிக்கு 1 ஆண்டு விகிதாச்சாரக் கிராஜுவிட்டி) வழங்கப்பட வேண்டும். லேப்டாப் மற்றும் ID திருப்பிய ரசீதை மின்னஞ்சலில் சேமித்து வையுங்கள்.",
            },
            {
                "h_en": "PF transfer vs PF withdrawal (2026 EPFO rules)",
                "h_ta": "PF மாற்றம் vs PF பணம் எடுத்தல் (2026 EPFO விதிகள்)",
                "p_en": "Both your PF share and employer PF share belong 100% to you (earning 8.25% interest). Check that HR updates the right Date of Exit on the EPFO portal. Under the EPF Scheme, 2026, you can withdraw up to 75% via Form 31 after 1 month without a job (keeping 25% minimum balance), while full 100% settlement via Form 19 requires 12 continuous months (an EPFO Board rollback to 2 months is awaiting formal Gazette notification). Transferring PF to your next employer keeps compounding and pension continuity intact.",
                "p_ta": "உங்கள் PF தொகை முழுமையாக உங்களுக்குச் சொந்தமானது (8.25% வட்டி). EPFO தளத்தில் HR சரியான Date of Exit பதிந்துள்ளதா எனப் பாருங்கள். EPF Scheme, 2026 படி 1 மாத வேலையின்மைக்குப் பின் 75% முன்பணமும் (Form 31; 25% குறைந்தபட்ச இருப்பு), 12 மாதங்களுக்குப் பின் முழு 100% PF-ஐயும் (Form 19) எடுக்கலாம் (2 மாதமாகக் குறைக்கும் வாரிய ஒப்புதல் அரசிதழ் அறிவிப்பிற்காக உள்ளது). விரைவில் புதிய வேலையில் சேர இருந்தால் PF-ஐ மாற்றுவது கூட்டு வட்டியையும் பென்ஷன் தொடர்ச்சியையும் காப்பாற்றும்.",
            },
            {
                "h_en": "Office health insurance stops on your last day",
                "h_ta": "கடைசி நாளில் அலுவலக மருத்துவக் காப்பீடு முடிந்துவிடும்",
                "p_en": "One hospital bill for parents or family during a job gap can wipe out savings. Most office medical policies end on your last working day. Before leaving, ask HR or the insurance company to convert it into a personal policy, or take an individual family health cover right away.",
                "p_ta": "வேலையில்லாத நேரத்தில் மருத்துவமனை செலவு வந்தால் சேமிப்பு முழுவதும் கரையும். பெரும்பாலான அலுவலகக் காப்பீடுகள் கடைசி நாளில் முடிந்துவிடும். வெளியேறும் முன்பே தனிப்பட்ட காப்பீடாக மாற்ற HR-இடம் கேளுங்கள்.",
            },
        ),
    },
    {
        "slug": "layoff-scams-tamil-nadu",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "Fake job & HR scams after a layoff in Tamil Nadu",
        "title_ta": "பணிநீக்கத்திற்குப் பின் வரும் போலி வேலை & HR மோசடிகள்",
        "desc_en": "Fake paid backdoor IT jobs, ₹999 resume/ATS fee traps, and fake WhatsApp HR calls — how to spot them fast.",
        "desc_ta": "பணம் கேட்கும் பின்வாசல் IT வேலை, ₹999 ரெஸ்யூம் கட்டணப் பொறி, போலி WhatsApp HR அழைப்புகளை அடையாளம் காண்பது எப்படி.",
        "sections": (
            {
                "h_en": "Why scammers message laid-off people first",
                "h_ta": "பணிநீக்கம் ஆனவர்களை மோசடியாளர்கள் ஏன் குறிவைக்கிறார்கள்",
                "p_en": "When EMIs and rent are due, urgency makes anyone trust a quick offer. Scammers watch 'Open to Work' posts and message within hours pretending to be Chennai OMR, Coimbatore, or Bengaluru HR consultants.",
                "p_ta": "EMI மற்றும் வீட்டு வாடகை அழுத்தத்தில் இருக்கும்போது அவசரமாக வேலை தேடுவோம். இதைச் சாதகமாக்கி சென்னை OMR, கோவை அல்லது பெங்களூரு HR என நடித்து மோசடியாளர்கள் தொடர்பு கொள்வார்கள்.",
            },
            {
                "h_en": "Four common job scams after a layoff",
                "h_ta": "பணிநீக்கத்திற்குப் பின் அதிகம் நடக்கும் 4 வேலை மோசடிகள்",
                "p_en": "1) 'Pay ₹1,500–₹5,000 refundable interview/registration fee on UPI.' 2) 'Your resume failed ATS screening — pay ₹999 right now to fix it and get the interview.' 3) 'Direct backdoor job in a big IT company — pay advance.' 4) Fake offer letter from a Gmail/Yahoo ID asking for Aadhaar, PAN, and a 'laptop courier deposit'.",
                "p_ta": "1) 'UPI-இல் ₹1,500–₹5,000 திரும்பக் கிடைக்கும் நேர்காணல் கட்டணம் அனுப்புங்கள்.' 2) 'உங்கள் ரெஸ்யூம் தேர்வு ஆகவில்லை — இப்போதே ₹999 கட்டி மாற்றுங்கள்.' 3) 'பெரிய IT கம்பெனியில் பின்வாசல் வேலை — முன்பணம் கொடுங்கள்.' 4) Gmail/Yahoo முகவரியில் போலி ஆஃபர் அனுப்பி ஆதார், PAN மற்றும் 'லேப்டாப் கூரியர் பணம்' கேட்பது.",
            },
            {
                "h_en": "Check the message before you reply",
                "h_ta": "பதில் சொல்லும் முன் செய்தியைச் சோதியுங்கள்",
                "p_en": "Paste any doubtful HR message or link into our free Fake Job / HR Check tool. Real companies hire through official websites and never take money from candidates. If you have already lost money to a job scam, report it immediately at cybercrime.gov.in or dial India's free 1930 cybercrime helpline.",
                "p_ta": "சந்தேகமான HR செய்தி அல்லது இணைப்பை எங்கள் இலவச 'போலி வேலை / HR சோதனை' கருவியில் போட்டுப் பாருங்கள். உண்மையான நிறுவனங்கள் ஒருபோதும் பணம் கேட்காது. ஏற்கனவே பணம் இழந்திருந்தால் உடனே cybercrime.gov.in அல்லது இலவச 1930 சைபர் கிரைம் உதவி எண்ணில் புகாரளிக்கவும்.",
            },
        ),
    },
    {
        "slug": "first-week-and-family-talk",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "First 7 days after losing a job: family talk, EMIs & routine",
        "title_ta": "வேலை போன முதல் 7 நாட்கள்: குடும்பப் பேச்சு, EMI & தினசரி வழக்கம்",
        "desc_en": "A calm Tamil Nadu guide for telling family without panic, protecting EMI savings, and avoiding expensive course traps.",
        "desc_ta": "குடும்பத்திடம் அமைதியாகச் சொல்வது, EMI சேமிப்பைப் பாதுகாப்பது மற்றும் அவசர கோர்ஸ் மோசடியைத் தவிர்ப்பது எப்படி.",
        "sections": (
            {
                "h_en": "A layoff is a company decision — not personal shame",
                "h_ta": "பணிநீக்கம் என்பது நிறுவன முடிவு — உங்கள் தோல்வி அல்ல",
                "p_en": "In many Tamil Nadu families, elders are used to lifelong jobs and may mistake a layoff for being fired for a mistake. Tell them simply: 'The company closed our team to cut costs. Many people were affected, and my relieving papers are completely clean.'",
                "p_ta": "தமிழ்நாட்டுக் குடும்பங்களில் முதியவர்கள் நிரந்தர வேலையை மட்டுமே பார்த்திருப்பதால் பணிநீக்கத்தைத் தவறாக நினைக்கலாம். எளிமையாகச் சொல்லுங்கள்: 'செலவைக் குறைக்க நிறுவனம் எங்கள் பிரிவைக் குறைத்தது; பலர் பாதிக்கப்பட்டனர்; என் ஆவணங்கள் அனைத்தும் சுத்தமாக உள்ளன.'",
            },
            {
                "h_en": "Do not hide it and do not panic-buy ₹50,000 courses",
                "h_ta": "மறைத்து வைக்காதீர்கள்; அவசரப்பட்டு ₹50,000 கோர்ஸ் சேராதீர்கள்",
                "p_en": "Hiding job loss while paying rent and EMIs creates huge stress. Tell one trusted family member early, check how many months your money lasts using our calculator, and cut non-essential spending. Stay away from ₹30,000–₹1,00,000 '100% job guarantee' courses sold to worried job seekers.",
                "p_ta": "வேலை போனதை மறைத்துக்கொண்டு வாடகையும் EMI-யும் கட்டுவது மன உளைச்சலை அதிகரிக்கும். நம்பிக்கையான ஒருவரிடம் சொல்லி, உங்கள் சேமிப்பு எத்தனை மாதம் தாங்கும் எனக் கணக்கிடுங்கள். பதட்டத்தில் ₹30,000–₹1,00,000 '100% வேலை உத்தரவாத கோர்ஸ்' விளம்பரங்களில் சிக்காதீர்கள்.",
            },
            {
                "h_en": "Follow a simple 4-hour daily job plan",
                "h_ta": "தினமும் 4 மணி நேர எளிய வேலைத் தேடல் வழக்கம்",
                "p_en": "Applying blindly to 100 sites late at night only exhausts you. Spend 2 hours applying on real company career pages, 1 hour sharing your வேலைPechu request link with old colleagues/alumni, and 1 hour brushing up one practical skill.",
                "p_ta": "நள்ளிரவு வரை 100 இடங்களில் விண்ணப்பிப்பது சோர்வை மட்டுமே தரும். தினமும் 2 மணி நேரம் நிறுவன இணையதளங்களில் விண்ணப்பம், 1 மணி நேரம் முன்னாள் சகாக்களிடம் பேச்சு, 1 மணி நேரம் திறன் பயிற்சி என ஒழுங்காகச் செய்யுங்கள்.",
            },
        ),
    },
    {
        "slug": "where-tn-is-hiring",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "Where Tamil Nadu is hiring (GCCs, electronics & career shifts)",
        "title_ta": "தமிழ்நாட்டில் எங்கு வேலை வாய்ப்பு வளர்கிறது",
        "desc_en": "While routine IT support and voice BPO tighten, Chennai/Coimbatore offices and Hosur/Oragadam electronics plants are growing.",
        "desc_ta": "வழக்கமான IT/BPO சுருங்கினாலும் சென்னை, கோவை அலுவலகங்கள் மற்றும் ஓசூர், ஒரகடம் எலக்ட்ரானிக்ஸ் ஆலைகள் வளர்கின்றன.",
        "sections": (
            {
                "h_en": "Two different trends inside Tamil Nadu",
                "h_ta": "தமிழ்நாட்டில் இருவேறு போக்குகள்",
                "p_en": "Routine voice BPO, L1 support, and basic software maintenance have fewer openings because of automation. At the same time, Tamil Nadu leads India's electronics manufacturing and has over 370 global company tech centres (GCCs) in Chennai plus a fast-growing engineering cluster in Coimbatore.",
                "p_ta": "ஆட்டோமேஷன் காரணமாக வழக்கமான குரல் BPO, L1 ஆதரவுப் பணிகள் குறைகின்றன. அதே சமயம் தமிழ்நாடு இந்தியாவின் எலக்ட்ரானிக்ஸ் உற்பத்தியில் முன்னணியில் உள்ளது; சென்னையில் 370-க்கும் மேற்பட்ட பன்னாட்டு நிறுவன மையங்களும் (GCC) கோவையில் வேகமாக வளரும் தொழில்நுட்ப மையங்களும் உள்ளன.",
            },
            {
                "h_en": "Practical nearby roles you can shift into",
                "h_ta": "அதிக செலவில்லாமல் மாறக்கூடிய அடுத்தகட்டப் பணிகள்",
                "p_en": "• Voice BPO → Back-office operations, banking/insurance support, hospital front-office or clinic admin.\n• Manual QA / L1 IT → API & automation testing, software onboarding/application support, cloud/data operations.\n• Mechanical / EEE / Diploma → Electronics assembly & PCB quality testing, EV/auto quality and safety (EHS) roles in Sriperumbudur, Oragadam, Hosur, and Coimbatore.",
                "p_ta": "• குரல் BPO → அலுவலக Back-office, வங்கி/காப்பீடு சேவை, மருத்துவமனை நிர்வாகம்.\n• Manual QA / L1 IT → API/ஆட்டோமேஷன் சோதனை, மென்பொருள் ஆதரவு, கிளவுட்/தரவுப் பணி.\n• மெக்கானிக்கல் / EEE / டிப்ளமோ → எலக்ட்ரானிக்ஸ் PCB தரம் சோதனை, EV/ஆட்டோ தரம் & பாதுகாப்புப் பணிகள் (ஸ்ரீபெரும்புதூர், ஒரகடம், ஓசூர், கோவை).",
            },
            {
                "h_en": "Write a clear request on வேலைPechu",
                "h_ta": "வேலைPechu-இல் தெளிவாகப் பதிவிடுங்கள்",
                "p_en": "Instead of writing 'any job Chennai', mention your exact area, mark 'Can join immediately' or 'Lost job (Layoff)', and list 2–3 real skills you can do from Day 1.",
                "p_ta": "'சென்னை ஏதாவது வேலை' என்று எழுதாமல், உங்கள் பகுதி, 'உடனே சேரத் தயார்' நிலை, மற்றும் முதல் நாளே செய்யக்கூடிய 2–3 திறன்களைத் தெளிவாகப் பதிவிடுங்கள்.",
            },
        ),
    },
)


SETTLEMENT_FAQS = {
    "en": (
        (
            "Within how many days must an Indian employer pay final salary after a layoff?",
            "Under Section 17(2) of India's enforced Code on Wages, 2019, earned final wages are due within 2 working days of removal, dismissal, retrenchment, or resignation. Keep signed or emailed proof of laptop/ID return so clearance delays cannot be blamed.",
        ),
        (
            "Who qualifies for gratuity under the Code on Social Security, 2020?",
            "Under Section 53 of the Code on Social Security, 2020, permanent staff in establishments with 10+ employees earn gratuity after 5 years of service (Indian High Court rulings frequently recognise 4 years 240 days as 5 years), while fixed-term contract employees qualify for pro-rata gratuity after 1 year. The private-sector statutory ceiling is ₹20 lakh.",
        ),
        (
            "When must gratuity be paid after leaving a company?",
            "Under Section 56(3)–(4) of the Code on Social Security, 2020, employers must pay gratuity within 30 days of it becoming payable, failing which simple interest applies unless the delay is the employee's fault.",
        ),
    ),
    "ta": (
        (
            "பணிநீக்கத்திற்குப் பின் எத்தனை நாட்களில் இறுதி சம்பளம் வழங்கப்பட வேண்டும்?",
            "அமலில் உள்ள ஊதியச் சட்டம், 2019 பிரிவு 17(2) விதிப்படி பணிநீக்கம் அல்லது ராஜினாமா செய்த 2 வேலை நாட்களுக்குள் உழைத்த சம்பளம் வழங்கப்பட வேண்டும். லேப்டாப்/ID ஒப்படைப்பு ரசீதை மின்னஞ்சலில் சேமித்து வையுங்கள்.",
        ),
        (
            "சமூகப் பாதுகாப்புச் சட்டம், 2020 படி யாருக்கெல்லாம் கிராஜுவிட்டி கிடைக்கும்?",
            "பிரிவு 53 விதிப்படி 10+ ஊழியர் உள்ள நிறுவனங்களில் நிரந்தர ஊழியர்கள் 5 ஆண்டு முடித்தால் (பல நீதிமன்றத் தீர்ப்புகளில் 4 ஆண்டு 240 நாட்களும் ஏற்கப்பட்டுள்ளது), நிலையான கால ஒப்பந்த (Fixed-term) ஊழியர்கள் 1 ஆண்டு முடித்தாலே கிராஜுவிட்டி பெறத் தகுதி பெறுவர். தனியார் உச்சவரம்பு ₹20 லட்சம்.",
        ),
        (
            "கிராஜுவிட்டி எத்தனை நாட்களுக்குள் வங்கிக்கு வர வேண்டும்?",
            "சமூகப் பாதுகாப்புச் சட்டம், 2020 பிரிவு 56(3)–(4) விதிப்படி 30 நாட்களுக்குள் கிராஜுவிட்டி வழங்கப்பட வேண்டும்; தாமதம் ஏற்பட்டால் நிறுவனம் வட்டியுடன் செலுத்த வேண்டும்.",
        ),
    ),
}

SCAM_CHECK_FAQS = {
    "en": (
        (
            "Do genuine Indian companies ever charge an interview, registration, or ATS resume fee?",
            "No. Genuine IT companies, GCCs, hospitals, factories, and banks never ask job seekers to pay UPI registration fees, refundable interview passes, laptop courier deposits, or paid resume screening fees.",
        ),
        (
            "How can I verify a sudden WhatsApp or Gmail HR job message?",
            "Check whether the recruiter writes from the employer's official domain email and verify the opening independently on the company's official career portal. Never share Aadhaar, PAN, bank OTPs, or UPI PINs over chat.",
        ),
        (
            "Where should I report a job scam in Tamil Nadu if money was already paid?",
            "Report immediately on the official National Cyber Crime Portal (cybercrime.gov.in) or dial India's free 1930 cybercrime helpline with UPI transaction IDs and chat screenshots.",
        ),
    ),
    "ta": (
        (
            "உண்மையான நிறுவனங்கள் நேர்காணல், பதிவு அல்லது ATS ரெஸ்யூம் கட்டணம் கேட்குமா?",
            "இல்லை. உண்மையான IT நிறுவனங்கள், GCC, மருத்துவமனைகள், தொழிற்சாலைகள் அல்லது வங்கிகள் ஒருபோதும் UPI பதிவுக் கட்டணம், நேர்காணல் பாஸ், லேப்டாப் டெபாசிட் அல்லது ரெஸ்யூம் கட்டணம் கேட்பதில்லை.",
        ),
        (
            "திடீர் WhatsApp அல்லது Gmail HR செய்தியை எப்படிச் சரிபார்ப்பது?",
            "நிறுவனத்தின் அதிகாரப்பூர்வ டொமைன் மின்னஞ்சல் உள்ளதா எனப் பார்த்து, அந்த நிறுவனத்தின் அதிகாரப்பூர்வ career தளத்தில் வேலை உள்ளதா எனத் தனியாகச் சரிபாருங்கள். அரட்டையில் ஆதார், PAN, வங்கி OTP அல்லது UPI PIN பகிர வேண்டாம்.",
        ),
        (
            "வேலை மோசடியில் ஏற்கனவே பணம் இழந்திருந்தால் எங்கு புகார் அளிக்கலாம்?",
            "UPI பரிவர்த்தனை எண் மற்றும் அரட்டை ஸ்கிரீன்ஷாட்களுடன் உடனே cybercrime.gov.in தளத்திலோ இலவச 1930 சைபர் கிரைம் உதவி எண்ணிலோ புகார் அளிக்கவும்.",
        ),
    ),
}


def get_layoff_guide(slug):
    for guide in LAYOFF_GUIDES:
        if guide["slug"] == slug:
            return guide
    return None
