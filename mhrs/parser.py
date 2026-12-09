"""Türkçe, tek mesajlı randevu komutları. Klinik triyaj yapmaz."""
import re
import unicodedata
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Istanbul")
DEPARTMENTS = {
    "Dahiliye": ["dahiliye", "ic hastaliklari"],
    "Kardiyoloji": ["kardiyoloji"],
    "Dermatoloji": ["dermatoloji", "cildiye"],
    "Ortopedi ve Travmatoloji": ["ortopedi", "travmatoloji"],
    "Kulak Burun Boğaz": ["kulak burun bogaz", "kbb"],
    "Göz Hastalıkları": ["goz hastaliklari", "goz"],
    "Çocuk Sağlığı ve Hastalıkları": ["cocuk sagligi", "cocuk hastaliklari", "pediatri"],
    "Nöroloji": ["noroloji"],
    "Üroloji": ["uroloji"],
    "Kadın Hastalıkları ve Doğum": ["kadin hastaliklari", "kadin dogum"],
    "Psikiyatri": ["psikiyatri"],
}
MONTHS = "ocak subat mart nisan mayis haziran temmuz agustos eylul ekim kasim aralik".split()


def normalize(text):
    text = text.replace("İ", "i").replace("ı", "i").lower()
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def parse(message, now=None):
    now = (now or datetime.now(TZ)).astimezone(TZ)
    text = normalize(message)
    result = {"intent": "unknown", "department": None, "date": None,
              "time": None, "appointment_id": None, "errors": []}
    # Negated and mixed actions never cause a write.
    if re.search(r"\b(?:istemiyorum|istemedim|istemem|istemeyecegim|vazgectim|demedim|demiyorum|almadim|almayacagim|almiyorum|alma|almayin)\b|iptal\s+(?:etme(?:yin|yiniz)?|etmedim|etmiyorum|etmeyecegim|etmeden|edilmesin)\b|silme(?:yin|yiniz)?\b", text):
        result["errors"].append("negated_intent")
        return result
    if re.search(r"\b(?:desem|dersem|edersem|etsem|edilirse|istersem|yazarsam)\b|\bne (?:demek|anlama)\b", text):
        result["errors"].append("non_action_intent")
        return result
    cancel = bool(re.search(
        r"\biptal\s+(?:et|edin|ediniz|eder misin(?:iz)?|edebilir misin(?:iz)?|etmek istiyorum|edilmesini istiyorum|edilsin)\b"
        r"|\biptal(?:\s+lutfen)?[.!]?$|\b(?:vazgeciyorum|gelemeyecegim)\b"
        r"|\brandevu\w*\s+(?:sil|silin|siliniz|silmek istiyorum)\b", text))
    book = bool(re.search(r"randevu.{0,35}\b(almak|alabilir\w*|ali[rym]\w*|al|istiyorum|olustur\w*|ayir\w*|ayirt\w*)\b|(?:almak|istiyorum).{0,20}randevu", text))
    if cancel and book:
        result["errors"].append("ambiguous_intent")
        return result
    result["intent"] = "cancel" if cancel else "book" if book else "unknown"
    identifiers = re.findall(r"\bMHRS-[A-F0-9]{12}\b", message, re.I)
    if len(set(x.upper() for x in identifiers)) > 1:
        result["errors"].append("ambiguous_appointment")
    elif identifiers:
        result["appointment_id"] = identifiers[0].upper()
    departments = [name for name, aliases in DEPARTMENTS.items()
                   if any(re.search(r"\b" + re.escape(alias) + r"(?=\b|['’]|(?:den|dan|ye|ya|de|da)\b)", text) for alias in aliases)]
    if len(departments) == 1:
        result["department"] = departments[0]
    elif len(departments) > 1:
        result["errors"].append("ambiguous_department")
    dates = []
    scrubbed = text
    patterns = [
        (r"\b(\d{4})-(\d{2})-(\d{2})\b", lambda m: (int(m[1]), int(m[2]), int(m[3]))),
        (r"\b(\d{1,2})[./](\d{1,2})[./](\d{4})\b", lambda m: (int(m[3]), int(m[2]), int(m[1]))),
        (r"\b(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(\d{4})\b", lambda m: (int(m[3]), MONTHS.index(m[2]) + 1, int(m[1]))),
    ]
    for pattern, parts in patterns:
        for match in re.finditer(pattern, text):
            try:
                dates.append(datetime(*parts(match), tzinfo=TZ).date())
            except ValueError:
                result["errors"].append("invalid_date")
            scrubbed = scrubbed.replace(match[0], " ")
    for phrase, days in [("bugun", 0), ("yarin", 1), ("obur gun", 2)]:
        if re.search(r"\b" + phrase + r"\b", text):
            dates.append((now + timedelta(days=days)).date())
    if len(set(dates)) == 1:
        result["date"] = dates[0].isoformat()
    elif len(set(dates)) > 1:
        result["errors"].append("ambiguous_date")
    times = []
    remaining_times = scrubbed
    for match in re.finditer(r"\b(?:(sabah|ogleden sonra|aksam)\s+)?(?:saat\s+)?(\d{1,2})[:.](\d{2})(?!\d)", scrubbed):
        hour = int(match[2])
        if match[1] in ('ogleden sonra', 'aksam') and 1 <= hour < 12:
            hour += 12
        times.append((hour, int(match[3])))
        remaining_times = remaining_times.replace(match[0], " ")
    # 'saat 14', '14'te', 'öğleden sonra 2' are also supported.
    short_times = (r"\b(?:(?P<period>sabah|ogleden sonra|aksam)\s+(?:saat\s+)?(?P<period_hour>\d{1,2})(?![\d:.])"
                   r"|saat\s+(?P<clock_hour>\d{1,2})(?![\d:.])"
                   r"|(?P<suffix_hour>\d{1,2})['’](?:te|ta|de|da))\b")
    for match in re.finditer(short_times, remaining_times):
        hour = int(match['period_hour'] or match['clock_hour'] or match['suffix_hour'])
        if match['period'] in ('ogleden sonra', 'aksam') and 1 <= hour < 12:
            hour += 12
        times.append((hour, 0))
    if any(h > 23 or m > 59 for h, m in times):
        result["errors"].append("invalid_time")
    elif len(set(times)) == 1:
        result["time"] = "%02d:%02d" % times[0]
    elif len(set(times)) > 1:
        result["errors"].append("ambiguous_time")
    return result
