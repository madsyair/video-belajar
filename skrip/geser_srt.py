"""Geser SRT isi sebesar OFFSET detik (pembuka 1,2 dtk): python3 geser_srt.py MASUK KELUAR"""
import re, sys, os
off = float(os.environ.get("OFFSET", "1.2"))
def f(m):
    h, mi, s, ms = map(int, m.groups()); x = h*3600 + mi*60 + s + ms/1000 + off
    ms = int(round(x*1000)); h, ms = divmod(ms, 3600000); mi, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{mi:02d}:{s:02d},{ms:03d}"
t = open(sys.argv[1], encoding="utf-8-sig").read()
open(sys.argv[2], "w", encoding="utf-8").write(re.sub(r"(\d\d):(\d\d):(\d\d),(\d\d\d)", f, t))
