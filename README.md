```markdown
# Platformer

Overview:
- A simple, polished 2D platformer written in Python using Pygame.
- Includes multiple levels, collectible coins, enemies, moving platforms, and several platform types.

Main files:
- `src/main.py`: Main game loop and state management.
- `src/player.py`: Player class with health, invincibility frames, movement and animations.
- `src/enemy.py`: Enemy classes with basic patrol behavior.
- `src/coin.py`: Collectible coins with simple animations and collection effects.
- `src/platform.py`: Static and moving platforms and various platform types (grass, stone, wood, lava, etc.).
- `src/goal.py`: Level goal/flag.
- `src/level_loader.py`: Loads levels from simple text files.
- `src/menu.py`: Game menus (main menu, controls, credits, pause, win/lose screens).
- `src/settings.py`: Game settings, constants and helpers for graphics/sound.

Requirements:
- Python 3.8+
- pygame

Install & run:
```bash
python -m pip install --upgrade pip
pip install pygame
# then to run the game
python src/main.py
# or use the provided Windows launcher:
# run_game.bat
```

Controls:
- Left / Right arrows: Move
- SPACE / Up arrow: Jump
- ESC: Pause / Back
- R: Restart level

Notes:
- A basic sound manager is included in `src/settings.py`; place audio in the `assets` folder to enable sounds.
- You can edit or add level text files and load them via `src/level_loader.py`.

See the detailed feature list in `docs/FEATURES.md`.
```
# Platformer - مشروع ماريو

موجز:
- لعبة منصة احترافية بسيطة مكتوبة بـ Python + Pygame.
- تتضمن مستويات متعددة، عملات قابلة للجمع، أعداء، منصات متحركة وأنواع منصات مختلفة.

الملفات الرئيسية:
- src/main.py: حلقة اللعبة الرئيسية وإدارة الحالات.
- src/player.py: لاعب مع صحة، لا يتأثر لفترة قصيرة، وحركات/رسوم متحركة.
- src/enemy.py: أعداء بأنواع مختلفة وسلوك دوراني بسيط.
- src/coin.py: عملات متحركة ومؤثرة عند جمعها.
- src/platform.py: منصات ثابتة ومتحركة وأنواع (grass, stone, wood, lava، الخ).
- src/goal.py: علم النهاية/الهدف.
- src/level_loader.py: محمل مستويات من ملفات نصية.
- src/menu.py: قوائم اللعبة (القائمة الرئيسية، الضوابط، الكريدتس، إيقاف، فوز/خسارة).
- src/settings.py: إعدادات اللعبة والثوابت ومساعدة لرسومات/أصوات.

المتطلبات:
- Python 3.8+
- pygame

التثبيت والتشغيل:
```bash
python -m pip install --upgrade pip
pip install pygame
# ثم لتشغيل اللعبة
python src/main.py
# أو استخدم الملف الموجود في الجذر:
# run_game.bat (Windows)
```

التحكم:
- ← / → : الحركة
- SPACE / ↑ : القفز
- ESC : إيقاف مؤقت / العودة
- R : إعادة تشغيل المستوى

ملاحظات:
- مدير الصوت موجود كنسخة مبدئية في `src/settings.py` ويمكن توصيل ملفات صوت في مجلد `assets`.
- يمكنك تعديل أو إضافة مستويات نصية واستخدام `src/level_loader.py` لتحميلها.

انظر تفاصيل الميزات في `docs/FEATURES.md`.