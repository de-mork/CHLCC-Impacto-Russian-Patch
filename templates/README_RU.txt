CHAOS;HEAD Love Chu☆Chu! — русификатор (Impacto), версия v0.4
================================================================

Что это
-------
Неофициальный русификатор для PS3-версии CHAOS;HEAD Love Chu☆Chu!,
работающий через Impacto (Committee of Zero) как профиль патча «Russian».
Установка не изменяет файлы игры и не затрагивает английский/японский патчи.

Что нового в v0.4
-----------------
* Второй проход вычитки: 152 глоссарные и стилистические правки, а также
  8 правок женского POV-рода Рими (согласование в её внутренних монологах).
* Финальная глоссарная нормализация: 160 строк приведены к каноническому
  глоссарию.
* Караоке в опенингах: исправлен межбуквенный интервал (Spacing) ромадзи-стилей
  после замены шрифтов — латинские буквы больше не слипаются в OP_karaonly —
  OP4_karaonly.

Что нового в v0.3
-----------------
* Точечные правки перевода (340 строк): шутка в прологе, интернет-сленг и
  аббревиатуры латиницей (GJ, DQN, OMG, WTF, LOL и др.), вронгсайдер/райтсайдер,
  вежливые обращения Юа и взрослых (врачей, учителей) к Такуми, местоимения.
* Обновлён глоссарий tools/glossary.json (и glossary.json в корне).
* TIPS LIST: падение при повторном открытии и переключении вкладок исправлено
  в движке Impacto (upstream-коммит 82a480f5); в стабильной Impacto 1.0.0 этот
  баг есть, поэтому нужна Impacto 1.0.1-dev.1374 или новее.

Что нового в v0.2
-----------------
* Исправлена сортировка TIPS: заголовки категорий отображаются как 【А】…【Я】,
  устранены иероглифы/обрезка и зависания при сортировке.
* Добавлен каноничный глоссарий glossary.json (имена, термины, стили, антикальки).
* Проведена глубокая вычитка перевода: исправлено 2 646 строк по падежам,
  склонениям имён, родам, согласованию и лексике (убраны кальки с английского).
* В архиве — скрипт вычитки tools/proofread.py для будущих обновлений перевода.

Что переведено в v0.4
---------------------
* Скрипты игры (c0script.cpk, 94 файла) — по мере заполнения перевода;
  незаполненные строки автоматически остаются на английском.
* Строки интерфейса в Lua (справка, достижения).
* Субтитры OP/ENDROLL/contract/violet_prayer (.ass).
* Кириллический растровый шрифт диалогов (LanguageBarrier) и шрифты субтитров.

Известные ограничения v0.4
--------------------------
* Надписи на системных PNG (главное меню, сохранение/загрузка, меню настроек,
  список трофеев и т.п.) и вшитые в видео титры пока остаются на английском —
  это этап полировки.
* Некоторые декоративные шрифты субтитров заменены на кириллические аналоги
  (Russo One, Pangolin, Pacifico).

Требования
----------
* Установленная CHAOS;HEAD Love Chu☆Chu! (PS3) с Impacto (Committee of Zero),
  в директории данных которого есть patches/english/ (английский патч).
* Impacto 1.0.1-dev.1374 или новее: в стабильной Impacto 1.0.0 падает повторное
  открытие TIPS LIST (исправлено в движке, upstream-коммит 82a480f5).
* Python 3.8+ (для запуска install.py).

Автор русификатора: de mork

Установка
---------
Закройте игру и распакуйте архив в любую папку, затем выполните в ней:

    python install.py

Скрипт сам найдёт директории Impacto:
  Windows:     данные  %LOCALAPPDATA%\Committee of Zero\Impacto
               конфиг  %APPDATA%\Committee of Zero\Impacto
  Linux:       данные  ~/.local/share/Committee of Zero/Impacto
               конфиг  ~/.config/Committee of Zero/Impacto
  Steam Deck:  то же, что для Linux (запускайте install.py в Desktop Mode из
               Konsole/терминала; Proton не нужен — Impacto нативный Linux-
               бинарник, пути XDG-стандартные). Если Impacto ставился через
               Proton/Wine, укажите пути вручную ключами --data-dir/--config-dir.

На Windows команда может называться `py install.py` или `python install.py`
(если Python не установлен — установите с python.org, галочка «Add Python to PATH»).
На Steam Deck при необходимости добавьте права: `chmod +x install.py` не требуется,
запуск через `python3 install.py`.

Скрипт сделает следующее:

  1. скопирует patches/russian/ в директорию данных Impacto;
  2. добавит профиль Russian в gamedefinitions.lua (English и Japanese сохраняются;
     перед изменением создаётся резервная копия gamedefinitions.lua.bak);
  3. выставит в userconfig.toml в секции [GameSettings.chlcc]
     PatchProfile = "Russian" и UsePatch = true, чтобы игра сразу запускалась
     с русским патчем.

Полезные ключи:
    python install.py --dry-run        — только показать, что будет сделано
    python install.py --no-profile     — установить, но не менять выбранный патч
    python install.py --data-dir DIR --config-dir DIR   — указать пути вручную
    python install.py --uninstall      — удалить русификатор (вернуть профиль English)

Ручная установка (без Python)
-----------------------------
В архиве рядом лежит готовый gamedefinitions.lua (с уже добавленным профилем Russian).
1. Скопируйте папку patches/russian в <данные Impacto>/patches/.
2. Замените <конфиг Impacto>/gamedefinitions.lua файлом gamedefinitions.lua из архива
   (или в своём файле в блоке chlcc -> Patch = { ... } добавьте строку:
     Russian = root.BasePaths.RootPatchesDir .. "/russian/profiles/chlcc/patch.lua",
   сохранив English и Japanese).
3. В <конфиг Impacto>/userconfig.toml в секции [GameSettings.chlcc] установите:
     PatchProfile = "Russian"
     UsePatch = true
4. Запустите игру. Чтобы вернуть английский — PatchProfile = "English".

Где лежат файлы Impacto:
  Windows:    <данные> %LOCALAPPDATA%\Committee of Zero\Impacto
              <конфиг> %APPDATA%\Committee of Zero\Impacto
  Linux / Steam Deck (Desktop Mode):
              <данные> ~/.local/share/Committee of Zero/Impacto
              <конфиг> ~/.config/Committee of Zero/Impacto

Удаление
--------
    python install.py --uninstall
или вручную: удалите <данные Impacto>/patches/russian и строку Russian из
gamedefinitions.lua, верните PatchProfile = "English" в userconfig.toml.

Шрифты и лицензии
-----------------
В патче используются шрифты под свободными лицензиями:
* Noto Sans (SIL OFL 1.1) — кириллические глифы растрового шрифта диалогов;
* Russo One, Pangolin, Pacifico (SIL OFL 1.1) — замена декоративным шрифтам
  субтитров Lilita One, Sour Gummy SemiBold, Swanky and Moo Moo;
* Doulos SIL, Futehodo-MaruGothic, KTEGAKI, Natsuzemi-MaruGothic-Black,
  genkai-mincho_edited, Lilita One, Sour Gummy SemiBold, Swanky and Moo Moo —
  из оригинального английского патча Committee of Zero.

Отзывы и ошибки
---------------
Присылайте проблемные места (скриншот + примерный момент в игре) автору сборки.
