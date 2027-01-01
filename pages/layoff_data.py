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
        "lastmod": "2026-12-31",
        "title_en": "Forced resignation vs layoff & sudden PIP (India Guide)",
        "title_ta": "கட்டாய ராஜினாமா vs பணிநீக்கம் & திடீர் PIP வழிகாட்டி",
        "desc_en": "What to do when HR asks you to resign or hands a 14-day PIP in India — written records, 48-hour review, settlement checks & relieving letters.",
        "desc_ta": "HR ராஜினாமா கேட்கும்போதோ 14 நாள் PIP கொடுக்கும்போதோ என்ன செய்ய வேண்டும்? 48 மணி நேர அவகாசம், ஆவணங்கள் & செட்டில்மென்ட் வழிகாட்டி.",
        "faqs_en": (
            (
                "Should I send a resignation email during an HR layoff call?",
                "No. Politely ask for 48 hours and request the separation terms in writing (notice pay, unused leave cash, gratuity, and relieving letter wording) before signing or emailing anything.",
            ),
            (
                "Does a clean relieving letter look different if I negotiate a mutual separation?",
                "In most Indian IT and corporate exits, both standard resignations and mutual separations issue a neutral Relieving Letter and Experience Certificate stating dates worked and role — without mentioning PIP or performance remarks.",
            ),
        ),
        "faqs_ta": (
            (
                "HR பணிநீக்க அழைப்பில் இருக்கும்போதே ராஜினாமா மின்னஞ்சல் அனுப்பலாமா?",
                "வேண்டாம். கடிதத்தைப் படிக்க 48 மணி நேரம் கேட்டு, நோட்டீஸ் சம்பளம், விடுப்புப் பணம், கிராஜுவிட்டி மற்றும் Relieving Letter விவரங்களை மின்னஞ்சலில் பெற்ற பிறகே முடிவெடுங்கள்.",
            ),
            (
                "பரஸ்பர பிரிவு (Mutual Separation) என்றால் Relieving Letter-இல் எதிர்மறை குறிப்பு வருமா?",
                "பெரும்பாலான இந்திய IT மற்றும் கார்ப்பரேட் நிறுவனங்களில் சாதாரண Relieving Letter-இல் வேலை செய்த தேதிகளும் பதவியும் மட்டுமே இருக்கும்; PIP அல்லது எதிர்மறைக் குறிப்புகள் இருக்காது. இதை முன்கூட்டியே மின்னஞ்சலில் உறுதி செய்யவும்.",
            ),
        ),
        "sections": (
            {
                "h_en": "Why companies ask employees to resign during a downsizing",
                "h_ta": "ஆள்குறைப்பின்போது நிறுவனங்கள் ஏன் நீங்களே ராஜினாமா செய்யச் சொல்கின்றன",
                "p_en": (
                    "When an employer eliminates roles to cut costs, restructure a delivery unit, or wind down a client project, that is an involuntary layoff (retrenchment) — not a voluntary resignation. Many HR teams in India still ask staff during a surprise video call to 'resign voluntarily today so your background check stays clean'.\n\n"
                    "Understand the trade-off calmly. If you email a plain resignation on the spot without checking written terms, you may unintentionally give up notice period pay, severance/ex-gratia pay, or retrenchment compensation under Section 70 of India's Industrial Relations Code, 2020 (applicable to qualifying non-managerial workers with 1+ year of service, plus the Section 83 Worker Reskilling Fund employer contribution). On the other hand, if HR offers a fair written mutual-separation package — full notice pay + unused leave encashment + earned gratuity + clean relieving letter — taking time to verify the math protects both your bank balance and your next background verification (BGV)."
                ),
                "p_ta": (
                    "செலவைக் குறைக்கவோ, கிளையன்ட் புராஜெக்ட் முடிந்தாலோ நிறுவனம் பணியிடங்களைக் குறைப்பது பணிநீக்கம் (Retrenchment) ஆகும் — அது நீங்களாக வேலையை விடுவது அல்ல. இருந்தாலும் பல HR குழுக்கள் திடீர் வீடியோ அழைப்பில் 'BGV சுத்தமாக இருக்க இன்றே நீங்களே ராஜினாமா அனுப்பிவிடுங்கள்' எனக் கேட்பார்கள்.\n\n"
                    "இதன் விளைவை அமைதியாகப் புரிந்து கொள்ளுங்கள். எழுத்துப்பூர்வ விவரங்களைப் பார்க்காமலே அவசரப்பட்டு ராஜினாமா மின்னஞ்சல் அனுப்பினால், நோட்டீஸ் சம்பளம், கூடுதல் செவரன்ஸ் அல்லது தொழில்துறை உறவுகள் சட்டம், 2020 பிரிவு 70-இன் கீழ் தகுதியான மேலாளர் அல்லாத ஊழியருக்கு வர வேண்டிய இழப்பீட்டை (மற்றும் பிரிவு 83 திறன் மேம்பாட்டு நிதியை) இழக்க நேரிடும். மாறாக, முழு நோட்டீஸ் சம்பளம், விடுப்புப் பணம், கிராஜுவிட்டி மற்றும் சுத்தமான Relieving Letter ஆகியவற்றை எழுத்துப்பூர்வமாக உறுதி செய்த பிறகே எந்த முடிவும் எடுங்கள்."
                ),
            },
            {
                "h_en": "Genuine coaching PIP vs quiet-layoff PIP",
                "h_ta": "உண்மையான திறன் மேம்பாட்டு PIP vs வெளியேற்றும் PIP",
                "p_en": (
                    "A real Performance Improvement Plan (PIP) usually spans 60 to 90 days, follows documented prior feedback, gives objective measurable deliverables, and includes weekly manager coaching. A 'quiet-layoff PIP' looks very different: you receive a sudden 10- to 30-day PIP right after steady ratings, project ramp-down, or bench reallocation, paired with vague goals such as 'improve stakeholder ownership' or unrealistic delivery volume.\n\n"
                    "Never argue emotionally on a call. Within the same day, send a polite, factual email asking for (1) specific weekly metrics, (2) written sign-off at each weekly checkpoint, and (3) confirmation of any required access or support. Meanwhile, download your own past appraisal letters, payslips, Form 16, and appreciation emails (never copy confidential client code or data), and begin interviewing outside immediately."
                ),
                "p_ta": (
                    "உண்மையான PIP என்பது 60 முதல் 90 நாட்கள் வரை நீடிக்கும்; முந்தைய எழுத்துப்பூர்வ மதிப்பீடுகளின் அடிப்படையில் தெளிவான அளவிடக்கூடிய இலக்குகளும் வாராந்திர வழிகாட்டலும் இருக்கும். ஆனால் வெளியேற்றும் நோக்கிலான PIP முற்றிலும் வேறுபட்டது: முன்பு நல்ல மதிப்பீடு இருந்தும் பெஞ்ச் அல்லது புராஜெக்ட் முடிந்த உடனே 10–30 நாட்கள் காலக்கெடுவும், அளவிட முடியாத பொதுவான இலக்குகளும் கொடுக்கப்படும்.\n\n"
                    "அழைப்பில் கோபப்பட வேண்டாம். அன்றே பணிவான மின்னஞ்சல் அனுப்பி, வாராந்திர இலக்குகள் மற்றும் எழுத்துப்பூர்வ வாராந்திர மதிப்பாய்வைக் கேளுங்கள். அதேசமயம் உங்கள் பழைய அப்ரைசல் கடிதங்கள், சம்பளச் சீட்டுகள், Form 16 ஆகியவற்றை மட்டும் பாதுகாப்பாகச் சேமித்து (நிறுவன ரகசியக் கோப்புகளை ஒருபோதும் எடுக்க வேண்டாம்), உடனே வெளி வாய்ப்புகளுக்கு விண்ணப்பிக்கத் தொடங்குங்கள்."
                ),
            },
            {
                "h_en": "What to ask in your 48-hour review window (worked example)",
                "h_ta": "48 மணி நேர அவகாசத்தில் என்னென்ன கேட்க வேண்டும் (உதாரணம்)",
                "p_en": (
                    "Use one calm line on the call: 'I understand this is a restructuring decision. I need 48 hours to review the written terms before responding.' During those two days, verify five concrete items on email:\n"
                    "• Exact Last Working Day (LWD) and whether you are on paid garden leave or immediate release with notice pay.\n"
                    "• Worked example: Suppose your monthly Gross is ₹70,000 (Basic ₹35,000), contract notice is 60 days, unused earned leave is 14 days, and service is 4 years 9 months. Notice pay should reflect your offer letter basis (~₹1,40,000 on Gross or ₹70,000 on Basic), unused leave ~₹16,300–₹32,600, and check gratuity carefully because 4 years 240+ days is widely recognised as 5 completed years (~₹1,00,960 under the 15/26 formula).\n"
                    "• Written assurance that your Relieving Letter & Experience Certificate will carry neutral wording.\n"
                    "• Corporate health insurance end date and insurer portability contact so parents/family stay covered.\n"
                    "• Clear asset-return acknowledgement and timeline for EPFO Date of Exit update."
                ),
                "p_ta": (
                    "அழைப்பில் அமைதியாகச் சொல்லுங்கள்: 'இதைப் புரிந்துகொள்கிறேன்; எழுத்துப்பூர்வ விவரங்களைப் படிக்க 48 மணி நேரம் வேண்டும்.' அந்த இரண்டு நாட்களில் ஐந்து விஷயங்களை மின்னஞ்சலில் உறுதி செய்யுங்கள்:\n"
                    "• கடைசி வேலை நாள் (LWD) மற்றும் சம்பளத்துடன் கூடிய Garden Leave அல்லது உடனடி நோட்டீஸ் சம்பளம்.\n"
                    "• உதாரணக் கணக்கு: உங்கள் மாத Gross ₹70,000 (Basic ₹35,000), நோட்டீஸ் 60 நாட்கள், மீதி விடுப்பு 14 நாட்கள், பணிக்காலம் 4 ஆண்டு 9 மாதம் எனில் — ஒப்பந்தப்படி நோட்டீஸ் சம்பளம் (Gross என்றால் ~₹1,40,000; Basic என்றால் ₹70,000), விடுப்புப் பணம், மற்றும் 4 ஆண்டு 240+ நாட்கள் பல தீர்ப்புகளில் 5 ஆண்டுகளாகக் கருதப்படுவதால் கிராஜுவிட்டி (~₹1,00,960) ஆகியவற்றைச் சரிபாருங்கள்.\n"
                    "• Relieving Letter மற்றும் Experience Certificate-இல் எதிர்மறைக் குறிப்பு இருக்காது என்ற உறுதி.\n"
                    "• அலுவலக மருத்துவக் காப்பீடு முடியும் தேதி மற்றும் தனி பாலிசி மாற்ற (Portability) தொடர்பு விவரம்.\n"
                    "• லேப்டாப்/ID ஒப்படைப்பு ரசீது மற்றும் EPFO Date of Exit புதுப்பிக்கும் தேதி."
                ),
            },
            {
                "h_en": "Protecting your statutory dues & when to consult a labour advocate",
                "h_ta": "சட்ட உரிமைப் பாதுகாப்பு & எப்போது வழக்கறிஞரை அணுக வேண்டும்",
                "p_en": (
                    "Under India's enforced Four Labour Codes, earned final wages are due within 2 working days of separation (Code on Wages Section 17(2)) and gratuity within 30 days (Code on Social Security Section 56(3)–(4)). Keep your personal email in CC on asset-handover confirmations so payroll cannot delay dues claiming pending clearance.\n\n"
                    "This guide is general awareness only and not legal advice. If an employer withholds large earned wages, refuses legitimate gratuity or maternity-benefit protections, or pressures you to sign an unfair waiver forfeiting statutory dues, consult a qualified Tamil Nadu labour advocate or review your rights at the Tamil Nadu Labour Department before signing."
                ),
                "p_ta": (
                    "அமலான 4 தொழிலாளர் சட்டத் தொகுப்புகளின்படி, உழைத்த இறுதி சம்பளம் 2 வேலை நாட்களிலும் (ஊதியச் சட்டம் பிரிவு 17(2)), கிராஜுவிட்டி 30 நாட்களிலும் (சமூகப் பாதுகாப்புச் சட்டம் பிரிவு 56(3)–(4)) வழங்கப்பட வேண்டும். லேப்டாப் ஒப்படைப்பு மின்னஞ்சலில் உங்கள் தனிப்பட்ட மின்னஞ்சலையும் இணைத்து ஆதாரம் வைத்திருங்கள்.\n\n"
                    "இது பொது விழிப்புணர்வுத் தகவல் மட்டுமே; சட்ட ஆலோசனை அல்ல. பெரிய சம்பள பாக்கி, கிராஜுவிட்டி அல்லது மகப்பேறு விடுப்பு உரிமைகள் மறுக்கப்பட்டால், எந்த ஒப்பந்தத்திலும் கையெழுத்திடும் முன் தமிழ்நாட்டில் உள்ள தகுதியான தொழிலாளர் நல வழக்கறிஞரைக் கலந்தாலோசியுங்கள்."
                ),
            },
        ),
    },
    {
        "slug": "final-settlement-pf-gratuity-insurance",
        "lastmod": "2026-12-31",
        "title_en": "Final settlement, gratuity, PF & office health insurance",
        "title_ta": "இறுதி செட்டில்மென்ட், கிராஜுவிட்டி, PF & மருத்துவக் காப்பீடு",
        "desc_en": "Complete 2026 India checklist for final salary (2-day rule), gratuity (5-yr / 1-yr fixed-term), EPF Scheme 2026 withdrawal & health cover.",
        "desc_ta": "2026 இந்திய விதிகளின்படி 2 நாள் இறுதி சம்பளம், கிராஜுவிட்டி (5 ஆண்டு / 1 ஆண்டு ஒப்பந்தம்), EPFO PF எடுப்பு & மருத்துவக் காப்பீடு முழு வழிகாட்டி.",
        "faqs_en": (
            (
                "How is gratuity calculated in India after a layoff?",
                "The standard formula is (Last drawn Basic + DA) × 15 ÷ 26 × completed years of service (rounding 6+ months up to the next year), subject to the ₹20 lakh private-sector ceiling.",
            ),
            (
                "Should I withdraw my PF right after a layoff or transfer it?",
                "If your savings and settlement cover rent and EMIs, transferring PF to your next employer avoids Section 192A TDS (10%/20% if under 5 years' combined service) and keeps 8.25% tax-free compounding intact.",
            ),
        ),
        "faqs_ta": (
            (
                "இந்தியாவில் கிராஜுவிட்டி எப்படிக் கணக்கிடப்படும்?",
                "(கடைசி Basic + DA) × 15 ÷ 26 × முடித்த பணியாண்டுகள் (6 மாதத்திற்கு மேல் முழு ஆண்டாகக் கருதப்படும்) என்ற சூத்திரத்தில் கணக்கிடப்படும்; தனியார் துறை உச்சவரம்பு ₹20 லட்சம்.",
            ),
            (
                "பணிநீக்கத்திற்குப் பின் PF-ஐ உடனே எடுக்கலாமா அல்லது மாற்றலாமா?",
                "அவசர வாடகை/EMI செலவுக்குத் தேவையில்லை என்றால் அடுத்த நிறுவனத்திற்கு PF-ஐ மாற்றுவது 5 ஆண்டுக்குள் 10%/20% TDS வரியைத் தவிர்க்கவும், 8.25% வரியில்லா கூட்டு வட்டியைத் தொடரவும் உதவும்.",
            ),
        ),
        "sections": (
            {
                "h_en": "Five line items to verify inside your Final Settlement",
                "h_ta": "இறுதி செட்டில்மென்ட்டில் சரிபார்க்க வேண்டிய 5 முக்கிய பகுதிகள்",
                "p_en": (
                    "Never accept a single lump-sum bank transfer without asking Payroll for an itemised settlement statement. Verify five distinct parts against your offer letter and last payslip:\n"
                    "1. Earned salary for days worked in your final month (including approved overtime or shift allowances).\n"
                    "2. Notice period salary if your employer releases you early instead of letting you serve notice — verify whether your contract bases notice pay on Basic or Gross.\n"
                    "3. Leave encashment for unused Earned / Privilege Leave (EL/PL) accrued up to your Last Working Day as per company policy.\n"
                    "4. Statutory Gratuity if you completed 5 years (or ~4 years 240 days per Indian judicial precedent), or 1 year of continuous service if you worked on a fixed-term contract under Section 53 of the Code on Social Security, 2020.\n"
                    "5. Any approved reimbursements, pro-rata statutory bonus, or agreed ex-gratia severance — plus verify that no 18% GST is wrongly charged if there is a notice buyout (prohibited by CBIC Circular No. 178/10/2022-GST)."
                ),
                "p_ta": (
                    "மொத்தமாக ஒரு தொகை வங்கிக்கு வந்தவுடன் அதைக் கணக்கு பார்க்காமல் ஏற்காதீர்கள்; Payroll குழுவிடம் விரிவான Settlement Statement கேளுங்கள். ஐந்து பகுதிகளைச் சரிபாருங்கள்:\n"
                    "1. கடைசி மாதத்தில் வேலை செய்த நாட்களுக்கான சம்பளம் (அங்கீகரிக்கப்பட்ட ஷிப்ட்/கூடுதல் அலவன்ஸ் உட்பட).\n"
                    "2. நோட்டீஸ் காலத்தை முழுமையாக வேலை செய்ய விடாமல் முன்கூட்டியே விடுவித்தால் அதற்கான நோட்டீஸ் சம்பளம் (Basic அல்லது Gross ஒப்பந்தப்படி).\n"
                    "3. கடைசி வேலை நாள் வரை மீதமுள்ள Earned / Privilege Leave (EL/PL) நாட்களுக்கான விடுப்புப் பணம்.\n"
                    "4. நிரந்தர ஊழியராக 5 ஆண்டுகள் (பல தீர்ப்புகளில் 4 ஆண்டு 240 நாட்கள்), அல்லது சமூகப் பாதுகாப்புச் சட்டம், 2020 பிரிவு 53-இன் கீழ் நிலையான கால ஒப்பந்தப் பணியில் 1 ஆண்டு முடித்திருந்தால் கிராஜுவிட்டி.\n"
                    "5. அங்கீகரிக்கப்பட்ட ரீஇம்பர்ஸ்மென்ட், போனஸ் அல்லது ஒப்புக்கொண்ட செவரன்ஸ் — மேலும் நோட்டீஸ் பைஅவுட் இருந்தால் CBIC சுற்றறிக்கை 178/10/2022-GST படி 18% GST பிடிக்கப்படவில்லை என்பதை உறுதி செய்யுங்கள்."
                ),
            },
            {
                "h_en": "Statutory payout timelines (2-day final wages & 30-day gratuity)",
                "h_ta": "சட்டப்பூர்வ பணம் வரும் காலக்கெடு (2 நாள் சம்பளம் & 30 நாள் கிராஜுவிட்டி)",
                "p_en": (
                    "Under India's Four Labour Codes (enforced November 21, 2025; Central Rules notified May 8, 2026), Section 17(2) of the Code on Wages mandates payment of earned final wages within 2 working days of separation (dismissal, removal, retrenchment, or resignation). Gratuity is governed by Section 56(3)–(4) of the Code on Social Security: employers must pay it within 30 days of separation, with statutory simple interest payable for employer-caused delays (private-sector ceiling ₹20 lakh).\n\n"
                    "In practice, some corporate payroll teams still run full settlements in the next monthly cycle (30–45 days) citing IT/admin clearance. Protect yourself by obtaining a stamped or emailed IT Asset Return Receipt on your exact Last Working Day, and send a calm written reminder from your personal email if timelines slip."
                ),
                "p_ta": (
                    "நவம்பர் 21, 2025 முதல் அமலான இந்தியாவின் 4 தொழிலாளர் சட்டத் தொகுப்புகளின்படி (Central Rules மே 8, 2026), ஊதியச் சட்டம் பிரிவு 17(2)-இன் கீழ் உழைத்த இறுதி சம்பளம் பிரிந்த 2 வேலை நாட்களுக்குள் வழங்கப்பட வேண்டும். சமூகப் பாதுகாப்புச் சட்டம் பிரிவு 56(3)–(4)-இன் கீழ் கிராஜுவிட்டி 30 நாட்களுக்குள் வழங்கப்பட வேண்டும்; நிறுவனத் தாமதத்திற்கு வட்டி செலுத்த வேண்டும் (தனியார் உச்சவரம்பு ₹20 லட்சம்).\n\n"
                    "நடைமுறையில் சில நிறுவனங்கள் கிளியரன்ஸ் தாமதம் எனக் கூறி 30–45 நாட்கள் இழுத்தடிக்கலாம். எனவே கடைசி வேலை நாளன்றே லேப்டாப்/ID ஒப்படைப்பு ரசீதை மின்னஞ்சலில் பெற்று, தாமதமானால் உங்கள் தனிப்பட்ட மின்னஞ்சலிலிருந்து அமைதியான நினைவூட்டல் அனுப்புங்கள்."
                ),
            },
            {
                "h_en": "EPF Scheme, 2026 withdrawal rules, TDS & ESIC ABVKY",
                "h_ta": "EPF Scheme, 2026 விதிகள், TDS வரி & ESIC ABVKY உதவி",
                "p_en": (
                    "Both employee and employer PF contributions (12% each, with the mandatory EPFO wage ceiling revised to ₹25,000/month via S.O. 5109(E) in September 2026) stay 100% yours and earn ~8.25% interest. First verify that your UAN KYC (Aadhaar, PAN, bank account) is approved and your employer marks the correct Date of Exit — if they fail to mark it, you can self-mark Date of Exit on the EPFO Unified Member Portal after 2 months.\n\n"
                    "Under EPF Scheme, 2026, after 1 continuous month without employment you can claim up to 75% via Form 31 (retaining a 25% minimum balance), while full 100% Form 19 settlement carries a 12-month waiting period (an EPFO Central Board decision to restore 2 months / 10% minimum balance awaits formal Gazette notification). Remember Section 192A TDS: if combined continuous PF service across all transferred employers is under 5 years and withdrawal exceeds ₹50,000, EPFO deducts 10% TDS with PAN linked or 20% without PAN (avoidable with Form 15G if annual income stays below the exemption limit). Also, if your monthly wage was ₹21,000 or less and you were ESIC-insured, check ESIC's Atal Beemit Vyakti Kalyan Yojana (ABVKY) for up to 90 days of unemployment cash relief."
                ),
                "p_ta": (
                    "உங்கள் PF மற்றும் நிறுவனத்தின் PF பங்கு (செப்டம்பர் 2026 S.O. 5109(E) அறிவிப்பின்படி கட்டாய EPFO ஊதிய வரம்பு ₹25,000/மாதம்) 100% உங்களுடையது; ~8.25% வட்டி கிடைக்கும். முதலில் UAN-இல் ஆதார், PAN, வங்கி KYC மற்றும் சரியான Date of Exit உள்ளதா எனப் பாருங்கள் (நிறுவனம் பதியாவிட்டால் 2 மாதம் கழித்து நீங்களே EPFO தளத்தில் பதியலாம்).\n\n"
                    "EPF Scheme, 2026 படி 1 மாத வேலையின்மைக்குப் பின் Form 31 மூலம் 75% முன்பணம் எடுக்கலாம் (25% குறைந்தபட்ச இருப்பு); முழு 100% எடுப்பிற்கு (Form 19) 12 மாதக் காத்திருப்பு உள்ளது (2 மாதம் / 10% இருப்பாகக் குறைக்கும் வாரிய ஒப்புதல் அரசிதழ் அறிவிப்பிற்காகக் காத்திருக்கிறது). மொத்த தொடர் PF சேவை 5 ஆண்டுகளுக்குள் இருந்து ₹50,000-க்கு மேல் எடுத்தால் பிரிவு 192A TDS (PAN உடன் 10% / PAN இன்றி 20%; வருமானம் குறைவெனில் Form 15G மூலம் 0%) பொருந்தும். மாத சம்பளம் ₹21,000-க்குள் இருந்து ESIC உறுப்பினராக இருந்தால் ESIC-இன் ABVKY திட்டத்தில் 90 நாள் வேலையின்மை உதவித்தொகைக்கும் விண்ணப்பிக்கலாம்."
                ),
            },
            {
                "h_en": "Protecting family health insurance & Form 16 before exit",
                "h_ta": "வெளியேறும் முன் மருத்துவக் காப்பீடு & Form 16 பாதுகாப்பு",
                "p_en": (
                    "Most corporate group mediclaim policies expire at midnight on your Last Working Day. If your parents or spouse have pre-existing conditions, losing continuity can trigger 2–3 year fresh waiting periods on a new retail plan. Email HR at least 15 days before your LWD requesting group-to-individual policy conversion/portability details and a coverage continuity certificate.\n\n"
                    "Finally, confirm the personal email address where Payroll will deliver your final payslip, settlement breakup, and Part A + Part B of Form 16 for the financial year so tax filing stays smooth."
                ),
                "p_ta": (
                    "பெரும்பாலான அலுவலக மருத்துவக் காப்பீடுகள் கடைசி வேலை நாளன்றே நின்றுவிடும். பெற்றோர் அல்லது குடும்பத்தினருக்கு ஏற்கனவே உள்ள நோய்களுக்குப் புதிய பாலிசியில் 2–3 ஆண்டு காத்திருப்பு வராமல் தடுக்க, கடைசி நாளுக்கு 15 நாட்கள் முன்பே HR-இடம் தனி பாலிசி மாற்ற (Portability) விவரம் மற்றும் தொடர்ச்சிச் சான்றிதழ் கேளுங்கள்.\n\n"
                    "கடைசியாக, இறுதி சம்பளச் சீட்டு, செட்டில்மென்ட் அறிக்கை மற்றும் Form 16 (Part A & B) ஆகியவற்றை உங்கள் தனிப்பட்ட மின்னஞ்சலுக்கு அனுப்புவதை Payroll குழுவிடம் உறுதிப்படுத்திக் கொள்ளுங்கள்."
                ),
            },
        ),
    },
    {
        "slug": "layoff-scams-tamil-nadu",
        "lastmod": "2026-12-31",
        "title_en": "Fake job & HR scams after a layoff in Tamil Nadu",
        "title_ta": "பணிநீக்கத்திற்குப் பின் வரும் போலி வேலை & HR மோசடிகள்",
        "desc_en": "How laid-off Tamil Nadu job seekers get targeted by paid backdoor IT scams, ₹999 ATS resume traps & fake WhatsApp HR — plus 1930 reporting.",
        "desc_ta": "பணிநீக்கத்திற்குப் பின் வரும் பின்வாசல் IT வேலை மோசடி, ₹999 ATS ரெஸ்யூம் பொறி, போலி WhatsApp HR அழைப்புகளைத் தவிர்ப்பது & 1930 புகார் வழிகாட்டி.",
        "faqs_en": (
            (
                "Why do fake HR scammers message within hours of updating LinkedIn or job portals?",
                "Scammers scrape 'Immediate Joiner' and 'Open to Work' profiles daily, knowing EMI and rent pressure makes laid-off professionals more likely to pay small ₹999–₹3,000 'verification' charges quickly.",
            ),
            (
                "What should I do immediately if I already sent UPI money to a fake recruiter?",
                "Stop all further transfers (never pay a 'refund unlock fee'), save UPI UTR numbers and WhatsApp screenshots, call 1930 immediately, and file an online complaint at cybercrime.gov.in so banks can freeze the fraudster's account.",
            ),
        ),
        "faqs_ta": (
            (
                "LinkedIn அல்லது வேலை தளத்தில் 'Immediate Joiner' போட்ட உடனேயே போலி HR அழைப்புகள் ஏன் வருகின்றன?",
                "EMI மற்றும் வாடகை அழுத்தத்தில் இருப்பவர்கள் ₹999–₹3,000 போன்ற சிறிய கட்டணத்தை விரைவாகக் கட்டிவிடுவார்கள் என்ற கணக்கில் மோசடியாளர்கள் தினமும் புதிய சுயவிவரங்களைத் தேடித் தொடர்பு கொள்கிறார்கள்.",
            ),
            (
                "போலி வேலை முகவருக்கு ஏற்கனவே UPI-இல் பணம் அனுப்பிவிட்டால் உடனே என்ன செய்வது?",
                "மேலும் ஒரு ரூபாய் கூட அனுப்ப வேண்டாம் ('பணம் திரும்பப் பெற கட்டணம்' என்பது அடுத்த பொறி). UPI UTR எண் மற்றும் அரட்டை ஸ்கிரீன்ஷாட்களுடன் உடனே 1930-க்கு அழைத்து cybercrime.gov.in-இல் புகார் அளியுங்கள்.",
            ),
        ),
        "sections": (
            {
                "h_en": "Why laid-off professionals in Chennai, Coimbatore & Madurai get hit first",
                "h_ta": "சென்னை, கோவை, மதுரையில் பணிநீக்கம் ஆனவர்கள் ஏன் முதலில் குறிவைக்கப்படுகிறார்கள்",
                "p_en": (
                    "When rent, home loan EMIs, and school fees are running every month, urgency lowers everyone's guard. Fraud rings operating across India monitor job portals and LinkedIn 'Open to Work' badges every morning and message affected IT, BPO, accounts, and manufacturing candidates within hours — posing as Chennai OMR, Coimbatore TIDEL Park, Bengaluru, or Dubai HR consultants.\n\n"
                    "Their script is carefully engineered to feel legitimate: they reference your real job title, send a clean PDF interview invite carrying a stolen MNC logo, and schedule a brief 5-minute 'HR screening call' before asking for money."
                ),
                "p_ta": (
                    "மாதாந்திர வாடகை, வீட்டுக் கடன் EMI மற்றும் குடும்பச் செலவுகள் ஓடிக்கொண்டிருக்கும்போது விரைவாக வேலை வேண்டும் என்ற பதட்டம் இருக்கும். இதைச் சாதகமாக்கி மோசடிக் கும்பல்கள் தினமும் 'Open to Work' மற்றும் வேலைத் தள சுயவிவரங்களைக் கண்காணித்து, சென்னை OMR, கோவை டைடல் பார்க், பெங்களூரு அல்லது துபாய் HR என நடித்து சில மணி நேரங்களிலேயே தொடர்பு கொள்கின்றன.\n\n"
                    "உங்கள் உண்மையான பதவியைக் குறிப்பிட்டு, பெரிய நிறுவன லோகோவுடன் நேர்காணல் PDF அனுப்பி, 5 நிமிட 'HR அழைப்பு' பேசிய பிறகே பணம் கேட்பதால் பலரும் நம்பி ஏமாந்துவிடுகிறார்கள்."
                ),
            },
            {
                "h_en": "Five job scams hitting Tamil Nadu job seekers right now",
                "h_ta": "தமிழ்நாட்டில் இப்போது அதிகம் நடக்கும் 5 வேலை மோசடிகள்",
                "p_en": (
                    "1. 'Refundable' Registration / Interview Gate Pass (₹1,500–₹6,500): Sent via personal UPI/GPay with a promise that it will be refunded in your first salary. No real employer or genuine staffing agency charges candidates an entry or gate-pass fee.\n"
                    "2. Paid ATS Resume Rewrite Trap (₹999–₹2,999): A caller claims your profile was 'shortlisted for an MNC' but failed their automated ATS score — and sends a payment link to an 'approved resume vendor' that belongs to the same scammer.\n"
                    "3. 'Backdoor / Direct Joining' IT Offers (₹25,000–₹1,50,000): Fraudsters promise bypass joining at major IT services firms or banks. Even fake 'offer letters' fail real BGV and leave candidates losing life savings.\n"
                    "4. Laptop Courier / Security Deposit Scam: A fake Gmail/Yahoo recruiter sends an offer letter and asks for ₹4,999–₹12,000 towards 'refundable laptop shipping insurance' or 'BGV verification'.\n"
                    "5. Telegram Prepaid Task & Fake Overseas Visa Agents: Part-time review tasks that pay ₹200 twice to build trust before trapping you in ₹50,000 'merchant tasks', or unregistered Gulf/Singapore agents asking for cash and original passports."
                ),
                "p_ta": (
                    "1. 'திரும்பக் கிடைக்கும்' பதிவு / நேர்காணல் பாஸ் கட்டணம் (₹1,500–₹6,500): முதல் சம்பளத்தில் திரும்பி வரும் என UPI-இல் கேட்பார்கள். உண்மையான எந்த நிறுவனமும் நேர்காணலுக்குப் பணம் கேட்பதில்லை.\n"
                    "2. ₹999–₹2,999 ATS ரெஸ்யூம் கட்டணப் பொறி: 'உங்கள் சுயவிவரம் தேர்வு ஆனது, ஆனால் ATS மதிப்பெண் குறைவு — எங்கள் கூட்டாளி தளத்தில் ₹999 கட்டி ரெஸ்யூம் மாற்றுங்கள்' என ஏமாற்றுவார்கள்.\n"
                    "3. 'பின்வாசல் / நேரடி சேர்வு' IT வேலை (₹25,000–₹1,50,000): பெரிய IT நிறுவனங்களில் நேர்காணலின்றி வேலை எனப் பணம் வாங்கி போலி ஆஃபர் கொடுப்பார்கள்; BGV-இல் சிக்கி பணமும் வாழ்க்கையும் பாதிக்கும்.\n"
                    "4. லேப்டாப் கூரியர் / BGV டெபாசிட்: Gmail/Yahoo முகவரியில் போலி ஆஃபர் அனுப்பி ₹4,999–₹12,000 லேப்டாப் டெபாசிட் அல்லது வெரிபிகேஷன் கட்டணம் கேட்பது.\n"
                    "5. Telegram டாஸ்க் & போலி வெளிநாட்டு வேலை முகவர்கள்: முதலில் ₹200 கொடுத்து நம்ப வைத்து ₹50,000 முதலீடு கேட்பது, அல்லது eMigrate பதிவின்றி வளைகுடா வேலைக்குப் பணம்/பாஸ்போர்ட் கேட்பது."
                ),
            },
            {
                "h_en": "Three-minute verification routine & emergency 1930 reporting",
                "h_ta": "3 நிமிட சரிபார்ப்பு முறை & அவசர 1930 புகார் வழிமுறை",
                "p_en": (
                    "Before replying to any unsolicited offer, run three quick checks: (1) inspect the sender's exact email domain (never trust `hr.company-careers@gmail.com` or look-alike `.in`/`.org` domains), (2) paste the text or link into our free private Fake Job / HR Check tool, and (3) open the employer's official website independently in a new tab to verify the requisition ID.\n\n"
                    "Never share Aadhaar PDFs, PAN images, bank OTPs, or UPI PINs over WhatsApp to 'lock an interview slot'. If you or a family member already sent money to a scammer, act within the golden hour: dial India's free 1930 national cybercrime helpline and log your UPI UTR number at cybercrime.gov.in immediately so the bank can place a lien on the fraud account."
                ),
                "p_ta": (
                    "திடீரென வரும் எந்த வேலை செய்திக்கும் பதிலளிக்கும் முன் 3 நிமிடம் சரிபாருங்கள்: (1) அனுப்புநரின் மின்னஞ்சல் டொமைனைப் பாருங்கள் (Gmail/Yahoo அல்லது போலியான டொமைன்களை நம்ப வேண்டாம்), (2) செய்தியை எங்கள் இலவச 'போலி வேலை / HR சோதனை' கருவியில் ஒட்டிப் பாருங்கள், (3) நிறுவனத்தின் அதிகாரப்பூர்வ இணையதளத்தில் அந்த வேலை உள்ளதா எனத் தனியாகச் சரிபாருங்கள்.\n\n"
                    "நேர்காணல் ஸ்லாட் உறுதி செய்ய என ஆதார், PAN, வங்கி OTP அல்லது UPI PIN-ஐ ஒருபோதும் பகிர வேண்டாம். ஏற்கனவே பணம் இழந்திருந்தால் தாமதிக்காமல் 1930 சைபர் கிரைம் எண்ணிற்கு அழைத்து cybercrime.gov.in-இல் UPI UTR எண்ணுடன் புகார் அளித்தால் மோசடிக் கணக்கை முடக்க வாய்ப்பு அதிகம்."
                ),
            },
        ),
    },
    {
        "slug": "first-week-and-family-talk",
        "lastmod": "2026-12-31",
        "title_en": "First 7 days after losing a job: family talk, EMIs & routine",
        "title_ta": "வேலை போன முதல் 7 நாட்கள்: குடும்பப் பேச்சு, EMI & தினசரி வழக்கம்",
        "desc_en": "A practical Tamil Nadu 7-day plan after a layoff — how to tell family calmly, protect EMIs & health cover, avoid course traps & structure your search.",
        "desc_ta": "வேலை போன முதல் 7 நாட்களுக்கான தமிழ்நாடு வழிகாட்டி — குடும்பத்திடம் அமைதியாகச் சொல்வது, EMI & மருத்துவக் காப்பீடு பாதுகாப்பு மற்றும் தினசரி வேலைத் தேடல் திட்டம்.",
        "faqs_en": (
            (
                "Should I take a personal loan or pay ₹50,000 for a 'job guarantee' bootcamp right after a layoff?",
                "No. Taking new debt or paying ₹30,000–₹1,00,000 for unverified '100% placement' courses drains your cash cushion when you need it most. Use free official documentation, portfolio projects, and low-cost verified upskilling instead.",
            ),
            (
                "Should I tell my bank immediately if I might struggle with an EMI later?",
                "First calculate exactly how many months your savings plus final settlement cover. If your cash cushion is under 3 months, speak early with your bank branch about temporary restructuring or tenure extension rather than silently missing EMIs and damaging your CIBIL score.",
            ),
        ),
        "faqs_ta": (
            (
                "வேலை போன உடனே ₹50,000 கட்டி 'வேலை உத்தரவாத' கோர்ஸில் சேரலாமா?",
                "வேண்டாம். கையில் உள்ள சேமிப்பைக் காலி செய்து ₹30,000–₹1,00,000 '100% வேலை உத்தரவாத' கோர்ஸ்களில் சேருவது ஆபத்தானது. இலவச ஆன்லைன் பயிற்சிகள், நேரடி புராஜெக்ட்கள் மற்றும் குறைந்த செலவு சான்றிதழ்களே போதுமானவை.",
            ),
            (
                "EMI கட்டச் சிரமம் இருந்தால் வங்கியிடம் முன்கூட்டியே பேச வேண்டுமா?",
                "முதலில் உங்கள் சேமிப்பு + செட்டில்மென்ட் எத்தனை மாதம் தாங்கும் எனக் கணக்கிடுங்கள். 3 மாதத்திற்குள் தான் கையிருப்பு இருந்தால், EMI தவறி CIBIL மதிப்பெண் கெடுவதற்கு முன்பே வங்கி கிளையில் கால நீட்டிப்பு (Tenure Extension) குறித்துப் பேசுங்கள்.",
            ),
        ),
        "sections": (
            {
                "h_en": "A layoff is a business restructuring — not personal failure",
                "h_ta": "பணிநீக்கம் என்பது நிறுவன முடிவு — உங்கள் தோல்வி அல்ல",
                "p_en": (
                    "The hardest part of Day 1 after a layoff in Tamil Nadu is often not HR — it is walking into the living room and telling parents or a spouse. Many elders grew up in an era of government jobs or lifelong factory roles and assume losing a job means you made a serious mistake.\n\n"
                    "Keep the conversation calm, factual, and reassuring: 'Our company shut down or shrank the project team to reduce costs. Many experienced colleagues across Chennai and Bengaluru were affected in the same wave. My relieving documents are completely clean, my final settlement is coming, and here is our 3-month plan.' Sharing facts calmly removes panic and stops well-meaning relatives from turning rumour into pressure."
                ),
                "p_ta": (
                    "தமிழ்நாட்டில் வேலை போன முதல் நாளில் HR அழைப்பை விட, வீட்டில் பெற்றோரிடமும் வாழ்க்கைத் துணையிடமும் சொல்வதே பலருக்கும் பெரிய சுமையாக இருக்கும். முந்தைய தலைமுறையினர் நிரந்தர வேலைகளை மட்டுமே பார்த்திருப்பதால், பணிநீக்கம் என்றால் ஏதோ தவறு நடந்துவிட்டதோ எனக் கவலைப்படலாம்.\n\n"
                    "பதட்டமின்றி தெளிவாகச் சொல்லுங்கள்: 'செலவைக் குறைக்க நிறுவனம் எங்கள் புராஜெக்ட் குழுவைக் குறைத்தது; சென்னை, பெங்களூரு முழுவதும் பல அனுபவமுள்ள ஊழியர்கள் பாதிக்கப்பட்டுள்ளனர். என் ஆவணங்கள் அனைத்தும் சுத்தமாக உள்ளன, செட்டில்மென்ட் பணம் வரும், அடுத்த 3 மாதத் திட்டம் இதுதான்.' உண்மையை அமைதியாகப் பகிர்வது வீட்டு மன அழுத்தத்தைப் பாதியாகக் குறைக்கும்."
                ),
            },
            {
                "h_en": "Day 2–3: Build a clear cash map & protect EMIs and health cover",
                "h_ta": "நாள் 2–3: பணக் கணக்கு, EMI & மருத்துவக் காப்பீடு பாதுகாப்பு",
                "p_en": (
                    "Hiding a layoff while pretending to leave for office every morning drains both mental health and bank balance. Sit down on Day 2 with one trusted family member and write down three exact numbers: (1) liquid cash in bank + expected final settlement (never count locked PF unless it is a true emergency), (2) non-negotiable monthly costs (rent, EMI, groceries, school fees, parents' medicines), and (3) discretionary expenses you can pause immediately (dining out, OTT subscriptions, non-urgent EMIs/gadgets).\n\n"
                    "Use our free Settlement & Savings Calculator's expense slider to see how trimming 15%–25% of discretionary spending buys an extra 1 to 2 months of breathing room. Equally important: check that your family has active health insurance outside your ex-employer's policy, and stay strictly away from ₹30,000–₹1,00,000 '100% job guarantee' bootcamps marketed aggressively to anxious job seekers."
                ),
                "p_ta": (
                    "வேலை போனதை மறைத்துக்கொண்டு தினமும் அலுவலகம் போவது போல் நடிப்பது மன உளைச்சலையும் பண இழப்பையும் மட்டுமே கூட்டும். 2-வது நாளில் நம்பிக்கையான ஒரு குடும்ப உறுப்பினருடன் அமர்ந்து 3 எண்களை எழுதுங்கள்: (1) கையில் உள்ள வங்கி சேமிப்பு + வரவுள்ள செட்டில்மென்ட் தொகை, (2) அவசிய மாதாந்திரச் செலவுகள் (வாடகை, EMI, மளிகை, பள்ளி கட்டணம், மருந்துகள்), (3) உடனே நிறுத்தக்கூடிய தேவையற்ற செலவுகள்.\n\n"
                    "எங்கள் இலவச செட்டில்மென்ட் & சேமிப்புக் கணக்கீட்டுக் கருவியில் செலவை 15%–25% குறைத்தால் எத்தனை கூடுதல் மாதங்கள் தாங்கும் எனப் பாருங்கள். குடும்ப மருத்துவக் காப்பீடு தொடர்வதை உறுதி செய்துவிட்டு, பதட்டத்தில் ₹30,000–₹1,00,000 '100% வேலை உத்தரவாத கோர்ஸ்' விளம்பரங்களை அறவே தவிருங்கள்."
                ),
            },
            {
                "h_en": "Day 4–7: A sustainable 4-hour daily comeback routine",
                "h_ta": "நாள் 4–7: சோர்வடையாமல் தொடரும் 4 மணி நேர தினசரி வேலைத் தேடல்",
                "p_en": (
                    "Scrolling job portals until 1 AM and clicking 'Easy Apply' on 150 mismatched postings leads straight to burnout and zero callbacks. Replace panic scrolling with a disciplined 4-hour daily block:\n"
                    "• Hour 1–2 (Targeted Applications): Apply to 5–8 high-fit roles directly on official company career pages, tailoring your 1-page resume headline and top 5 skills to each job description.\n"
                    "• Hour 3 (Warm Referrals): Message 3 former colleagues, college seniors, or peers politely on LinkedIn/WhatsApp with your clear immediate-joiner summary and public வேலைPechu job request link.\n"
                    "• Hour 4 (Hands-on Prep): Practice real interview questions, build one small verifiable sample/case study, or close one concrete skill gap employers keep asking for.\n\n"
                    "Protect your sleep, take an evening walk, and remind yourself that landing the right role in India typically takes 6 to 12 weeks — steady weekly action beats panicked overnight bursts."
                ),
                "p_ta": (
                    "நள்ளிரவு 1 மணி வரை போனில் 150 பொருத்தமில்லாத வேலைகளுக்கு 'Easy Apply' அழுத்துவது சோர்வை மட்டுமே தரும். அதற்குப் பதிலாக தினமும் ஒழுங்கான 4 மணி நேரத் திட்டத்தைப் பின்பற்றுங்கள்:\n"
                    "• முதல் 2 மணி நேரம்: பொருத்தமான 5–8 வேலைகளுக்கு மட்டும் நிறுவனங்களின் அதிகாரப்பூர்வ இணையதளத்தில் உங்கள் 1 பக்க ரெஸ்யூமைச் சரிசெய்து விண்ணப்பியுங்கள்.\n"
                    "• 3-வது மணி நேரம்: பழைய சக ஊழியர்கள், கல்லூரி நண்பர்கள் 3 பேரிடம் அமைதியாகப் பேசி பரிந்துரை (Referral) கேளுங்கள்; உங்கள் வேலைPechu பதிவைப் பகிரலாம்.\n"
                    "• 4-வது மணி நேரம்: நேர்காணல் கேள்விகள் பயிற்சி அல்லது நிறுவனங்கள் அதிகம் கேட்கும் ஒரு நடைமுறைத் திறனை மேம்படுத்துங்கள்.\n\n"
                    "நல்ல தூக்கத்தையும் மாலை நடைப்பயிற்சியையும் கைவிடாதீர்கள்; சரியான வேலை கிடைக்க சராசரியாக 6 முதல் 12 வாரங்கள் ஆகலாம் — அமைதியான தொடர் முயற்சியே வெற்றி தரும்."
                ),
            },
        ),
    },
    {
        "slug": "where-tn-is-hiring",
        "lastmod": "2026-12-31",
        "title_en": "Where Tamil Nadu is hiring (GCCs, electronics & career shifts)",
        "title_ta": "தமிழ்நாட்டில் எங்கு வேலை வாய்ப்பு வளர்கிறது (GCC & உற்பத்தி)",
        "desc_en": "Where active hiring is growing across Chennai GCCs, Coimbatore SaaS/engineering, Hosur EV & Sriperumbudur electronics — plus practical role pivots.",
        "desc_ta": "சென்னை GCC, கோவை மென்பொருள்/பொறியியல், ஓசூர் EV & ஸ்ரீபெரும்புதூர் எலக்ட்ரானிக்ஸ் ஆலைகளில் வளரும் வேலை வாய்ப்புகள் & துறை மாற்ற வழிகாட்டி.",
        "faqs_en": (
            (
                "Which Tamil Nadu cities are hiring IT and engineering staff outside Chennai OMR?",
                "Coimbatore (TIDEL Park, Saravanampatti, Peelamedu) leads tier-2 IT, SaaS, and engineering GCC hiring, while Hosur (Krishnagiri) and Sriperumbudur/Oragadam (Kancheepuram) drive EV, auto, and electronics manufacturing roles, alongside growing hubs in Madurai and Trichy.",
            ),
            (
                "Can manual QA testers or L1 support engineers switch into growing roles without a costly degree?",
                "Yes. Hands-on API testing (Postman/Playwright), SQL/cloud ops, SaaS customer onboarding, and business operations roles actively hire former manual QA and support staff who demonstrate practical portfolio skills.",
            ),
        ),
        "faqs_ta": (
            (
                "சென்னை OMR தவிர தமிழ்நாட்டின் எந்த நகரங்களில் IT மற்றும் பொறியியல் ஆளெடுப்பு அதிகம்?",
                "கோவை (டைடல் பார்க், சரவணம்பட்டி, பீளமேடு) இரண்டாம் நிலை IT/SaaS மற்றும் பொறியியல் மையமாக வளர்கிறது; ஓசூர் மற்றும் ஸ்ரீபெரும்புதூர்/ஒரகடம் EV மற்றும் எலக்ட்ரானிக்ஸ் உற்பத்தியில் முன்னணியில் உள்ளன; மதுரை, திருச்சியிலும் IT பூங்காக்கள் விரிவடைகின்றன.",
            ),
            (
                "Manual QA அல்லது L1 சப்போர்ட் ஊழியர்கள் அதிக செலவின்றி வளரும் பணிகளுக்கு மாற முடியுமா?",
                "முடியும். API/Playwright ஆட்டோமேஷன் சோதனை, SQL/கிளவுட் செயல்பாடு, SaaS வாடிக்கையாளர் ஆதரவு (Onboarding) மற்றும் வணிக செயல்பாட்டுப் பணிகளில் நேரடி திறன் காட்டுபவர்களுக்கு நல்ல வாய்ப்புகள் உள்ளன.",
            ),
        ),
        "sections": (
            {
                "h_en": "Two different hiring realities inside Tamil Nadu",
                "h_ta": "தமிழ்நாட்டின் வேலைச் சந்தையில் இருவேறு போக்குகள்",
                "p_en": (
                    "Headlines about IT bench tightening and AI automation can make it feel like nobody is hiring — yet Tamil Nadu's actual job market is split into two distinct tracks. Routine voice BPO, repetitive L1 ticket monitoring, basic manual testing, and non-hands-on middle coordination are shrinking because automation and global client margin pressure directly hit those roles.\n\n"
                    "At the same time, four concrete engines inside Tamil Nadu continue hiring steadily: (1) Global Capability Centres (GCCs) in Chennai across banking, insurance, healthcare, and automotive software (Taramani, Guindy, Perungudi, DLF Porur, OMR), (2) Coimbatore's engineering R&D, SaaS, and precision-manufacturing ecosystem (Saravanampatti, Peelamedu, Kurichi), (3) India's leading electronics & EV assembly corridors in Sriperumbudur, Oragadam, and Hosur SIPCOT, and (4) healthcare, pharma, logistics, and renewable-energy hubs across Madurai, Trichy, Salem, and Thoothukudi."
                ),
                "p_ta": (
                    "IT பெஞ்ச் அழுத்தம் மற்றும் AI ஆட்டோமேஷன் செய்திகளைப் பார்க்கும்போது எங்குமே வேலை இல்லையோ என்ற அச்சம் வரலாம் — ஆனால் தமிழ்நாட்டின் வேலைச் சந்தையில் இருவேறு போக்குகள் உள்ளன. வழக்கமான குரல் BPO, எளிய L1 சப்போர்ட், மேனுவல் டெஸ்டிங் மற்றும் நேரடி திறன் இல்லாத நடுத்தர ஒருங்கிணைப்புப் பணிகள் சுருங்கி வருகின்றன.\n\n"
                    "அதேசமயம் தமிழ்நாட்டில் நான்கு வலுவான துறைகளில் ஆளெடுப்பு தொடர்ந்து நடக்கிறது: (1) சென்னை வங்கி, காப்பீடு, ஆட்டோமொபைல் & மருத்துவ பன்னாட்டு மையங்கள் (GCC — தரமணி, கிண்டி, பெருங்குடி, போரூர், OMR), (2) கோவை SaaS, பொறியியல் R&D மற்றும் துல்லிய உற்பத்தி (சரவணம்பட்டி, பீளமேடு), (3) ஸ்ரீபெரும்புதூர், ஒரகடம், ஓசூர் SIPCOT எலக்ட்ரானிக்ஸ் & EV ஆலைகள், (4) மதுரை, திருச்சி, சேலம், தூத்துக்குடி மருத்துவமனை, லாஜிஸ்டிக்ஸ் மற்றும் எரிசக்தி மையங்கள்."
                ),
            },
            {
                "h_en": "Practical low-cost role pivots that employers recognise",
                "h_ta": "பெரிய செலவின்றி மாறக்கூடிய நடைமுறைப் பணி மாற்றங்கள்",
                "p_en": (
                    "Instead of abandoning your entire past experience to start from scratch, pivot one step sideways where your existing domain knowledge still counts:\n"
                    "• Voice BPO / Customer Support → Banking/insurance back-office operations, KYC/compliance verification, SaaS customer onboarding, or hospital front-office & billing administration.\n"
                    "• Manual QA / L1 IT Support → API testing (Postman), UI test automation (Playwright/Selenium), SQL/production application support, or cloud monitoring & IAM operations.\n"
                    "• Mechanical / EEE / ECE / Diploma Graduates → SMT/PCB electronics quality testing, EV battery/harness quality, PLC automation maintenance, and industrial EHS/safety roles in Hosur, Sriperumbudur, Oragadam, and Coimbatore.\n"
                    "• Retail / Field Sales → B2B inside sales, SaaS SDR/account management, logistics coordination, or GST/Tally commercial billing across district trading hubs."
                ),
                "p_ta": (
                    "உங்கள் பழைய அனுபவத்தை முழுமையாகக் கைவிட்டு பூஜ்ஜியத்தில் தொடங்காமல், உங்கள் அனுபவம் பயன்படும் அருகிலுள்ள வளரும் பணிக்கு மாறுங்கள்:\n"
                    "• குரல் BPO / சப்போர்ட் → வங்கி/காப்பீடு Back-office, KYC சரிபார்ப்பு, SaaS வாடிக்கையாளர் சேவை, மருத்துவமனை பில்லிங் & நிர்வாகம்.\n"
                    "• Manual QA / L1 IT → API சோதனை (Postman), ஆட்டோமேஷன் டெஸ்டிங் (Playwright/Selenium), SQL/மென்பொருள் ஆதரவு, கிளவுட் செயல்பாடு.\n"
                    "• மெக்கானிக்கல் / EEE / ECE / டிப்ளமோ → PCB எலக்ட்ரானிக்ஸ் தரம் சோதனை, EV உற்பத்தித் தரம், PLC பராமரிப்பு மற்றும் தொழிற்சாலை பாதுகாப்பு (EHS) பணிகள் (ஓசூர், ஸ்ரீபெரும்புதூர், ஒரகடம், கோவை).\n"
                    "• விற்பனை / சேல்ஸ் → B2B இன்சைட் சேல்ஸ், லாஜிஸ்டிக்ஸ் ஒருங்கிணைப்பு, Tally/GST வணிகக் கணக்குப் பணிகள்."
                ),
            },
            {
                "h_en": "How to stand out as an immediate joiner in Tamil Nadu",
                "h_ta": "உடனே சேரத் தயார் (Immediate Joiner) என்பதைச் சாதகமாக்குவது எப்படி",
                "p_en": (
                    "Many Indian IT services firms lock candidates into 90-day notice periods. Being laid off or already serving your last 15 days gives you one genuine hiring edge: GCCs, startups, and manufacturing plants with urgent backfill needs actively prioritise immediate joiners.\n\n"
                    "Use that advantage clearly: mention 'Immediate Joiner' in your resume headline, post a specific public request on வேலைPechu naming your district, exact work corridor (for example, Guindy / Peelamedu / Hosur SIPCOT), and 3 Day-1 skills, and verify every company directly on our district guides and official Tamil Nadu government private job portals (tnprivatejobs.tn.gov.in and ncs.gov.in)."
                ),
                "p_ta": (
                    "பல பெரிய நிறுவனங்களில் 90 நாள் நோட்டீஸ் காலம் இருப்பதால், உடனே சேரத் தயாராக இருக்கும் ஊழியர்களுக்கு GCC, ஸ்டார்ட்அப் மற்றும் உற்பத்தி ஆலைகளில் முன்னுரிமை கிடைக்கிறது.\n\n"
                    "இந்த வாய்ப்பைத் தெளிவாகப் பயன்படுத்துங்கள்: உங்கள் ரெஸ்யூம் தலைப்பில் 'Immediate Joiner' எனக் குறிப்பிடுங்கள்; வேலைPechu-இல் உங்கள் மாவட்டம், தொழில் பகுதி (எ.கா. கிண்டி / பீளமேடு / ஓசூர் SIPCOT) மற்றும் முதல் நாளே செய்யக்கூடிய 3 திறன்களைத் தெளிவாகப் பதிவிடுங்கள்; அதிகாரப்பூர்வ TN தனியார் வேலைவாய்ப்பு தளங்களையும் (tnprivatejobs.tn.gov.in, ncs.gov.in) தொடர்ந்து சரிபாருங்கள்."
                ),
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
