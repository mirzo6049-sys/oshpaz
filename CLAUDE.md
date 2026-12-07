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
