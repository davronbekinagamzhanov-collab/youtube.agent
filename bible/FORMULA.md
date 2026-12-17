# Omar Why? — формула серии (читать перед написанием сценариев)

Канал: @omarwhyy, английский, США. Формат: «What if…?» Shorts 30–50 сек.
Рассказчик = Омар (голос Chatterbox, bible/voices_cb.json). Мустафа = «ты», с ним всё происходит, кричит 2–3 короткие реплики.
Религию и национальности не трогаем. Чужих персонажей (Marvel, аниме и т.п.) не используем. Только наука + свои существа.

## ГЛАВНЫЙ ФОРМАТ с 13.12.2026: «Imagine YOU…» (по анализу 23 вирусных видео, claude/analiz-video-2026-12-11.md)
- История от ВТОРОГО лица: первая фраза «Imagine you…» / «You're…» + ставка в первом кадре ($, °F, таймер, % выжить).
- Мустафа = «ты» в кадре (hero:true), Омар = рассказчик, считает РЕАЛЬНЫЕ последствия (налоги, физика, законы).
- Эскалация: HUD-цифра растёт каждые 3–5 сек (anim), на каждом шаге sfx boom/tick + звукоподражание текстом в props ({"txt":"THUMP!","c":"#ffd84d"}).
- Финал чередовать: (а) "choice": {"a":"…","b":"…"} + фраза «A or B? Comment 👇»; (б) СЕРИАЛ: клиффхэнгер + choice + "cta":"WINNER = PART 2 TOMORROW 👀" → следующая серия = Part 2 по самому популярному ответу (по умолчанию — более интересный вариант); (в) петля.
- 2 из 7 серий в неделю — «What if X disappeared/for 5 seconds» (проверенный формат), 1 — «как выжить при…» (факты по шагам), остальные — «Imagine you…» со ставкой.
- Выбор A/B — только безопасные дилеммы (деньги, время, риск). Никакого насилия, оружия, вреда людям.
- HUD для денег: {"key":"m","label":"💰 OFFER","pre":"$","unit":"","max":…}.

## Что доказанно залетает (разбор vidIQ, дек 2026; каналы 268–55K подписчиков, 0.5–19M просмотров)
1. «What if X disappeared for 5 seconds» (friction, oxygen, skeleton) — 1.5–3M.
2. «What if YOUR body…» (сердце колибри, ноги растут ×2 каждую секунду) — 1–3M.
3. «How would [существо] survive [своё свойство]» (дракон и его огонь) — 19M.
4. Космос: столкновения, чёрные дыры, скорость света 1 м/с — 0.8–1.1M.
5. Абсурдная математика: «сложить бумагу 42 раза» — 0.7M за 20 сек.

## Рецепт Zack D. Films (13M просмотров) — применять всегда
- Без приветствия. Первая фраза = «представь/в одну секунду…» + подвох.
- КАЖДАЯ фраза рассказчика = новое препятствие С ЧИСЛОМ (скорость, вес, градусы, проценты, время).
- Финал = итоговая цифра или вопрос.

## Анти-шаблон (риск потерять монетизацию)
- Структура может повторяться, но у каждой серии СВОЙ исход, свои 2 счётчика, минимум 3 разных фона, свои эффекты.
- Не повторять одну и ту же концовку 2 серии подряд. Тон 16+ (подростки и взрослые), никаких детских тем, «Made for kids» = No.

## Структура (обязательно)
- Строка 1 = хук ≤ 1.5 сек: сразу событие, без вступления. Таймлайн «SECOND 0».
- Лестница времени: SECOND 0 → +1 SECOND → … → BACK TO NOW. Каждые 3–5 сек новый «t», хуже, чем было.
- 2 HUD-счётчика, которые меняются (одна «норма» падает, «опасность» растёт).
- Каждая строка ≤ 16 слов. Реплики Мустафы ≤ 8 слов с тегом [gasp]/[chuckle].
- Пик на 70% длины (boom + shake), потом возврат.
- Финал (чередовать): (а) вопрос YES/NO в комменты; (б) клиффхэнгер + "cta": "PART 2 TOMORROW 👀" — тогда следующая серия ОБЯЗАТЕЛЬНО продолжение, и в weeks/ пометить «связать Part 1 → Part 2 (Related video)»; (в) петля: последняя фраза перетекает в первую.
- НИКОГДА не ставить пороги лайков («10K likes = Part 2»): для нового канала это выглядит нереально и снижает доверие.
- Все факты проверять поиском, источники в поле "sources". Нет источника — нет факта.

## JSON-схема эпизода (episodes/epNNN.json)
{ "title", "format":"whatif", "gap":6, "hud":[{key,label,unit,max,badBelow|badAbove,good?,bad?}], "sources":[...],
  "lines":[{ "who":"narrator|mustafa", "text", "bg", "t"?, "shot":"push|punch_m|shake|two",
    "big"?, "cta"?, "sfx":"boom|whoosh|tick|riser|pop|ding|scratch", "mood"?(shock|confused|smirk|happy),
    "hero"?:true (показать Мустафу), "vals":{key:число}, "anim"?:{key:[от,до]},
    "props"?:[{ "e":"эмодзи", "x":0-1080, "y":900-1700, "s":масштаб, "fx":"fall|fly|slide|float|shake|spin|grow|vanish", "d":задержка }] }] }
