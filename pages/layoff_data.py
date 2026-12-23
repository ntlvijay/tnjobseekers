"""Bilingual (English + Tamil) layoff hub content, HR decoder, scripts, and guides.

General information and checklists only — not legal, tax, or HR advice.
"""

LAYOFF_LASTMOD = "2026-12-23"

CHECKLIST_PHASES = (
    {
        "id": "phase-48h",
        "step": "01",
        "title_en": "First 48 hours (before laptop access ends)",
        "title_ta": "முதல் 48 மணி நேரம் (லேப்டாப் அணுகல் முடியும் முன்)",
        "items": (
            {
                "id": "c-pause",
                "en": "Do not sign a voluntary resignation or full waiver on the spot — politely ask for 48 hours to review.",
                "ta": "அவசரப்பட்டு தானாக ராஜினாமா (Voluntary resignation) அல்லது ஒப்பந்தத்தில் கையெழுத்திட வேண்டாம் — படிக்க 48 மணி நேரம் கேளுங்கள்.",
            },
            {
                "id": "c-docs",
                "en": "Save personal copies of last 12–24 payslips, Form 16, offer/appraisal letters, and performance praise emails (never company client data).",
                "ta": "கடந்த 12–24 மாத சம்பள சீட்டு, Form 16, ஆஃபர்/மதிப்பீட்டுக் கடிதங்கள் மற்றும் பாராட்டு மின்னஞ்சல்களைத் தனிப்பட்ட மின்னஞ்சலில் சேமிக்கவும் (நிறுவன வாடிக்கையாளர் தரவு வேண்டாம்).",
            },
            {
                "id": "c-reason",
                "en": "Request the separation reason (restructuring/redundancy vs performance) and exact last working day in writing.",
                "ta": "பணிநீக்கக் காரணம் (மறுசீரமைப்பு / பணி குறைப்பு) மற்றும் கடைசி வேலை நாளை எழுத்துப்பூர்வமாகக் கேளுங்கள்.",
            },
        ),
    },
    {
        "id": "phase-money",
        "step": "02",
        "title_en": "Money, F&F settlement & insurance",
        "title_ta": "பணம், இறுதிக் கணக்கு (F&F) & மருத்துவக் காப்பீடு",
        "items": (
            {
                "id": "c-fnf",
                "en": "Ask for an itemized F&F sheet: earned wages, notice pay in lieu, leave encashment, bonus/variable terms, and gratuity (if eligible).",
                "ta": "விரிவான F&F கணக்கு கேளுங்கள்: மீதி சம்பளம், நோட்டீஸ் தொகை, விடுப்புப் பணம், போனஸ் விதி, மற்றும் கிராஜுவிட்டி (தகுதி இருந்தால்).",
            },
            {
                "id": "c-insurance",
                "en": "Check when corporate health insurance ends and request retail portability before your last working day.",
                "ta": "நிறுவன மருத்துவக் காப்பீடு முடியும் தேதியைச் சரிபார்த்து, கடைசி வேலை நாளுக்கு முன் தனிப்பட்ட காப்பீடாக மாற்ற (Portability) கேளுங்கள்.",
            },
            {
                "id": "c-epf",
                "en": "Verify your UAN, Aadhaar/PAN KYC on the EPFO portal so your employer updates Date of Exit cleanly.",
                "ta": "EPFO தளத்தில் உங்கள் UAN, ஆதார்/PAN விவரம் சரியாக உள்ளதா எனச் சரிபார்க்கவும் — Date of Exit தாமதமின்றி பதிய உதவும்.",
            },
        ),
    },
    {
        "id": "phase-papers",
        "step": "03",
        "title_en": "Exit letters & timelines",
        "title_ta": "விடுவிப்பு ஆவணங்கள் & காலக்கெடு",
        "items": (
            {
                "id": "c-letters",
                "en": "Collect Relieving Letter, Experience Certificate, No-Dues receipt, and final payslip — verify neutral wording.",
                "ta": "Relieving Letter, Experience Certificate, No-Dues ரசீது மற்றும் இறுதி சம்பள சீட்டைப் பெறுங்கள் — நடுநிலையான வாசகம் உள்ளதா எனப் பார்க்கவும்.",
            },
            {
                "id": "c-timeline",
                "en": "Track statutory timelines (final wages within 2 working days under Code on Wages; gratuity within 30 days) and keep all HR emails.",
                "ta": "சட்ட காலக்கெடுவைக் கவனிக்கவும் (ஊதியச் சட்டப்படி இறுதி ஊதியம் 2 வேலை நாட்கள்; கிராஜுவிட்டி 30 நாட்கள்) — அனைத்து HR மின்னஞ்சல்களையும் சேமிக்கவும்.",
            },
        ),
    },
    {
        "id": "phase-next",
        "step": "04",
        "title_en": "Stay scam-safe & restart cleanly",
        "title_ta": "மோசடி தவிர்த்து புதிய தேடலைத் தொடங்குங்கள்",
        "items": (
            {
                "id": "c-scam",
                "en": "Never pay for 'immediate joining', 'backdoor entry', 'ATS resume guarantee', or WhatsApp interview passes.",
                "ta": "'உடனடி சேர்வு', 'பின்வாசல் வேலை', 'ATS ரெஸ்யூம் உத்தரவாதம்', அல்லது WhatsApp நேர்காணல் பாஸுக்கு ஒருபோதும் பணம் கொடுக்க வேண்டாம்.",
            },
            {
                "id": "c-post",
                "en": "Post a clean Immediate Joiner request on வேலைPechu (district + core skill, no phone/Aadhaar) and share your link in alumni groups.",
                "ta": "வேலைPechu-இல் 'உடனடி சேர்வு' எனப் பதிவிட்டு (மாவட்டம் + திறன் மட்டும்; எண்/ஆதார் வேண்டாம்) உங்கள் இணைப்பை பழைய மாணவர் குழுக்களில் பகிருங்கள்.",
            },
        ),
    },
)


