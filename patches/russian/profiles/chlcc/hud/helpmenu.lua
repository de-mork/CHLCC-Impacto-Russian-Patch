root.Overlay.HelpMenu = {
    UseOverlayHelp = true,
    OverlayHelpKbCustomId = 51, -- F1
    Sections = {
        { ["Диалог и навигация"] = {
            { Action = "Подтвердить", KeyboardMouse = "Enter, ЛКМ", Controller = "Южная кнопка", Touch = "Касание" },
            { Action = "Назад / Скрыть текст", KeyboardMouse = "Backspace, ПКМ", Controller = "Восточная кнопка", Touch = "Два пальца, сжатие" },
            { Action = "Выбор / Перемещение", KeyboardMouse = "Стрелки", Controller = "D-Pad, левый стик", Touch = "-" },
            { Action = "Авторежим", KeyboardMouse = "F3, Delete", Controller = "Западная кнопка", Touch = "Долгое касание" },
            { Action = "Пропуск / След. страница", KeyboardMouse = "E", Controller = "Правый бампер", Touch = "Свайп влево" },
            { Action = "Форс. пропуск / Пред. страница", KeyboardMouse = "Ctrl, Q", Controller = "Левый бампер", Touch = "Свайп вправо" },
            { Action = "Триггер иллюзий (левый)", KeyboardMouse = "Z", Controller = "Левый триггер", Touch = "Касание левого сердца" },
            { Action = "Триггер иллюзий (правый)", KeyboardMouse = "C", Controller = "Правый триггер", Touch = "Касание правого сердца" },
            { Action = "Прокрутка текста и списка / История", KeyboardMouse = "Стрелки, колесо мыши", Controller = "D-Pad, стик", Touch = "Свайп" },
        }},
        { ["Меню и система"] = {
            { Action = "Системное меню", KeyboardMouse = "1, ПКМ", Controller = "Start", Touch = "Два пальца, сжатие" },
            { Action = "Справка", KeyboardMouse = "F1", Controller = "-", Touch = "-" },
            { Action = "История", KeyboardMouse = "F2, Insert", Controller = "Северная кнопка", Touch = "Свайп вниз" },
            { Action = "Советы", KeyboardMouse = "F4", Controller = "Select", Touch = "-" },
            { Action = "Загрузка", KeyboardMouse = "F5", Controller = "-", Touch = "-" },
            { Action = "Сохранение", KeyboardMouse = "F6", Controller = "-", Touch = "-" },
            { Action = "Быстрая загрузка", KeyboardMouse = "F7", Controller = "-", Touch = "-" },
            { Action = "Быстрое сохранение", KeyboardMouse = "F8", Controller = "Нажатие правого стика", Touch = "-" },
            { Action = "Настройки", KeyboardMouse = "F9", Controller = "-", Touch = "-" },
            { Action = "Заголовок", KeyboardMouse = "F10", Controller = "-", Touch = "-" },
            { Action = "Полный экран", KeyboardMouse = "Alt-Enter", Controller = "-", Touch = "-" },
        }},
    },
}
