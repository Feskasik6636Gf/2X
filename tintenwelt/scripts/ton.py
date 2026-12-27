#!/usr/bin/env python3
"""Mischt Stimme, Musik, Atmosphaere, Schritte und Effekte -> ton.wav und quellen.md.
Benutzung: python3 scripts/ton.py ORDNER
Effekte stehen im Film: b.ton(t, 'plopp', db). Orte: @plan(atmo='platz', boden='stein'). Musik: MUSIK = [(von, bis, 'schelmisch' oder Titel, db, Start im Stueck)] in film.py.
Musikpause: b.stille(t, dauer) im Plan oder STILLE = [(t, dauer)] in film.py: Musik ganz weg, Ort fast weg (Vorbild: 2-6 je Minute, meist 1-3 s, auf Pointe, Figurensatz, Gefuehl).
Der Ort soll weiterlaufen: b.stille(t, dauer, ort=True)."""
import sys, os, json, glob, random, subprocess, urllib.parse, urllib.request, math
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d as glatt
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER, os.path.join(HIER, '..', 'engine'), os.path.join(HIER, '..', 'assets')]
KL = os.path.join(HIER, '..', 'assets', 'klang'); SR = 48000
import klang
# Name -> Dateien (Wechsel bei Wiederholung), Grundlautstaerke gegen die Stimme in dB
FX = {'plopp': (['pop-small-bubble', 'pop-medium-bubble', 'plop_1', 'plop_2'], -13), 'tick': (['click-tap-medium', 'click-toggle-on-firm', 'tone-step-1'], -14), 'ping': (['tone-ding-high', 'tone-ding-mid'], -15), 'pfeife': (['props-shop-bell'], -14), 'papier': (['foley-paper-slide', 'swish-medium', 'props-page-turn'], -13), 'stempel': (['impact-medium-firm', 'impactwood_heavy_000'], -10), 'knall': (['boom-hit-medium', 'cinematic-slam-big'], -11), 'raunen': (['crowd_gasp'], -13), 'uhr': (['time-clock'], -20), 'stopp': (['record_scratch_1', 'record_scratch_2'], -13), 'sofa': (['cloth2', 'plumps_1'], -15), 'plumps': (['impactsoft_heavy_000', 'plumps_1'], -12), 'tuer': (['dooropen_1', 'dooropen_2'], -14), 'tuer_zu': (['doorclose_1', 'doorclose_2'], -13), 'tuer_knall': (['door_slam'], -9), 'klopfen': (['knock_1', 'knock_2'], -12), 'klingel': (['doorbell'], -14),
      'wusch': (['whoosh-medium-medium', 'whoosh-fast-medium', 'whoosh-medium-soft'], -15), 'wusch_gross': (['whoosh-medium-hard', 'whoosh-slow-hard'], -11), 'wusch_leise': (['whoosh-fast-soft', 'swish-soft'], -20), 'sprung': (['spring_1', 'spring_2', 'spring_3'], -14), 'landung': (['impactsoft_medium_000', 'ground_slam_1'], -12), 'schlag': (['impactpunch_medium_000', 'impactpunch_medium_001', 'impactpunch_heavy_000'], -10), 'krach': (['impact-heavy-hard', 'car_crash_1'], -10), 'glas': (['impactglass_heavy_000', 'shatter'], -11), 'metall': (['clang_1', 'impactmetal_heavy_000', 'metalpot1'], -14), 'holz': (['impactwood_heavy_000', 'wood_chop_1'], -13), 'holzknarren': (['creak1', 'creak2'], -17), 'stein': (['steinriss_1', 'dig_1'], -13), 'donner': (['thunder'], -12), 'blitzidee': (['notification-success-bubble', 'shimmer-short-sparkle'], -15), 'zauber': (['magic_1', 'magic_2', 'shimmer-medium-sparkle'], -16), 'glitzern': (['shimmer-short-bright', 'shimmer-medium-soft'], -18), 'herz': (['loop_heartbeat'], -14), 'spannung': (['riser-2s-soft', 'riser-1s-soft'], -16), 'fall': (['faller-1s-soft', 'faller-2s-soft'], -15), 'bumm': (['boom-drop-medium', 'bass-sub-drop-medium'], -10),
      'geld': (['cash', 'handlecoins', 'money-coins-pour'], -13), 'muenze': (['money-coin-drop', 'money-coin-spin'], -14), 'handy': (['notification-message-in-clear', 'phone-vibrate-hand'], -14), 'nachricht': (['notification-message-in-soft', 'notification-message-out-soft'], -15), 'tippen': (['keyboard-typing-quick-short'], -18), 'foto': (['camera_2', 'foto_1'], -13), 'schreiben': (['writing-pencil-write', 'bleistift_1', 'pencil_1'], -14), 'kreide': (['writing-chalk-write'], -14), 'seite': (['page_turn_1', 'page_turn_2', 'umblaettern_1'], -14), 'riss': (['paper_rip'], -12), 'fehler': (['notification-error-soft', 'digital-denied'], -14), 'erfolg': (['notification-success-chime', 'notification-success-warm'], -15), 'fanfare': (['notification-success-fanfare', 'jingles_sax05'], -14), 'alarm': (['time-alarm', 'alarm_bell'], -14), 'sirene': (['siren'], -16), 'glocke': (['bell_1', 'church_bell'], -14), 'wecker': (['alarm_bell'], -13),
      'magen': (['magenknurren'], -11), 'essen': (['eat_1', 'crunch_bread', 'eat_3'], -15), 'schluerfen': (['slurp'], -14), 'schlucken': (['gulp'], -14), 'giessen': (['pour_1', 'pour_2'], -16), 'pfanne': (['loop_frying'], -20), 'topf': (['metalpot1', 'topf_1'], -15), 'geschirr': (['dishes_1', 'porcelain_1', 'porcelain_2'], -15), 'schneiden': (['chop_food_1', 'chop_food_2'], -15), 'schnarchen': (['snore_1', 'snore_2'], -14), 'niesen': (['sneeze_1', 'sneeze_2'], -11), 'seufzer': (['sigh_2'], -13), 'kichern': (['giggle'], -14), 'lachen': (['crowd_laugh_1', 'crowd_laugh_2'], -16), 'kinderlachen': (['kids_laugh'], -16), 'jubel': (['cheer_1', 'cheer_3', 'kids_cheer'], -14), 'applaus': (['applause_short', 'applause_polite'], -15), 'buh': (['boo'], -15), 'schrei': (['scream'], -13), 'keuchen': (['keuch_1', 'keuch_2'], -14),
      'hund': (['dog_1', 'dog_3'], -12), 'katze': (['cat_1'], -13), 'vogel': (['bird_1', 'bird_2'], -18), 'taube': (['pigeon'], -16), 'hahn': (['rooster'], -13), 'kuh': (['cow'], -14), 'schaf': (['sheep_2'], -14), 'moewe': (['seagull_2'], -17), 'kraehe': (['crow'], -16), 'fluegel': (['wing_flap_1', 'wing_flap_2'], -16), 'auto': (['car_pass'], -15), 'autostart': (['car_start'], -14), 'hupe': (['car_horn'], -12), 'autotuer': (['car_door'], -13), 'fahrrad': (['bicycle_bell'], -14), 'platsch': (['splash_3', 'splash_big'], -11), 'tropfen': (['props-drip', 'tropf_1'], -17), 'feuer': (['loop_fire'], -18), 'schwert': (['cinematic-metal-big', 'clang_2'], -13), 'kette': (['chain_1', 'chain_2'], -15), 'schluessel': (['keys', 'unlock_1'], -14), 'schloss': (['mechanical-lock-heavy', 'unlock_2'], -13), 'peitsche': (['whip'], -12), 'trommel': (['drumroll'], -15), 'pferd': (['impactwood_heavy_000'], -15), 'stoff': (['cloth1', 'cloth3', 'cloth4'], -20), 'reissverschluss': (['zipper'], -16), 'dampf': (['spray_1'], -18), 'roboter': (['digital-power-up'], -15), 'aus': (['digital-power-down'], -14), 'schrumpfen': (['transform-shrink'], -14), 'wachsen': (['transform-grow'], -14), 'zisch': (['ballon_zisch_1'], -14)}