HR_DECODER_ITEMS = (
    {
        "id": "voluntary-resignation",
        "tag": "meeting",
        "tag_en": "HR meeting",
        "tag_ta": "HR சந்திப்பு",
        "phrase_en": "“Resign voluntarily so it looks clean on your record.”",
        "phrase_ta": "“நீங்களே ராஜினாமா செய்தால் உங்கள் ரெக்கார்டு சுத்தமாக இருக்கும்.”",
        "meaning_en": "The company wants to avoid recording a retrenchment/termination and reduce statutory severance obligations.",
        "meaning_ta": "பணிநீக்கம் எனப் பதிவு செய்வதையும், சட்டப்பூர்வ இழப்பீடு கொடுப்பதையும் தவிர்க்க நிறுவனம் முயல்கிறது.",
        "trap_en": "If you send a plain voluntary resignation without a written severance agreement, you may lose notice pay or retrenchment leverage.",
        "trap_ta": "எழுத்துப்பூர்வ இழப்பீட்டு ஒப்பந்தம் இன்றி நீங்களே ராஜினாமா செய்தால் நோட்டீஸ் பணம் அல்லது இழப்பீட்டு உரிமையை இழக்க நேரிடும்.",
        "ask_en": "Ask for 48 hours and request the separation terms (notice pay, severance, neutral relieving letter) in writing before deciding.",
        "ask_ta": "48 மணி நேரம் அவகாசம் கேட்டு, நோட்டீஸ் தொகை, இழப்பீடு மற்றும் நடுநிலையான Relieving Letter விவரங்களை எழுத்துப்பூர்வமாகக் கேளுங்கள்.",
    },
    {
        "id": "short-pip",
        "tag": "pip",
        "tag_en": "PIP",
        "tag_ta": "PIP எச்சரிக்கை",
        "phrase_en": "“We are putting you on a 14-day Performance Improvement Plan (PIP).”",
        "phrase_ta": "“உங்களை 14 நாள் செயல்திறன் மேம்பாட்டுத் திட்டத்தில் (PIP) சேர்க்கிறோம்.”",
        "meaning_en": "Very short PIPs (10–21 days) with vague goals are often used as a paper trail before a quiet layoff.",
        "meaning_ta": "தெளிவற்ற இலக்குகளுடன் 10–21 நாள் குறுகிய PIP என்பது பல நேரங்களில் அமைதியான பணிநீக்கத்திற்கான முன்னேற்பாடு.",
        "trap_en": "Signing vague targets or failing to document past good appraisals leaves you with no record if HR later claims poor performance.",
        "trap_ta": "தெளிவற்ற இலக்குகளில் கையெழுத்திடுவதும், முந்தைய நல்ல மதிப்பீடுகளைச் சேமிக்காததும் பின்னர் உங்கள் தரப்பைப் பலவீனமாக்கும்.",
        "ask_en": "Reply calmly by email asking for measurable, realistic targets, weekly check-ins, and start updating your job search immediately.",
        "ask_ta": "அளவிடக்கூடிய தெளிவான இலக்குகள் மற்றும் வாராந்திர மதிப்பாய்வு கேட்டு மின்னஞ்சல் அனுப்புங்கள்; அதே சமயம் உடனடியாகப் புதிய வேலை தேடத் தொடங்குங்கள்.",
    },
    {
        "id": "role-redundancy",
        "tag": "meeting",
        "tag_en": "HR meeting",
        "tag_ta": "HR சந்திப்பு",
        "phrase_en": "“Your role has been impacted due to restructuring / AI automation.”",
        "phrase_ta": "“மறுசீரமைப்பு / AI ஆட்டோமேஷன் காரணமாக உங்கள் பதவி நீக்கப்படுகிறது.”",
        "meaning_en": "This is a business-driven layoff (retrenchment), NOT disciplinary misconduct.",
        "meaning_ta": "இது நிறுவனத்தின் வணிக முடிவால் ஏற்பட்ட பணிநீக்கம்; உங்கள் ஒழுக்கக் குறைவால் அல்ல.",
        "trap_en": "Accepting verbal promises about bonus, notice pay, or outplacement without an itemized email.",
        "trap_ta": "நோட்டீஸ் பணம், போனஸ் அல்லது இழப்பீடு பற்றி வாய்மொழி வாக்குறுதியை மட்டும் நம்பி ஒப்புக்கொள்வது.",
        "ask_en": "Ask for the restructuring letter, confirm notice pay in lieu, and clarify whether relieving documents state neutral separation.",
        "ask_ta": "மறுசீரமைப்புக் கடிதம், நோட்டீஸ் தொகை மற்றும் நடுநிலையான Relieving Letter விவரங்களை மின்னஞ்சலில் உறுதிப்படுத்துங்கள்.",
    },
    {
        "id": "mutual-separation",
        "tag": "exit",
        "tag_en": "Exit papers",
        "tag_ta": "வெளியேற்ற ஆவணம்",
        "phrase_en": "“Sign this Mutual Separation & Full Release agreement today.”",
        "phrase_ta": "“இந்த பரஸ்பர பிரிவு ஒப்பந்தத்தில் இன்றே கையெழுத்திடுங்கள்.”",
        "meaning_en": "You agree to exit in exchange for a stated package, and waive future legal claims against the employer.",
        "meaning_ta": "குறிப்பிட்ட தொகையைப் பெற்றுக்கொண்டு பிரிந்து, எதிர்காலத்தில் சட்டப்பூர்வ கோரிக்கை வைக்க மாட்டேன் என ஒப்புக்கொள்ளும் ஆவணம்.",
        "trap_en": "Signing before verifying exact rupee numbers (notice pay, leave encashment, gratuity, payout date) locks you in.",
        "trap_ta": "சரியான தொகை (நோட்டீஸ், விடுப்பு, கிராஜுவிட்டி) மற்றும் பணம் வரும் தேதியைச் சரிபார்க்காமல் கையெழுத்திட்டால் மாற்ற முடியாது.",
        "ask_en": "Verify every line item and payout date in the document; if the amount is large or disputed, have a labour advocate review it first.",
        "ask_ta": "ஒவ்வொரு தொகையும் பணம் வரும் தேதியும் தெளிவாக உள்ளதா எனச் சரிபார்க்கவும்; பெரிய தொகை அல்லது முரண்பாடு இருந்தால் வழக்கறிஞரிடம் காட்டிப் பின் கையெழுத்திடவும்.",
    },
    {
        "id": "garden-leave",
        "tag": "exit",
        "tag_en": "Exit papers",
        "tag_ta": "வெளியேற்ற ஆவணம்",
        "phrase_en": "“You are on Garden Leave for the next 30–60 days.”",
        "phrase_ta": "“அடுத்த 30–60 நாட்களுக்கு நீங்கள் Garden Leave-இல் இருப்பீர்கள்.”",
        "meaning_en": "You stay on payroll and draw salary during notice, with system access revoked and no daily work assigned.",
        "meaning_ta": "அலுவலக கணினி அணுகல் நிறுத்தப்படும்; ஆனால் நோட்டீஸ் காலம் வரை சம்பளமும் பணியில் உள்ள நிலையும் தொடரும்.",
        "trap_en": "Joining a new employer *during* garden leave creates overlapping PF/UAN service dates (dual employment flag in background checks).",
        "trap_ta": "Garden Leave முடியும் முன் புதிய நிறுவனத்தில் சேர்ந்தால் PF/UAN தேதிகள் மோதும் (Dual employment சிக்கல்).",
        "ask_en": "Use garden leave to interview actively, and either join after the official last working day or ask HR in writing for an early release.",
        "ask_ta": "நேர்காணல்களுக்கு இந்தக் காலத்தைப் பயன்படுத்துங்கள்; அதிகாரப்பூர்வ கடைசி நாளுக்குப் பின் சேருங்கள் அல்லது முன்கூட்டியே விடுவிக்க (Early release) எழுத்துப்பூர்வமாகக் கேளுங்கள்.",
    },
    {
        "id": "bench-release",
        "tag": "pip",
        "tag_en": "PIP & Bench",
        "tag_ta": "PIP & பெஞ்ச்",
        "phrase_en": "“You are released to the bench; find an internal project in 30 days.”",
        "phrase_ta": "“பெஞ்சுக்கு மாற்றப்படுகிறீர்கள்; 30 நாட்களில் உள்ளூர் திட்டம் (Project) தேடுங்கள்.”",
        "meaning_en": "In IT services, tight 30–45 day bench policies are an early warning of involuntary exit if no billable seat opens.",
        "meaning_ta": "IT சேவை நிறுவனங்களில் 30–45 நாள் பெஞ்ச் கெடு என்பது புதிய திட்டம் கிடைக்காவிட்டால் பணிநீக்கத்திற்கான முன்னெச்சரிக்கை.",
        "trap_en": "Waiting passively for internal RMG/HR calls for 25 days and only starting external applications in the final week.",
        "trap_ta": "உள் நிறுவன அழைப்புக்காக 25 நாட்கள் காத்திருந்துவிட்டு கடைசி வாரத்தில் மட்டும் வெளியே வேலை தேடுவது.",
        "ask_en": "Apply internally *and* externally from Day 1, save your project/appraisal records, and prepare your immediate-joiner pitch.",
        "ask_ta": "முதல் நாளிலிருந்தே உள்ளேயும் வெளியேயும் விண்ணப்பியுங்கள்; ஆவணங்களைச் சேமித்து உடனடி சேர்வுக்கான தயாரிப்பைத் தொடங்குங்கள்.",
    },
    {
        "id": "fnf-delay",
        "tag": "money",
        "tag_en": "Money & F&F",
        "tag_ta": "பணம் & F&F",
        "phrase_en": "“F&F settlement takes 60 to 90 days after exit.”",
        "phrase_ta": "“இறுதிக் கணக்கு (F&F) வர 60 முதல் 90 நாட்கள் ஆகும்.”",
        "meaning_en": "Many companies still quote old corporate payroll habits even though India's Code on Wages mandates clearing final wages in 2 working days.",
        "meaning_ta": "ஊதியச் சட்டம் இறுதி ஊதியத்தை 2 வேலை நாட்களில் வழங்கச் சொன்னாலும், பல நிறுவனங்கள் பழைய 60–90 நாள் வழக்கத்தைச் சொல்கின்றன.",
        "trap_en": "Leaving without a written F&F date or asset-return acknowledgement makes follow-up very difficult.",
        "trap_ta": "லேப்டாப்/சொத்து திருப்பிய ரசீது மற்றும் F&F தேதி எழுத்துப்பூர்வமாக இல்லாமல் வெளியேறினால் பின்னர் பின்தொடர்வது கடினம்.",
        "ask_en": "Get a signed/emailed asset-handover confirmation and a specific F&F credit date before handing over your ID and laptop.",
        "ask_ta": "லேப்டாப் மற்றும் அடையாள அட்டையைத் திருப்பும் முன் ரசீது மற்றும் F&F பணம் வரும் குறிப்பிட்ட தேதியை மின்னஞ்சலில் பெறுங்கள்.",
    },
    {
        "id": "pay-in-lieu",
        "tag": "money",
        "tag_en": "Money & F&F",
        "tag_ta": "பணம் & F&F",
        "phrase_en": "“Today is your last day; we will pay in lieu of notice.”",
        "phrase_ta": "“இன்றே உங்கள் கடைசி நாள்; நோட்டீஸ் காலத்திற்குப் பதில் பணம் தருகிறோம்.”",
        "meaning_en": "Immediate release where the company compensates your contractual notice period (e.g. 30, 60, or 90 days) as money.",
        "meaning_ta": "உடனடி விடுவிப்பு — ஒப்பந்தத்தில் உள்ள நோட்டீஸ் நாட்களுக்கு (30/60/90 நாட்கள்) ஈடான சம்பளத்தை நிறுவனம் வழங்க வேண்டும்.",
        "trap_en": "Some employers calculate notice pay on Basic salary instead of Gross, or deduct unverified 'recovery' amounts.",
        "trap_ta": "சில நிறுவனங்கள் முழு சம்பளத்திற்கு (Gross) பதில் அடிப்படைச் சம்பளத்தில் (Basic) மட்டும் கணக்கிட முயலும்.",
        "ask_en": "Check your offer letter's notice-pay clause (Basic vs Gross) and ask HR to confirm the calculation basis in writing.",
        "ask_ta": "உங்கள் ஆஃபர் கடிதத்தில் நோட்டீஸ் தொகை Basic-ஆ Gross-ஆ எனப் பார்த்து, கணக்கீட்டு முறையை மின்னஞ்சலில் உறுதிப்படுத்துங்கள்.",
    },
)


