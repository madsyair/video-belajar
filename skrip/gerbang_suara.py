"""Gerbang suara: bandingkan teks TTS dengan ASR per potongan setelah normalisasi angka. EP=epNNN"""
import json, os, re, sys, jiwer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import konfig as K
EP, D = K.folder_ep()
SAT = "nol satu dua tiga empat lima enam tujuh delapan sembilan".split()
def sebut(n):
    n = int(n)
    if n < 10: return SAT[n]
    if n == 10: return "sepuluh"
    if n == 11: return "sebelas"
    if n < 20: return SAT[n-10] + " belas"
    if n < 100: return SAT[n//10] + " puluh" + ("" if n % 10 == 0 else " " + SAT[n % 10])
    if n < 200: return "seratus" + ("" if n == 100 else " " + sebut(n-100))
    if n < 1000: return SAT[n//100] + " ratus" + ("" if n % 100 == 0 else " " + sebut(n % 100))
    if n < 2000: return "seribu" + ("" if n == 1000 else " " + sebut(n-1000))
    if n < 1000000: return sebut(n//1000) + " ribu" + ("" if n % 1000 == 0 else " " + sebut(n % 1000))
    return str(n)
ALIAS = json.load(open(D + "/rev/alias.json")) if os.path.exists(D + "/rev/alias.json") else {}
def norm(s):
    s = s.lower()
    s = re.sub(r"(\d)\s*[x×]\s*(\d)", r"\1 kali \2", s)
    s = re.sub(r"(\d)\s*\+\s*(\d)", r"\1 tambah \2", s); s = re.sub(r"(\d)\s*\+\s*(\d)", r"\1 tambah \2", s)
    s = re.sub(r"(\d)\s*=\s*(\d)", r"\1 jadi \2", s)
    s = re.sub(r"(\d)-(\d)", r"\1 \2", s); s = re.sub(r"(\d)-(\d)", r"\1 \2", s)
    s = re.sub(r"\b0\.(\d+)", r"0,\1", s)   # 0.99 dari ASR = desimal, bukan pemisah ribuan
    s = re.sub(r"\b(\d+)\.(\d{1,2})\b", r"\1,\2", s)   # 8.7 = desimal
    s = re.sub(r"(\d+),(\d+)", lambda m: sebut(m.group(1)) + " koma " + " ".join(SAT[int(c)] for c in m.group(2)), s)
    s = re.sub(r"(\d+)\.(\d{3})", r"\1\2", s)
    s = re.sub(r"\d+", lambda m: " " + sebut(m.group()) + " ", s)
    s = s.replace("%", " persen ")
    s = re.sub(r"[^\w\s]", " ", s)
    s = " " + " ".join(s.split()) + " "
    for k, v in ALIAS.items():
        if " " in k: s = s.replace(" " + k + " ", " " + v + " ")
    w = " ".join(ALIAS.get(x, x) for x in s.split()).split()
    return " ".join(w)
hasil = json.load(open(D + "/rev/asr.json"))
ref = [norm(h["tts"]) for h in hasil]; hyp = [norm(h["asr"]) for h in hasil]
tot = jiwer.process_words(ref, hyp)
print(f"WER total {tot.wer*100:.1f}%")
for h, r, y in zip(hasil, ref, hyp):
    w = jiwer.wer(r, y)
    if w > 0:
        print(f'{h["id"]} {w*100:.0f}% | REF: {r}\n          HYP: {y}')
