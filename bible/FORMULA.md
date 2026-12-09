# Omar Why? — формула серии (читать перед написанием сценариев)

Канал: @omarwhyy, английский, США. Формат: «What if…?» Shorts 30–50 сек.
Рассказчик = Омар (голос Chatterbox, bible/voices_cb.json). Мустафа = «ты», с ним всё происходит, кричит 2–3 короткие реплики.
Религию и национальности не трогаем. Чужих персонажей (Marvel, аниме и т.п.) не используем. Только наука + свои существа.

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
Фоны bg: night, beach, reef, space (vals.tilt), split, и градиенты: day, street, lab, fire, ice, body, desert, toxic, dark.

## Воскресный разбор
- Если в weeks/ есть stats-*.md (цифры «chose to view» и досмотр от Давронбека) — выбери 3 лучших и 3 худших, повтори темы/хуки лучших, не повторяй худшие.

## Публикация
Название = вопрос + 1 эмодзи. Описание: 1 строка + #whatif #science #facts #shorts + 1 тематический.
Not made for kids. Время: 22:00 и 05:00 Алматы (12:00 / 19:00 ET). 1 серия в день (лучше 1 сильная, чем 2 слабых).

## Очередь тем
- [x] ep003 Moon disappeared (готово)
- [x] ep004 Friction gone 5 seconds (готово)
- [ ] Gravity off for 5 seconds
- [ ] How would a dragon survive its own fire
- [ ] Earth stopped spinning for 1 second
- [ ] You fell into a black hole
- [ ] You had a hummingbird's heart
- [ ] Oxygen doubled for 5 seconds
- [ ] Speed of sound became 1 m/s
- [ ] Your bones became glass for 1 day
- [ ] The Sun disappeared (8 minutes 20 seconds)
- [ ] Sharks could fly
