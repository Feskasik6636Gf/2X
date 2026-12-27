# Персонажи: параметры, эмоции, движения

Единица **H** = диаметр головы героя (в мире .5 м × `mass`). Все числа измерены по референсу, см. `STYLE_BIBLE.md` §1–2.

## 1. Создать персонажа
```python
FIG['ben'] = figur('held')                       # герой канала (аватар), готов целиком
FIG['mutter'] = figur('frau', haar='dutt', haarfarbe='#7a3a1e', oben='mantel', obenfarbe='#2f8f8a', muede=.75)
```
**Основа `typ`:** `held` (герой канала) · `teen` (подросток, лысый) · `kind` (≈8 лет) · `kleinkind` (≈5) · `frau` · `mann` · `dick` · `muskel` · `alt` · `hungrig`.

| Параметр | Значения |
|---|---|
| **Тело** | `bauch 0–1` живот · `muskel 0–1` (от .45 руки-бицепсы) · `duenn 0–1` · `breite .8–1.2` · `beine .36–1.1` · `rumpf .56–1` · `hals 0–.2` · `mass .8–1.3` рост |
| **Возраст** | `alt 0–1` морщины; тип `alt`; седые волосы `#c9c4d6` |
| **Лицо** | `kopfform` ball / breit (щёки) / birne (узкий подбородок) · `auge` · `braue` · `wimpern` ресницы · `ohr` |
| **Волосы `haar`** | None (лысый) · **wuschel** (лохматые пряди героя) · kurz · pony · scheitel · seite · bob · lang · dutt · zopf · zoepfe · afro · locken · stachel · buerste · iro · glatze |
| **Борода `bart`** | schnauz · zwirbel (закрученные усы) · voll · spitz · stoppeln; можно вместе: `('schnauz','stoppeln')` |
| **Очки `brille`** | `True` толстые · `('rund','#4a2c1c')` тонкие · `('sonne','#1f1738')` тёмные |
| **Головной убор `hut`** | **strick** (вязаная с отворотом) · muetze (с помпоном) · kappe · schirm · polizei · koch · helm · stroh · krone · zylinder, с цветом: `('polizei','#2f4f9a')` |
| **Верх `oben`** | hoodie · pulli · shirt · top · hemd · karo · streifen · jacke · mantel · kittel · weste · latz · kleid. Цвета: `obenfarbe`, `innen`, `zweit` |
| **Низ `unten`** | jeans · shorts · rock · barbein, `untenfarbe` |
| **Обувь** | sneaker · stiefel · barfuss, `schuhfarbe`, `schuhzweit` |
| **Украшения `schmuck`** | кортеж: `('krawatte',)`, `('schuerze',)`, `('rucksack',)` … |
| **Состояние 0–1** | **`hunger`** голод целиком: впалые щёки, двойные мешки, тонкая шея с жилами, костлявые руки (.4 похудел, .75 щёк нет, 1 как у автора 02 10:13) · `muede` мешки · `traene` слёзы · `schweiss` пот · `wange` румянец · `pflaster` пластырь · `haut` цвет кожи: по умолчанию белый, у героя тоже (болен `#dfe6d2`, загорелая `#dca07a`, тёмная `#8a5638`) |
| **Мелочи** | `iris` цвет глаз снизу (герой `#8a3d12`) · `oesen` металлические кольца у шнурков худи |

**Правила**
- **Герой канала = `figur('held')`**: лицо, волосы и кожа одинаковы в каждом ролике. **Тело и одежда следуют теме** (`SKILL.md` §2). Темы нет → салатовое худи с «?». По истории: `figur('held', oben='kittel', obenfarbe='#ffffff')`. Головной убор по сюжету: `hut=('helm', '#ffd34a')`, волосы под ним прижимаются сами. Знак «?» есть только на худи.
- Его салатовый `#a4f000` больше никто не носит. Не ставь его вплотную на яркую траву и листву: сделай их темнее, размой или поставь его на дорогу, песок, стену.
- С волосами герой выше лысого на .30 H и шире на .35 H с каждой стороны. Камеру поднимай так, чтобы волосы и число над ними были в кадре **в конце наезда** тоже. Число над головой: `y=-1.02` (у лысых `-.80`).
- Фирменный жест с аватара: `ben.pose(t, 'pistole', .2).mimik(t, 'frech')`. Ставь 1 раз за ролик, на шутку или концовку.
- Второстепенный = причёска-силуэт + 1 яркая вещь + 1 аксессуар.
- Толпа: `b.menge(n, x0, x1, y0, y1, seed)` даёт приглушённых людей с разными причёсками. Проверено до 30 человек. Сотни людей, как в референсе (04 2:22, 10 10:30), не проверялись: сначала сделай пробный кадр.
- **Вид следует истории.** «Потолстел», «накачался», «устал» меняется прямо в кадре: `ben.werde(t, .6, bauch=1, breite=1.12)`.