COPY_SCRIPTS = (
    {
        "id": "script-48h",
        "title_en": "Ask for 48 hours before signing",
        "title_ta": "கையெழுத்திட 48 மணி நேரம் கேட்க",
        "when_en": "Send right after an unexpected layoff or forced-resignation call.",
        "when_ta": "திடீர் பணிநீக்கம் அல்லது ராஜினாமா கேட்கப்பட்ட சந்திப்புக்கு உடனே அனுப்பவும்.",
        "body": (
            "Subject: Following up on our discussion today\n\n"
            "Hi [HR / Manager Name],\n\n"
            "Thank you for speaking with me today regarding the restructuring update affecting my role. "
            "As this is a major decision, I would like 48 hours to review the separation terms carefully before signing any document.\n\n"
            "Could you please share in writing:\n"
            "1. The official reason for separation and proposed last working day\n"
            "2. The itemized Full & Final (F&F) breakdown (notice pay, leave encashment, gratuity if applicable, and any severance)\n"
            "3. Health insurance end date and portability contact\n\n"
            "Regards,\n"
            "[Your Name]"
        ),
    },
    {
        "id": "script-pip",
        "title_en": "Respond calmly to a sudden/short PIP",
        "title_ta": "திடீர் PIP-க்கு அமைதியாகப் பதிலளிக்க",
        "when_en": "Creates a professional written record if targets are vague or unrealistic.",
        "when_ta": "தெளிவற்ற இலக்குகளுடன் திடீர் PIP தரப்பட்டால் ஆவணப் பதிவுக்கு உதவும்.",
        "body": (
            "Subject: Clarification on PIP goals and support\n\n"
            "Hi [Manager Name] and [HR Name],\n\n"
            "I acknowledge receipt of the Performance Improvement Plan shared on [Date]. "
            "I am committed to performing well and would appreciate written clarity on:\n"
            "1. Specific, measurable deliverables for each week\n"
            "2. Any training, access, or dependencies needed to complete them\n"
            "3. Weekly written feedback notes after each check-in\n\n"
            "Please confirm these details so we are aligned.\n\n"
            "Regards,\n"
            "[Your Name]"
        ),
    },
    {
        "id": "script-epf-fnf",
        "title_en": "Follow up on delayed F&F, Relieving Letter, or EPF exit",
        "title_ta": "தாமதமான F&F, Relieving Letter அல்லது EPF exit கேட்க",
        "when_en": "Send from your personal email if dues or EPFO Date of Exit are delayed.",
        "when_ta": "F&F பணம், Relieving Letter அல்லது EPFO Date of Exit தாமதமானால் தனிப்பட்ட மின்னஞ்சலிலிருந்து அனுப்பவும்.",
        "body": (
            "Subject: Follow-up — F&F settlement, Relieving Letter & EPF Date of Exit ([Employee ID])\n\n"
            "Hi HR / Payroll Team,\n\n"
            "My last working day with [Company Name] was [Date], and asset handover was completed on [Date]. "
            "I am writing to follow up on:\n"
            "1. Itemized Full & Final settlement statement and credit date\n"
            "2. Relieving Letter and Experience Certificate\n"
            "3. Updating my Date of Exit on the EPFO portal (UAN: [Last 4 digits only if needed])\n\n"
            "Please confirm the exact timeline by [Date, 3 working days away].\n\n"
            "Regards,\n"
            "[Your Name]"
        ),
    },
    {
        "id": "script-open-to-work",
        "title_en": "Dignified 'Open to Work' WhatsApp / LinkedIn message",
        "title_ta": "WhatsApp / LinkedIn-இல் கண்ணியமாகப் பகிர",
        "when_en": "Short, clear, and easy for friends/alumni to forward — no desperation.",
        "when_ta": "நண்பர்கள் மற்றும் பழைய மாணவர் குழுக்களில் எளிதாகப் பகிரக்கூடிய தெளிவான செய்தி.",
        "body": (
            "Hi everyone — my recent role at [Company/Sector] was impacted by restructuring, so I am now immediately available for my next opportunity.\n\n"
            "• Role: [e.g. Support Analyst / QA / Accounts / Production Supervisor]\n"
            "• Experience: [X] years in [Key Skills]\n"
            "• Preferred location: [e.g. Chennai / Coimbatore / Remote]\n\n"
            "If your team is hiring or you can point me to an official career link, please reply on my public post here:\n"
            "https://velaipechu.com/requests/[your-slug]/\n\n"
            "Thank you for any leads or forwards."
        ),
    },
    {
        "id": "script-interview",
        "title_en": "Answer 'Why did you leave your last company?'",
        "title_ta": "நேர்காணலில் பணிநீக்கத்தை எளிமையாக விளக்க",
        "when_en": "Keep it factual, calm, and forward-looking — never criticize your ex-manager.",
        "when_ta": "பழைய நிறுவனத்தைக் குறை சொல்லாமல், உண்மையைச் சுருக்கமாகவும் நம்பிக்கையுடனும் சொல்லவும்.",
        "body": (
            "English version:\n"
            "\"My previous team went through a company-wide restructuring in [Month/Year] and several roles in our unit were eliminated. "
            "I left on good terms with all exit documents complete. Over the past few weeks I have sharpened my skills in [Skill], "
            "and I am available to join immediately.\"\n\n"
            "தமிழ் / Tanglish version (for local interviews):\n"
            "\"என் முந்தைய நிறுவனத்தில் [மாதம்/ஆண்டு] team restructuring நடந்ததால் எங்கள் பிரிவில் பல பதவிகள் குறைக்கப்பட்டன. "
            "எல்லா relieving documents-உம் சரியாக உள்ளது. இப்போது உடனடியாக join செய்யத் தயாராக இருக்கிறேன்.\""
        ),
    },
)


