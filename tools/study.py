"""Агент «Разбор лидеров»: берёт 15 самых сильных залётов нашей ниши и смотрит изнутри: длина, число роликов канала, что пишут зрители.
Бесплатный YouTube API, токены Claude не тратит. Пишет scout/study.md"""
import json, glob, re, os, urllib.request, urllib.parse, datetime as dt
K = os.environ["YT_API_KEY"].strip(); A = "https://www.googleapis.com/youtube/v3/"
def get(p, **k):
    k["key"] = K
    return json.load(urllib.request.urlopen(A + p + "?" + urllib.parse.urlencode(k), timeout=30))
S = {}
for f in sorted(glob.glob("scout/2026-*.json") + glob.glob("scout/2027-*.json"))[-3:]:
    for r in json.load(open(f)): S[r["id"]] = r
rows = [r for r in S.values() if re.search(r"what if|how (long|high|big|fast|deep)|what happens|would happen", r["title"].lower())]
rows = sorted(rows, key=lambda r: -r["ratio"])[:15]
V = {v["id"]: v for v in get("videos", part="snippet,contentDetails,statistics", id=",".join(r["id"] for r in rows))["items"]}
C = {c["id"]: c for c in get("channels", part="statistics,snippet", id=",".join({v["snippet"]["channelId"] for v in V.values()}))["items"]}
out = ["# Лидеры ниши изнутри", ""]
try: from youtube_transcript_api import YouTubeTranscriptApi as T
except Exception: T = None
for r in rows:
    v = V.get(r["id"]); 
    if not v: continue
    d = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"]["duration"]); sec = int(d[1] or 0) * 60 + int(d[2] or 0)
    c = C[v["snippet"]["channelId"]]; s = v["statistics"]
    out += [f"## {v['snippet']['title']}", f"https://youtube.com/shorts/{r['id']}  ·  {int(s['viewCount']):,} просмотров · {sec} сек · {c['snippet']['title']}: {int(c['statistics'].get('subscriberCount',0)):,} подп., {c['statistics']['videoCount']} роликов, создан {c['snippet']['publishedAt'][:10]}",
            "описание: " + v["snippet"].get("description", "")[:200].replace("\n", " ")]
    try:
        for t in get("commentThreads", part="snippet", videoId=r["id"], maxResults=6, order="relevance")["items"]:
            q = t["snippet"]["topLevelComment"]["snippet"]; out.append(f"- ({q['likeCount']}👍) {q['textOriginal'][:140]}".replace("\n", " "))
    except Exception as e: out.append("- комментарии закрыты")
    if T:
        try: out.append("ТЕКСТ: " + " ".join(x.text for x in T().fetch(r["id"], languages=["en"]))[:1500].replace("\n", " "))
        except Exception as e: out.append("текст недоступен: " + type(e).__name__)
    out.append("")
open("scout/study.md", "w").write("\n".join(out)); print("\n".join(out))
