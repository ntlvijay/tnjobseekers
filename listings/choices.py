"""Official Tamil Nadu district names and listing choices."""

from django.db import models


class District(models.TextChoices):
    ARIYALUR = "ariyalur", "Ariyalur / அரியலூர்"
    CHENGALPATTU = "chengalpattu", "Chengalpattu / செங்கல்பட்டு"
    CHENNAI = "chennai", "Chennai / சென்னை"
    COIMBATORE = "coimbatore", "Coimbatore / கோயம்புத்தூர்"
    CUDDALORE = "cuddalore", "Cuddalore / கடலூர்"
    DHARMAPURI = "dharmapuri", "Dharmapuri / தருமபுரி"
    DINDIGUL = "dindigul", "Dindigul / திண்டுக்கல்"
    ERODE = "erode", "Erode / ஈரோடு"
    KALLAKURICHI = "kallakurichi", "Kallakurichi / கள்ளக்குறிச்சி"
    KANCHIPURAM = "kanchipuram", "Kanchipuram / காஞ்சிபுரம்"
    KANNIYAKUMARI = "kanniyakumari", "Kanniyakumari / கன்னியாகுமரி"
    KARUR = "karur", "Karur / கரூர்"
    KRISHNAGIRI = "krishnagiri", "Krishnagiri / கிருஷ்ணகிரி"
    MADURAI = "madurai", "Madurai / மதுரை"
    MAYILADUTHURAI = "mayiladuthurai", "Mayiladuthurai / மயிலாடுதுறை"
    NAGAPATTINAM = "nagapattinam", "Nagapattinam / நாகப்பட்டினம்"
    NAMAKKAL = "namakkal", "Namakkal / நாமக்கல்"
    NILGIRIS = "nilgiris", "Nilgiris / நீலகிரி"
    PERAMBALUR = "perambalur", "Perambalur / பெரம்பலூர்"
    PUDUKKOTTAI = "pudukkottai", "Pudukkottai / புதுக்கோட்டை"
    RAMANATHAPURAM = "ramanathapuram", "Ramanathapuram / இராமநாதபுரம்"
    RANIPET = "ranipet", "Ranipet / ராணிப்பேட்டை"
    SALEM = "salem", "Salem / சேலம்"
    SIVAGANGA = "sivaganga", "Sivaganga / சிவகங்கை"
    TENKASI = "tenkasi", "Tenkasi / தென்காசி"
    THANJAVUR = "thanjavur", "Thanjavur / தஞ்சாவூர்"
    THENI = "theni", "Theni / தேனி"
    THOOTHUKUDI = "thoothukudi", "Thoothukudi / தூத்துக்குடி"
    TIRUCHIRAPPALLI = "tiruchirappalli", "Tiruchirappalli / திருச்சிராப்பள்ளி"
    TIRUNELVELI = "tirunelveli", "Tirunelveli / திருநெல்வேலி"
    TIRUPATHUR = "tirupathur", "Tirupathur / திருப்பத்தூர்"
    TIRUPPUR = "tiruppur", "Tiruppur / திருப்பூர்"
    TIRUVALLUR = "tiruvallur", "Tiruvallur / திருவள்ளூர்"
    TIRUVANNAMALAI = "tiruvannamalai", "Tiruvannamalai / திருவண்ணாமலை"
    TIRUVARUR = "tiruvarur", "Tiruvarur / திருவாரூர்"
    VELLORE = "vellore", "Vellore / வேலூர்"
    VILUPPURAM = "viluppuram", "Viluppuram / விழுப்புரம்"
    VIRUDHUNAGAR = "virudhunagar", "Virudhunagar / விருதுநகர்"


class Category(models.TextChoices):
    IT = "it", "IT / தகவல் தொழில்நுட்பம்"
    BPO = "bpo", "BPO / வாடிக்கையாளர் சேவை & BPO"
    HOSPITAL = "hospital", "Hospital / மருத்துவம் & நலம்"
    SHOP = "shop", "Shop / விற்பனை & சில்லறை வணிகம்"
    FACTORY = "factory", "Factory / உற்பத்தி & தொழிற்சாலை"
    GOVERNMENT = "government", "Government / அரசுப் பணிகள்"
    OTHER = "other", "Other / பிற துறைகள்"


class ListingType(models.TextChoices):
    WALK_IN = "walk_in", "Walk-in / நேரடி நேர்காணல்"
    CAREER_PAGE = "career_page", "Career page / நிறுவன பணிப்பக்கம்"
