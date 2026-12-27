# CHAOS;HEAD Love Chu☆Chu! — русский патч v0.1

**Первый в мире нативный русификатор для свежего ПК-порта CHAOS;HEAD Love Chu☆Chu! (PS3) от Committee of Zero на движке Impacto.**

Автор: **de mork** · Версия: **v0.1** · Платформы: **Windows · Linux · Steam Deck**

---

## Что это

Полный русский перевод визуальной новеллы **CHAOS;HEAD Love Chu☆Chu!** (CHAOS;HEAD らぶChu☆Chu!),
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
- **Все 131 статья TIPS** с русской сортировкой **А–Я** (категории `【А】…【Я】` в меню TIPS LIST).
- **Интерфейс**: 184 строки Lua-профиля — справка (управление, разделы) и достижения (названия и описания).
- **Субтитры** OP/ENDROLL/контракт/violet_prayer (424 строки в 20 файлах `.ass`), шрифты субтитров
  подобраны с поддержкой кириллицы (Russo One, Pangolin, Pacifico вместо Lilita One, Sour Gummy
  SemiBold, Swanky and Moo Moo; Doulos SIL и 源界明朝 уже поддерживают кириллицу).
- **Отдельные сейвы**: русский профиль хранит сохранения в `saves/chlcc/rus/`, не смешивая их с английскими.

### Дисклеймер по v0.1
- Патч и автоустановщик `install.py` разрабатывались и проверялись на **Linux**; полноценное тестирование на **Windows** и **Steam Deck** пока не проводилось (пути в коде кроссплатформенные — если столкнётесь с проблемой при установке на Windows, пожалуйста, откройте Issue).
- Перевод выполнен с помощью ИИ-пайплайна (DeepSeek) с глоссарием и сверкой с японским оригиналом,
  **вычитка и правка формулировок ещё идут по мере прохождения игры**. Возможны шероховатости,
  неудачные термины и опечатки — сообщения об ошибках очень приветствуются.
- Надписи, вшитые в **системные PNG** (главное меню, сохранение/загрузка, меню настроек, список трофеев
  и пр. — 11 изображений) и **титры внутри видео**, в v0.1 остаются на английском. Это этап полировки.
- Караоке-субтитры (`*_karaonly.ass`) не переводятся; переводятся только реплики (`*_tlonly.ass`).
- В 12 случаях поле перевода sort-ключа TIPS содержало описание статьи вместо ключа — для стабильности
  сборка автоматически оставляет там английский ключ (сортировка при этом полностью рабочая).

---

## Установка

### Требования

- Установленная **CHAOS;HEAD Love Chu☆Chu! (PS3)** с **Impacto** (Committee of Zero) и английским
  патчем (в директории данных Impacto должна быть папка `patches/english/`).
- **Python 3.8+** — только для автоматического установщика `install.py` (для ручной установки не нужен).

### Способ 1: автоматический (рекомендуется)

1. Закройте игру.
2. Скачайте `CHLCC_RuPatch_v0.1.zip` из раздела **Releases** и распакуйте в любую папку.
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

## Для разработчиков: структура репозитория

```text
ru-patch/
├── extracted/                 # тексты для перевода (JSON, отслеживаются Git)
│   ├── scripts/<ИМЯ>.json     # 94 скрипта c0script.cpk (21 710 строк)
│   ├── ui_lua.json            # строки интерфейса из Lua-профиля (184)
│   ├── subtitles.json         # субтитры .ass (424 строки в 20 файлах)
│   └── README.md              # формат JSON и плейсхолдеров
├── patches/russian/           # готовый патч (копируется в Impacto)
│   ├── profiles/chlcc/*.lua   # Lua-профиль Russian
│   └── gamedata/chlcc/
│       ├── font-lb/           # кириллический атлас LanguageBarrier + widths.bin
│       ├── fonts/             # шрифты субтитров
│       ├── subtitles/         # .ass с русским текстом
│       ├── achievements/      # иконки достижений
│       ├── system.mlp + system/  # ID00026/ID00027 из английского патча (нужны sprites.lua)
│       └── c0script.cpk       # собранный архив скриптов (в .gitignore)
├── tools/
│   ├── common.py              # плейсхолдеры, charset, ширины, TIPS-структура
│   ├── export_text.py         # выгрузка текста из EN/JP скриптов, Lua и .ass в JSON
│   ├── build_font.py          # charset.lua, атлас кириллицы, compiler-charset
│   ├── pack.py                # валидатор + сборка CPK / Lua / субтитров
│   ├── build_release.py       # сборка CHLCC_RuPatch_vX.Y.zip
│   ├── install.py             # кроссплатформенный установщик
│   └── vendor/                # MagesScriptTool, mgs-spec-bank, CRI CPK (из coalesc3)
├── templates/                 # README_RU.txt и gamedefinitions_base.lua
├── source/                    # исходники для сборки (в .gitignore, см. ниже)
├── build/                     # промежуточные файлы (в .gitignore)
└── dist/                      # релизные архивы (в .gitignore)
```

