"""Local hiring hubs, key sectors, and nearby links for all 38 Tamil Nadu districts."""

from listings.choices import District

DISTRICT_LASTMOD = "2026-12-30"

FEATURED_DISTRICT_SLUGS = (
    "chennai",
    "coimbatore",
    "madurai",
    "tiruchirappalli",
    "salem",
    "tiruppur",
    "krishnagiri",
    "kanchipuram",
    "chengalpattu",
    "erode",
    "vellore",
    "tirunelveli",
    "thanjavur",
    "thoothukudi",
    "tiruvallur",
    "virudhunagar",
)

# Each entry: (hubs_en, hubs_ta, sectors_en, sectors_ta, tip_en, tip_ta, nearby)
_DETAILS = {
    "ariyalur": (
        "Ariyalur town, Jayankondam, Sendurai, Udayarpalayam",
        "அரியலூர், ஜெயங்கொண்டம், செந்துறை, உடையார்பாளையம்",
        "Cement plants, mining/quarry operations, retail shops, schools, clinics, and transport",
        "சிமெண்ட் ஆலைகள், சுரங்க/குவாரிப் பணிகள், கடைகள், பள்ளிகள், கிளினிக்குகள் மற்றும் போக்குவரத்து",
        "Mention if you have ITI, diploma, safety, or accounting experience and whether you can commute along the Ariyalur–Jayankondam belt.",
        "ITI, டிப்ளமோ, கணக்கு அல்லது ஆலை அனுபவம் இருந்தால் குறிப்பிடுங்கள்; நீங்கள் செல்லக்கூடிய ஊரையும் எழுதுங்கள்.",
        ("tiruchirappalli", "perambalur", "cuddalore", "thanjavur"),
    ),
    "chengalpattu": (
        "Tambaram, Mahindra World City, Maraimalai Nagar, Guduvanchery, Chengalpattu town, Pallavaram",
        "தாம்பரம், மஹிந்திரா வேர்ல்ட் சிட்டி, மறைமலை நகர், கூடுவாஞ்சேரி, செங்கல்பட்டு, பல்லாவரம்",
        "IT parks, automotive & pharma manufacturing, warehouses, hospitals, colleges, and retail",
        "IT பூங்காக்கள், ஆட்டோமொபைல் & மருந்து ஆலைகள், கிடங்குகள், மருத்துவமனைகள், கல்லூரிகள்",
        "Specify whether you can travel along the GST Road / Tambaram–Mahindra World City belt and if rotational shifts work for you.",
        "GST சாலை / தாம்பரம்–மறைமலை நகர் பகுதிக்கு செல்ல முடியுமா, சுழற்சி ஷிப்ட் ஏற்புடையதா என எழுதுங்கள்.",
        ("chennai", "kanchipuram", "viluppuram", "tiruvallur"),
    ),
    "chennai": (
        "OMR, Guindy, Ambattur, T. Nagar, Velachery, Porur, Anna Nagar, Perungudi, Avadi border",
        "OMR, கிண்டி, அம்பத்தூர், தி.நகர், வேளச்சேரி, போரூர், அண்ணா நகர், பெருங்குடி, ஆவடி எல்லை",
        "IT services & global tech centres (GCCs), BPO & customer support, hospitals, retail, finance, and logistics",
        "IT & பன்னாட்டு நிறுவனங்கள் (GCC), BPO, மருத்துவமனைகள், சில்லறை வணிகம், வங்கி மற்றும் லாஜிஸ்டிக்ஸ்",
        "Name the exact belt you can commute to (OMR, GST Road, Guindy, or Ambattur) and whether you need a day shift or can handle rotational BPO/hospital shifts. Always verify walk-in notices on the company's own career page and never pay WhatsApp 'Chennai placement' agents.",
        "OMR, GST சாலை, கிண்டி, அம்பத்தூர் போன்ற செல்லக்கூடிய பகுதியையும், பகல் ஷிப்ட் தேவையா அல்லது இரவு சுழற்சி ஏற்புடையதா என்பதையும் எழுதுங்கள். WhatsApp 'சென்னை பிளேஸ்மென்ட்' முகவர்களுக்குப் பணம் செலுத்த வேண்டாம்.",
        ("chengalpattu", "tiruvallur", "kanchipuram", "vellore"),
    ),
    "coimbatore": (
        "Saravanampatti, Tidel Park, Peelamedu, Gandhipuram, Kurichi SIDCO, Ganapathy, Pollachi",
        "சரவணம்பட்டி, டைடல் பார்க், பீளமேடு, காந்திபுரம், குறிச்சி, கணபதி, பொள்ளாச்சி",
        "IT & engineering GCCs, pumps & foundries, textiles, hospitals, colleges, and retail",
        "IT & பொறியியல் நிறுவனங்கள், பம்பு & ஃபவுண்டரி, ஜவுளி, மருத்துவமனைகள், கல்லூரிகள்",
        "Name your concrete skill (software, embedded, CNC/fitter, machine operator, sales, or nursing support) and say if you can commute to outskirts/industrial belts with 2–3 shifts. Never pay any broker claiming a 'direct factory pass'.",
        "குறிப்பிட்ட திறன் (IT, CNC/பிட்டர், இயந்திர ஆபரேட்டர், விற்பனை, நர்சிங்) மற்றும் 2–3 ஷிப்ட் உள்ள புறநகர் தொழிற்பேட்டைகளுக்குச் செல்ல முடியுமா என எழுதுங்கள். 'நேரடி தொழிற்சாலை பாஸ்' சொல்லிப் பணம் கேட்கும் தரகர்களை நம்ப வேண்டாம்.",
        ("tiruppur", "erode", "nilgiris", "dindigul"),
    ),
    "cuddalore": (
        "Cuddalore SIPCOT, Neyveli (NLC), Chidambaram, Panruti, Virudhachalam",
        "கடலூர் சிப்காட், நெய்வேலி, சிதம்பரம், பண்ருட்டி, விருத்தாசலம்",
        "Power & chemical industries, cashew & agro processing, retail, hospitals, and colleges",
        "மின்சாரம் & ரசாயன ஆலைகள், முந்திரி/வேளாண் பதப்படுத்துதல், கடைகள், மருத்துவமனைகள், கல்லூரிகள்",
        "State whether you hold an ITI/diploma or office qualification and which town (Cuddalore, Neyveli, or Chidambaram) is reachable daily.",
        "ITI/டிப்ளமோ அல்லது அலுவலகத் தகுதியையும், கடலூர், நெய்வேலி, சிதம்பரம் ஆகியவற்றில் எங்கு செல்ல முடியும் என்பதையும் எழுதுங்கள்.",
        ("viluppuram", "mayiladuthurai", "ariyalur", "kallakurichi"),
    ),
    "dharmapuri": (
        "Dharmapuri town, Harur, Palacode, Pennagaram, Karimangalam",
        "தருமபுரி, அரூர், பாலக்கோடு, பென்னாகரம், காரிமங்கலம்",
        "Agro-processing & granite units, retail, hospitals, schools, and commuter roles near Hosur/Salem",
        "வேளாண் பதப்படுத்துதல், கிரானைட் அலகுகள், கடைகள், மருத்துவமனைகள், பள்ளிகள்",
        "Mention if you are open to daily travel or relocation to nearby Hosur SIPCOT or Salem in addition to local Dharmapuri town roles.",
        "தருமபுரி உள்ளூர் வேலைகளுடன் அருகிலுள்ள ஓசூர் சிப்காட் அல்லது சேலத்திற்கும் செல்லத் தயாரா எனக் குறிப்பிடுங்கள்.",
        ("krishnagiri", "salem", "tirupathur", "tiruvannamalai"),
    ),
    "dindigul": (
        "Dindigul town, Oddanchatram, Palani, Batlagundu, Nilakottai, Kodaikanal",
        "திண்டுக்கல், ஒட்டன்சத்திரம், பழனி, வத்தலகுண்டு, நிலக்கோட்டை, கொடைக்கானல்",
        "Spinning & textile mills, leather tanneries, lock manufacturing, agro/cold storage, and hospitality",
        "நூற்பாலை & ஜவுளி, தோல் தொழில்கள், பூட்டு தயாரிப்பு, வேளாண் வணிகம், சுற்றுலா/ஹோட்டல்",
        "Clearly mention your role (mill operator, billing/Tally, hospital, or hotel staff) and which town in Dindigul district you prefer.",
        "ஆலை ஆபரேட்டர், பில்லிங்/Tally, மருத்துவமனை அல்லது ஹோட்டல் பணி போன்ற விவரங்களையும் விருப்ப ஊரையும் எழுதுங்கள்.",
        ("madurai", "theni", "karur", "tiruppur"),
    ),
    "erode": (
        "Erode town, Perundurai SIPCOT, Gobichettipalayam, Bhavani, Sathyamangalam",
        "ஈரோடு, பெருந்துறை சிப்காட், கோபிசெட்டிபாளையம், பவானி, சத்தியமங்கலம்",
        "Textiles & powerlooms, turmeric & agro trading, dyeing/processing units, food mills, and hospitals",
        "ஜவுளி & விசைத்தறி, மஞ்சள்/வேளாண் வணிகம், பெருந்துறை தொழிற்பேட்டை, மருத்துவமனைகள்",
        "Mention if you can commute to Perundurai SIPCOT or Erode town and highlight practical skills like Tally, quality checking, or machine operation.",
        "பெருந்துறை சிப்காட் அல்லது ஈரோடு நகருக்குச் செல்ல முடியுமா, Tally/தரச் சோதனை/இயந்திர அனுபவம் உள்ளதா என எழுதுங்கள்.",
        ("tiruppur", "coimbatore", "namakkal", "salem"),
    ),
    "kallakurichi": (
        "Kallakurichi town, Ulundurpet, Sankarapuram, Chinnasalem, Thirukovilur",
        "கள்ளக்குறிச்சி, உளுந்தூர்பேட்டை, சங்கராபுரம், சின்னசேலம், திருக்கோவிலூர்",
        "Sugar & agro mills, retail & finance branches, schools, hospitals, and highway logistics",
        "சர்க்கரை & வேளாண் ஆலைகள், கடைகள், வங்கி/நிதி கிளைகள், பள்ளிகள், மருத்துவமனைகள்",
        "Include your nearest town along the Ulundurpet–Kallakurichi–Chinnasalem route and whether you prefer office, sales, or technical work.",
        "உளுந்தூர்பேட்டை–கள்ளக்குறிச்சி–சின்னசேலம் வழித்தடத்தில் உங்கள் ஊரையும், அலுவலக/விற்பனை/தொழில்நுட்ப விருப்பத்தையும் எழுதுங்கள்.",
        ("viluppuram", "cuddalore", "salem", "tiruvannamalai"),
    ),
    "kanchipuram": (
        "Sriperumbudur, Oragadam, Sunguvarchatram, Kanchipuram town, Walajabad",
        "ஸ்ரீபெரும்புதூர், ஒரகடம், சுங்குவார்சத்திரம், காஞ்சிபுரம், வாலாஜாபாத்",
        "Electronics manufacturing, EV & automobile plants, industrial warehouses, silk weaving, and hospitals",
        "எலக்ட்ரானிக்ஸ் உற்பத்தி, EV & ஆட்டோமொபைல் ஆலைகள், கிடங்குகள், பட்டு நெசவு, மருத்துவமனைகள்",
        "Name your qualification (Diploma, ITI, B.E., or degree) and whether you can work shifts in Sriperumbudur or Oragadam.",
        "டிப்ளமோ, ITI, B.E. அல்லது பட்டப்படிப்பு விவரத்தையும் ஸ்ரீபெரும்புதூர்/ஒரகடம் ஷிப்ட் பணியில் சேர முடியுமா எனவும் எழுதுங்கள்.",
        ("chengalpattu", "chennai", "tiruvallur", "ranipet"),
    ),
    "kanniyakumari": (
        "Nagercoil, Marthandam, Kuzhithurai, Colachel, Kanyakumari town",
        "நாகர்கோவில், மார்த்தாண்டம், குழித்துறை, குளச்சல், கன்னியாகுமரி",
        "Hospitals & nursing, schools & colleges, remote/local IT teams, retail, and tourism/hospitality",
        "மருத்துவமனைகள், பள்ளி & கல்லூரிகள், IT/ரிமோட் பணிகள், கடைகள், சுற்றுலா/ஹோட்டல்கள்",
        "State if you are looking for Nagercoil/Marthandam local roles or remote IT/back-office jobs, and mention English/Tamil fluency.",
        "நாகர்கோவில்/மார்த்தாண்டம் உள்ளூர் வேலையா அல்லது வீட்டிலிருந்து செய்யும் IT வேலையா எனக் குறிப்பிடுங்கள்.",
        ("tirunelveli", "tenkasi", "thoothukudi", "madurai"),
    ),
    "karur": (
        "Karur town, Pugalur, Kulithalai, Aravakurichi",
        "கரூர், புகழூர், குளித்தலை, அரவக்குறிச்சி",
        "Home textile exports, bus-body building, paper manufacturing (TNPL Pugalur), banking, and retail",
        "வீட்டு ஜவுளி ஏற்றுமதி, பஸ் பாடி கட்டமைப்பு, காகித ஆலை (TNPL), வங்கி மற்றும் வணிகம்",
        "Highlight textile export skills (merchandiser, QC, packing, accounts) or mechanical/electrical trade skills for Karur units.",
        "ஜவுளி ஏற்றுமதி (QC, பேக்கிங், கணக்கு) அல்லது மெக்கானிக்கல்/எலக்ட்ரிக்கல் திறன்களைத் தெளிவாக எழுதுங்கள்.",
        ("tiruchirappalli", "namakkal", "erode", "dindigul"),
    ),
    "krishnagiri": (
        "Hosur SIPCOT, Krishnagiri town, Bargur, Denkanikottai, Pochampalli",
        "ஓசூர் சிப்காட், கிருஷ்ணகிரி, பர்கூர், தேன்கனிக்கோட்டை, போச்சம்பள்ளி",
        "EV & automobile manufacturing, electronics assembly (ESDM), precision engineering, warehouses, and IT/ops",
        "EV & ஆட்டோமொபைல் ஆலைகள், எலக்ட்ரானிக்ஸ் உற்பத்தி, பொறியியல் தொழிற்சாலைகள், கிடங்குகள்",
        "Specify if you live near Hosur SIPCOT or Krishnagiri town and list technical skills (CNC, SMT/PCB, quality, EHS, or stores/ERP).",
        "ஓசூர் சிப்காட் அல்லது கிருஷ்ணகிரி பகுதியை எழுதி, CNC, எலக்ட்ரானிக்ஸ் தரம், ஸ்டோர்ஸ்/ERP போன்ற திறன்களைக் குறிப்பிடுங்கள்.",
        ("dharmapuri", "tirupathur", "vellore", "salem"),
    ),
    "madurai": (
        "Anna Nagar, Mattuthavani, Kappalur SIDCO, Thirumangalam, Melur, Usilampatti",
        "அண்ணா நகர், மாட்டுத்தாவணி, கப்பலூர் சிட்கோ, திருமங்கலம், மேலூர், உசிலம்பட்டி",
        "IT & ELCOT parks, hospitals & clinics, wholesale/retail trade, small industries, and colleges",
        "IT & எல்காட் பூங்கா, மருத்துவமனைகள், மொத்த/சில்லறை வணிகம், சிறு தொழில்கள், கல்லூரிகள்",
        "Name the area you can reach daily (city, Mattuthavani, Kappalur, or nearby town) and note whether you handle Tamil/English customer billing, retail sales, clinic support, or software roles.",
        "மதுரை நகர், மாட்டுத்தாவணி, கப்பலூர் அல்லது அருகிலுள்ள ஊர் எனச் செல்லக்கூடிய பகுதியையும், தமிழ்/ஆங்கில பில்லிங், விற்பனை, கிளினிக் அல்லது IT திறனையும் எழுதுங்கள்.",
        ("dindigul", "virudhunagar", "sivaganga", "theni"),
    ),
    "mayiladuthurai": (
        "Mayiladuthurai town, Sirkazhi, Kuthalam, Tharangambadi",
        "மயிலாடுதுறை, சீர்காழி, குத்தாலம், தரங்கம்பாடி",
        "Retail & jewellery shops, banks & microfinance, schools, clinics, and agro-services",
        "கடைகள் & நகை வணிகம், வங்கி/நிதி, பள்ளிகள், கிளினிக்குகள், வேளாண் சேவைகள்",
        "Mention whether you want office/accounts, sales, teaching, or clinic roles in Mayiladuthurai or Sirkazhi.",
        "மயிலாடுதுறை அல்லது சீர்காழி பகுதியில் கணக்கு, விற்பனை, ஆசிரியர் அல்லது கிளினிக் பணி எது தேவை என எழுதுங்கள்.",
        ("cuddalore", "thanjavur", "tiruvarur", "nagapattinam"),
    ),
    "nagapattinam": (
        "Nagapattinam town, Velankanni, Vedaranyam, Kilvelur",
        "நாகப்பட்டினம், வேளாங்கண்ணி, வேதாரண்யம், கீழ்வேளூர்",
        "Port & fisheries logistics, hospitality & tourism, retail, schools, and healthcare",
        "துறைமுகம் & மீன்வள லாஜிஸ்டிக்ஸ், சுற்றுலா/ஹோட்டல், கடைகள், பள்ளிகள், மருத்துவம்",
        "Note your preferred town (Nagapattinam or Velankanni) and skills such as hotel front desk, billing, driving, or office admin.",
        "நாகப்பட்டினம் அல்லது வேளாங்கண்ணி பகுதியையும், ஹோட்டல், பில்லிங், அலுவலகப் பணித் திறன்களையும் குறிப்பிடுங்கள்.",
        ("tiruvarur", "mayiladuthurai", "thanjavur", "pudukkottai"),
    ),
    "namakkal": (
        "Namakkal town, Tiruchengode, Rasipuram, Paramathi Velur",
        "நாமக்கல், திருச்செங்கோடு, ராசிபுரம், பரமத்தி வேலூர்",
        "Transport & truck body-building, poultry & feed industry, textiles, drilling rigs, and colleges",
        "போக்குவரத்து & லாரி பாடி கட்டமைப்பு, கோழிப்பண்ணை & தீவனத் தொழில், ஜவுளி, கல்லூரிகள்",
        "Mention experience in transport dispatch, Tally/accounts, veterinary/feed operations, or technical trades in Namakkal or Tiruchengode.",
        "போக்குவரத்து நிர்வாகம், Tally/கணக்கு, பண்ணை/தீவன ஆலை அல்லது தொழில்நுட்ப அனுபவத்தை நாமக்கல்/திருச்செங்கோடு பகுதியுடன் எழுதுங்கள்.",
        ("salem", "erode", "karur", "tiruchirappalli"),
    ),
    "nilgiris": (
        "Ooty (Udhagamandalam), Coonoor, Kotagiri, Gudalur",
        "ஊட்டி (உதகமண்டலம்), குன்னூர், கோத்தகிரி, கூடலூர்",
        "Hotels & resorts, tea estates & factories, residential schools, hospitals, and local retail",
        "ஹோட்டல் & ரிசார்ட், தேயிலைத் தோட்டம் & தொழிற்சாலை, பள்ளிகள், மருத்துவமனைகள், கடைகள்",
        "Specify your hill town (Ooty, Coonoor, or Gudalur) and whether staff accommodation is needed for hospitality or school jobs.",
        "ஊட்டி, குன்னூர், கூடலூர் என உங்கள் ஊரையும், ஹோட்டல்/பள்ளிப் பணிக்குத் தங்கும் வசதி தேவையா எனவும் எழுதுங்கள்.",
        ("coimbatore", "erode", "tiruppur", "salem"),
    ),
    "perambalur": (
        "Perambalur town, Veppanthattai, Kunnam, Alathur",
        "பெரம்பலூர், வேப்பந்தட்டை, குன்னம், ஆலத்தூர்",
        "Agro-processing, retail, colleges & schools, healthcare, and Trichy-corridor jobs",
        "வேளாண் பதப்படுத்துதல், கடைகள், கல்லூரி & பள்ளிகள், மருத்துவம், திருச்சி வழித்தடப் பணிகள்",
        "Mention if you are looking locally in Perambalur town or open to commuting toward Trichy or Ariyalur.",
        "பெரம்பலூர் உள்ளூர் வேலையா அல்லது திருச்சி/அரியலூர் பகுதிக்கும் செல்ல முடியுமா எனக் குறிப்பிடுங்கள்.",
        ("tiruchirappalli", "ariyalur", "salem", "cuddalore"),
    ),
    "pudukkottai": (
        "Pudukkottai town, Aranthangi, Alangudi, Viralimalai, Illuppur",
        "புதுக்கோட்டை, அறந்தாங்கி, ஆலங்குடி, விராலிமலை, இலுப்பூர்",
        "SIDCO units, food & agro mills, retail, schools & colleges, clinics, and Viralimalai industrial belt",
        "சிட்கோ தொழிற்பேட்டை, வேளாண் ஆலைகள், கடைகள், கல்லூரிகள், விராலிமலை தொழிற்பகுதி",
        "Note if you can commute to Viralimalai industrial units or Pudukkottai town and list your practical trade or office skills.",
        "விராலிமலை தொழிற்பகுதி அல்லது புதுக்கோட்டை நகருக்குச் செல்ல முடியுமா என்பதை உங்கள் திறனுடன் எழுதுங்கள்.",
        ("tiruchirappalli", "thanjavur", "sivaganga", "ramanathapuram"),
    ),
    "ramanathapuram": (
        "Ramanathapuram town, Paramakudi, Rameswaram, Kamuthi, Mudukulathur",
        "இராமநாதபுரம், பரமக்குடி, இராமேஸ்வரம், கமுதி, முதுகுளத்தூர்",
        "Tourism & hotels (Rameswaram), fisheries & marine trade, solar power parks, retail, and schools",
        "சுற்றுலா & ஹோட்டல் (இராமேஸ்வரம்), மீன்வள வணிகம், சூரிய மின் பூங்காக்கள், கடைகள், பள்ளிகள்",
        "Name whether you are based near Ramnad, Paramakudi, or Rameswaram and mention electrical/solar, hospitality, or office skills.",
        "இராமநாதபுரம், பரமக்குடி, இராமேஸ்வரம் என உங்கள் பகுதியையும் ஹோட்டல்/சோலார்/அலுவலகத் திறனையும் எழுதுங்கள்.",
        ("sivaganga", "virudhunagar", "thoothukudi", "pudukkottai"),
    ),
    "ranipet": (
        "Ranipet SIPCOT, Walajapet, Arcot, Arakkonam, Sholinghur",
        "ராணிப்பேட்டை சிப்காட், வாலாஜாபேட்டை, ஆற்காடு, அரக்கோணம், சோளிங்கர்",
        "Leather & footwear exports, BHEL & heavy engineering, automotive ancillaries, ceramics, and chemicals",
        "தோல் & காலணி ஏற்றுமதி, BHEL & பொறியியல் ஆலைகள், ஆட்டோ உதிரிபாகம், செராமிக்ஸ்",
        "Mention ITI/diploma, QC, production supervision, or accounts skills and whether Ranipet SIPCOT or Arakkonam is reachable.",
        "ராணிப்பேட்டை சிப்காட் அல்லது அரக்கோணம் பகுதிக்குச் செல்ல முடியுமா, ITI/தரச் சோதனை/கணக்கு அனுபவம் உள்ளதா என எழுதுங்கள்.",
        ("vellore", "kanchipuram", "tiruvallur", "tiruvannamalai"),
    ),
    "salem": (
        "Hasthampatti, Fairlands, Salem Steel Plant, Omalur, Attur, Mettur, Sankari",
        "அஸ்தம்பட்டி, பேர்லேண்ட்ஸ், சேலம் உருக்காலை, ஓமலூர், ஆத்தூர், மேட்டூர், சங்ககிரி",
        "Steel & engineering, sago/agro mills, textiles, IT/ELCOT, hospitals, retail, and logistics",
        "உருக்கு & பொறியியல், ஜவ்வரிசி/வேளாண் ஆலைகள், ஜவுளி, IT/எல்காட், மருத்துவமனைகள், லாஜிஸ்டிக்ஸ்",
        "Specify your area (Salem city, Omalur, Attur, or Mettur) and whether you seek factory, hospital, IT, or shop/billing work.",
        "சேலம் நகர், ஓமலூர், ஆத்தூர், மேட்டூர் என உங்கள் பகுதியையும் தொழிற்சாலை/மருத்துவமனை/IT/கடை விருப்பத்தையும் எழுதுங்கள்.",
        ("namakkal", "erode", "dharmapuri", "kallakurichi"),
    ),
    "sivaganga": (
        "Karaikudi, Sivaganga town, Devakottai, Manamadurai, Tiruppathur",
        "காரைக்குடி, சிவகங்கை, தேவகோட்டை, மானாமதுரை, திருப்பத்தூர்",
        "Colleges & research institutes, banking/finance, retail, heritage tourism, and small industries",
        "கல்லூரிகள் & கல்வி நிறுவனங்கள், வங்கி/நிதி, கடைகள், பாரம்பரிய சுற்றுலா, சிறு தொழில்கள்",
        "Mention if you prefer Karaikudi, Sivaganga, or Manamadurai and include teaching, lab, accounts, or sales skills.",
        "காரைக்குடி, சிவகங்கை, மானாமதுரை ஆகியவற்றில் விருப்ப ஊரையும் ஆசிரியர்/கணக்கு/விற்பனைத் திறனையும் எழுதுங்கள்.",
        ("madurai", "pudukkottai", "ramanathapuram", "virudhunagar"),
    ),
    "tenkasi": (
        "Tenkasi town, Sankarankovil, Kadayanallur, Shencottai, Courtallam",
        "தென்காசி, சங்கரன்கோவில், கடையநல்லூர், செங்கோட்டை, குற்றாலம்",
        "Agro & spice trade, hospitality/tourism, spinning/weaving units, retail, hospitals, and schools",
        "வேளாண் வணிகம், சுற்றுலா/ஹோட்டல், நூற்பாலை/நெசவு, கடைகள், மருத்துவமனைகள், பள்ளிகள்",
        "State your town (Tenkasi, Sankarankovil, or Kadayanallur) and whether you want local office/retail jobs or remote IT work.",
        "தென்காசி, சங்கரன்கோவில், கடையநல்லூர் என உங்கள் ஊரையும் உள்ளூர்/ரிமோட் பணி விருப்பத்தையும் எழுதுங்கள்.",
        ("tirunelveli", "virudhunagar", "kanniyakumari", "thoothukudi"),
    ),
    "thanjavur": (
        "Thanjavur town, Kumbakonam, Pattukkottai, Orathanadu, Thiruvaiyaru",
        "தஞ்சாவூர், கும்பகோணம், பட்டுக்கோட்டை, ஒரத்தநாடு, திருவையாறு",
        "Colleges & universities, hospitals, retail & jewellery, tourism/hotels, and rice/agro mills",
        "கல்லூரிகள் & பல்கலைக்கழகங்கள், மருத்துவமனைகள், கடைகள் & நகை வணிகம், ஹோட்டல், அரிசி ஆலைகள்",
        "Mention if you are looking in Thanjavur, Kumbakonam, or Pattukkottai and specify teaching, nursing, accounts, or sales skills.",
        "தஞ்சாவூர், கும்பகோணம், பட்டுக்கோட்டை என உங்கள் பகுதியையும் கணக்கு/நர்சிங்/விற்பனைத் திறனையும் எழுதுங்கள்.",
        ("tiruvarur", "tiruchirappalli", "pudukkottai", "mayiladuthurai"),
    ),
    "theni": (
        "Theni town, Bodinayakanur, Periyakulam, Cumbum, Uthamapalayam",
        "தேனி, போடிநாயக்கனூர், பெரியகுளம், கம்பம், உத்தமபாளையம்",
        "Cardamom & agro trading, spinning mills, retail, hospitals, schools, and logistics",
        "ஏலக்காய் & வேளாண் வணிகம், நூற்பாலைகள், கடைகள், மருத்துவமனைகள், பள்ளிகள்",
        "Highlight billing/Tally, warehouse/agro-trading, sales, or clinic skills and name your nearest town in Theni district.",
        "பில்லிங்/Tally, வேளாண் வணிகம், விற்பனை அல்லது மருத்துவமனை அனுபவத்தை உங்கள் ஊருடன் எழுதுங்கள்.",
        ("madurai", "dindigul", "virudhunagar", "tiruppur"),
    ),
    "thoothukudi": (
        "Thoothukudi Port, SPIC Nagar, Kovilpatti, Tiruchendur, Kayalpattinam",
        "தூத்துக்குடி துறைமுகம், ஸ்பிக் நகர், கோவில்பட்டி, திருச்செந்தூர், காயல்பட்டினம்",
        "Port & shipping logistics, chemical/fertiliser & power plants, salt/food units, match/packaging, and retail",
        "துறைமுகம் & கப்பல் லாஜிஸ்டிக்ஸ், ரசாயன/மின் ஆலைகள், உணவு/உப்பு அலகுகள், கடைகள்",
        "Mention port/customs documentation, warehouse/logistics, safety/ITI, or accounting skills in Thoothukudi or Kovilpatti.",
        "துறைமுக/லாஜிஸ்டிக்ஸ் ஆவணப் பணி, ITI/பாதுகாப்பு அல்லது கணக்கு அனுபவத்தை தூத்துக்குடி/கோவில்பட்டி பகுதியுடன் எழுதுங்கள்.",
        ("tirunelveli", "virudhunagar", "ramanathapuram", "kanniyakumari"),
    ),
    "tiruchirappalli": (
        "Thuvakudi, BHEL, Thillai Nagar, Srirangam, Cantonment, Manapparai, Lalgudi",
        "துவாக்குடி, BHEL, தில்லை நகர், ஸ்ரீரங்கம், கன்டோன்மென்ட், மணப்பாறை, லால்குடி",
        "Heavy engineering & fabrication (BHEL ancillaries), IT/ELCOT, hospitals, colleges, and retail",
        "கனரகப் பொறியியல் (BHEL சார்ந்த அலகுகள்), IT/எல்காட், மருத்துவமனைகள், கல்லூரிகள், வணிகம்",
        "Specify whether you seek IT/BPO, mechanical/welding/CNC (Thuvakudi–BHEL belt), hospital, or office roles in Trichy.",
        "திருச்சி IT/BPO, துவாக்குடி–BHEL பொறியியல்/CNC, மருத்துவமனை அல்லது அலுவலகப் பணி எது தேவை என எழுதுங்கள்.",
        ("thanjavur", "karur", "pudukkottai", "perambalur"),
    ),
    "tirunelveli": (
        "Palayamkottai, Tirunelveli town, Gangaikondan SIPCOT, Valliyoor, Ambasamudram",
        "பாளையங்கோட்டை, திருநெல்வேலி, கங்கைகொண்டான் சிப்காட், வள்ளியூர், அம்பாசமுத்திரம்",
        "IT/ELCOT, solar & electronics manufacturing (Gangaikondan), hospitals, colleges, and retail",
        "IT/எல்காட், கங்கைகொண்டான் சிப்காட் சோலார்/எலக்ட்ரானிக்ஸ், மருத்துவமனைகள், கல்லூரிகள்",
        "Mention if you can commute to Gangaikondan SIPCOT or Palayamkottai and highlight engineering, IT, nursing, or accounts skills.",
        "கங்கைகொண்டான் சிப்காட் அல்லது பாளையங்கோட்டைக்குச் செல்ல முடியுமா, உங்கள் பொறியியல்/IT/நர்சிங் திறன் என்ன என எழுதுங்கள்.",
        ("thoothukudi", "tenkasi", "kanniyakumari", "virudhunagar"),
    ),
    "tirupathur": (
        "Tirupathur town, Ambur, Vaniyambadi, Jolarpettai, Natrampalli",
        "திருப்பத்தூர், ஆம்பூர், வாணியம்பாடி, ஜோலார்பேட்டை, நாட்டறம்பள்ளி",
        "Leather & shoe manufacturing exports (Ambur/Vaniyambadi), railway logistics, retail, and schools",
        "தோல் & காலணி ஏற்றுமதி (ஆம்பூர்/வாணியம்பாடி), ரயில்வே லாஜிஸ்டிக்ஸ், கடைகள், பள்ளிகள்",
        "Mention shoe/leather production, quality checking, export documentation, or office skills in Ambur, Vaniyambadi, or Tirupathur.",
        "ஆம்பூர்/வாணியம்பாடி காலணி தயாரிப்பு, தரச் சோதனை, ஏற்றுமதி ஆவணப் பணி அல்லது அலுவலக அனுபவத்தை எழுதுங்கள்.",
        ("vellore", "krishnagiri", "dharmapuri", "tiruvannamalai"),
    ),
    "tiruppur": (
        "Tiruppur town, Avinashi, Palladam, Udumalpet, Kangeyam, Dharapuram",
        "திருப்பூர், அவிநாசி, பல்லடம், உடுமலைப்பேட்டை, காங்கேயம், தாராபுரம்",
        "Knitwear & garment exports, spinning & dyeing units, quality checking, merchandising, and logistics",
        "பின்னலாடை & ஆடை ஏற்றுமதி, நூற்பாலை/சாய ஆலை, தரச் சோதனை, மெர்ச்சண்டைசிங், லாஜிஸ்டிக்ஸ்",
        "List exact garment skills (tailoring, cutting, checking, packing, merchandiser, or accounts) and confirm shift preferences. Get shift/overtime hours in writing from the mill, inspect hostels in person, and never pay upfront 'uniform' or 'guaranteed export job' fees.",
        "தையல், வெட்டு, செக்கிங், பேக்கிங், மெர்ச்சண்டைசிங் அல்லது கணக்குத் திறனையும் ஷிப்ட் விருப்பத்தையும் எழுதுங்கள். ஓவர்டைம் நேரத்தை நிறுவனத்திடம் எழுத்துப்படி பெறுங்கள்; 'சீருடைத் தொகை' அல்லது 'உத்தரவாத ஏற்றுமதி வேலை' என முன்பணம் கேட்பதைத் தவிருங்கள்.",
        ("coimbatore", "erode", "dindigul", "karur"),
    ),
    "tiruvallur": (
        "Avadi, Gummidipoondi SIPCOT, Ponneri, Tiruvallur town, Poonamallee, Sri City border",
        "ஆவடி, கும்மிடிப்பூண்டி சிப்காட், பொன்னேரி, திருவள்ளூர், பூந்தமல்லி, ஸ்ரீ சிட்டி எல்லை",
        "Automobile & heavy engineering, industrial warehouses & logistics, electronics, and hospitals",
        "ஆட்டோமொபைல் & கனரகப் பொறியியல், கிடங்கு & லாஜிஸ்டிக்ஸ், எலக்ட்ரானிக்ஸ், மருத்துவமனைகள்",
        "Name your commute corridor (Avadi–Poonamallee or Gummidipoondi–Ponneri) and list warehouse, ITI/diploma, or office skills.",
        "ஆவடி–பூந்தமல்லி அல்லது கும்மிடிப்பூண்டி–பொன்னேரி பகுதியையும் கிடங்கு/ITI/அலுவலகத் திறனையும் குறிப்பிடுங்கள்.",
        ("chennai", "kanchipuram", "ranipet", "chengalpattu"),
    ),
    "tiruvannamalai": (
        "Tiruvannamalai town, Cheyyar SIPCOT, Arani, Polur, Vandavasi",
        "திருவண்ணாமலை, செய்யாறு சிப்காட், ஆரணி, போளூர், வந்தவாசி",
        "Footwear & industrial units (Cheyyar SIPCOT), silk weaving (Arani), hospitality, retail, and clinics",
        "செய்யாறு சிப்காட் காலணி/தொழிற்சாலைகள், ஆரணி பட்டு நெசவு, ஹோட்டல், கடைகள், கிளினிக்குகள்",
        "Specify if you can work at Cheyyar SIPCOT or Tiruvannamalai/Arani town, and whether shift work or transport is needed.",
        "செய்யாறு சிப்காட் அல்லது திருவண்ணாமலை/ஆரணி நகரப் பணியா, ஷிப்ட்/பேருந்து வசதி தேவையா என எழுதுங்கள்.",
        ("vellore", "ranipet", "viluppuram", "kallakurichi"),
    ),
    "tiruvarur": (
        "Tiruvarur town, Mannargudi, Thiruthuraipoondi, Nannilam, Needamangalam",
        "திருவாரூர், மன்னார்குடி, திருத்துறைப்பூண்டி, நன்னிலம், நீடாமங்கலம்",
        "Rice & agro mills, retail, banking & cooperative services, schools, colleges, and clinics",
        "அரிசி & வேளாண் ஆலைகள், கடைகள், வங்கி/கூட்டுறவு, பள்ளி/கல்லூரிகள், மருத்துவம்",
        "Mention your town (Tiruvarur, Mannargudi, or Thiruthuraipoondi) and skills like Tally, computer operator, sales, or teaching.",
        "திருவாரூர், மன்னார்குடி, திருத்துறைப்பூண்டி என உங்கள் ஊரையும் Tally, கணினி, விற்பனை அல்லது ஆசிரியர் திறனையும் எழுதுங்கள்.",
        ("thanjavur", "nagapattinam", "mayiladuthurai", "pudukkottai"),
    ),
    "vellore": (
        "Katpadi, Vellore town, Gudiyatham, Sathuvachari, Bagayam",
        "காட்பாடி, வேலூர், குடியாத்தம், சத்துவாச்சாரி, பாகாயம்",
        "Hospitals & allied healthcare (CMC area), colleges & universities (VIT belt), retail, and IT/office support",
        "மருத்துவமனைகள் & நர்சிங், கல்லூரிகள் (காட்பாடி/VIT பகுதி), கடைகள், அலுவலகம் & IT ஆதரவு",
        "Highlight healthcare, lab tech, front-office, college admin, or IT/BPO skills and note whether you prefer Vellore town or Katpadi.",
        "மருத்துவமனை, ஆய்வகம், முன்பக்க அலுவலகம், கல்லூரி அல்லது IT ஆதரவுத் திறனை வேலூர்/காட்பாடி பகுதியுடன் எழுதுங்கள்.",
        ("ranipet", "tirupathur", "tiruvannamalai", "kanchipuram"),
    ),
    "viluppuram": (
        "Viluppuram town, Tindivanam, Gingee, Vikravandi, Vanur (Puducherry border)",
        "விழுப்புரம், திண்டிவனம், செஞ்சி, விக்கிரவாண்டி, வானூர் (புதுச்சேரி எல்லை)",
        "Highway logistics, agro & sugar mills, retail, schools/colleges, and Puducherry-corridor industries",
        "நெடுஞ்சாலை லாஜிஸ்டிக்ஸ், வேளாண் ஆலைகள், கடைகள், கல்லூரிகள், புதுச்சேரி எல்லைத் தொழிற்சாலைகள்",
        "Note if you can commute to Tindivanam, Viluppuram town, or the Puducherry border industrial estates.",
        "விழுப்புரம், திண்டிவனம் அல்லது புதுச்சேரி எல்லைத் தொழிற்பேட்டைகளுக்குச் செல்ல முடியுமா என எழுதுங்கள்.",
        ("cuddalore", "chengalpattu", "kallakurichi", "tiruvannamalai"),
    ),
    "virudhunagar": (
        "Sivakasi, Virudhunagar town, Rajapalayam, Sattur, Aruppukkottai",
        "சிவகாசி, விருதுநகர், இராஜபாளையம், சாத்தூர், அருப்புக்கோட்டை",
        "Printing & packaging (Sivakasi), spinning & surgical cotton mills (Rajapalayam), wholesale spice/oil trade, and retail",
        "அச்சு & பேக்கேஜிங் (சிவகாசி), நூற்பாலை & மருத்துவப் பஞ்சு (இராஜபாளையம்), மொத்த வணிகம், கடைகள்",
        "Specify your hub (Sivakasi, Rajapalayam, or Virudhunagar) and mention printing/DTP, mill supervision, billing, or dispatch skills.",
        "சிவகாசி, இராஜபாளையம், விருதுநகர் என உங்கள் பகுதியையும் அச்சு/DTP, ஆலை, பில்லிங் அல்லது டிஸ்பேட்ச் திறனையும் எழுதுங்கள்.",
        ("madurai", "thoothukudi", "tirunelveli", "tenkasi"),
    ),
}


