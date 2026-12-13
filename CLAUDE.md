# oshpaz.tj — карта проекта (читать первым)

Маркетплейс личных поваров в Душанбе. PWA на Cloudflare Pages (корень репозитория = сайт), данные в Supabase `wdojgpjfxxbropuilnwj`.

## Где что лежит
- `dev/src/js/NN-*.js` — код приложения по темам: 00 состояние, 10 оплата, 12 push, 31 переводы (RU|TG|EN построчно), 41 фото блюд, 50 админка, 60 экраны, 75 бронирование, 80 обработчики кнопок, 90 запуск.
- `dev/src/css/*.css` — стили; `dev/src/index.template.html` — каркас; `dev/src/assets/` — фото (блюда: `dishes/` + `dishes.json`).
- `dev/tools/build_src.py` — собирает однофайловую версию; `dev/tools/build_web.py` — делает из неё сайт (вход через Supabase, PAYAPI, PUSHAPI, CSP).
- `dev/backend/` — SQL-миграции и edge-функции `pay`, `push` (копии того, что развёрнуто).
- Лендинг: `dev/tools/tilda_collage.py` → `tilda/oshpaz-collage.html` (блок T123 в Тильде, страница 449646203 — главная) и `about.html` (oshpaz.pages.dev/about).
- В корне: `index.html` (сгенерирован, руками не править), `sw.js`, `config.js`, `_headers` — правятся руками.

## Сборка и выкладка
`sh dev/build.sh` → `git add -A && git commit && git push` (Cloudflare выкладывает сам).
Тесты: `/home/claude/qa/{web,paytest,payvis,resp,pushtest}.py` (мок Supabase в `webmock.py`).

## Правила
- Телефоны и почта не попадают к другим пользователям: ID новых аккаунтов `u_<hex>`, у повара в `osh_chefs.doc` нет `phone`, звонить повару нельзя — только чат после оплаты.
- Оплату подтверждает только сервер. Секреты — в `osh_pay_secrets`/секретах функций, не в репозитории.
- Не трогать проекты zabondonn/choy/ibtido/ibtido-eu.

## Состояние (13.12.2026) — чтобы новый чат не начинал с нуля
- Сайт oshpaz.pages.dev, страница /about, Android 1.0.8 (`downloads/oshpaz.apk`). Ключ подписи хранится у владельца (резервная копия отправлена 13.12) — в новом чате попросить прислать файл .jks. Пакет для Google Play и инструкция: https://claude.ai/artifact/Hu4c8SNuPWkws3f3dkdEsE
- Антиспам: капча Turnstile на входе (секрет в Supabase ещё не вставлен владельцем), лимит регистраций и проверка дублей Gmail в `osh_register`.
- В базе только 2 аккаунта (g_mirzo6049 — админ, Alijo), поваров и заказов нет.
- Instagram @oshpaztj: 11 подписчиков, 6 постов-каруселей (исходники `dev/ig`). Чужой аккаунт oshpaz.tj — не наш.
- 13.12: сделаны 5 Reels, 6 Stories, 5 обложек Highlights (исходники `dev/reels`, см. README), описание профиля обновлено (призыв «ОШПАЗ» в Direct). План запуска, подписи, расписание с 15.12, KPI 30/60/90: https://claude.ai/artifact/7BvS9dQzcVUFTniHnpcYZe. Все 5 Reels запланированы в Instagram 13.12 (владелец сказал «сделай»): «Ищем ошпазов» опубликован 13.12 по просьбе владельца (https://www.instagram.com/oshpaztj/reel/Dg-P2F5hzce/), 17.12 POV, 19.12 квиз (20:00), 21.12 «Мама», 23.12 «Палов» — все в 19:30, кроме квиза. Stories со стикерами владелец ставит с телефона. Слова в Direct: «ОШПАЗ» (повара), «ХОЧУ» (лист ожидания).
- Маркетинговая стратегия: https://claude.ai/artifact/TK2aGeFb7EvwivSezJFm1Y
- Ждём от владельца: повара (лично), ключи Alif и ответ про карты из России, правила возврата и комиссия, Telegram Gateway для SMS, домен oshpaz.tj, аккаунт Google Play.
- Следующие задачи в коде (по команде «делай»): учёт источника заказа `?src=` и «Откуда узнали?», лист ожидания по городам, анкета «Стать поваром», подарочный сертификат.