Фоны bg: night, beach, reef, space (vals.tilt), split, forest ("fire":true — костёр), house (окна загораются), elevator, mall, desert, money, и градиенты: day, street, lab, fire, ice, body, desert, toxic, dark.

## Воскресный разбор
- Если в weeks/ есть stats-*.md (цифры «chose to view» и досмотр от Давронбека) — выбери 3 лучших и 3 худших, повтори темы/хуки лучших, не повторяй худшие.

## Музыка
- Фоновая музыка подставляется автоматически (video/public/music/m1–m3, Фонотека YouTube, без указания авторства). Можно задать в эпизоде "music": "m2". Под голосом тихо, в паузах громче. Новые треки — только из Фонотеки YouTube с пометкой «не требуется указывать авторство».

## Публикация
Название = вопрос + 1 эмодзи. Описание: 1 строка + #whatif #science #facts #shorts + 1 тематический.
Not made for kids. Время: 22:00 и 05:00 Алматы (12:00 / 19:00 ET). 1 серия в день (лучше 1 сильная, чем 2 слабых).

## Очередь тем (новые сверху — из анализа)
- [x] Imagine you live on floor 9,000 (разведка 12.12, 1088x) — ep012/ep013
- [x] What if the Sun disappeared (разведка 12.12, 1029x) — ep014
- [x] What if Earth stopped spinning for 1 second (по мотивам «Earth lost these things», 1715x) — ep015
- [ ] Imagine you break a bone — what happens inside, second by second (разведка 12.12, 914x)
- [ ] Imagine you could steal speed with one touch (разведка 12.12, 898x)
- [x] Imagine a stranger offers you $10M to never touch your phone again
- [x] You're lost in a forest at −20°F with only a lighter
- [x] You find a gold bar the size of a car in your backyard
- [x] You win $100M at 18 — how much do taxes take?
- [x] You're stuck in an elevator for 3 days
- [x] A meteorite lands in your yard — can you sell it?
- [x] You find a diamond on a public beach — who owns it? (ep018, Arkansas)
- [ ] You inherit a skyscraper — what does it cost per month?
- [ ] You must survive one night in a mall after closing
- [ ] Every light in your city goes out at 3 AM
- [ ] You get $1 for every step you take
- [ ] You become the richest person on Earth for one day

## Старая очередь
- [x] ep003 Moon disappeared (готово)
- [x] ep004 Friction gone 5 seconds (готово)
- [x] Gravity off for 5 seconds
- [ ] How would a dragon survive its own fire
- [x] Earth stopped spinning for 1 second
- [ ] You fell into a black hole
- [ ] You had a hummingbird's heart
- [ ] Oxygen doubled for 5 seconds
- [ ] Speed of sound became 1 m/s
- [ ] Your bones became glass for 1 day
- [x] The Sun disappeared (8 minutes 20 seconds)
- [ ] Sharks could fly

## ОБЯЗАТЕЛЬНО (с 13.12.2026)
Перед каждым сценарием прочитай bible/LONG.md: чек-лист «как кино» (12 пунктов) применяется и к Shorts, где влезает. Каждую неделю: 7 Shorts + 1 длинная серия сериала (long/S1E0N.md, суббота 23:00).

## ПОСЕКУНДНАЯ КАРТА SHORT (с 17.12.2026, из разборов 11.12 и 17.12) — обязательна
0.0–1.0 с  ХУК: картинка-ставка + цифра крупно + ярлык раздела сверху (THE PRICE / DAY 1). Без вступлений.
1.0–3.0 с  Ставка словами: «Imagine YOU…». Мустафа в кадре, эмоция на лице.
каждые 2–3 с  Новая визуальная деталь: зум, UI-карточка, подпись-выноска, смена ракурса. Статики > 3 с нет.
каждые 5–8 с  Поворот «но… поэтому…» (Мустафа: «but what if…?» → Омар: «then…»). Скептик ↔ знающий.
каждый факт  Омар В КАДРЕ: табличка/доска с цифрой, сухая реплика. Минимум 4–6 появлений.
~середина   Смена палитры на повороте (день → тёмно-синий / красный) + звук-удар.
по ходу      Вставка телефона/чата или UI-карточки (цена, счётчик, push-уведомление), если уместно.
текст        3 слоя: ярлык раздела (мелко сверху) · фраза с плашкой на ключевом слове · одно крупное слово снизу.
звук         Каждое событие = SFX; музыка подложкой, удар в бит на ключевых цифрах.
финал        Карточка A/B двумя цветными кнопками + «Comment ___ for Part 2» (реальная цель) + последний кадр = первый (петля).