def district_label(slug, lang="en"):
    raw = str(District(slug).label)
    en, ta = raw.split(" / ", 1)
    return ta if lang == "ta" else en


def _short_list(csv_text, limit=3):
    parts = [part.strip() for part in csv_text.split(",") if part.strip()]
    return ", ".join(parts[:limit])


def _lc_lead(phrase):
    """Lowercase only a sentence-initial normal word, preserving acronyms like IT, EV, BPO, SIDCO."""
    text = (phrase or "").strip()
    if len(text) >= 2 and text[0].isupper() and text[1].islower():
        return text[0].lower() + text[1:]
    return text


def _district_meta_desc(name_en, name_ta, hubs_en, hubs_ta, sectors_en, sectors_ta, lang):
    if lang == "ta":
        candidates = (
            f"{name_ta} ({_short_list(hubs_ta, 3)}) வேலை தேடுகிறீர்களா? {_short_list(sectors_ta, 2)} வேலைத் தேவைகளை வேலைPechu-இல் இலவசமாகப் பதிவிடுங்கள்.",
            f"{name_ta} ({_short_list(hubs_ta, 2)}) வேலை தேடுகிறீர்களா? {_short_list(sectors_ta, 2)} வேலைத் தேவைகளை இலவசமாகப் பதிவிடுங்கள்.",
            f"{name_ta} ({_short_list(hubs_ta, 2)}) வேலை தேடுகிறீர்களா? {_short_list(sectors_ta, 1)} உள்ளிட்ட வேலைத் தேவைகளை வேலைPechu-இல் இலவசமாகப் பதிவிடுங்கள்.",
            f"{name_ta} ({_short_list(hubs_ta, 2)}) மாவட்டத்தில் வேலை தேடுகிறீர்களா? உங்கள் வேலைத் தேவையை வேலைPechu-இல் இலவசமாகப் பதிவிட்டுப் பொதுப் பதில் பெறுங்கள்.",
        )
        for text in candidates:
            if len(text) <= 160:
                return text
        return candidates[-1]
    sec2 = _lc_lead(_short_list(sectors_en, 2))
    sec1 = _lc_lead(_short_list(sectors_en, 1))
    candidates = (
        f"Jobs in {name_en} ({_short_list(hubs_en, 3)}): post free job requests in {sec2} & more and get public replies on வேலைPechu.",
        f"Jobs in {name_en} ({_short_list(hubs_en, 2)}): post free job requests in {sec2} and get public replies on வேலைPechu.",
        f"Jobs in {name_en} ({_short_list(hubs_en, 2)}): post free job requests in {sec1} & local roles on வேலைPechu.",
        f"Looking for a job in {name_en} ({_short_list(hubs_en, 2)})? Post your job request and get public replies for free on வேலைPechu.",
    )
    for text in candidates:
        if len(text) <= 160:
            return text
    return candidates[-1]


