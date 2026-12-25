import urllib.request
import urllib.parse
import json

# あなたのntfyトピック名
NTFY_TOPIC = "Zendaman0929"

# 豊川市の座標
LAT = 34.8270
LON = 137.3767

def get_random_trivia_ja():
    try:
        # 1. ランダムな英語の雑学を取得
        req_t = urllib.request.Request(
            "https://uselessfacts.jsph.pl/api/v2/facts/random?language=en",
            headers={"User-Agent": "weather-bot"}
        )
        with urllib.request.urlopen(req_t, timeout=10) as res:
            t_data = json.loads(res.read().decode())
            en_text = t_data["text"]

        # 2. 無料翻訳APIで日本語に翻訳
        encoded = urllib.parse.quote(en_text)
        trans_url = f"https://api.mymemory.translated.net/get?q={encoded}&langpair=en|ja"
        with urllib.request.urlopen(trans_url, timeout=10) as res:
            tr_data = json.loads(res.read().decode())
            ja_text = tr_data["responseData"]["translatedText"]

        return ja_text
    except Exception:
        return "今日もいい一日にしましょう！"

# Open-Meteoから天気データを取得
url = (
    f"https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}"
    f"&current=temperature_2m,weather_code,cloud_cover"
    f"&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
    f"&timezone=Asia%2FTokyo"
)
with urllib.request.urlopen(url) as res:
    data = json.loads(res.read().decode())

current = data["current"]
daily = data["daily"]

temp = current["temperature_2m"]
cloud = current["cloud_cover"]
wcode = current["weather_code"]
temp_max = daily["temperature_2m_max"][0]
temp_min = daily["temperature_2m_min"][0]
rain_prob = daily["precipitation_probability_max"][0]

def get_weather_text(code):
    if code == 0:
        return "快晴"
    elif code in (1, 2):
        return "晴れ"
    elif code == 3:
        return "くもり"
    elif code in (45, 48):
        return "霧"
    elif 51 <= code <= 67 or 80 <= code <= 82:
        return "雨"
    elif 71 <= code <= 77 or code in (85, 86):
        return "雪"
    elif 95 <= code <= 99:
        return "雷雨"
    return f"天気コード: {code}"

weather_text = get_weather_text(wcode)
umbrella = "傘を持っていこう！" if rain_prob >= 40 else "傘はたぶん不要です"
trivia = get_random_trivia_ja()

# 送るメッセージ（絵文字なし）
message = (
    f"今の天気：{weather_text}\n"
    f"今の気温：{temp}℃（雲量：{cloud}%）\n"
    f"最高：{temp_max}℃ / 最低：{temp_min}℃\n"
    f"今日の降水確率：{rain_prob}%（{umbrella}）\n"
    f"今日の雑学：{trivia}"
)

# ntfyへJSON形式で送信
payload = {
    "topic": NTFY_TOPIC,
    "title": "豊川市の天気",
    "message": message
}

req = urllib.request.Request(
    "https://ntfy.sh/",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)
with urllib.request.urlopen(req) as res:
    print("ntfyへ天気を送信しました！")