SCHRITT = {'stein': ['schritt_beton_%d' % i for i in range(1, 6)], 'holz': ['schritt_diele_%d' % i for i in range(1, 5)], 'gras': ['footstep_grass_00%d' % i for i in range(4)], 'teppich': ['footstep_carpet_00%d' % i for i in range(4)], 'schnee': ['footstep_snow_00%d' % i for i in range(3)]}
ATMO = {'platz': 'loop_street_1', 'strasse': 'loop_street_2', 'park': 'loop_forest_birds', 'wald': 'loop_forest', 'klasse': 'loop_classroom', 'schulhof': 'loop_school_yard', 'cafe': 'loop_cafe_1', 'zimmer': 'loop_clock', 'kueche': 'loop_fridge_hum', 'abend': 'loop_night_crickets', 'nachtstadt': 'loop_city_night', 'regen': 'loop_rain', 'regen_innen': 'loop_rain_window', 'meer': 'loop_sea_waves', 'wasser': 'loop_water', 'unterwasser': 'loop_bubbles', 'wind': 'loop_wind', 'menge': 'loop_crowd', 'stadion': 'loop_stadium', 'metro': 'loop_metro_1', 'buero': 'loop_office', 'feuer': 'loop_fire'}
MUSIKLISTE = {'alltag': ['Carefree', 'Wallpaper', 'Bright Wish', 'Easy Lemon', 'Somewhere Sunny', 'Life of Riley'], 'schelmisch': ['Sneaky Snitch', 'Scheming Weasel faster', 'Fluffing a Duck', 'Quirky Dog', 'Marty Gots a Plan'], 'albern': ['Monkeys Spinning Monkeys', 'Merry Go', 'Pixel Peeker Polka - faster', 'Meatball Parade'], 'warten': ['Local Forecast - Elevator'], 'raetsel': ['Investigations', 'Hidden Agenda', 'Deliberate Thought'], 'cool': ['Vibing Over Venus', 'Digital Lemonade', 'Funkorama'], 'jagd': ['Run Amok', 'Hyperfun', 'Volatile Reaction', 'Impact Moderato'], 'gefahr': ['Dark Fog', 'Long Note Four', 'Ossuary 5 - Rest'], 'gefuehl': ['Touching Moments One - Pulse', 'Heartwarming', 'Dreamer', 'Healing', 'Clean Soul', 'At Rest'], 'traurig': ['Bittersweet'], 'gross': ['Rising Tide', 'Our Story Begins'], 'mittelalter': ['Thatched Villagers', 'Village Consort', 'Minstrel Guild', 'Master of the Feast', 'Pippin the Hunchback', 'Suonatore di Liuto', 'Lord of the Land', 'Achaidh Cheide'], 'land': ['Magic Scout - Farm', 'Fiddles McGinty']}