## 1а. Тема → тело, одежда, вещи
```python
welt_aller('dick')                                   # одна строка в film.py: жирные все, включая b.menge(...)
FIG['ben']  = kostuem('koch')                        # герой в костюме: лицо, волосы, кожа остаются
FIG['chef'] = kostuem('boss', 'mann', bauch=.8)      # другой человек: волосы из костюма, числа поверх
b.figur('dieb', 1, 2, 0, ausnahme=True)              # этот не подчиняется миру
```
| В теме звучит | `welt_aller` | Одежда | Вещи в мире (≥ 3) |
|---|---|---|---|
| все жирные | `dick` | своя, натянута на живот | бургеры, широкие лавки, пекарня, весы |
| все качки | `muskel` | майки, закатанные рукава | гантели, протеин, турник |
| голод, нет еды | `hungrig` | висит | пустая банка, пустые полки, очередь |
| все старые | `alt` | кардиган, очки | лавочка, аптека, трость |
| одни дети | `kinder` | яркая | мел, мяч, замок из подушек |
| все богатые | `reich` | костюм, галстук, цепь | золото, портреты, лимузин |
| у всех суперсилы | `superhelden` | трико, плащ, маска, у каждого свой цвет | дыры в стенах, сигнал в небе |
| эпидемия, усталость | `krank`, `muede` | обычная | платки, лекарства, кофе |

Можно складывать: `welt_aller('alt', 'muskel')`. Новый мир = одна функция в `WELTEN` (`engine/kostueme.py`).

**Костюмы `kostuem(имя)`:** praechtig (свой супергерой-звезда «Herr Prächtig») · superheld · schurke · ritter · koenig · pirat · cowboy · zauberer · astronaut · arzt · koch · polizist · feuerwehr · haeftling · boss · millionaer · bodybuilder · fussballer · bettler.

**Детали для своего костюма** (в `figur` и `kostuem`): `oben='suit'` трико · `umhang='#5a2f8f'` или `('#5a2f8f', .62)` плащ и длина · `guertel=(цвет, пряжка)` · `kragen` · `schaerpe` лента через плечо · `schultern` `'platte'` / `'gold'` · `handschuh`, `schaft` = `(цвет, кант)` · `maske` · `klappe=True` повязка · `emblem=stern() / blitz() / sonne() / wappen() / buchstabe('B') / nummer(10) / abzeichen()` · шляпы ещё: pirat, cowboy, zauber, astro, stirnband. Суперсила: `strahl(g, x0, y0, x1, y1, t)`.
Рецепт: силуэт (шапка или плащ) + 2 цвета + 1 знак. Узнаётся чёрным пятном → хорошо.
**Известных персонажей не перерисовывай**, даже с мелкими заменами: бери роль и характер, а имя, форму и цвета придумай.

## 2. Эмоции (`mimik`)
cool · neutral · grinsen · froh · lachen · staunen · wach · traurig · weinen · wuetend · bruellen · angst · muede · skeptisch · ruhig · verliebt · begeistert · verlegen · ekel · stolz · benommen · frech (наглая улыбка с зубами).
Тонкая настройка поверх: `q.mimik(t, 'traurig', .16, mo=.35)`. `mo` рот открыт 0–1.2, `mk` улыбка −1…1, `lid` веко 0–1, `bl/br` высота брови, `wl/wr` угол брови, `blick/blicky` взгляд.
Без причины держи `cool`: это лицо стиля. Сильная эмоция живёт .6–1.5 с.

## 3. Позы (`pose`)
stehen huefte huefte_r achsel offen praesentieren zeigen zeigen_l zeigen_hoch finger ich winken jubeln jubeln_offen verschraenkt denken gruebeln schlau kopf_halten augen_zu mund_zu facepalm erschrocken halten halten_r halten_hoch zeigt_ding handy telefon lesen trinken essen flehen stopp daumen sieg schultern_tief wut klatschen salut schieben ziehen tragen_schwer anlehnen hocken ducken sitzen sitzen_seite tisch aufstuetzen schlafen_sitz boden_sitz schleichen schreiben klopfen pistole.