### Формат перевода

В JSON заполняется только поле `"ru"` (пустая строка = оставить английский оригинал).
Поля `en`, `jp`, `speaker_en`, `speaker_jp` — для справки. Плейсхолдеры `{{TAG_01}}`, `{{TAG_02}}`…
из поля `tags` нужно перенести в `ru` все и ровно по одному разу; курсив оформляется парным тегом
`<i_block>…</i_block>` (при сборке он разворачивается в посимвольный `<i>c</i>`, как в английских скриптах).
Подробнее — в [`extracted/README.md`](extracted/README.md).

### Как переводить и собирать

```bash
python tools/pack.py              # проверить и собрать; пустые ru → English
python tools/pack.py --strict     # релизный режим: пустые ru — ошибка
python tools/pack.py --no-compile # только пересобрать Lua/субтитры, без .NET
```

`pack.py` проверяет: все `{{TAG_XX}}` на месте (нет пропущенных, лишних, дублей); корректность
`<i_block>`; отсутствие символов вне charset профиля; ширину строк по `widths.bin` (диалог — до 4 строк
при 32 px и 960 px; UI — одна строка до 920 px; TIPS — подписи до 920 px, описания до 10 строк при
24 px и 760 px; субтитры — до 70 символов). Нарушения ширины выводятся предупреждениями со списком id.

Сборка перекомпилирует `.scs/.sct` через MagesScriptTool (charset `chaos_head_lcc-ru` с кириллицей в
normal- и italic-таблицах), упаковывает 94 скрипта в `patches/russian/gamedata/chlcc/c0script.cpk`,
обновляет строки в `helpmenu.lua`/`achievementsystem.lua` и тексты субтитров, генерирует
`patches/russian/profiles/chlcc/tipssystem.lua` с расширенным `SortCategoryMapping`.

<details>
<summary><b>Сборка из исходников (pack.py, build_release.py, build_font.py)</b></summary>

#### Требования

- Python 3.10+, для `tools/build_font.py` — пакеты `Pillow`, `numpy`, `fonttools`.
- .NET Runtime 8+ (`dotnet`); скрипты сами выставляют `DOTNET_ROLL_FORWARD=LatestMajor`.
  `dotnet` ищется в переменной `DOTNET`, затем в `PATH`, затем в `~/dotnet/dotnet`.
- Все пути в скриптах относительные (`pathlib`), сборка работает на Linux и Windows.

#### Что нужно для сборки (в репозиторий не входит)

`.gitignore` исключает тяжёлые бинарники, поэтому для сборки из чистого клона нужно положить в
`source/` исходные ассеты (они берутся из установленного Impacto и английского патча
`patches/english/`):

```text
source/
├── c0script_en.cpk            # patches/english/gamedata/chlcc/c0script.cpk
├── eng_decomp/ jp_decomp/     # .scs/.sct (EN — decompile c0script_en.cpk; JP — decompile gamedata/chlcc/SCRIPT.CPK + 5 jp-скриптов из patches/japanese)
├── subtitles_en/              # patches/english/gamedata/chlcc/subtitles/*.ass
├── font-lb/                   # impacto/resources/chlcc/font-lb/{foreground.png,outline.png,widths.bin}
├── font-atlas/NotoSans-Regular.ttf
├── script_class/script.cls    # coalesc3/data/chaos_head_lcc/cls_ps3_eng/script.cls
├── charset_en.lua, font_base.lua, tipsmenu_base.lua, tipssystem_base.lua, ...
```

