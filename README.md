# CHAOS;HEAD Love Chu☆Chu! — русский патч v0.4

**Русификатор для свежего ПК-порта CHAOS;HEAD Love Chu☆Chu! (PS3) от Committee of Zero на движке Impacto.**

Автор: **de mork** · Версия: **v0.4** · Платформы: **Windows · Linux · Steam Deck**

---

## Что это

Полный русский нейро-перевод визуальной новеллы **CHAOS;HEAD Love Chu☆Chu!** (CHAOS;HEAD らぶChu☆Chu!),
оформленный как отдельный профиль патча **`Russian`** в [Impacto](https://github.com/CommitteeOfZero/impacto).

Патч устанавливается рядом с Impacto и **не заменяет оригинальные файлы игры** — английский и японский
патчи остаются нетронутыми, переключение между языками делается одной строкой в конфиге.

### Особенности

- **Отдельный профиль `Russian`** в `gamedefinitions.lua`; оригинальные файлы Impacto и игры не изменяются.
- **Windows, Linux и Steam Deck** — установщик сам находит директории Impacto на всех платформах.
- **Нативные кириллические шрифты** для движка Impacto (атлас `LanguageBarrier` в формате mgsfontgen-dx):
  - добавлены `А–Я`, `а–я`, `Ё`, `ё`, `№`, `«`, `»`;
  - сделаны наклонные (italic) глифы для внутренних монологов и «иллюзий»;
  - сетка атласа расширена до 64×41 (4096×2624), оригинальные глифы сохранены пиксель-в-пиксель.
- **Переведены все 94 сценария** (`c0script.cpk`, 21 710 строк): сюжет, имена, выборы, системные сообщения.
- **Все 131 статья TIPS** с русской сортировкой **А–Я** (категории `【А】…【Я】` в меню TIPS LIST); в v0.2 сортировка и заголовки категорий полностью исправлены. Для исправления падения при повторном открытии TIPS LIST требуется Impacto 1.0.1-dev.1374 или новее.
- **Интерфейс**: 184 строки Lua-профиля — справка (управление, разделы) и достижения (названия и описания).
- **Субтитры** OP/ENDROLL/контракт/violet_prayer (424 строки в 20 файлах `.ass`), шрифты субтитров
  подобраны с поддержкой кириллицы (Russo One, Pangolin, Pacifico вместо Lilita One, Sour Gummy
  SemiBold, Swanky and Moo Moo; Doulos SIL и 源界明朝 уже поддерживают кириллицу).
- **Отдельные сейвы**: русский профиль хранит сохранения в `saves/chlcc/rus/`, не смешивая их с английскими.

### Что нового в v0.4

- **Второй проход вычитки**: 152 глоссарные и стилистические правки, а также 8 правок женского POV-рода Рими — исправлено согласование рода в её внутренних монологах.
- **Финальная глоссарная нормализация**: приведены к каноническому глоссарию 160 строк перевода.
- **Караоке в опенингах**: исправлен межбуквенный интервал (Spacing) ромадзи-стилей после замены декоративных шрифтов на кириллические аналоги — латинские буквы больше не слипаются в OP_karaonly — OP4_karaonly.

### Что нового в v0.3

- **Точечные правки перевода (340 строк)**: исправлена шутка в прологе; интернет-сленг и аббревиатуры (`GJ`, `DQN`, `OMG`, `WTF`, `LOL` и др.) оставлены латиницей; `wrongsider`/`rightsider` приведены к «вронгсайдер»/«райтсайдер»; уточнены вежливые обращения Юа Кусуноки и взрослых (врачей, учителей) к Такуми; исправлены местоимения и согласование.
- **Обновлён глоссарий** `tools/glossary.json` (и копия `glossary.json` в корне): добавлены правила по интернет-сленгу латиницей, вронгсайдеру/райтсайдеру и вежливым обращениям.
- **TIPS LIST**: падение при повторном открытии и переключении вкладок TIPS LIST было ошибкой движка Impacto (use-after-free `CurrentlyFocusedElement`/`FocusStart` в `TipsMenu::Init`, исправлено upstream-коммитом `82a480f5`). В стабильной Impacto 1.0.0 этот баг присутствует — используйте Impacto 1.0.1-dev.1374 или новее.

### Что нового в v0.2

- **Исправлена сортировка TIPS**: в `_tips.scx` строка 10 (алфавит сортировки) дополнена 33 парами `АаБб…Яя` и всеми знаками пунктуации/типографики из sort-ключей (247 символов), строка 5 (заголовки категорий) — 33 заглавными `А…Я`; `SortCategoryMapping` в `tipssystem.lua` генерируется согласованно (247 записей). Устранены иероглифы/обрезка заголовков вроде `[英]`/`[` и «плавающие» зависания при сортировке TIPS.
- **Добавлен каноничный глоссарий** `tools/glossary.json` (копия — `glossary.json` в корне): 20 персонажей со стилями и правилами склонения, 33 термина, 7 антикалек.
- **Глубокая вычитка перевода**: 2 646 строк исправлено по падежам, склонениям имён (Такуми, Рими, Нанами, Кодзуэ, Аясэ и др.), родам, согласованию и лексике — убраны кальки с английского, оживлены реплики в стиле персонажей, приведены к глоссарию фирменные фразы.
- **Добавлен `tools/proofread.py`** — многопоточный (40–50 потоков) скрипт вычитки через DeepSeek API с батчами по 45 последовательных строк, чекпоинтами, вшитым глоссарием и авто-ретраем при повреждении тегов.

### Дисклеймер по v0.4
- Патч и автоустановщик `install.py` разрабатывались и проверялись на **Linux**; полноценное тестирование на **Windows** и **Steam Deck** пока не проводилось (пути в коде кроссплатформенные — если столкнётесь с проблемой при установке на Windows, пожалуйста, откройте Issue).
- Перевод выполнен с помощью ИИ-пайплайна (DeepSeek) с глоссарием и сверкой с японским оригиналом,
  **вычитка и правка формулировок ещё идут по мере прохождения игры**. Возможны шероховатости,
  неудачные термины и опечатки — сообщения об ошибках очень приветствуются.
- Надписи, вшитые в **системные PNG** (главное меню, сохранение/загрузка, меню настроек, список трофеев
  и пр. — 11 изображений) и **титры внутри видео**, в v0.4 остаются на английском. Это этап полировки.
- Караоке-субтитры (`*_karaonly.ass`) не переводятся; переводятся только реплики (`*_tlonly.ass`).
- В 12 случаях поле перевода sort-ключа TIPS содержало описание статьи вместо ключа — для стабильности
  сборка автоматически оставляет там английский ключ (сортировка при этом полностью рабочая).

---

## Установка

### Требования

- Установленная **CHAOS;HEAD Love Chu☆Chu! (PS3)** с **Impacto** (Committee of Zero) и английским
  патчем (в директории данных Impacto должна быть папка `patches/english/`).
- **Impacto 1.0.1-dev.1374 или новее** — в стабильной Impacto 1.0.0 есть падение при повторном открытии TIPS LIST; обновите движок до dev-сборки с исправлением (upstream-коммит `82a480f5`).
- **Python 3.8+** — только для автоматического установщика `install.py` (для ручной установки не нужен).

### Способ 1: автоматический (рекомендуется)

1. Закройте игру.
2. Скачайте `CHLCC_RuPatch_v0.4.zip` из раздела **Releases** и распакуйте в любую папку.
3. В этой папке выполните:

   ```bash
   python install.py
   ```

   На Windows команда может называться `py install.py` или `python install.py`
   (если Python не установлен — поставьте с python.org с галочкой «Add Python to PATH»).
   На Steam Deck — переключитесь в Desktop Mode и запустите `python3 install.py` в Konsole.

Установщик сам найдёт директории Impacto и:

1. скопирует `patches/russian/` в директорию данных Impacto;
2. добавит профиль `Russian` в `gamedefinitions.lua` (с резервной копией `.bak`; English и Japanese
   сохраняются);
3. выставит в `userconfig.toml` в секции `[GameSettings.chlcc]`:
   ```toml
   PatchProfile = "Russian"
   UsePatch = true
   ```
   чтобы игра сразу запускалась с русским патчем.

Полезные ключи:

```text
python install.py --dry-run          только показать, что будет сделано
python install.py --no-profile       установить, но не менять выбранный патч
python install.py --data-dir DIR --config-dir DIR   указать пути вручную
python install.py --uninstall        удалить русификатор и вернуть профиль English
```

Где Impacto хранит файлы:

| Платформа | Данные (`<данные>`) | Конфиг (`<конфиг>`) |
|---|---|---|
| **Windows** | `%LOCALAPPDATA%\Committee of Zero\Impacto` | `%APPDATA%\Committee of Zero\Impacto` |
| **Linux** | `~/.local/share/Committee of Zero/Impacto` (или `$XDG_DATA_HOME`) | `~/.config/Committee of Zero/Impacto` (или `$XDG_CONFIG_HOME`) |
| **Steam Deck** | как Linux (Desktop Mode, Konsole). Impacto — нативный бинарник, Proton не нужен | как Linux |

Если на Steam Deck Impacto запускается через Proton/Wine — укажите пути вручную
ключами `--data-dir` и `--config-dir`.

### Способ 2: ручной (без Python)

В архиве рядом с `install.py` лежит готовый `gamedefinitions.lua` с уже добавленным профилем `Russian`.

1. Скопируйте папку `patches/russian` в `<данные Impacto>/patches/`.
2. Замените `<конфиг Impacto>/gamedefinitions.lua` файлом `gamedefinitions.lua` из архива — либо
   в своём файле в блоке `chlcc -> Patch = { ... }` добавьте строку, сохранив English и Japanese:
   ```lua
   Russian = root.BasePaths.RootPatchesDir .. "/russian/profiles/chlcc/patch.lua",
   ```
3. В `<конфиг Impacto>/userconfig.toml` в секции `[GameSettings.chlcc]` установите:
   ```toml
   PatchProfile = "Russian"
   UsePatch = true
   ```
4. Запустите игру. Чтобы вернуть английский — `PatchProfile = "English"`.

### Удаление

```bash
python install.py --uninstall
```

или вручную: удалить `<данные Impacto>/patches/russian` и строку `Russian` из `gamedefinitions.lua`,
вернуть `PatchProfile = "English"` в `userconfig.toml`.

---

## Скриншоты

<img width="2560" height="1440" alt="image" src="https://github.com/user-attachments/assets/8a4d18db-06a0-4186-baa4-c89e8d94b3ab" />
<img width="2560" height="1440" alt="image" src="https://github.com/user-attachments/assets/4256e101-9fcf-4699-836c-ddabb809f4b7" />
<img width="2560" height="1440" alt="image" src="https://github.com/user-attachments/assets/cac12c37-9ddb-4c2f-b54d-93aada631e75" />

---

## Для разработчиков

- `extracted/` — тексты для перевода (`scripts/*.json`, `ui_lua.json`, `subtitles.json`); поле `ru` правится, пустое значение = английский оригинал.
- `tools/glossary.json` — каноничный глоссарий; `tools/proofread.py` — вычитка через DeepSeek API (`python3 tools/proofread.py --dry-run`, полный прогон с чекпоинтом `tools/proofread_checkpoint.jsonl`).
- Сборка и проверка: `python3 tools/pack.py --strict`, релиз: `python3 tools/build_release.py --run-pack --strict --version 0.4` → `dist/CHLCC_RuPatch_v0.4.zip`, установка: `python3 tools/install.py`.
- Подробности по шрифту, TIPS и сборке — в истории коммитов и `tools/common.py`.

---

## Шрифты и лицензии

- **Noto Sans** (SIL OFL 1.1) — кириллические глифы растрового шрифта диалогов `LanguageBarrier`.
- **Russo One**, **Pangolin**, **Pacifico** (SIL OFL 1.1) — замена шрифтам субтитров
  Lilita One, Sour Gummy SemiBold, Swanky and Moo Moo.
- **Doulos SIL**, **Futehodo-MaruGothic**, **KTEGAKI**, **Natsuzemi-MaruGothic-Black**,
  **genkai-mincho_edited**, **Lilita One**, **Sour Gummy SemiBold**, **Swanky and Moo Moo** —
  из оригинального английского патча Committee of Zero.
- Код инструментов сборки основан на проектах Committee of Zero: Impacto (ISC),
  coalesc3, MagesScriptTool, mgs-spec-bank.

---

## Благодарности

- **Committee of Zero** — за Impacto, английский патч и инструменты `coalesc3` / `MagesScriptTool`.
- **de mork** — автор перевода и сборки русификатора.

## Обратная связь

Нашли опечатку, неудачную фразу или баг отображения? Присылайте Issue с указанием момента в игре
(сцена/файл/строка) и, если возможно, скриншотом.

Сслыка на донаты: https://boosty.to/chlcc_ruspatch/donate
