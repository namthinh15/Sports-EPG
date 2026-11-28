import gzip
import os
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
    tmp_gz = "tmp_source.xml.gz"
    tmp_xml = "tmp_source.xml"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as resp, open(tmp_gz, "wb") as f_out:
            while True:
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                f_out.write(chunk)

        if url.endswith(".gz"):
            with gzip.open(tmp_gz, "rb") as f_in, open(tmp_xml, "wb") as f_xml:
                while True:
                    chunk = f_in.read(1024 * 1024)
                    if not chunk:
                        break
                    f_xml.write(chunk)
            parse_target = tmp_xml
        else:
            parse_target = tmp_gz

        matched = set()
        for event, elem in ET.iterparse(parse_target, events=("end",)):
            if elem.tag == "channel":
                cid = elem.attrib.get("id", "").strip()
                names = [dn.text.strip() for dn in elem.findall("display-name") if dn.text and dn.text.strip()]
                text_check = f"{cid} {' '.join(names)}".lower()
                if any(kw in text_check for kw in KEYWORDS):
                    matched.add((cid, " / ".join(names)))
                elem.clear()
            elif elem.tag == "programme":
                elem.clear()

        if matched:
            for cid, dname in sorted(matched):
                print(f'  id="{cid}"  -->  {dname}')
        else:
            print("  (Không tìm thấy kênh khớp từ khóa)")

    except Exception as err:
        print(f"  [Lỗi]: {err}")
    finally:
        for p in (tmp_gz, tmp_xml):
            if os.path.exists(p):
                os.remove(p)
