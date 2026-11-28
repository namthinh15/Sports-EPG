import gzip
import urllib.request
import xml.etree.ElementTree as ET

# Nguồn EPG gốc
EPG_URL = "https://epgshare01.online/epgshare01/epg_ripper_ALL_SOURCES1.xml.gz"
SOURCE_FILE = "source.xml.gz"
OUTPUT_FILE = "sports_epg.xml.gz"

# Danh sách chính xác 12 tvg-id bạn cần giữ lại
KEEP_IDS = {
    "TNT.Sports.1.HD.uk",
    "TNT.Sports.2.HD.uk",
    "TNT.Sports.3.HD.uk",
    "TNT.Sports.4.HD.uk",
    "beINSports1.au",
    "beINSports2.au",
    "beINSports3.au",
    "plex.tv.Fubo.Sports.Network.plex",
    "Fox.Deportes.HD.us2",
    "sportdigital.Fussball.de",
    "CBS.Sports.Golazo.Network.us2",
    "plex.tv.ONE.Championship.TV.plex",
    "Sky.Sports.Premier.League.de",
}

print("Đang tải file EPG nguồn...")
req = urllib.request.Request(EPG_URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req) as resp, open(SOURCE_FILE, "wb") as out:
    out.write(resp.read())

print("Đang lọc dữ liệu theo 12 kênh...")
tv_root = ET.Element("tv", {"generator-info-name": "Custom-Sports-EPG"})

with gzip.open(SOURCE_FILE, "rb") as f:
    context = ET.iterparse(f, events=("end",))
    for event, elem in context:
        if elem.tag == "channel":
            if elem.attrib.get("id") in KEEP_IDS:
                tv_root.append(elem)
            else:
                elem.clear()
        elif elem.tag == "programme":
            if elem.attrib.get("channel") in KEEP_IDS:
                tv_root.append(elem)
            else:
                elem.clear()

tree = ET.ElementTree(tv_root)
with gzip.open(OUTPUT_FILE, "wb") as out_gz:
    tree.write(out_gz, encoding="utf-8", xml_declaration=True)

print(f"Hoàn tất! Đã xuất file {OUTPUT_FILE}")
