# Движок: фильм = один файл `film.py`
```python
from regie import *
FIG.update(ben=figur('held'), mutter=figur('frau', haar='dutt', oben='mantel', obenfarbe='#2f8f8a'))

@kulisse
def platz_():                                   # 3D-декорация, см. references/welt.md
    from haeuser import haus, platz, laterne; platz(46, 46, 10); haus(-3, 9, 0, 5.2, 5, 3, '#e9a46c', '#5f8a55', shop=('BUCHLADEN', '#2f6f8a')); laterne(-3.3, 5.2)

@plan(ab=0, kulisse='platz_', licht='tag', lichtwerte=dict(sonne=(42, -52)), kamera=((0, -5, 1.35), (0, 2, 1.2), 44), zoom=(1, 1.05), unschaerfe=.2,
      atmo='platz', boden='stein', treff='hundert',
      satz='In deiner Stadt…', bild='площадь, знак «100»', person='Ben, герой канала', emotion='cool', aktion='идёт, смотрит на знак', dinge='знак', hintergrund='дома, башня', kam='в рост, мягкий наезд', lichtwort='полдень', ton='шаги, plopp')
def p01(b):
    ben = b.figur('ben', -2.6, 1.1, 60).gehe(-.6, 2.2, -.35, 1.1)
    t = wort('hundert'); ben.blick(t - .1, 25, -10); b.ton(t, 'plopp')

MUSIK = [(0, 8, 'alltag', -14, 0), (8, None, 'gefuehl', -13, 0)]            # с, по, настроение или название, дБ к голосу, старт в треке
VERGLEICH = [(1.0, '03_draussen:1,1', 'Platz am Tag')]                      # время, лист:ряд,столбец, подпись
```
- `ab` = секунда или слово (`ab='Dein'`). План кончается там, где начинается следующий.
- `wort('Test')` = начало слова, `wort('Test', 2)` второе, `wort('Test', ende=True)` конец. Без номера внутри плана берётся **ближайшее слово этого плана**; `ab='Du'` ищется после начала предыдущего плана. **Каждое действие привязывай к слову**, не к секунде.
- `b.stille(t, 1.4)` музыка пропадает (`klang.md` §3) · `fahrt=((-.9,.5,0),(.6,-.1,2.4))` в `@plan`: камера летит (`regie.md` §2).
- Рабочий пример целиком: `beispiel/` (ролик 25 с). Скопируй папку в `$F` и запусти `rendern.py $F platten --entwurf --nur p05`, потом `bogen --entwurf --nur p05`: так видно, что всё установлено.

## Команды по порядку
| Шаг | Команда | Готово, когда |
|---|---|---|
| Раскадровка | `python3 -W ignore $T/scripts/rendern.py $F brett` | нет пустых полей, `brett.md` |
| План | `python3 $T/scripts/pruefen.py $F plan` | 0 Hinweise |
| Черновики | `rendern.py $F platten --entwurf`, потом `bogen --entwurf` | ты посмотрел `bau/bogen_*.jpg` рядом с `references/frames/` |
| Правка | то же с `--nur p03,p07` | каждый план ≥ 8 |
| Чистовые фоны и кадры | `rendern.py $F platten` → `bogen` → `bilder` | лист чистовых кадров просмотрен |
| Найти звук | `python3 $T/scripts/klang.py suche "coin drop"` | имена для `b.ton` (`klang.md` §4) |
| Звук | `python3 -W ignore $T/scripts/ton.py $F` **до** `film` | −15 ± 1 LUFS, LRA ≥ 2 |
| Фильм | `rendern.py $F film` | `film.mp4` |
| Проверка | `pruefen.py $F film`, `detail`, `vergleich`, `streifen pNN 10` | чек-лист `SKILL.md` §4 |

После правки `assets/` → `platten --neu`; после правки `film.py` или `engine/` → `bilder --neu` (или `--nur`).

## Время и машина
4 ядра, без видеокарты: черновой фон ≈ 20 с, чистовой ≈ 60 с, 1 с готового видео ≈ 20–25 с работы, план с `fahrt` вдвое дольше. Минута ролика ≈ 1–1.5 часа. Долгие шаги запускай **в фоне** с логом; всё можно прервать и продолжить: делается только недостающее. Длинный ролик делай частями по 60–90 с: `--nur`.
