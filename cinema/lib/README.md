# cinema/lib: полка готовых вещей
Начать ролик: `cinema/tools/new.sh epNNN` (пустая серия), потом писать только `cinema/epNNN/film.cpp`, функцию `scene()`. Образец: `cinema/ep051/film.cpp`.
Каталог в кадрах: `cinema/lib/test/film.cpp`, посмотреть полку N: `cinema/tools/blend.sh lib/test 360 "N*30+20" 8`.
Оси: x вправо, y вверх, z к зрителю, 1 = метр, рост героя около 2.6. `p` 0..1 по реплике, `L` секунды от её начала, `t` секунды ролика.

**Свет, одно слово, ПЕРВОЙ строкой сцены (сбрасывает настройки):** `light("night|sunset|storm|fire|day|room|deep|space", сила)`. Потом можно `G.front`, `G.clouds`, `G.fog`, `G.key`. Луна: `G.moon=1` и `MOON=1` в assets.sh. Земля: `G.earth=1`, `EARTH=1`. Космос с освещёнными героями: `G.sunlit=1`.
**Объёмы:** `smoke(p,высота,ширина,t)` `steam(...)` `fire(...)` `dust(p,V размер,t)` `mist(p,V размер,t)` `explosion(p,радиус,возраст 0..1)` `beam(откуда,куда,ширина,t)` `rays(p,сколько,длина,ширина,t)` `lamp(p,цвет,ватт)` `flash(...)`. Огонь и взрыв снимаются в 2–3 раза дольше обычного кадра: не ставить во все сцены.
**Твёрдое:** `sparks(d,p,возраст)` `embers` `debris` (камни) `shards` (осколки) `splash` `rain` `snowfall` `lightning(d,a,b,номер)` `cracks(d,p,радиус,рост 0..1)` `ground(d,материал,цвет)` `sheet` (вода) `holeIn` (дыра в полу) `tunnel` `island` `crater` (рана на планете).
**Камера:** `camPush` наезд, `camOrbit` облёт, `camPull` отъезд, `camPunch` удар (не больше 3 за ролик), `camFly` пролёт по точкам, `camClose` крупно лицо, `camSelfie`, `camPov` глазами, `camShake`.
**Материалы:** GLASS WET STONE ICE LEATHER SNOW SAND RUST OCEAN FOAM LAVAROCK STAR STEEL SOIL + старые CLOTH WOOD METAL GOLD GLAZE SKIN LEAF LAVA WATER.
**Места:** `nightTown` `splitTown` `beach`+`sea` `mountain` `kitchenRoom` `island` (космос). **Вещи:** table plate lidPot fridge kettle scales peak umbrella boat floatHouse suitcase phone mug pan egg tomato spoon remote blob.
**Герои (внешность не менять):** `feel(поза,"happy|proud|calm|fear|shock|sad|angry|think")`, `walk run jump panic hold point shrug tumble lie`, прохожие `crew`. Поворот головы и тела только плавно: `mix` и `s(a,b,p)`.
**Звуки в JSON:** `{"s":"lib:имя","line":0,"plus":0.5,"v":0.3}`, удар звука сам попадает в нужный момент; `dur` для фоновых. Имена: snd/index.json. Тишина перед ударом: `"silence":[{"line":11,"plus":1,"dur":0.5}]`.
**Настоящие записи (86, CC0, источники snd/SOURCES.txt), брать первыми:** металл metal1–5 metaltap hammer grate, дерево wood1–3 woodtap crate, камень stone1–3, стекло glass1–3, дверь dooropen doorclose doorslam knock lock unlock key rattle, удары slam1–3 punch1–2, посуда dishes cookware utensils, шаги footstep footwet footwood, вода splash2 plop water water2 pump bubble1 drink, бумага и ткань page crumple tear cloth velcro, монеты coins1–2 register, разное camera shutter phonering bell alarm spring1–2 squeak swish1–3 airrush rolling saw motor traffic typing thunder2 cork pop1 snap ding2 sparkle cymbal, мемы wahwah badum scratch drumroll applause claps wrong cartoonpop.
**Громкость фона** mix.py держит сам на 15 дБ ниже голоса, поле `under` меняет.
**Экран телефона:** `"phone":[{"line":1,"clock":1,"batt":84}]` в JSON.
**12 приёмов картинки:** небо с облаками, вода, отражения, рельеф, мягкие тени, частицы, свет в воздухе, цвет (из разборов), и ещё четыре, которые выбрал режиссёр: дымка вдали, размытие по глубине, свечение, просвет материала (кожа, лёд, стекло).

Правило: сделал новую вещь для серии, перенеси её сюда и впиши одну строку.
