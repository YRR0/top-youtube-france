from update_api import api

fait = open("chaines.txt", encoding="utf-8").read()
with open("chaines.txt", "a", encoding="utf-8") as f:
    f.write("\n")
    for nom in map(str.strip, open("noms.txt", encoding="utf-8")):
        if not nom or f"# {nom}\n" in fait:
            continue
        r = api("search", part="snippet", type="channel", q=nom, maxResults=1)["items"]
        if r:
            i = r[0]
            f.write(f'{i["id"]["channelId"]} # {nom}\n')
            print(nom, "->", i["snippet"]["title"])
