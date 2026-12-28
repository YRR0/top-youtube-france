import json, os, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

KEY = os.environ["YOUTUBE_API_KEY"]

def api(path, **params):
    url = f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode({**params, "key": KEY})
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)

# lecture du fichier
handles = [l.split()[0] for l in open("chaines.txt", encoding="utf-8") if l.startswith(("@", "UC"))]

# appel "channels"
channels = []
for h in dict.fromkeys(handles):
    items = api("channels", part="snippet,statistics,contentDetails",
                **({"id": h} if h.startswith("UC") else {"forHandle": h})).get("items")
    if not items:
        print("Introuvable :", h)
        continue
    c = items[0]
    if c["snippet"]["title"].lower().startswith("bfm"):
        print("Exclue :", c["snippet"]["title"])
        continue
    channels.append({
        "nom": c["snippet"]["title"],
        "url": "https://www.youtube.com/channel/" + c["id"],
        "avatar": c["snippet"]["thumbnails"]["medium"]["url"],
        "abonnes": int(c["statistics"].get("subscriberCount", 0)),
        "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"],
    })

# classement (évite les doublons)
top = sorted({c["url"]: c for c in channels}.values(), key=lambda c: -c["abonnes"])[:100]
# 1 Film & Animation, 10 Musique, 20 Gaming, 22 People & Blogs, 23 Humour, 24 Divertissement, 26 Howto & Style
CATEGORIES = {"1", "10", "20", "22", "23", "24", "26"}
limite = datetime.now(timezone.utc) - timedelta(hours=48)
videos = []
for c in top:
    try:
        items = api("playlistItems", part="snippet,contentDetails", playlistId="UULF" + c.pop("uploads")[2:], maxResults=5)["items"]
    except Exception as e:
        print("Erreur", c["nom"], type(e).__name__)
        continue
    for v in items:
        date = v["contentDetails"].get("videoPublishedAt")
        if date and datetime.fromisoformat(date.replace("Z", "+00:00")) >= limite:
            videos.append({
                "id": v["contentDetails"]["videoId"],
                "titre": v["snippet"]["title"],
                "chaine": c["nom"],
                "date": date,
                "url": "https://www.youtube.com/watch?v=" + v["contentDetails"]["videoId"],
                "image": v["snippet"]["thumbnails"].get("medium", {}).get("url", ""),
            })

categories = {}
for i in range(0, len(videos), 50):
    try:
        lots = api("videos", part="snippet", id=",".join(v["id"] for v in videos[i:i+50])).get("items", [])
    except Exception as e:
        print("Erreur catégories", type(e).__name__)
        continue
    for it in lots:
        categories[it["id"]] = it["snippet"].get("categoryId")

videos = [v for v in videos if categories.get(v["id"]) in CATEGORIES]
for v in videos:
    v.pop("id")

videos.sort(key=lambda v: v["date"], reverse=True)
with open("data.json", "w", encoding="utf-8") as f:
    json.dump({"maj": datetime.now(timezone.utc).isoformat(), "chaines": top, "videos": videos}, f, ensure_ascii=False)
print(len(top), "chaînes,", len(videos), "vidéos")