def lies(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True); assert r.returncode == 0, p + r.stderr.decode()[-200:]; return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def laut(x):
    """Lautheit der lautesten 0.3 s in dB (fuer kurze Klaenge verlaesslicher als LUFS)."""
    m = (x ** 2).mean(1); n = min(len(m), int(.3 * SR)); q = glatt(m, n)[::480] if len(m) > n else [m.mean()]; return 10 * math.log10(max(np.max(q), 1e-9))


def finde(n):
    q = [p for e in ('ogg', 'mp3', 'wav') for p in glob.glob(os.path.join(KL, n + '.' + e))]; return q[0] if q else None


def lade_musik(titel, O):
    p = os.path.join(O, 'bau', 'musik', titel + '.mp3'); os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): urllib.request.urlretrieve('https://incompetech.com/music/royalty-free/mp3-royaltyfree/' + urllib.parse.quote(titel) + '.mp3', p + '.t'); os.replace(p + '.t', p)
    return p


def blende(x, ein=.05, aus=.05):
    n, m = min(len(x), int(ein * SR)), min(len(x), int(aus * SR)); x = x.copy()
    if n: x[:n] *= np.linspace(0, 1, n)[:, None]
    if m: x[-m:] *= np.linspace(1, 0, m)[:, None]
    return x