LAYOFF_GUIDES = (
    {
        "slug": "forced-resignation-and-pip",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "Forced resignation vs layoff & sudden PIP in India",
        "title_ta": "கட்டாய ராஜினாமா vs பணிநீக்கம் & திடீர் PIP",
        "desc_en": "What to know when HR asks you to resign or drops a 14-day PIP. Plain English and Tamil guide — not legal advice.",
        "desc_ta": "HR ராஜினாமா கேட்கும்போதோ 14 நாள் PIP கொடுக்கும்போதோ கவனிக்க வேண்டியவை. பொது வழிகாட்டி மட்டுமே; சட்ட ஆலோசனை அல்ல.",
        "sections": (
            {
                "h_en": "Why companies ask for a 'voluntary' resignation",
                "h_ta": "நிறுவனங்கள் ஏன் தானாக ராஜினாமா கேட்கின்றன",
                "p_en": "In Indian labour law, a business-driven permanent cut is retrenchment, not a voluntary exit. When an employee sends an unconditional resignation email, the employer avoids recording a layoff and can resist paying extra severance. Never rush to type a resignation on a live call.",
                "p_ta": "இந்தியத் தொழிலாளர் சட்டப்படி வணிகக் காரணத்தால் நிரந்தரமாக வேலையிலிருந்து நீக்குவது 'பணிநீக்கம்' (Retrenchment). நீங்களே நிபந்தனையின்றி ராஜினாமா மின்னஞ்சல் அனுப்பினால், நிறுவனம் அதைப் பணிநீக்கமாகப் பதிவு செய்யாமல் இழப்பீட்டைத் தவிர்க்க முடியும். நேரடி அழைப்பில் அவசரப்பட்டு ராஜினாமா அனுப்ப வேண்டாம்.",
            },
            {
                "h_en": "How to tell a genuine PIP from a layoff pretext",
                "h_ta": "உண்மையான PIP-ஐயும் பணிநீக்க PIP-ஐயும் வேறுபடுத்துவது எப்படி",
                "p_en": "A genuine improvement plan gives 60–90 days, clear metrics, and regular coaching. A sudden 10–14 day PIP right after good past ratings or company cost-cuts is usually a quiet exit signal. Stay calm, ask for measurable goals in writing, save your past appraisal copies, and begin interviewing immediately.",
                "p_ta": "உண்மையான PIP 60–90 நாட்கள், தெளிவான அளவுகோல் மற்றும் வழிகாட்டல் கொண்டிருக்கும். முன்பு நல்ல மதிப்பீடு இருந்தும் திடீரென 10–14 நாள் PIP கொடுத்தால் அது அமைதியான பணிநீக்க அறிகுறி. கோபப்படாமல் தெளிவான இலக்குகளை மின்னஞ்சலில் கேட்டுவிட்டு, உடனே வெளியே வேலை தேடத் தொடங்குங்கள்.",
            },
            {
                "h_en": "The 48-hour rule",
                "h_ta": "48 மணி நேர விதி",
                "p_en": "You are allowed to say: 'I need 48 hours to read the separation terms.' Use that window to check your offer letter's notice clause, calculate your rough F&F and gratuity, and confirm in writing that your relieving letter will be neutral.",
                "p_ta": "'விதிமுறைகளைப் படிக்க 48 மணி நேரம் வேண்டும்' என்று பணிவாகக் கேட்க உங்களுக்கு உரிமை உண்டு. அந்த நேரத்தில் ஆஃபர் கடிதத்தின் நோட்டீஸ் விதி, F&F தொகை, கிராஜுவிட்டி மற்றும் நடுநிலையான Relieving Letter ஆகியவற்றை உறுதிப்படுத்துங்கள்.",
            },
            {
                "h_en": "When to speak with a labour advocate",
                "h_ta": "எப்போது வழக்கறிஞரை அணுக வேண்டும்",
                "p_en": "This site gives general information only, not legal advice. If large dues, gratuity, or maternity/protected-leave rights are being withheld, consult a local labour advocate in Tamil Nadu or check the official Labour Department portal before signing a release waiver.",
                "p_ta": "இத்தளம் பொதுத் தகவல் மட்டுமே தருகிறது; சட்ட ஆலோசனை அல்ல. பெரிய தொகை, கிராஜுவிட்டி அல்லது மகப்பேறு விடுப்பு உரிமை மறுக்கப்பட்டால் ஒப்பந்தத்தில் கையெழுத்திடும் முன் தமிழ்நாடு தொழிலாளர் வழக்கறிஞரை அணுகுங்கள்.",
            },
        ),
    },
    {
        "slug": "final-settlement-pf-gratuity-insurance",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "F&F settlement, gratuity, EPF & health insurance after layoff",
        "title_ta": "பணிநீக்கத்திற்குப் பின் F&F, கிராஜுவிட்டி, EPF & காப்பீடு",
        "desc_en": "Checklists for final wages (2-day rule), gratuity (5-year / fixed-term rule), EPF Date of Exit, and porting medical cover.",
        "desc_ta": "இறுதி ஊதியம் (2 நாள் விதி), கிராஜுவிட்டி, EPF Date of Exit, மற்றும் மருத்துவக் காப்பீடு மாற்றம் பற்றிய வழிகாட்டி.",
        "sections": (
            {
                "h_en": "What goes into Full & Final (F&F) settlement",
                "h_ta": "இறுதிக் கணக்கில் (F&F) என்னவெல்லாம் இருக்கும்",
                "p_en": "Check five buckets: (1) days worked in your final month, (2) notice period pay if released early, (3) encashment of unused earned leave as per company policy, (4) statutory gratuity if you completed 5 years (or 1 year on a fixed-term contract), and (5) any promised severance or pro-rata bonus.",
                "p_ta": "ஐந்து பகுதிகளைச் சரிபார்க்கவும்: (1) கடைசி மாத வேலை நாட்கள் சம்பளம், (2) முன்கூட்டியே விடுவித்தால் நோட்டீஸ் தொகை, (3) மீதமுள்ள விடுப்புப் பணம், (4) 5 ஆண்டுகள் முடிந்திருந்தால் கிராஜுவிட்டி (நிலையான கால ஒப்பந்தம் என்றால் 1 ஆண்டு), (5) ஒப்புக்கொண்ட இழப்பீடு அல்லது போனஸ்.",
            },
            {
                "h_en": "Statutory payout timelines",
                "h_ta": "சட்டப்பூர்வ காலக்கெடு",
                "p_en": "Under India's Code on Wages, earned final wages are meant to be paid within 2 working days of the last working day, while gratuity is payable within 30 days. Always keep email proof of your laptop/ID handover so clearances cannot be blamed for delays.",
                "p_ta": "இந்திய ஊதியச் சட்டப்படி கடைசி வேலை நாளுக்குப் பின் 2 வேலை நாட்களுக்குள் இறுதி ஊதியமும், 30 நாட்களுக்குள் கிராஜுவிட்டியும் வழங்கப்பட வேண்டும். தாமதத்திற்குக் காரணம் சொல்லாமல் இருக்க லேப்டாப்/அடையாள அட்டை திருப்பிய ரசீதை மின்னஞ்சலில் சேமிக்கவும்.",
            },
            {
                "h_en": "EPF transfer vs unemployment withdrawal",
                "h_ta": "EPF மாற்றம் vs வேலையின்மை திரும்பப் பெறுதல்",
                "p_en": "Your EPF balance belongs completely to you. Make sure your employer marks the correct Date of Exit on the EPFO Unified Portal. If you expect to join a new job soon, transferring PF preserves compounding and pension continuity. Full PF withdrawal is allowed after 2 continuous months of unemployment.",
                "p_ta": "உங்கள் EPF தொகை முழுமையாக உங்களுக்குச் சொந்தமானது. EPFO தளத்தில் உங்கள் Date of Exit சரியாகப் பதிவாகியுள்ளதா எனப் பார்க்கவும். விரைவில் புதிய வேலையில் சேர இருந்தால் PF-ஐ மாற்றுவது (Transfer) வட்டி மற்றும் ஓய்வூதியத்திற்கு நல்லது. தொடர்ந்து 2 மாதம் வேலையின்றி இருந்தால் முழுத் தொகையையும் எடுக்க அனுமதி உண்டு.",
            },
            {
                "h_en": "Do not miss corporate health insurance expiry",
                "h_ta": "மருத்துவக் காப்பீடு முடிவதை மறக்க வேண்டாம்",
                "p_en": "One hospital bill for parents or family during unemployment can wipe out savings. Most corporate group health policies stop on your last working day. Ask HR or the insurer about porting to a personal policy before you exit, or buy a standalone retail cover immediately.",
                "p_ta": "வேலையில்லாத நேரத்தில் குடும்பத்திற்கு மருத்துவச் செலவு வந்தால் சேமிப்பு முழுவதும் கரையும். பெரும்பாலான நிறுவனக் காப்பீடுகள் கடைசி வேலை நாளில் முடிந்துவிடும். வெளியேறும் முன்பே தனிப்பட்ட காப்பீடாக மாற்ற (Portability) HR அல்லது காப்பீட்டு நிறுவனத்திடம் கேளுங்கள்.",
            },
        ),
    },
    {
        "slug": "layoff-scams-tamil-nadu",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "Job scams targeting laid-off workers in Tamil Nadu",
        "title_ta": "பணிநீக்கம் ஆனவர்களைக் குறிவைக்கும் வேலை மோசடிகள்",
        "desc_en": "Fake backdoor IT offers, paid ₹999 ATS resume traps, and WhatsApp HR numbers — how to spot them fast.",
        "desc_ta": "போலி பின்வாசல் IT வேலை, ₹999 ATS ரெஸ்யூம் பொறி, மற்றும் போலி WhatsApp HR எண்களை அடையாளம் காண்பது எப்படி.",
        "sections": (
            {
                "h_en": "Why laid-off professionals get targeted most",
                "h_ta": "பணிநீக்கம் ஆனவர்களை மோசடியாளர்கள் ஏன் குறிவைக்கிறார்கள்",
                "p_en": "When EMIs and family pressure hit, urgency lowers our guard. Scammers scrape 'Open to Work' posts and message within hours pretending to be HR consultants from Chennai OMR, Bengaluru, or Gulf recruiters.",
                "p_ta": "EMI மற்றும் குடும்ப அழுத்தம் இருக்கும்போது அவசரத்தில் எச்சரிக்கை குறையும். 'Open to Work' பதிவுகளைப் பார்த்து சில மணி நேரங்களில் சென்னை OMR, பெங்களூரு அல்லது வளைகுடா HR என நடித்து மோசடியாளர்கள் தொடர்பு கொள்வார்கள்.",
            },
            {
                "h_en": "Four classic 2027 layoff-scam patterns",
                "h_ta": "2027-இல் அதிகம் நடக்கும் 4 மோசடி வகைகள்",
                "p_en": "1) 'Pay ₹1,500–₹5,000 refundable interview/registration fee via UPI.' 2) 'Your CV failed ATS — pay ₹999 to our partner right now to unlock the interview.' 3) 'Backdoor entry into Tier-1 IT/GCC — pay 1 month salary in advance.' 4) Fake offer letter from a Gmail/Outlook address asking for Aadhaar, PAN, and a 'laptop courier deposit'.",
                "p_ta": "1) 'UPI வழியாக ₹1,500–₹5,000 திரும்பக் கிடைக்கும் நேர்காணல் கட்டணம் செலுத்துங்கள்.' 2) 'உங்கள் ரெஸ்யூம் ATS-இல் தோல்வி — இப்போதே ₹999 செலுத்தி மாற்றுங்கள்.' 3) 'பெரிய IT நிறுவனத்தில் பின்வாசல் வேலை — முன்பணம் கொடுங்கள்.' 4) Gmail/Outlook முகவரியில் போலி ஆஃபர் லெட்டர் அனுப்பி ஆதார், PAN மற்றும் 'லேப்டாப் கூரியர் டெபாசிட்' கேட்பது.",
            },
            {
                "h_en": "Verify before replying",
                "h_ta": "பதிலளிக்கும் முன் சரிபார்க்கவும்",
                "p_en": "Use the free Scam Checker in this Layoff Hub to scan suspicious messages or links. Real employers use official company domains, publish roles on their career pages, and never charge candidates.",
                "p_ta": "சந்தேகமான செய்தி அல்லது இணைப்பை இங்கிருக்கும் இலவச மோசடி சரிபார்ப்பியில் (Scam Checker) சோதிக்கவும். உண்மையான நிறுவனங்கள் அதிகாரப்பூர்வ மின்னஞ்சலைப் பயன்படுத்தும்; விண்ணப்பதாரரிடம் பணம் கேட்காது.",
            },
        ),
    },
    {
        "slug": "first-week-and-family-talk",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "First 7 days after a layoff: family talk, savings & routine",
        "title_ta": "பணிநீக்கத்தின் முதல் 7 நாட்கள்: குடும்பப் பேச்சு, சேமிப்பு & வழக்கம்",
        "desc_en": "A grounded Tamil Nadu guide to handling family pressure calmly, protecting EMI runway, and avoiding panic decisions.",
        "desc_ta": "குடும்ப அழுத்தத்தை அமைதியாகக் கையாள்வது, EMI சேமிப்பைப் பாதுகாப்பது, மற்றும் அவசர முடிவுகளைத் தவிர்ப்பது எப்படி.",
        "sections": (
            {
                "h_en": "A layoff is a company decision, not personal shame",
                "h_ta": "பணிநீக்கம் என்பது நிறுவன முடிவு — உங்கள் தோல்வி அல்ல",
                "p_en": "In Tamil Nadu households, older relatives often grew up with lifelong government or factory jobs and may confuse a corporate layoff with being fired for wrongdoing. Explain it plainly: 'The company closed our project/team to cut costs. Many people were affected, and I have clean documents.'",
                "p_ta": "தமிழ்நாட்டுக் குடும்பங்களில் முதியவர்கள் நிரந்தர வேலையை மட்டுமே பார்த்திருப்பதால், கார்ப்பரேட் பணிநீக்கத்தைத் தவறாகப் புரிந்துகொள்ளலாம். தெளிவாகச் சொல்லுங்கள்: 'செலவைக் குறைக்க நிறுவனம் எங்கள் பிரிவை மூடியது; பலர் பாதிக்கப்பட்டனர்; என் ஆவணங்கள் அனைத்தும் சுத்தமாக உள்ளன.'",
            },
            {
                "h_en": "Do not hide it for months, and do not panic-buy courses",
                "h_ta": "மாதக்கணக்கில் மறைக்காதீர்கள்; அவசரப்பட்டு ₹50,000 கோர்ஸ் சேராதீர்கள்",
                "p_en": "Hiding a layoff while paying rent and EMIs drains mental health fast. Tell one trusted family member early, map your exact monthly runway using the Settlement & Runway calculator, and pause non-essential spending. Avoid ₹30,000–₹1,00,000 'AI job guarantee' bootcamps sold to anxious seekers.",
                "p_ta": "பணிநீக்கத்தை மறைத்துக்கொண்டு EMI கட்டுவது மன அழுத்தத்தை அதிகரிக்கும். நம்பிக்கையான குடும்ப உறுப்பினரிடம் சொல்லி, உங்கள் சேமிப்பு எத்தனை மாதம் தாங்கும் என்பதைக் கணக்கிடுங்கள். பதட்டத்தில் ₹30,000–₹1,00,000 'உத்தரவாத கோர்ஸ்' விளம்பரங்களில் சிக்காதீர்கள்.",
            },
            {
                "h_en": "Build a calm 4-hour daily job routine",
                "h_ta": "அமைதியான தினசரி 4 மணி நேர வழக்கம்",
                "p_en": "Applying blindly to 100 portals at 2 AM causes burnout. Spend 2 hours tailoring applications to official company career pages, 1 hour messaging former teammates/alumni with your public வேலைPechu request link, and 1 hour building or refreshing one practical skill.",
                "p_ta": "நள்ளிரவு வரை 100 இடங்களில் குருட்டுத்தனமாக விண்ணப்பிப்பது சோர்வைத் தரும். தினமும் 2 மணி நேரம் அதிகாரப்பூர்வ நிறுவனப் பக்கங்களில் விண்ணப்பம், 1 மணி நேரம் முன்னாள் சகாக்களிடம் பேச்சு, 1 மணி நேரம் திறன் மேம்பாடு என ஒழுங்காகச் செய்யுங்கள்.",
            },
        ),
    },
    {
        "slug": "tn-career-pivot-2027",
        "lastmod": LAYOFF_LASTMOD,
        "title_en": "Where Tamil Nadu is hiring in 2027 (GCCs, electronics & pivots)",
        "title_ta": "2027-இல் தமிழ்நாட்டில் எங்கு வேலை வாய்ப்பு வளர்கிறது",
        "desc_en": "While routine IT services and voice BPO tighten, Chennai/Coimbatore GCCs and Hosur/Oragadam electronics are expanding.",
        "desc_ta": "வழக்கமான IT/BPO சுருங்கினாலும் சென்னை, கோவை GCC மற்றும் ஓசூர், ஒரகடம் எலக்ட்ரானிக்ஸ் துறைகள் வளர்கின்றன.",
        "sections": (
            {
                "h_en": "Two-speed market inside Tamil Nadu",
                "h_ta": "தமிழ்நாட்டில் இருவேறு போக்குகள்",
                "p_en": "Routine voice BPO, L1 support, and legacy software maintenance are shrinking due to automation. At the same time, Tamil Nadu leads India's electronics exports and hosts over 400 Global Capability Centres (GCCs) in Chennai plus a rapidly growing Tier-2 GCC belt in Coimbatore.",
                "p_ta": "ஆட்டோமேஷன் காரணமாக வழக்கமான குரல் BPO, L1 ஆதரவு மற்றும் பழைய பராமரிப்புப் பணிகள் குறைகின்றன. அதே சமயம் தமிழ்நாடு இந்தியாவின் எலக்ட்ரானிக்ஸ் ஏற்றுமதியில் முன்னணியில் உள்ளது; சென்னையில் 400+ GCC மையங்களும் கோவையில் வேகமாக வளரும் GCC பிரிவுகளும் உள்ளன.",
            },
            {
                "h_en": "Practical adjacent pivots (without expensive bootcamps)",
                "h_ta": "அதிக செலவில்லாமல் மாறக்கூடிய அடுத்தகட்டப் பணிகள்",
                "p_en": "• Voice BPO → Customer success operations, banking/insurance back-office GCCs, hospital/clinic coordination.\n• Manual QA / L1 IT → API & automation testing, SaaS onboarding/application support, cloud/data ops.\n• Mechanical / EEE / Diploma → Electronics assembly/PCB testing (EMS), EV battery/quality/EHS roles in Sriperumbudur, Oragadam, Hosur, and Coimbatore.",
                "p_ta": "• குரல் BPO → வாடிக்கையாளர் செயல்பாடு (Ops), வங்கி/காப்பீடு GCC அலுவலகப் பணி, மருத்துவமனை நிர்வாகம்.\n• Manual QA / L1 IT → API/ஆட்டோமேஷன் சோதனை, SaaS தொழில்நுட்ப ஆதரவு, கிளவுட்/தரவு செயல்பாடு.\n• மெக்கானிக்கல் / EEE / டிப்ளமோ → எலக்ட்ரானிக்ஸ் PCB சோதனை, EV தரம்/பாதுகாப்பு (EHS) பணிகள் — ஸ்ரீபெரும்புதூர், ஒரகடம், ஓசூர், கோவை.",
            },
            {
                "h_en": "Post clearly for your target corridor",
                "h_ta": "இலக்குப் பகுதியைத் தெளிவாகப் பதிவிடுங்கள்",
                "p_en": "Instead of writing 'any IT job Tamil Nadu', post your exact district, availability (Immediate joiner / Affected by layoff), and 2–3 concrete skills you can demonstrate on Day 1.",
                "p_ta": "'தமிழ்நாடு எந்த IT வேலையும்' என்று எழுதாமல், உங்கள் மாவட்டம், உடனடி சேர்வு நிலை, மற்றும் முதல் நாளே செய்யக்கூடிய 2–3 திறன்களைத் தெளிவாகப் பதிவிடுங்கள்.",
            },
        ),
    },
)


def get_layoff_guide(slug):
    for guide in LAYOFF_GUIDES:
        if guide["slug"] == slug:
            return guide
    return None
