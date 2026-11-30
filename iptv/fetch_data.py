# Download the inputs build.py needs into <workdir>:
#   <workdir>/iptv_data/*.json   iptv-org API (channels, feeds, streams, guides, …)
#   <workdir>/iptv_epg/es_<CODE>.xml.gz   epgshare01 country guides used to recover guides by channel name
# Usage: python fetch_data.py <workdir> [EPGSHARE_CODES, default: every file build.py reads (FILE_CC)]
import os, sys, urllib.request

W = sys.argv[1]
codes = (sys.argv[2] if len(sys.argv) > 2 else "US2,UK1,CA2,ES1,MX1,AR1,CL1,CO1,PE1,EC1,DO1,CR1,PA1,SV1,UY1,SE1,DE1,NL1,PLEX1,DISTROTV1,MUSICBOX1").split(",")
os.makedirs(f"{W}/iptv_data", exist_ok=True)
os.makedirs(f"{W}/iptv_epg", exist_ok=True)
# epgshare01 answers 403 to the default "Python-urllib" User-Agent
opener = urllib.request.build_opener(); opener.addheaders = [("User-Agent", "Mozilla/5.0 (fetch_data)")]
urllib.request.install_opener(opener)
get = lambda url, path: urllib.request.urlretrieve(url, path) and print("ok", path)
for name in ("channels", "feeds", "streams", "guides", "categories", "countries", "languages", "blocklist", "logos"):
    get(f"https://iptv-org.github.io/api/{name}.json", f"{W}/iptv_data/{name}.json")
get("https://iptv-org.github.io/iptv/index.m3u", f"{W}/iptv_data/index.m3u")  # logos for write_m3u.py
for name in ("PlutoTV", "SamsungTVPlus", "Roku"):  # i.mjh.nz guides for free-streaming channels, matched by stream id
    get(f"https://github.com/matthuisman/i.mjh.nz/raw/refs/heads/master/{name}/all.xml.gz", f"{W}/iptv_epg/mjh_{name}.xml.gz")
for c in codes:
    try:
        get(f"https://epgshare01.online/epgshare01/epg_ripper_{c}.xml.gz", f"{W}/iptv_epg/es_{c}.xml.gz")
    except Exception as e:  # epgshare01 is flaky; build.py simply skips missing files
        print("failed", c, e)
