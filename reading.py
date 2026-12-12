"""명리 계산과 서버 측 Gemini 해석."""
import json
from datetime import date, datetime, timedelta, timezone
from urllib.request import Request, urlopen

from lunar_python import Solar


def today_korea():
    return datetime.now(timezone(timedelta(hours=9))).date()


def pillars(day):
    return Solar.fromYmdHms(day.year, day.month, day.day, 11, 0, 0).getLunar().getEightChar()


def calculate(birthday, partner, today=None):
    current = today or today_korea()
    if not isinstance(birthday, date) or not date(1900, 1, 1) <= birthday <= current:
        raise ValueError("양력 생년월일을 확인해 주세요.")
    if partner not in ("man", "woman"):
        raise ValueError("만나고 싶은 인연을 선택해 주세요.")
    natal = pillars(birthday)
    branches = "子丑寅卯辰巳午未申酉戌亥"
    target = "丑子亥戌酉申未午巳辰卯寅"[branches.index(natal.getDay()[1])]
    reference = current
    for _ in range(13):
        month = pillars(reference).getMonth()
        if month[1] == target:
            break
        solar = Solar.fromYmdHms(reference.year, reference.month, reference.day, 11, 0, 0)
        term = solar.getLunar().getNextJie().getSolar()
        reference = date(term.getYear(), term.getMonth(), term.getDay()) + timedelta(days=1)
    else:
        raise ValueError("만남의 시기를 계산하지 못했어요.")
    index = "甲乙丙丁戊己庚辛壬癸".index(month[0]) // 2
    people = [
        "새로운 취미를 즐기고 먼저 말을 건네는 사람",
        "웃음이 많고 작은 성취도 함께 기뻐하는 사람",
        "약속을 소중히 여기고 이야기를 차분히 들어주는 사람",
        "취향이 뚜렷하고 작은 변화도 잘 알아보는 사람",
        "호기심이 깊고 대화를 편안하게 이어가는 사람",
    ]
    scenes = ["같은 관심사로 모인 작은 수업", "함께 준비하는 모임", "단골 공간에서의 재회",
              "취향을 나누는 전시", "책이나 음악을 나누는 자리"]
    label = "남자친구" if partner == "man" else "여자친구"
    return {
        "period": f"{reference.year}년 {reference.month}월 무렵",
        "chart": [natal.getYear(), natal.getMonth(), natal.getDay()],
        "month": month, "partner": partner,
        "person": f"{people[index]}와 {label}로 가까워지는 모습을 그려볼 수 있어요.",
        "scene": f"{scenes[index]}에서 자연스럽게 말을 건네 보세요.",
        "basis": f"일지 {natal.getDay()[1]}와 월지 {target}가 육합을 이루는 달이에요. 월간의 {'목화토금수'[index]} 기운을 상대의 분위기로 풀었어요.",
    }


def interpret(base, key="", model="gemini-3.5-flash"):
    result = dict(base, source="기본 명리 풀이")
    if not key:
        return result
    prompt = (
        "친절한 한국어 연애 명리 해설. 제공된 시기와 간지를 유지하고 일지 육합과 월간의 오행을 바탕으로 "
        "선택한 연인(man 남자친구, woman 여자친구)의 성향, 만남의 상황, 명리 근거를 각각 1~2문장으로 표현하세요. "
        "미래는 가능성으로 표현하고 시주를 추정하지 마세요. "
    )
    payload = {
        "contents": [{"parts": [{"text": prompt + json.dumps(base, ensure_ascii=False)}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": {
                "type": "OBJECT",
                "properties": {name: {"type": "STRING"} for name in ("person", "scene", "basis")},
                "required": ["person", "scene", "basis"],
            },
        },
    }
    try:
        from urllib.parse import quote
        request = Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{quote(model, safe='')}:generateContent",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json", "x-goog-api-key": key},
            method="POST",
        )
        with urlopen(request, timeout=25) as response:
            body = json.load(response)
        parts = body["candidates"][0]["content"]["parts"]
        content = json.loads("".join(p.get("text", "") for p in parts if not p.get("thought")))
        for name in ("person", "scene", "basis"):
            if not isinstance(content.get(name), str) or not content[name].strip():
                raise ValueError("Invalid response")
        result.update({name: content[name] for name in ("person", "scene", "basis")})
        result["source"] = "Gemini 명리 풀이"
    except Exception:
        result["source"] = "기본 명리 풀이 · Gemini 일시 연결 실패"
    return result
