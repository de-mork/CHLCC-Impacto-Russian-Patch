local achievements = {
    { Name = "Перфекционист", Description = "Достигнута истинная любовь (Тю☆Тю).", Hidden = false, Rarity = AchievementRarity.Platinum },
    { Name = "Добро пожаловать в мир Тю☆Тю!", Description = "Первый шаг к любви (Тю☆Тю)!", Hidden = false, Rarity = AchievementRarity.Bronze },
    { Name = "Тю☆Тю с Рими!", Description = "Достигнута концовка Рими.", Hidden = true, Rarity = AchievementRarity.Silver },
    { Name = "Тю☆Тю с Нанами!", Description = "Достигнута концовка Нанами.", Hidden = true, Rarity = AchievementRarity.Silver },
    { Name = "Тю☆Тю с Юа!", Description = "Достигнута концовка Юа.", Hidden = true, Rarity = AchievementRarity.Silver },
    { Name = "Тю☆Тю с Мией!", Description = "Достигнута концовка Мии.", Hidden = true, Rarity = AchievementRarity.Silver },
    { Name = "Тю☆Тю с Аясэ!", Description = "Достигнута концовка Аясэ.", Hidden = true, Rarity = AchievementRarity.Silver },
    { Name = "Тю☆Тю с Сэной!", Description = "Достигнута концовка Сэны.", Hidden = true, Rarity = AchievementRarity.Silver },
    { Name = "Тю☆Тю с Кодзуэ!", Description = "Достигнута концовка Кодзуэ.", Hidden = true, Rarity = AchievementRarity.Silver },
    { Name = "Тю☆Тю с Сэйрой!", Description = "Достигнута концовка Сэйры.", Hidden = true, Rarity = AchievementRarity.Silver },
    { Name = "Позитивный человек (второй раз)", Description = "Увидены все позитивные иллюзии.", Hidden = false, Rarity = AchievementRarity.Silver },
    { Name = "Негативный человек (второй раз)", Description = "Увидены все негативные иллюзии.", Hidden = false, Rarity = AchievementRarity.Silver },
    { Name = "Разрешено Тю☆Тю с Рими!", Description = "Открыт маршрут Рими.", Hidden = false, Rarity = AchievementRarity.Bronze },
    { Name = "Разрешено Тю☆Тю с Нанами!", Description = "Открыт маршрут Нанами.", Hidden = false, Rarity = AchievementRarity.Bronze },
    { Name = "Разрешено Тю☆Тю с Юа!", Description = "Открыт маршрут Юа.", Hidden = false, Rarity = AchievementRarity.Bronze },
    { Name = "Разрешено Тю☆Тю с Аясэ!", Description = "Открыт маршрут Аясэ.", Hidden = false, Rarity = AchievementRarity.Bronze },
    { Name = "Разрешено Тю☆Тю с Сэной!", Description = "Открыт маршрут Сэны.", Hidden = false, Rarity = AchievementRarity.Bronze },
    { Name = "Разрешено Тю☆Тю с Кодзуэ!", Description = "Открыт маршрут Кодзуэ.", Hidden = false, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Тю☆Тю! #1", Description = "Пробуждение с Нанами...", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Тю☆Тю! #2", Description = "Пробуждение с Рими...", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Тю☆Тю! #3", Description = "Едва уловимый запах пота...", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Тю☆Тю! #4", Description = "Купил билет в один конец к её ляжкам.", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Тю☆Тю! #5", Description = "О нет... Оно повсюду...", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #6", Description = "Юри-любовь (Чу☆Чу), да? Круто...", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #7", Description = "Есть черты, которые переходить нельзя, ясно?!", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #8", Description = "Аааа, хваааатит...!", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #9", Description = "Божественная гладь спортивного купальника...", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #10", Description = "Она краснеет! Это не учения!", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #11", Description = "Раздел слишком сильно. Жалею обо всём.", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #12", Description = "Она там... внизу... без всего... ОХТЫЖБЛЯТЬ", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #13", Description = "Вот оно, “утро после”, да? Всё сходится.", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #14", Description = "Розоволосая Чу☆Чу x2 комбо!", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #15", Description = "Скорее уж “Высококлассный школьный брак”.", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #16", Description = "Прости, детка, но сегодня я — пёс. Сорян.", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #17", Description = "Может, просто попробуешь улыбнуться?", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #18", Description = "Всё обратится в ничто; но я — нет.", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #19", Description = "Её грудь трётся об меня...", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #20", Description = "Она упала! Бей, пока слаба! Давай, фу-хи-хи!", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #21", Description = "Да начнётся эра подушек на коленях!", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #22", Description = "Подглядывать строго запрещено!", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #23", Description = "Запретное Чу☆Чу!", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "От Триггера иллюзий к Чу☆Чу! #24", Description = "Тела двигаются туда-сюда… тяжёлое дыхание… капает пот…", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "Чу☆Чу на 25%!", Description = "Просмотрено 25% CG.", Hidden = false, Rarity = AchievementRarity.Silver },
    { Name = "Чу☆Чу на 50%!", Description = "Просмотрено 50% CG.", Hidden = false, Rarity = AchievementRarity.Silver },
    { Name = "Чу☆Чу на 75%!", Description = "Просмотрено 75% CG.", Hidden = false, Rarity = AchievementRarity.Silver },
    { Name = "Чу☆Чу на 100%!", Description = "Просмотрены все CG.", Hidden = false, Rarity = AchievementRarity.Silver },
    { Name = "Финал без любви (Чу☆Чу)!", Description = "Достиг концовки, ни разу не отвлёкшись на иллюзию.", Hidden = false, Rarity = AchievementRarity.Silver },
    { Name = "Первый Триггер иллюзий", Description = "Отбросил страхи и нырнул в Триггер иллюзий☆", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "Король спидрана Чу☆Чу!", Description = "В следующий раз читай текст, а?", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "Любовь к очкам (раунд 2)", Description = "Запал на добрую взрослую тян.", Hidden = true, Rarity = AchievementRarity.Bronze },
    { Name = "Советы☆100%", Description = "Прочитаны все советы.", Hidden = false, Rarity = AchievementRarity.Gold },
};

local iconDir = root.BasePaths.RootPatchesDir .. "/english/gamedata/chlcc/achievements";
for i, achievement in ipairs(achievements) do
    achievement.IconPath = string.format(iconDir .. "/TROP%03d.PNG", i - 1);
end

root.AchievementData.Type = AchievementDataType.CHLCC;
root.AchievementData.AchievementSystem = root.BasePaths.RootSavesDir .. "/chlcc/eng/ACHIEVEMENT.DAT";
root.AchievementData.Achievements = achievements;
root.AchievementData.LockedIconPath = iconDir .. "/TROPLOCK.PNG";
