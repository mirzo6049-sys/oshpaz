# Reels и Stories @oshpaztj

Ролики собираются кодом: HTML-таймлайн → кадры (Playwright/Chromium) → ffmpeg. Звук синтезируется (`audio.py`: дойра, дутар, эффекты), чужой музыки и видео нет.

    cd dev/reels
    python3 render.py                 # все 5 Reels → build/<имя>.mp4 + обложка
    python3 render.py quiz --stills=0,5,10   # только кадры для проверки
    python3 stories.py                # Stories и обложки Highlights → build/stories/

Ролики: `quiz` (угадай блюдо), `pov` (гости через 3 часа), `chefs` (набор ошпазов), `legend` (палов — шифр), `mama` (мама — гостья).
Для загрузки через браузер (лимит 3,8 МБ): `ffmpeg -i build/X.mp4 -vf hqdn3d=4:3:6:4 -c:v libx264 -preset slow -crf 23 -c:a aac -b:a 128k -movflags +faststart build/up/X.mp4`.
Подписи, расписание и план: https://claude.ai/artifact/7BvS9dQzcVUFTniHnpcYZe
