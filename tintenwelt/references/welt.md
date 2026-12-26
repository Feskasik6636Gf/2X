# Мир: дома, комнаты, транспорт, вещи

Метры. x вправо, y от камеры вглубь, z вверх. Герой стоит примерно на y = −1…1, задняя стена комнаты y = 0 (комната тянется к камере, y отрицательный).

## 1. Кулиса = функция
```python
@kulisse
def pizzeria():
    strasse(40, 4.6, .2, 2.3); haus(0, 4.6, 0, 6.2, 5, 3, '#f0cf6a', '#c22e22', shop=('PIZZERIA', '#c8352a'), seed=21)
    laterne(-3.4, 3.1, .12); moebel.tisch(1.9, 3.0, .12, .8, .8, .62, rund_=True); fahrzeuge.roller(-1.9, 3.1, .12, 12)
```
Импортируй модули **внутри** функции (`from haeuser import *` и т. д.): Blender нужен только при рендере фона.

| Модуль | Что есть |
|---|---|
| `haeuser` | haus (этажи, цвет, ставни, `shop=(имя, цвет)`, `licht=.5` окна ночью, balkon) · **aussentreppe** (лестница у стены, даёт большую тень) · **nachtstadt** (целый ночной город) · hochhaus · laden · turm · strasse · platz · laterne(an=) · bank · zaun · mauer · brunnen · wimpel · pfosten_schild · tafel · schriftzug · verbot |
| `raeume` | raum (своя комната) · kueche · wohnzimmer · kinderzimmer · klassenzimmer · flur · supermarkt; `nacht=True` включает лампу |
| `moebel` | tisch stuhl sofa sessel bett schrank kommode regal teppich bild_wand uhr fernseher kuehlschrank kuechenzeile lampe_tisch lampe_steh lampe_decke obstschale topf teller tasse buch wecker kiste koffer ball eimer staffelei_tafel |
| `fahrzeuge` | auto (klein, kombi, lieferwagen) · bus · fahrrad · roller · boot · eiswagen |
| `kueste` | meer (волны до горизонта) · insel · leuchtturm(an=) · linse · laterne_innen (комната лампы) · stube (каюта) · schiff · deck · schaum · fels · rettungsring · fass · konserven · ofen · liegestuhl |
| `natur` | baum busch hecke wiese blumen berg huegel wald stein topfpflanze boden |
| `welt` | kasten zyl kugel dreh prisma rohr flaeche + материалы matt lack metall putz holz ziegel dielen karo bruchstein gras stoff glas wasser leucht |

Высоты под кукол: сиденье .31–.38, стол .62, кухня .85, дверь 2.05, тротуар .12.

## 2. Правила сцены
1. **Три слоя:** передний край или предмет → герой → стена/улица на 2–5 м → дальний слой.
2. На каждом метре стены что-то есть: картина, полка, часы, окно, рейка, узор. На улице: ставни, ящики, вывеска, фонарь.
3. Стена двухцветная с рейкой, узор обоев 25–40 % силы.
4. Пара «тёплое + холодное»: жёлтая стена ↔ зелёный низ, рыжий дом ↔ синие ставни.
5. Фаска 1–3 см на каждом ребре (`r=.01–.06`), острых кубов нет.
6. Контура у 3D нет. Контур только у людей, зверей и вещей в руках.
7. Правило мира видно **вывеской** без слов (`pfosten_schild`, `verbot`).
8. **Дом снимай наискосок, не в лоб:** камера сдвинута вбок на 4–6 м, цель у дальнего угла, солнце `sonne=(34, ∓52)` с той же стороны, что и камера. На фасад падает одна большая тень: лестница, дерево за кадром, соседний дом (03 14:36).
9. Меняй место каждые 2–4 плана. Для 25 с нужно 5–7 кулис, на минуту 8–12.

## 3. Нет нужной вещи: строй
```python
def kaktus(x, y, z=0):
    m = matt('#4f9a4a', .8, .1); zyl(x, y, z + .12, .11, .55, m, rund=.10); [rohr([(x, y, z + .35), (x + u*.2, y, z + .36), (x + u*.2, y, z + .55)], .05, m) for u in (-1, 1)]
    dreh(x, y, z, [(0, 0), (.12, 0), (.15, .16), (0, .16)], matt('#c65a35', .8))
```
Порядок: силуэт из 3–8 простых тел → фаска → 2–3 цвета → одна деталь, по которой вещь узнают (кнопка, ручка, надпись) → посмотреть черновик рядом с `frames/`. Готовую вещь впиши в `assets/`, чтобы она осталась в скиле.
Картинка на поверхности: `tafel(x, y, z, b, h, lambda g, w, h: …, 'имя')` рисует 2D (экран, плакат, вывеска).
Движущаяся 3D-вещь (машина едет): `b.koerper(lambda x, y: auto(x, y), lambda t: (x(t), y), 'auto')`.

**Едет на скутере или велосипеде** (вещь = 3D, человек = кукла чуть ближе к камере):
```python
roller(.3, -.2, 0, 0, '#f2b82e')                                   # в кулисе
q = b.figur('teen', x=.06, y=-.42, z=.26, yaw=82); q.sitz(-1, .43, 'sitzen_seite', .01, yaw=82, rx=.86, ry=.34, lx=.88, ly=.30, rh='faust', lh='faust')
```
**Берёт вещь со стола:** рука `rh='offen'` тянется .34 с, нижний палец выше столешницы; в кадр касания `q.ding(t, 'r', …)` и вещь на столе исчезает (`bis=t`); потом поза `halten_r` .32 с.
**Ночной город:** `nachtstadt(24, 80, 3, 0, seed)` + вода `boden(120, 26, welt.wasser('#2c2a86', 5.), 5, -1.7)` + перила впереди, `licht='nacht'`, угол 52.

## 4. Эпохи, страны, погода
Меняются материалы и 3–4 предмета, стиль тот же: Средневековье = bruchstein + holz + факел + флаг; Япония = тёмное дерево, бумажные стены (`leucht` слабо), красный фонарь; космос = lack белый + leucht полосы + иллюминатор. Дождь `licht='regen'`, вода `licht='wasser'`.
**Шторм ночью:** `licht='nacht', lichtwerte=dict(kraft=.9, himmel=.40, sterne=False, wolkenfarbe='#39427e')` + `b.regen(300)` + `b.blitz(t)`. Белые облака ночью = ошибка, облака всегда темнее лица героя.

## 5. Кадрирование по высоте
Герой 1,45 м, центр головы на 1,2 м. Цель камеры (второй кортеж) по z: крупно 1,10–1,20, по пояс 1,0–1,1, сидит на полу .85, общий план с домом 1,7. Цель выше 1,5 = герой уезжает под нижний край.
**После правки в `assets/`** старые фоны не обновятся сами: `rendern.py ORDNER platten --neu --nur p03,p08`.
