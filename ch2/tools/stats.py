"""Агент «Счётчик»: открытая статистика канала, бесплатно. -> ch2/reports/stats.md"""
import json,os,urllib.parse,urllib.request,datetime as dt,sys
KEY=(os.environ.get("YT_API_KEY") or "").strip();C=json.load(open("ch2/channel.json"));g=lambda p,**k:json.load(urllib.request.urlopen("https://www.googleapis.com/youtube/v3/"+p+"?"+urllib.parse.urlencode({**k,"key":KEY}),timeout=30))
r=g("channels",part="snippet,statistics,contentDetails",**({"id":C["channelId"]} if C["channelId"] else {"forHandle":C["handle"]})).get("items")
if not r:print("канала пока нет");sys.exit()
c=r[0];up=c["contentDetails"]["relatedPlaylists"]["uploads"];ids=[]
try:ids=[i["contentDetails"]["videoId"] for i in g("playlistItems",part="contentDetails",playlistId=up,maxResults=50)["items"]]
except Exception:pass
V=g("videos",part="snippet,statistics,contentDetails",id=",".join(ids))["items"] if ids else [];L=[f"# {c['snippet']['title']} ({dt.date.today()})",f"Подписчики {c['statistics'].get('subscriberCount')}, просмотры {c['statistics']['viewCount']}","","| дата | просмотры | лайки | комментарии | ролик |","|---|---|---|---|---|"]
L+=[f"| {v['snippet']['publishedAt'][:10]} | {v['statistics'].get('viewCount',0)} | {v['statistics'].get('likeCount',0)} | {v['statistics'].get('commentCount',0)} | [{v['snippet']['title']}](https://youtu.be/{v['id']}) |" for v in V];open("ch2/reports/stats.md","w").write("\n".join(L)+"\n");print("\n".join(L))