def main():
    O = os.path.abspath(sys.argv[1]); import rendern; R = rendern.laden(O); film = sys.modules.get('film'); G = R.grenzen(); ende = G[-1][1]; N = int(ende * SR); mix, atm, mus = (np.zeros((N, 2), np.float32) for _ in range(3)); st, sr = sf.read(os.path.join(O, 'stimme.wav'), dtype='float32', always_2d=True); st = np.repeat(st[:, :1], 2, 1) if st.shape[1] == 1 else st; st = st[:N]; sprache = np.zeros((N, 2), np.float32); sprache[:len(st)] = st; V = laut_stimme(sprache); quellen, zahl, fehl = [], {}, []
    def setz(ziel, x, t, db):
        a = int(t * SR)
        if a < 0: x = x[-a:]; a = 0
        x = x[:max(0, N - a)]; ziel[a:a + len(x)] += x * 10 ** (db / 20)
    gespielt = set(); stille = [tuple(q) + (False,) * (3 - len(q)) for q in (getattr(film, 'STILLE', []) if film else [])]
    for i, p in enumerate(R.PLAENE):
        b = R.buehne(i); t0, t1 = G[i]
        stille += b.stillen
        for t, n, db in b.toene:
            if n in ATMO: continue
            eigen = klang.dateien(n, O) if n not in FX or os.path.isdir(os.path.join(O, 'klang')) else []      # eigener Klang des Films oder Katalogname wie 'step/gravel'
            if n not in FX and not eigen: fehl.append(n); continue
            k = zahl.get(n, 0); zahl[n] = k + 1
            if eigen and (n not in FX or eigen[0].startswith(O)): w, gr = eigen[k % len(eigen)], -14; gespielt.add(n)
            else: f, gr = FX[n]; w = finde(f[k % len(f)]); gespielt.add(f[k % len(f)])
            x = lies(w); x = x[:int(min(len(x) / SR, 2.6 if n != 'uhr' else t1 - t0) * SR)]; setz(mix, blende(x, .003, .12), t, V + gr + db - laut(x))
        for q in b.spieler:                                                 # Schritte genau dann, wenn ein Fuss aufsetzt
            if q.name == 'x': continue
            for u0, u1, zx, zy, art, _, _ in q.wege:
                alt = {}; ts = np.arange(max(t0, u0), min(t1, u1 + .1), .02)
                for t in ts:
                    _, po, _, _, _, h = q.stand(t)
                    for s in 'lr':
                        am = po[s + 'fy'] < .02 and h < .02
                        if am and alt.get(s) is False: k = zahl.get('schritt', 0); zahl['schritt'] = k + 1; f = SCHRITT[getattr(p, 'boden', 'stein')]; gespielt.add(f[k % len(f)]); x = lies(finde(f[k % len(f)])); setz(mix, x, t, V - 20 - laut(x))
                        alt[s] = am
        a = getattr(p, 'atmo', None)
        if a and a not in ATMO and not klang.dateien(a, O): fehl.append('atmo=' + a); a = None
        if a: gespielt.add(ATMO.get(a, a)); x = lies(finde(ATMO[a]) if a in ATMO else klang.dateien(a, O)[0]); n = int((t1 - t0 + .3) * SR); x = np.tile(x, (n // len(x) + 1, 1)); o = int(t0 * SR) % max(1, len(x) - n) if len(x) > n else 0; setz(atm, blende(x[o:o + n], .15, .15), max(0, t0 - .15), V - 28 - laut(x))
    n = int(.03 * SR); env = np.sqrt(np.maximum(glatt((sprache ** 2).mean(1), n), 0)); off = (env > 10 ** ((V - 22) / 20)).astype(np.float32); g = int(.35 * SR); off = np.clip(glatt(off, g) * 2.2, 0, 1)[:, None]      # Musik weicht der Stimme
    for m in getattr(film, 'MUSIK', []) if film else []:
        a, e, titel, db, start = (list(m) + [0, 0])[:5]; e = ende if e is None else e; titel = MUSIKLISTE[titel][0] if titel in MUSIKLISTE else titel; x = lies(lade_musik(titel, O))[int(start * SR):]; x = x[:int((e - a) * SR)]; setz(mus, blende(x, .15 if a > .1 else .02, 1.2 if e >= ende - .1 else .30), a, V + db - laut_stimme(x)); titel in quellen or quellen.append(titel)
    mus *= 1 - off * (1 - 10 ** (-5.5 / 20)); atm *= 1 - off * (1 - 10 ** (-4 / 20)); mus *= luecken(N, stille, 0.); atm *= luecken(N, [q for q in stille if not q[2]], .16); x = sprache + mix + mus + atm; ziel = os.path.join(O, 'ton.wav'); sf.write(ziel + '.roh.wav', x, SR, subtype='FLOAT')
    g = -15 - messen(ziel + '.roh.wav')[0]                                   # fester Pegel statt loudnorm: loudnorm drueckt Leises hoch und macht den Ton flach
    for _ in range(3):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ziel + '.roh.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60', '-ar', str(SR), ziel], check=True); I, lra = messen(ziel)
        if abs(I + 15) < .3: break
        g += -15 - I
    os.remove(ziel + '.roh.wav')
    schreibe_quellen(O, quellen, gespielt); v = V; L = lambda y: 10 * math.log10(max((y ** 2).mean(), 1e-9)); print(f'Stimme {v:.1f} dB | Musik unter Stimme {L((mus * off)[off[:, 0] > .9]) - v:.1f} dB | Effekte {sum(zahl.values())} = {sum(zahl.values()) / ende * 60:.0f}/min | {ende:.1f} s | {I:.1f} LUFS, LRA {lra:.1f} | Musikpausen {len(stille)} = {len(stille) / ende * 60:.1f}/min'); fehl and print('UNBEKANNTE KLAENGE:', sorted(set(fehl)))


