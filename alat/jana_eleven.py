#!/usr/bin/env python3
"""Jana semua suara Hari Baik Adik dengan ElevenLabs (suara Aisyah, Bahasa Melayu).
Kunci dibaca dari env ELEVENLABS_API_KEY (jangan tulis kunci dalam fail ini).
Rangkaian perlu benarkan api.elevenlabs.io.

  python3 alat/jana_eleven.py model                       # senarai model + baki kredit
  python3 alat/jana_eleven.py sampel OUT.mp3 [MODEL]      # satu ayat ujian
  python3 alat/jana_eleven.py semua SUMBER SASARAN [MODEL]
       contoh: python3 alat/jana_eleven.py semua ringkas/suara ringkas/suara_el
       (baca SUMBER/senarai.json -> SASARAN/<id>.mp3 + ada.json,
        serpihan SASARAN/f/<id>.mp3 + serpihan.json)
  python3 alat/jana_eleven.py nama SASARAN alat/nama_popular.txt [MODEL]
       (SASARAN/n/<fnv>.mp3 + nama.json)
"""
import json, os, re, sys, time, urllib.request, urllib.error

KEY = os.environ.get('ELEVENLABS_API_KEY', '').strip()
API = 'https://api.elevenlabs.io/v1/'
SUARA = os.environ.get('ELEVEN_VOICE', 'qAJVXEQ6QgjOQ25KuoU8')  # Aisyah - Expressive, Engaging and Clear
MODEL = 'eleven_multilingual_v2'
TETAPAN = {'stability': 0.5, 'similarity_boost': 0.75, 'style': 0.0, 'use_speaker_boost': True}

def fnv(t):
    h = 0x811c9dc5
    for ch in t: h ^= ord(ch); h = (h * 0x01000193) & 0xffffffff
    return f'{h:08x}'
def kunci(f): return 'f|' + re.sub(r'[\s"\'“”‘’]+', ' ', f.lower()).strip()

def panggil(path, data=None, binari=False):
    req = urllib.request.Request(API + path, data=json.dumps(data).encode() if data else None,
                                 headers={'xi-api-key': KEY, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read() if binari else json.load(r)

def jana(teks, fail, model):
    d = {'text': teks, 'model_id': model, 'language_code': 'ms', 'voice_settings': TETAPAN}
    for cuba in range(5):
        try:
            b = panggil(f'text-to-speech/{SUARA}?output_format=mp3_44100_64', d, True)
            open(fail, 'wb').write(b); return
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors='ignore')[:300]
            if e.code in (401, 402, 403) or 'quota' in msg: sys.exit(f'Berhenti: {e.code} {msg}')
            if cuba == 4: raise
            time.sleep(3 * (cuba + 1))
        except Exception:
            if cuba == 4: raise
            time.sleep(3 * (cuba + 1))

def main():
    if not KEY: sys.exit('ELEVENLABS_API_KEY belum ditetapkan.')
    mod = sys.argv[1]
    if mod == 'model':
        for m in panggil('models'):
            if any(l.get('language_id') == 'ms' for l in m.get('languages', [])):
                print(m['model_id'], '-', m.get('name'))
        u = panggil('user/subscription')
        print('kredit guna', u.get('character_count'), '/', u.get('character_limit'), 'pelan', u.get('tier'))
        return
    if mod == 'sampel':
        jana('Kring! Jam loceng berbunyi. Apa Adik patut buat? Bagus! Allah beri kita hari baru.',
             sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else MODEL); print('siap'); return
    if mod == 'semua':
        src, d = sys.argv[2], sys.argv[3]; model = sys.argv[4] if len(sys.argv) > 4 else MODEL
        os.makedirs(f'{d}/f', exist_ok=True)
        senarai = json.load(open(f'{src}/senarai.json'))
        json.dump(senarai, open(f'{d}/senarai.json', 'w'), ensure_ascii=False)
        ada = []
        for n, x in enumerate(senarai, 1):
            f = f"{d}/{x['id']}.mp3"
            if not os.path.exists(f): jana(x['teks'], f, model)
            ada.append(x['id'])
            if n % 100 == 0: print(n, '/', len(senarai), flush=True)
        json.dump(ada, open(f'{d}/ada.json', 'w'))
        fr = {}
        for e in senarai:
            if 'Adik' not in e['teks']: continue
            for s in e['teks'].split('Adik'):
                s = s.strip()
                if re.search(r'[a-z0-9]', s, re.I): fr[fnv(kunci(s))] = s
        for k, s in sorted(fr.items()):
            p = f'{d}/f/{k}.mp3'
            if not os.path.exists(p): jana(s, p, model)
        json.dump(sorted(fr), open(f'{d}/serpihan.json', 'w'))
        print('siap', len(ada), 'ayat,', len(fr), 'serpihan')
        return
    if mod == 'nama':
        d, senarai = sys.argv[2], sys.argv[3]; model = sys.argv[4] if len(sys.argv) > 4 else MODEL
        os.makedirs(f'{d}/n', exist_ok=True)
        ada = []
        for nm in [l.strip() for l in open(senarai, encoding='utf-8') if l.strip()]:
            k = fnv(nm.lower())
            p = f'{d}/n/{k}.mp3'
            if not os.path.exists(p): jana(nm, p, model)
            ada.append(k)
        json.dump(sorted(set(ada)), open(f'{d}/nama.json', 'w'))
        print('siap', len(ada), 'nama')

main()
