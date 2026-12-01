# Free US playlist (filtered)

`us-free.m3u`: 801 US channels taken from the Live TV app's channel list (jyotiprakash101/nuvio-livetv, `data` branch, `c/us.json`), keeping only streams served by the channel owner, a free ad-supported (FAST) distributor, or a public-access / government platform. Its guide is the Live TV app's `x/us.xml.gz` (tvg-id matches).

Left out: Pluto TV / Samsung TV Plus / Roku pass-through links, streams from bare IP addresses or unknown resellers, and paid cable networks. Snapshot of Dec 1, 2026; rebuild with `python3 build.py c/us.json us-free.m3u`.
