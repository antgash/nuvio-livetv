import json, re, sys, collections
src, out = sys.argv[1], sys.argv[2]
EPG = "https://raw.githubusercontent.com/jyotiprakash101/nuvio-livetv/data/x/us.xml.gz"
# Hosts that belong to the channel owner, a FAST distributor, a public-access/government platform,
# or a general video platform channel owners use themselves.
ALLOW = """amagi.tv wurl.tv wurl.com frequency.stream getpublica.com tubi.video tubi.io akamaized.net cloudfront.net
cablecast.tv telvue.com swagit.com dc.gov ct-n.com champds.com cbsnews.com cbsivideo.com pbs.org pbskids.org
bloomberg.com nbcuni.com xumo.com ottera.tv otteravision.com sinclairstoryline.com uplynk.com transmit.live livecdn.io
jwplayer.com jwplive.com brightcove.com zype.com kaltura.com dacast.com streamguys1.com streamhoster.com wowza.com
streamlock.net b-cdn.net ntdtv.com akctvcontrol.com sofast.tv its-newid.net vgcdn.net simplestreamcdn.com 30a-tv.com
tulix.tv cdn77.org vos360.video sardius.media azureedge.net piksel.tech castr.net viloud.tv lifestreamcdn.com
getstreamhosting.com connectto.com tripsmarter.com malimarcdn.com scientology.org isilive.ca 5centscdn.com""".split()
# Paid cable networks, regional cable feeds and foreign pay-TV: not free anywhere, so a free stream of them is a restream.
DENY = re.compile(r"latin america|middle east|\b(espn|hbo|cinemax|showtime|starz|amc|a&e|axn|discovery|nat(ional)? geo|"
                  r"nickelodeon|nick jr|cartoon network|disney|boomerang|mtv|cnn|tnt|tbs|tlc|hgtv|food network|fox sports|"
                  r"fx|syfy|usa network|bravo|e!|history|lifetime|cinecanal|galavision|univision|telemundo|tudn|dsports|"
                  r"paramount|comedy central|bet|vh1|adult swim|toonami|max|news ?12|sky|dazn|babyfirst)\b", re.I)
EXCEPT = re.compile(r"fox weather|livenow from fox|amc en espanol|bet pluto|bein sports xtra", re.I)
d = json.load(open(src))
keep, drop = [], collections.Counter()
for ch in d:
    name = ch["n"]
    if DENY.search(name) and not EXCEPT.search(name):
        drop["paid / cable network"] += 1; continue
    good = None
    for s in ch["s"]:
        if s["o"] in ("pluto", "samsung", "roku"): continue
        host = re.sub(r"^https?://([^/:]+).*", r"\1", s["u"]).lower()
        if re.match(r"^[\d.]+$", host): continue
        if not any(host == a or host.endswith("." + a) for a in ALLOW): continue
        good = s; break
    if good is None:
        if all(s["o"] in ("pluto", "samsung", "roku") for s in ch["s"]): drop["Pluto / Samsung / Roku pass-through"] += 1
        else: drop["unknown, reseller or bare-IP host"] += 1
        continue
    keep.append((ch, good))
with open(out, "w") as f:
    f.write(f'#EXTM3U url-tvg="{EPG}" x-tvg-url="{EPG}"\n')
    for ch, s in sorted(keep, key=lambda x: x[0]["n"].lower()):
        group = (ch.get("c") or ["general"])[0].replace("_", " ").title()
        attrs = f'tvg-id="{ch["id"]}" tvg-name="{ch["n"]}"'
        if ch.get("l"): attrs += f' tvg-logo="{ch["l"]}"'
        attrs += f' group-title="{group}"'
        f.write(f'#EXTINF:-1 {attrs},{ch["n"]}\n')
        if s.get("a"): f.write(f'#EXTVLCOPT:http-user-agent={s["a"]}\n')
        if s.get("r"): f.write(f'#EXTVLCOPT:http-referrer={s["r"]}\n')
        f.write(s["u"] + "\n")
print(len(d), "in,", len(keep), "kept;", dict(drop))