#### Шаги сборки

```bash
# 1. (если менялся текст или шрифт) выгрузка текста и генерация шрифта
python tools/export_text.py
python tools/build_font.py        # нужен venv с Pillow/numpy/fonttools

# 2. релизная сборка: pack.py --strict + zip
python tools/build_release.py --run-pack --strict
# результат: dist/CHLCC_RuPatch_v0.1.zip

# 3. установка в Impacto
python tools/install.py
# проверить без изменений: python tools/install.py --dry-run
```

Параметры `build_release.py`:

```text
--version 0.1     версия в имени архива
--out DIR         куда положить zip (по умолчанию dist/)
--run-pack        запустить tools/pack.py перед упаковкой
--strict          передать --strict в pack.py (все строки должны быть переведены)
--no-pack         не запускать pack.py
```

#### Шрифт LanguageBarrier

Исходный атлас Impacto (`resources/chlcc/font-lb`, 64×39 ячеек по 64×64 px, 2453 английских символа)
не содержит кириллицы. `tools/build_font.py`:

- копирует все исходные ячейки пиксель-в-пиксель;
- добавляет 69 символов (`А–Я`, `а–я`, `Ё`, `ё`, `№`, `«`, `»`) в normal-слоты 2453–2521 и их
  наклонные (italic, сдвиг 12°) копии в слоты 2522–2590;
- рендерит глифы Noto Sans Regular 48 px по метрикам оригинала (origin x=8, baseline y=49),
  синтезирует 7-проходную обводку с той же шкалой альфы, что у mgsfontgen-dx (`255/ceil(i/1.5)`);
- пишет атлас 4096×2624 (сетка 64×41), `widths.bin` на 2624 байта, `charset.lua` и компиляторный
  charset `tools/vendor/mgs-spec-bank/charset/chaos_head_lcc-ru.json` (регистрируется в `data.yaml`
  как `chaos_head_lcc-ru`).

Профиль `patches/russian/profiles/chlcc/font.lua` переопределяет пути и размеры сетки шрифта
`LanguageBarrier`. `vfs.lua` монтирует `russian/gamedata/chlcc/system.mlp` с двумя листами
(`ID00026.png` — DelusionHeart, `ID00027.png` — GuideSpritesNoIcons), которых нет в базовом
`SYSTEM.CPK` (там id 0–25); без них падал `Profile::LoadSpritesheets()`.

#### TIPS: строки 5 и 10 `_tips.scx`

`_tips.scx` состоит из 13 UI-строк (id 0–12) и 131 записи `dw N, [pad, title, reading, sortKey,
content1..contentN]` (у 8 записей по два content-стринга). В игре участвуют две структурные строки:

- **строка 10** (`SortStringIndex`, 144 символа: кана, пары `aA…zZ`, цифры, `@`, `β`) — алфавит
  сортировки; в сборке к ней дописываются 33 пары `АаБб…Яя` (итого 210);
- **строка 5** (`CategoryStringIndex`, 84 символа: кана, `A–Z`, цифры, `@`, `β`) — алфавит
  заголовков категорий; к ней дописываются 33 заглавные буквы `АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ`
  (итого 117).

`SortCategoryMapping[i]` (i — позиция в строке 10) указывает на индекс символа-заголовка **в строке 5**,
поэтому оба массива расширяются согласованно, а `tipssystem.lua` генерируется автоматически.
Для `sortKey` сборка отклоняет перевод, если он длиннее 40 символов, содержит теги/переносы или
начинается с символа вне алфавита сортировки, и подставляет английский ключ (предупреждение
`tips sort key replaced…`).

</details>

---

## Благодарности

- **Committee of Zero** — за Impacto, английский патч и инструменты `coalesc3` / `MagesScriptTool`.
- **de mork** — автор перевода и сборки русификатора.

## Обратная связь

Нашли опечатку, неудачную фразу или баг отображения? Присылайте Issue с указанием момента в игре
(сцена/файл/строка) и, если возможно, скриншотом.