def get_district_info(slug, lang="en"):
    if slug not in _DETAILS:
        return None
    hubs_en, hubs_ta, sectors_en, sectors_ta, tip_en, tip_ta, nearby = _DETAILS[slug]
    en_name = district_label(slug, "en")
    ta_name = district_label(slug, "ta")
    meta_desc_en = _district_meta_desc(en_name, ta_name, hubs_en, hubs_ta, sectors_en, sectors_ta, "en")
    meta_desc_ta = _district_meta_desc(en_name, ta_name, hubs_en, hubs_ta, sectors_en, sectors_ta, "ta")
    return {
        "slug": slug,
        "name_en": en_name,
        "name_ta": ta_name,
        "name": ta_name if lang == "ta" else en_name,
        "hubs": hubs_ta if lang == "ta" else hubs_en,
        "hubs_en": hubs_en,
        "sectors": sectors_ta if lang == "ta" else sectors_en,
        "sectors_en": sectors_en,
        "tip": tip_ta if lang == "ta" else tip_en,
        "meta_desc": meta_desc_ta if lang == "ta" else meta_desc_en,
        "meta_desc_en": meta_desc_en,
        "meta_desc_ta": meta_desc_ta,
        "nearby": [
            {"slug": nb, "name": district_label(nb, lang)}
            for nb in nearby
            if nb in _DETAILS
        ],
    }


def all_districts(lang="en"):
    return [get_district_info(slug, lang) for slug, _label in District.choices]
