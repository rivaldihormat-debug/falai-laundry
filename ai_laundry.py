import json, os, re
from difflib import SequenceMatcher

FILE = "data_laundry.json"
AWAL = {
    "berapa harga cuci setrika per kilo": "Cuci setrika Rp7.000/kg (contoh, ganti sesuai harga lo).",
    "berapa harga cuci kering saja": "Cuci kering Rp5.000/kg (contoh).",
    "berapa lama cucian selesai": "Reguler 2 hari, express 1 hari (contoh).",
    "jam buka laundry": "Buka jam 08.00-20.00 (contoh).",
    "baju saya luntur bagaimana": "Mohon maaf, bawa bajunya beserta nota supaya kami cek.",
}

def bersih(t):
    return re.sub(r"[^a-z0-9 ]", "", t.lower()).strip()

def skor(a, b):
    kata_a, kata_b = set(a.split()), set(b.split())
    kata = len(kata_a & kata_b) / max(len(kata_a | kata_b), 1)
    return (kata + SequenceMatcher(None, a, b).ratio()) / 2

data = dict(AWAL)
if os.path.exists(FILE):
    with open(FILE) as f:
        data = json.load(f)

print("AI Laundry siap. Ketik 'keluar' untuk berhenti.")
while True:
    tanya = bersih(input("\nTanya: "))
    if tanya == "keluar":
        break
    if not tanya:
        continue
    cocok = max(data, key=lambda k: skor(tanya, bersih(k)), default=None)
    if cocok and skor(tanya, bersih(cocok)) >= 0.45:
        print("AI:", data[cocok])
        continue
    jawab = input("AI: Belum tahu. Ajari jawabannya (Enter untuk lewati): ").strip()
    if jawab:
        data[tanya] = jawab
        with open(FILE, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print("AI: Oke, sudah gue simpan.")