Своя поза = готовая + числа: `q.pose(t, 'offen', .3, yaw=20, rx=.40, ry=.18, rh='flach')`.
`lx,ly / rx,ry` кисть от плеча в H (x вправо, y вниз, досягаемость .71 × `arm`) · `lb/rb` ±1 куда смотрит локоть · `lh/rh` форма кисти: ruhe offen winken zeigen faust griff prise daumen sieg drei flach pistole · `lr/rr` поворот кисти · `lo/ro=1` рука поверх лица · `yaw` поворот тела (0 к камере, + вправо, 172 спиной) · `kyaw nick kipp` голова · `lean` наклон · `hy` присесть · `lding/rding` вещь в руке.

## 4. Движение (все времена = секунды фильма)
```python
ben = b.figur('ben', x=-2.6, y=1.1, yaw=60).gehe(-.6, 2.2, -.35, 1.1)   # уже идёт, когда план начинается
ben.renne(t0, t1, x, y); ben.spring(t, h=.7, dx=.4)
ben.sitz(t, .36, 'sitzen', .34)        # высота сиденья в метрах: стул/диван .36
b.sprich(ben, wort('Hab'), wort('lieb', ende=True))   # губы идут по громкости голоса
ben.nicken(t); ben.schuetteln(t); ben.wink(t0, t1); ben.zittern(t0, t1); ben.lachen(t0, t1)
ben.blick(t, yaw=-8, nick=-8); ben.dreh(t, 40); ben.ding(t, 'r', RQ.handy()); ben.vor(t, RQ.paket())
ben.dazu(t0, t1, 'kopf', fn)           # рисунок, прикреплённый к голове: число, пузырь, искры
```
- Поза начинается за **.04–.10 с до слова** и приходит на слове; длительность .24–.34 с (6–8 кадров).
- Скорость шага ≈ 1.0–1.6 м/с, бег 3–4.5 м/с. Шагов движок считает сам, стопа не скользит.
- Реагирует второй персонаж позже: +.12…+.6 с.
- Диктор говорит → рот героя закрыт. Говорит персонаж → он в кадре.
- Каждые 1–1.5 с в кадре должно случиться что-то новое: поза, взгляд, вещь, число.

## 5. Вещи в руках (`requisiten`, `RQ`)
handy papier brief buch stift tasse glas flasche brot apfel pizza eis schluessel lupe geld muenze blume hammer schirm koffer tasche paket ballon pokal birne mikro taschenlampe besen loeffel schild fahne ball kuchen feuer · в воздухе: staub schreck herzchen zzz blase.
Бумага с текстом: `RQ.papier('2 Kugeln,\nbitte!', .78, .56, griff='unten')`, иначе рука закроет слова.
Еда крупно: dose(etikett, farbe, offen=) burger pizzastapel(n).
Звери (`TI`): hund katze taube huhn maus fisch moewe (`fliegt=`, `ruft=`, `hut=`) krabbe (`zwickt=`, `geht=`, `wuetend=`), ставить через `b.flach(lambda g, t: TI.hund(g, t), x, y)`.

**Нет нужной вещи → нарисуй её по правилам, не ставь кубик:**
```python
def gitarre(g):                      # (0,0) = где держит рука, 1 = H
    tinte(g, plus(kreis(0, .1, .17), kreis(0, -.1, .13)), P('#d9883a'), .018)   # силуэт одним контуром
    tinte(g, rechteck(-.03, -.62, .06, .5, .01), P('#7a4a2a'), .014)
    g.drawPath(kreis(0, .06, .05), P(TINTE)); strich(g, [(-.10, -.02), (-.06, .05)], .02, '#ffffff', .6)   # 1 блик
```
Рисуй в обычной функции с `g.save()`/`g.restore()` парами. Цепочки `g.save() or …` в lambda не работают: save() возвращает число, и остальное пропускается.
Сидит в мебели сбоку (шезлонг, кресло): ставь героя на 5–10 см **ближе к камере**, чем передний край мебели, иначе рейка пройдёт через тело.

Силуэт узнаётся за .5 с · 2–4 цвета · контур `TINTE` .014–.02 H · один блик · один тёмный край.