def messen(p): import re; o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'LRA:\s+(-?[\d.]+) LU', o)[-1])


def luecken(N, stille, rest):
    """1 = spielt, rest = Pause. Geht in .10 s weg und kommt in .30 s zurueck."""
    h = np.ones(N, np.float32); a, z = int(.10 * SR), int(.30 * SR)
    for t, d, *_ in stille:
        i, j = max(0, int(t * SR)), min(N, int((t + d) * SR)); q = np.ones(N, np.float32); q[i:j] = rest; v = max(0, i - a); q[v:i] = np.linspace(1, rest, i - v); e = min(N, j + z); q[j:e] = np.linspace(rest, 1, e - j) if e > j else 1; h = np.minimum(h, q)
    return h[:, None]


def schreibe_quellen(O, musik, namen):
    """quellen.md: Name | Link | Lizenz | Nennung. Oben der Block fuer die Videobeschreibung."""
    Q = json.load(open(os.path.join(HIER, '..', 'assets', 'klang_quellen.json'))); K = json.load(open(os.path.join(O, 'klang_quellen.json'))) if os.path.exists(os.path.join(O, 'klang_quellen.json')) else {}; by = 'https://creativecommons.org/licenses/by/4.0/'
    Z = ['# Quellen', '', '## In die Videobeschreibung kopieren (Pflicht)', '```', *[f'"{t}" Kevin MacLeod (incompetech.com)\nLicensed under Creative Commons: By Attribution 4.0 License\n{by}\n' for t in musik], *[f'Sound: "{K[n][0]}" ({K[n][1]}), {K[n][2]}, https://creativecommons.org/licenses/by/4.0/\n'.replace('by/4.0', 'by/' + (K[n][2].split() + ['4.0'])[2]) for n in sorted(namen) if n in K and K[n][2].startswith('CC BY')], '```', '', '## Liste', '| Name | Link | Lizenz | Urheber nennen? |', '|---|---|---|---|']
    Z += [f"| Musik: {t} | https://incompetech.com/music/royalty-free/mp3-royaltyfree/{urllib.parse.quote(t)}.mp3 | CC BY 4.0 | **ja** |" for t in musik]
    for n in sorted(namen): name, link, lz = {**Q, **K}.get(n) or klang.quelle(n) or ['?', '', 'PRUEFEN']; Z.append(f"| {n} ({name}) | {link or '-'} | {lz} | {'?' if lz == 'PRUEFEN' else '**ja**' if lz.startswith('CC BY') else 'nein'} |")
    open(os.path.join(O, 'quellen.md'), 'w').write('\n'.join(Z) + '\n')


def laut_stimme(x): m = (x ** 2).mean(1); n = int(.4 * SR); q = m[:len(m) // n * n].reshape(-1, n).mean(1); q = q[q > 1e-6]; return 10 * math.log10(np.percentile(q, 70)) if len(q) else -60


if __name__ == '__main__': main()
