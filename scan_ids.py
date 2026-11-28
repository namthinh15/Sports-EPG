import gzip
import urllib.request
import xml.etree.ElementTree as ET

SOURCES = [
    "https://epgshare01.online/epgshare01/epg_ripper_ALL_SOURCES1.xml.gz",
    "https://raw.githubusercontent.com/rootcoder/epgtv/main/guide.xml.gz",
    "https://www.open-epg.com/generate/JVDwzRJDcu.xml.gz",
    "https://warningfm.github.io/x1/epg/guide.xml.gz",
    "https://i.mjh.nz/PlutoTV/all.xml.gz",
    "https://i.mjh.nz/SamsungTVPlus/all.xml.gz",
]

KEYWORDS = ("fox", "caliente", "one", "championship")

for idx, url in enumerate(SOURCES, 1):
    print(f"\n=== [{idx}/{len(SOURCES)}] {url} ===")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw_bytes = resp.read()

        xml_bytes = gzip.decompress(raw_bytes) if url.endswith(".gz") else raw_bytes
        root = ET.fromstring(xml_bytes)

        matched = set()
        for ch in root.findall("channel"):
            cid = ch.attrib.get("id", "").strip()
            names = [dn.text.strip() for dn in ch.findall("display-name") if dn.text and dn.text.strip()]
            text_check = f"{cid} {' '.join(names)}".lower()

            if any(kw in text_check for kw in KEYWORDS):
                matched.add((cid, " / ".join(names)))

        if matched:
            for cid, dname in sorted(matched):
                print(f'  id="{cid}"  -->  {dname}')
        else:
            print("  (Không tìm thấy kênh khớp từ khóa)")

    except Exception as err:
        print(f"  [Lỗi]: {err}")
