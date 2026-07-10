import os
import random
import sqlite3
import logging
import asyncio
import time
from telebot.async_telebot import AsyncTeleBot
from telebot import types
from telebot.apihelper import ApiTelegramException

logging.basicConfig(level=logging.INFO)

# --- РЕЖИМ ТЕХНИЧЕСКИХ РАБОТ ---
# Раскомментируй (убери #) следующую функцию, чтобы включить режим

# ⚠️ ВПИШИ СВОИ ДАННЫЕ СЮДА:
TOKEN = '8841573448:AAFD98doqhhTXJmuwe_Z-BDI_bC1qjD1TS0'  
bot = AsyncTeleBot(TOKEN)
ADMIN_ID = 6554857720  # Твой численный Telegram ID

DB_FILE = 'lololoshka_universe.db'  # Ставим обычное имя по умолчанию

# А вот тут проверяем: если мы НА СЕРВЕРЕ (где есть папка /data), 
# то меняем путь на серверный. Если папки нет (на телефоне) — остаётся обычный файл.
# Железобетонный выбор пути: 
# На сервере Railway мы зададим переменную, а на телефоне бот сохранит файл рядом с кодом
DB_FILE = os.environ.get('DATABASE_URL', 'lololoshka_universe.db')

CHARACTERS_DATABASE = {
    "JDH": (5, ""), "Арнир": (3, ""), "Акула": (2, ""), "Абисса": (2, ""), "Альберто": (2, ""),
    "Аргус": (3, ""), "Акакий": (1, ""), "Ашра": (3, ""), "Абди": (3, ""), "Алькафир": (2, ""),
    "Альмухариб": (1, ""), "Абилка": (1, ""), "Автоматоны": (2, ""), '"Абсолютный" Лололошка': (5, ""),
    "Альфред": (2, ""), "Агнесс": (2, ""), "Аллан": (3, ""), "Альвар": (2, ""), "Аса Браун": (3, ""),
    "Ассараш": (3, ""), "Айтор": (3, ""), "Амарин": (4, ""), "Ану": (3, ""), "Аскар": (1, ""),
    "Балсмег": (2, ""), "Бариста (Последняя Реальность; 76 серия)": (1, ""), "Барм": (2, ""),
    "Бартоломью": (2, ""), "Басиль": (2, ""), "Бастиан": (4, ""), "Бен": (2, ""), "Бенджамин": (2, ""),
    "Беннет": (2, ""), "Беренгарий": (2, ""), "Брайана": (1, ""), "Бри": (2, ""), "Брок": (2, ""),
    "Брэндон": (2, ""), "Бурис": (3, ""), "Буф": (2, ""), "Валин": (2, ""), "Вальдхар": (3, ""),
    "Ванесса": (2, ""), "Варнер": (4, ""), "Вахуб": (2, ""), "Вебстер": (2, ""), "Вемунд": (2, ""),
    "Вера": (3, ""), "Верона": (2, ""), "Вилли": (2, ""), "Вито": (2, ""), "Войд": (4, ""),
    "Воланд": (3, ""), "Вольдемар": (2, ""), "Высший Совет (Игра Бога)": (4, ""), "Гедан": (2, ""),
    "Гектор": (4, ""), "Гимлин": (2, ""), "Глен": (2, ""), "Голос": (4, ""), "Горбатик": (3, ""),
    "Громкооротроксы": (1, ""), "Грумрак": (2, ""), "Гуах'ткш'кхтар": (2, ""), "Гусыня": (1, ""),
    "Дамиан": (3, ""), "Дана": (2, ""), "Дасти": (2, ""), "Джамиль": (2, ""), "Джеймс Ави": (3, ""),
    "Джек": (2, ""), "Дженна": (3, ""), "Джет Беринг": (2, ""), "Джованни Буон-Джорно": (2, ""),
    "Джодах": (5, ""), "Джоди Арист": (2, ""), "Джозеф": (2, ""), "Джон (Голос Времени)": (3, ""),
    "Джон (Идеальный Мир)": (3, ""), "Джонни (Голос Времени)": (2, ""), "Джонолошка": (4, ""),
    "Джули": (2, ""), "Диего Санчез": (2, ""), "Дилан": (4, ""), "Дина": (2, ""), "Доа": (2, ""),
    "Давин Баан": (2, ""), "Доктор Блэк": (3, ""), "Долорес": (2, ""), "Дорин": (2, ""),
    "Дороти": (2, ""), "Дот": (2, ""), "Дэрри": (2, ""), "Евсей": (2, ""), "Епископ Лукий": (4, ""),
    "Жаклин": (2, ""), "Заз": (2, ""), "Зал-Травник": (2, ""), "Зал-Чародей": (2, ""),
    "Зариф": (2, ""), "Зефирион": (2, ""), "Змей (Голос Времени)": (2, ""), "Иветт": (2, ""),
    "Изначальный-Банкир (Новое Поколение)": (3, ""), "Изначальный-Волшебник": (3, ""), "Илиар": (2, ""),
    "Ильстебан": (2, ""), "Имрептак": (2, ""), "Иоганнес": (2, ""), "Йеллер": (1, ""), "Йован": (2, ""),
    "Каверн": (2, ""), "Кавински": (3, ""), "Калеб": (4, ""), "Караваджо": (2, ""),
    "Карл (Новое Поколение)": (2, ""), "Карл (Последняя Реальность)": (3, ""), "Картер": (2, ""),
    "Катрина Баан": (2, ""), "Кацпер Малецки": (2, ""), "Кейт": (3, ""), "Кексик": (1, ""),
    "Келон": (2, ""), "Керкус": (2, ""), "Ким": (2, ""), "Киррь": (2, ""), "Кларк": (2, ""),
    "Клео": (2, ""), "Кнефмтити": (3, ""), "Корнетт Уинг": (2, ""), "Kpaйp": (2, ""), "Крис": (2, ""),
    "Кроу-тоу Вукха": (2, ""), "Крэб": (2, ""), "Ксавьер": (2, ""), "Кхаини": (2, ""),
    "Лайетана Каталонес": (3, ""), "Лейла": (2, ""), "Лейла (То'Ифэтун)": (3, ""), "Лефтарион": (4, ""),
    "Линда (Новое Поколение)": (2, ""), "Линда Vermut": (2, ""), "Линерра": (2, ""), "Лионель": (2, ""),
    "Лис": (2, ""), "Лололошка/Арка 1": (5, ""), "Лолошка/Арка 2": (5, ""), "Лоренс": (2, ""),
    "Луиза Де Саль": (2, ""), "Льярона": (2, ""), "Люк": (2, ""), "Люциус (Игра Бога)": (4, ""),
    "Люциус Эво": (3, ""), "Марло Брэндо": (2, ""), "Мартин": (2, ""), "Массинелло": (2, ""),
    "Матильда": (2, ""), "Междумирец": (5, ""), "Междумирец-Демиург": (5, ""), "Милли": (2, ""),
    "Миреска": (2, ""), "Мисс Жирафаель": (1, ""), "Мистер Труман": (2, ""), "Мо-мо": (2, ""),
    "Молли": (2, ""), "Молчун": (2, ""), "Монту": (2, ""), "Моти": (1, ""), "Мрк'груш'траклар": (2, ""),
    "Мускат": (2, ""), "Надим": (1, ""), "Нахаш": (3, ""), "Начало (Первая Мать)": (4, ""),
    "Невер": (3, ""), "Нелли": (2, ""), "Ника": (2, ""), "Нико": (2, ""), "Николас Вейн": (2, ""),
    "Нинель": (2, ""), "Ноксар": (2, ""), "Ноктир": (2, ""), "Нора": (2, ""),
    "Окетра": (5, ""), "Олли Зард": (2, ""), "Павел": (3, ""), "Патрик": (2, ""), "Патриша": (2, ""),
    "Персик": (1, ""), "Пимпаджон": (2, ""), "Пинки Кейк": (1, ""), "Питер (Идеальный Мир)": (3, ""),
    "Питер де Орас": (2, ""), "Помощник У.Т.К.Э.Р.": (3, ""), "Порко Пикколь": (2, ""),
    "Престон": (2, ""), "Продавец (Последняя Реальность)": (2, ""),
    "Продавец Зелий (Последняя Реальность; видео из бусти)": (1, ""), "Психопомп": (4, ""),
    "Пуговица": (1, ""), "Пэлиас": (2, ""), "Радан": (3, ""), "Райтарион": (4, ""),
    "Райя Абер": (3, ""), "Райя-Прайм": (5, ""), "Расул": (2, ""), "Реджинальд": (3, ""),
    "Рейнальд": (2, ""), "Ренуа Десандр": (2, ""), "Риарден": (2, ""), "Риз": (4, ""), "Рин": (3, ""),
    "Ричард": (3, ""), "Ровоам Кэлхун": (3, ""), "Розенталь": (2, ""), "Ронас": (2, ""),
    "Рудольф": (3, ""), "Рэй": (3, ""), "Рэн": (2, ""), "Садыка": (2, ""), "Сайман": (2, ""),
    "Саймон Иллинг": (2, ""), "Саймон Solus": (4, ""), "Сайрисса": (3, ""), "Сал и Ден": (2, ""),
    "Салик": (2, ""), "Салман Муджалид": (2, ""), "Сан-Фран": (4, ""), "Санфиш": (2, ""),
    "Саша": (2, ""), "Свен": (2, ""), "Сдерик": (5, ""), "Седрик": (3, ""), "Селести": (3, ""),
    "Селиасэт": (3, ""), "Сзубик": (1, ""), "Сильви Блямс": (2, ""), "Синдбад": (2, ""),
    "Скирс": (2, ""), "Скотт": (2, ""), "Скример": (2, ""), "Скульптор": (3, ""), "Слайми": (1, ""),
    "Смит": (2, ""), "Смотрящий": (5, ""), "Сорвен": (2, ""), "София": (2, ""), "Спектра": (2, ""),
    "Спенсер": (2, ""), "Старушка (Мать Зарифа)": (1, ""), "Стелла Песада": (2, ""),
    "Стефани Краун": (2, ""), "Стилл Беннер": (2, ""), "Стиплер": (2, ""), "Стоун": (2, ""),
    "Стэн": (2, ""), "Сэт": (3, ""), "Сяо": (2, ""), "Тадмавриэль": (4, ""), "Тайлер": (1, ""),
    "Тигpa": (1, ""), "Тим": (2, ""), "Титаны": (4, ""), "Тори": (2, ""), "Траин": (2, ""),
    "Тристан": (2, ""), "Туилин": (3, ""), "Фалхтра": (3, ""), "Фарагонда": (3, ""), "Фарах": (2, ""),
    "Фаронд": (2, ""), "Финдер": (2, ""), "Формики": (2, ""), "Формиксы": (2, ""), "Халима": (2, ""),
    "Хануф": (2, ""), "Харви": (2, ""), "Харон": (3, ""), "Хейли": (2, ""), "Хранитель Подземелья": (3, ""),
    "Хризеида": (2, ""), "Хулио": (2, ""), "Цесанна": (2, ""), "Чак": (2, ""), "Чарли": (2, ""),
    "Чарльз": (2, ""), "Чед": (2, ""), "Шакалы": (2, ""), "Шангрин": (5, ""), "Шарманщица": (2, ""),
    "Шелест": (2, ""), "Шерон": (3, ""), "Шляпа": (1, ""), "Шрам": (3, ""), "Шэрон": (3, ""),
    "Эбардо": (4, ""), "Эграссель": (4, ""), "Эдмунд Теннант": (2, ""), "Элеонора Труман": (2, ""),
    "Элиза": (2, ""), "Элиндил": (2, ""), "Элия": (3, ""), "Элория": (1, ""), "Emma": (3, ""),
    "Эмрис": (4, ""), "Энария": (3, ""), "Энди": (2, ""), "Эола": (2, ""), "Эрик": (2, ""),
    "Эрнест": (2, ""), "Югель": (2, "")
}

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY, username TEXT, first_name TEXT, eidos INTEGER, ether INTEGER, 
                  wins INTEGER DEFAULT 0, losses INTEGER DEFAULT 0, is_premium INTEGER DEFAULT 0, points INTEGER DEFAULT 0,
                  premium_until INTEGER DEFAULT 0, versiform INTEGER DEFAULT 0, last_arena_time INTEGER DEFAULT 0, coalition_id INTEGER DEFAULT 0)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS card_pool 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, rarity TEXT, base_power INTEGER, base_wealth INTEGER, img_url TEXT)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS inventory 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, card_name TEXT, 
                  current_power INTEGER, current_wealth INTEGER, level INTEGER DEFAULT 1, quantity INTEGER DEFAULT 1)''')
                  
    c.execute('''CREATE TABLE IF NOT EXISTS drop_limits 
                 (user_id INTEGER PRIMARY KEY, last_drop_time INTEGER, drop_count INTEGER)''')

    c.execute('''CREATE TABLE IF NOT EXISTS coalitions 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, owner_id INTEGER, creator_name TEXT)''')
                 
    c.execute('''CREATE TABLE IF NOT EXISTS coalition_requests 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, coalition_id INTEGER, user_id INTEGER, user_name TEXT)''')
                 
    conn.commit()
    conn.close()

def seed_lololoshka_multiverse():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM card_pool")
    if c.fetchone()[0] > 0:
        conn.close()
        return

    rarity_map = {1: "1⭐ COMMON", 2: "2⭐ UNCOMMON", 3: "3⭐ RARE", 4: "4⭐ EPIC", 5: "5⭐ LEGENDARY"}
    power_map = {1: 20, 2: 45, 3: 65, 4: 85, 5: 98}

    cards_to_insert = []
    for name, (score, _) in CHARACTERS_DATABASE.items():
        rarity_str = rarity_map.get(score, "1⭐ COMMON")
        base_pwr = power_map.get(score, 20) + random.randint(-5, 5)
        base_wlh = power_map.get(score, 20) + random.randint(-5, 5)
        cards_to_insert.append((name, rarity_str, base_pwr, base_wlh, ""))

    c.executemany("INSERT INTO card_pool (name, rarity, base_power, base_wealth, img_url) VALUES (?, ?, ?, ?, ?)", cards_to_insert)
    conn.commit()
    conn.close()

def get_user(user_id, first_name, username=""):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = c.fetchone()
    if not user:
        c.execute("INSERT INTO users (id, username, first_name, eidos, ether, wins, losses, is_premium, points, premium_until, versiform, last_arena_time, coalition_id) VALUES (?, ?, ?, 2000, 50, 0, 0, 0, 0, 0, 0, 0, 0)", 
                  (user_id, username, first_name))
        conn.commit()
        c.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = c.fetchone()
    conn.close()
    return user

def check_drop_limit(user_id, is_premium):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT premium_until FROM users WHERE id = ?", (user_id,))
    prem_row = c.fetchone()
    current_time = int(time.time())
    
    if is_premium == 1 and prem_row and prem_row[0] > 0:
        if current_time > prem_row[0]:
            c.execute("UPDATE users SET is_premium = 0, premium_until = 0 WHERE id = ?", (user_id,))
            conn.commit()
            is_premium = 0

    c.execute("SELECT last_drop_time, drop_count FROM drop_limits WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    max_drops = 8 if is_premium == 1 else 4

    if not row:
        c.execute("INSERT INTO drop_limits VALUES (?, ?, 1)", (user_id, current_time))
        conn.commit()
        conn.close()
        return True, max_drops - 1, "00:00:00"
        
    last_time, count = row
    
    if current_time - last_time >= 12 * 3600:
        c.execute("UPDATE drop_limits SET last_drop_time = ?, drop_count = 1 WHERE user_id = ?", (current_time, user_id))
        conn.commit()
        conn.close()
        return True, max_drops - 1, "00:00:00"
        
    if count < max_drops:
        c.execute("UPDATE drop_limits SET drop_count = drop_count + 1 WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()
        return True, max_drops - (count + 1), "00:00:00"
        
    conn.close()
    
    time_passed = current_time - last_time
    time_left = (12 * 3600) - time_passed
    hours = time_left // 3600
    minutes = (time_left % 3600) // 60
    seconds = time_left % 60
    return False, 0, f"{hours:02d}:{minutes:02d}:{seconds:02d}"

active_drops = {}
arena_lobby = {}
user_states = {}

def get_main_keyboard():
    # is_persistent=True делает их видимыми всегда
    # resize_keyboard=True делает их аккуратными
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, is_persistent=True)
    
    # Добавляем кнопки парами, чтобы они красиво смотрелись (2 ряда по 2 кнопки)
    markup.row("🎲 Получить карту", "🎒 Мои карты")
    markup.row("📋 Меню", "👤 Профиль")
    
    return markup

def get_inline_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(types.InlineKeyboardButton("🏪 Магазин", callback_data="open_shop"), types.InlineKeyboardButton("⚗️ Алхимия у Беренгария", callback_data="open_craft"))
    markup.add(types.InlineKeyboardButton("⚔️ Арена дуэлей", callback_data="open_arena"), types.InlineKeyboardButton("🛡️ Коалиции", callback_data="open_coalitions"))
    markup.add(types.InlineKeyboardButton("🏆 Рейтинг игроков", callback_data="open_rating"))
    markup.add(types.InlineKeyboardButton("✍️ Поддержка и Отзывы", callback_data="open_support"))
    return markup

@bot.message_handler(commands=['start'])
async def start_cmd(message):
    get_user(message.from_user.id, message.from_user.first_name, message.from_user.username)
    
    # 1. Создаем Inline-клавиатуру, где все кнопки будут вместе
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    # Кнопки-ссылки
    btn_channel = types.InlineKeyboardButton("📢 Наш канал", url="https://t.me/+tXAXj3lvGqxiNWQy")
    btn_chat = types.InlineKeyboardButton("💬 Чат игроков", url="https://t.me/+RtPBEphrFZ03ZmEy")
    
    # Кнопка добавления бота (замени на свой username БЕЗ @)
    bot_username = "LoLoDeckBot"
    btn_add = types.InlineKeyboardButton("➕ Добавить бота в группу", url=f"https://t.me/{bot_username}?startgroup=true")
    
    # Добавляем их в клавиатуру
    markup.add(btn_channel, btn_chat)
    markup.add(btn_add)
    
    welcome_text = (
        f"👋 **Привет, {message.from_user.first_name}! Добро пожаловать в LoLodeck!**\n\n"
        "Собирай персонажей мультивселенной, создавай Коалиции, участвуй в дуэлях на арене и развивай свою коллекцию!\n\n"
        "Ниже ты найдешь все необходимые ресурсы для игры:"
    )
    
    # 2. Отправляем сообщение: текст + Inline-кнопки (ссылки) + Reply-клавиатура (снизу)
    await bot.send_message(
        message.chat.id, 
        welcome_text, 
        parse_mode="Markdown", 
        reply_markup=markup # Здесь будут синенькие кнопки со ссылками
    )
# ЭТОТ ОБРАБОТЧИК ДЛЯ КОМАНД С "/"
@bot.message_handler(commands=['start', 'drop', 'menu', 'profile'])
async def handle_commands(message):
    if message.text == '/start':
        await start_cmd(message)
    elif message.text == '/drop':
        await generate_and_send_card(message.chat.id, message.from_user.id, is_free=True)
    elif message.text == '/menu':
        await bot.send_message(message.chat.id, "⚙️ **Меню:**", reply_markup=get_inline_menu(), parse_mode="Markdown")
    elif message.text == '/profile':
        # Чтобы не дублировать код, перенеси логику профиля в отдельную функцию 
        # или просто вызови её здесь
        pass  

@bot.message_handler(func=lambda m: True)
async def menu_router(message):
    text = message.text
    uid = message.from_user.id
    cid = message.chat.id
    
    # --- ВОТ ЭТОТ БЛОК ДЛЯ ПЕРЕХВАТА ОТЗЫВА ДОБАВЬ СЮДА: ---
    if user_states.get(uid) == "waiting_for_support":
        user_states[uid] = None  # Сразу сбрасываем состояние, чтобы обычные кнопки снова работали
        await process_anonymous_support(message)
        return
    # -----------------------------------------------------
        
    if text == "🎲 Получить карту":
        u = get_user(uid, message.from_user.first_name, message.from_user.username)
        ok, left, time_left = check_drop_limit(uid, u[7])
        if not ok:
            await bot.reply_to(message, f"❌ **Ваша Искра истощена!**\n⏱ Новые попытки через: `{time_left}`\n\n📦 Приобрести новые паки можно в Хроно-Магазине (⚙️ Меню -> Магазин)!", parse_mode="Markdown")
            return
        await generate_and_send_card(cid, uid, is_free=True)

    elif text == "🎒 Мои карты":
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT card_name, current_power, current_wealth, level, quantity FROM inventory WHERE user_id = ? ORDER BY level DESC", (uid,))
        cards = c.fetchall()
        conn.close()
        
        if not cards:
            await bot.send_message(cid, "🎒 Твой Хроно-Инвентарь пока пуст! Получи свою первую карту кнопкой **🎲 Получить карту**.", parse_mode="Markdown")
            return
            
        inv_text = f"🎒 **Твоя Хроно-Колода ({len(cards)} уник. видов):**\n\n"
        for card in cards[:20]:
            inv_text += f"• `{card[0]}` [Ур. {card[3]}] | ⚔️{card[1]} | 🔮{card[2]} — **x{card[4]} шт.**\n"
        if len(cards) > 20:
            inv_text += f"\n*И ещё {len(cards) - 20} карт...*"
        await bot.send_message(cid, inv_text, parse_mode="Markdown")

    elif text == "👤 Профиль":
        u = get_user(uid, message.from_user.first_name, message.from_user.username)
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT SUM(quantity) FROM inventory WHERE user_id = ?", (uid,))
        total_cards = c.fetchone()[0] or 0
        
        prem_status = '✨ Обычный игрок'
        if u[7] == 1:
            if u[9] == 0:
                prem_status = '👑 Премиум Искра (Навсегда)'
            else:
                time_rem = u[9] - int(time.time())
                if time_rem > 0:
                    prem_status = f'👑 Премиум Искра ({time_rem // 86400}д. {(time_rem % 86400) // 3600}ч. осталось)'
        conn.close()
        
        profile_text = (
            f"👤 **Профиль Путешественника**\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📝 **Имя:** {u[2]}\n"
            f"🔮 **Эйдосы:** `{u[3]} 🔮`\n"
            f"✨ **Эфиры:** `{u[4]} ✨`\n"
            f"🌀 **Версиформ (Повторки):** `{u[10]} 🌀`\n"
            f"🃏 **Карт в коллекции:** `{total_cards}`\n"
            f"⚔️ **Арена:** `⚔️ {u[5]} Поб. / 💀 {u[6]} Пор.`\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"Статус: {prem_status}"
        )
        await bot.send_message(cid, profile_text, parse_mode="Markdown")

    elif text == "⚙️ Меню":
        menu_text = (
            "⚙️ **Главное Меню Измерений**\n\n"
            "Здесь собраны продвинутые разделы игры.\n"
            "Выбери интересующую локацию:"
        )
        await bot.send_message(cid, menu_text, reply_markup=get_inline_menu(), parse_mode="Markdown")

async def generate_and_send_card(chat_id, user_id, is_free=True, is_elite=False):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    if is_elite:
        c.execute("SELECT name, rarity, base_power, base_wealth, img_url FROM card_pool WHERE rarity IN ('3⭐ RARE', '4⭐ EPIC', '5⭐ LEGENDARY') ORDER BY RANDOM() LIMIT 1")
    else:
        c.execute("SELECT name, rarity, base_power, base_wealth, img_url FROM card_pool ORDER BY RANDOM() LIMIT 1")
    char = c.fetchone()
    conn.close()
    
    u = get_user(user_id, "Traveler")
    if is_free and u[7] == 1 and char[1] in ["1⭐ COMMON", "2⭐ UNCOMMON"] and random.random() < 0.15:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT name, rarity, base_power, base_wealth, img_url FROM card_pool WHERE rarity IN ('3⭐ RARE', '4⭐ EPIC', '5⭐ LEGENDARY') ORDER BY RANDOM() LIMIT 1")
        char = c.fetchone()
        conn.close()
    
    type_str = "👑 Алхимический Синтез" if is_elite else ("🎲 Бесплатный Дроп" if is_free else "📦 Покупка Пака")
    caption_text = f"✨ **{type_str}!**\n\n👤 **Персонаж:** `{char[0]}`\n💎 **Редкость:** {char[1]}\n⚔️ **Сила:** `{char[2]}` | 🔮 **Искра:** `{char[3]}`"
    m = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🎯 СВЯЗАТЬ ИСКРУ", callback_data=f"claim_{chat_id}_{user_id}"))
    
    if char[4]:
        sent = await bot.send_photo(chat_id, photo=char[4], reply_markup=m, caption=caption_text, parse_mode="Markdown")
    else:
        sent = await bot.send_message(chat_id, text=caption_text + "\n\n✨ _Карта материализуется в тексте..._", reply_markup=m, parse_mode="Markdown")
    
    active_drops[sent.message_id] = {"chat_id": chat_id, "name": char[0], "rarity": char[1], "pwr": char[2], "wlh": char[3], "img": char[4], "claimed": False}

@bot.callback_query_handler(func=lambda call: True)
async def handle_callbacks(call):
    uid = call.from_user.id
    cid = call.message.chat.id
    
    if call.data == "open_shop":
        shop_text = (
            "🏪 **Центр Обмена Измерений (Магазин)**\n\n"
            "🎲 **РАЗДЕЛ КРУТОК (ПАКИ):**\n"
            "• **Обычный Пак:** любая редкость | `500 🔮`\n"
            "• **Элитный Пак:** от 3⭐ RARE и выше | `50 ⭐ Stars`\n\n"
            "👑 **ПРЕМИУМ ИСКРА — Гарантированные привилегии:**\n"
            "• **Лимиты:** До `8` бесплатных карт за цикл (вместо 4).\n"
            "• **Удача:** Шанс на выпадение редких карт повышен на `+15%`.\n"
            "• **Арена:** Кулдаун битв снижен с 2 часов до `1 часа`.\n"
            "• **Власть:** Возможность **основать собственную Коалицию** и принимать в неё игроков.\n"
            "• **Скидки:** Алхимический синтез (Крафт) стоит всего `12 🌀` вместо 15."
        )
        m = types.InlineKeyboardMarkup(row_width=2)
        m.add(
            types.InlineKeyboardButton("📦 Пак (500 🔮)", callback_data="buy_pack"),
            types.InlineKeyboardButton("👑 Элит Пак (50 ⭐)", callback_data="buy_elite_stars")
        )
        m.add(
            types.InlineKeyboardButton("🔮 Прем за Эйдосы", callback_data="shop_premium_coins"),
            types.InlineKeyboardButton("👑 Прем (100 ⭐)", callback_data="buy_premium_stars")
        )
        m.add(types.InlineKeyboardButton("🔙 Назад в меню", callback_data="back_to_menu"))
        await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text=shop_text, reply_markup=m, parse_mode="Markdown")

    elif call.data == "shop_premium_coins":
        m = types.InlineKeyboardMarkup(row_width=1)
        m.add(
            types.InlineKeyboardButton("🗓️ 1 Неделя (10,000 🔮)", callback_data="buy_prem_coins_1w"),
            types.InlineKeyboardButton("🗓️ 2 Недели (18,000 🔮)", callback_data="buy_prem_coins_2w"),
            types.InlineKeyboardButton("♾️ Навсегда (50,000 🔮)", callback_data="buy_prem_coins_perm"),
            types.InlineKeyboardButton("🔙 Назад в магазин", callback_data="open_shop")
        )
        await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text="👑 **Выбор периода подписки за Эйдосы:**", reply_markup=m, parse_mode="Markdown")

    elif call.data.startswith("buy_prem_coins_"):
        duration = call.data.split("_")[-1]
        prices = {"1w": 10000, "2w": 18000, "perm": 50000}
        seconds = {"1w": 7 * 86400, "2w": 14 * 86400, "perm": 0}
        cost = prices[duration]
        
        u = get_user(uid, call.from_user.first_name, call.from_user.username)
        if u[7] == 1 and u[9] == 0:
            await bot.answer_callback_query(call.id, "🥇 У вас уже куплен вечный Премиум!", show_alert=True)
            return
            
        if u[3] < cost:
            await bot.answer_callback_query(call.id, f"❌ Недостаточно Эйдосов! Требуется {cost} 🔮", show_alert=True)
            return
            
        current_time = int(time.time())
        until_time = 0 if duration == "perm" else ((u[9] if (u[7] == 1 and u[9] > current_time) else current_time) + seconds[duration])
            
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("UPDATE users SET eidos = eidos - ?, is_premium = 1, premium_until = ? WHERE id = ?", (cost, until_time, uid))
        conn.commit()
        conn.close()
        await bot.answer_callback_query(call.id, "👑 Премиум успешно оформлен!", show_alert=True)
        await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text="👑 Возможности Хроно-Колоды успешно расширены!", reply_markup=types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 В магазин", callback_data="open_shop")))

    elif call.data == "buy_pack":
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT eidos FROM users WHERE id = ?", (uid,))
        eidos = c.fetchone()[0]
        if eidos < 500:
            await bot.answer_callback_query(call.id, "❌ Недостаточно Эйдосов!", show_alert=True)
            conn.close()
            return
        c.execute("UPDATE users SET eidos = eidos - 500 WHERE id = ?", (uid,))
        conn.commit()
        conn.close()
        await bot.delete_message(cid, call.message.message_id)
        await generate_and_send_card(cid, uid, is_free=False)

    elif call.data == "buy_elite_stars":
        await bot.send_invoice(
            chat_id=cid,
            title="Элитный Пак (Stars)",
            description="Пакет из карт высокого качества (от 3⭐ RARE)",
            invoice_payload="buy_elite",
            provider_token="", 
            currency="XTR",
            prices=[types.LabeledPrice(label="Элитный Пак", amount=50)] 
        )

    elif call.data == "buy_premium_stars":
        await bot.send_invoice(
            chat_id=cid,
            title="Премиум Искры (Stars)",
            description="Статус Премиум на неограниченный срок",
            invoice_payload="buy_premium",
            provider_token="",
            currency="XTR",
            prices=[types.LabeledPrice(label="Премиум", amount=100)] 
        )

    elif call.data == "open_craft":
        u = get_user(uid, call.from_user.first_name, call.from_user.username)
        cost = 12 if u[7] == 1 else 15
        craft_text = (
            "⚗️ **Алхимия и Расщепление Искр**\n\n"
            f"Твой баланс: `{u[10]} 🌀 Версиформа`\n\n"
            "Используй энергию дубликатов для трансмутации новых сущностей.\n\n"
            f"🌀 **Высший синтез** (`{cost} 🌀`):\n"
            "Создать случайную элитную карту высокой редкости (**от 3⭐ RARE до 5⭐ LEGENDARY**)."
        )
        m = types.InlineKeyboardMarkup().add(
            types.InlineKeyboardButton(f"✨ Синтезировать карту ({cost} 🌀)", callback_data="craft_elite_card"),
            types.InlineKeyboardButton("🔙 Меню", callback_data="back_to_menu")
        )
        await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text=craft_text, reply_markup=m, parse_mode="Markdown")

    elif call.data == "craft_elite_card":
        u = get_user(uid, call.from_user.first_name, call.from_user.username)
        cost = 12 if u[7] == 1 else 15
        if u[10] < cost:
            await bot.answer_callback_query(call.id, f"❌ Недостаточно Версиформа! Требуется {cost} 🌀", show_alert=True)
            return
            
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("UPDATE users SET versiform = versiform - ? WHERE id = ?", (cost, uid))
        conn.commit()
        conn.close()
        
        await bot.answer_callback_query(call.id, "✨ Алхимическая реакция запущена...")
        await bot.delete_message(cid, call.message.message_id)
        await generate_and_send_card(cid, uid, is_free=False, is_elite=True)

    elif call.data == "open_arena":
        u = get_user(uid, call.from_user.first_name, call.from_user.username)
        current_time = int(time.time())
        cooldown = 3600 if u[7] == 1 else 2 * 3600
        
        if current_time - u[11] < cooldown:
            rem = cooldown - (current_time - u[11])
            await bot.answer_callback_query(call.id, f"⏳ Твоя Искра восстанавливается! До новой дуэли: {rem // 60} мин.", show_alert=True)
            return

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT card_name, current_power, current_wealth FROM inventory WHERE user_id = ?", (uid,))
        user_cards = c.fetchall()
        conn.close()
        
        if len(user_cards) < 3:
            await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, 
                                       text="❌ **Для входа на Арену необходимо иметь минимум 3 карты в инвентаре!**", 
                                       reply_markup=types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Назад", callback_data="back_to_menu")), parse_mode="Markdown")
            return

        arena_lobby[uid] = []
        await send_arena_picking_menu(cid, call.message.message_id, uid, user_cards)

    elif call.data.startswith("pick_"):
        card_index = int(call.data.split("_")[1])
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT card_name, current_power, current_wealth FROM inventory WHERE user_id = ?", (uid,))
        user_cards = c.fetchall()
        conn.close()
        
        chosen_card = user_cards[card_index]
        if chosen_card in arena_lobby.get(uid, []):
            await bot.answer_callback_query(call.id, "❌ Этот боец уже выбран в команду!", show_alert=True)
            return
            
        arena_lobby[uid].append(chosen_card)
        if len(arena_lobby[uid]) < 3:
            await bot.answer_callback_query(call.id, f"🃏 Выбран боец {len(arena_lobby[uid])}/3")
            await send_arena_picking_menu(cid, call.message.message_id, uid, user_cards)
        else:
            await bot.answer_callback_query(call.id, "⚔️ Отряд укомплектован! Начинаем сражение...")
            await run_arena_battle(cid, call.message.message_id, uid, arena_lobby[uid])

    elif call.data == "open_coalitions":
        u = get_user(uid, call.from_user.first_name, call.from_user.username)
        user_coalition_id = u[12] if len(u) > 12 else 0
        
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        
        if not user_coalition_id or user_coalition_id == 0:
            text = "🛡️ **Коалиции Измерений**\n\nОбъединяйтесь с другими игроками! Обычные пользователи могут вступать в существующие союзы по заявкам, а создавать коалиции могут только обладатели **👑 Премиум Искры**."
            m = types.InlineKeyboardMarkup(row_width=1)
            
            if u[7] == 1:
                m.add(types.InlineKeyboardButton("➕ Создать Коалицию", callback_data="create_coalition"))
            else:
                m.add(types.InlineKeyboardButton("🔒 Создать Коалицию (Нужен Премиум)", callback_data="coalition_prem_info"))
                
            m.add(types.InlineKeyboardButton("🔍 Список Коалиций / Вступить", callback_data="list_coalitions"))
            m.add(types.InlineKeyboardButton("🔙 Назад в меню", callback_data="back_to_menu"))
            await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text=text, reply_markup=m, parse_mode="Markdown")
        else:
            c.execute("SELECT name, owner_id, creator_name FROM coalitions WHERE id = ?", (user_coalition_id,))
            col = c.fetchone()
            c.execute("SELECT COUNT(*) FROM users WHERE coalition_id = ?", (user_coalition_id,))
            members_count = c.fetchone()[0]
            
            text = f"🛡️ **Твоя Коалиция: {col[0]}**\n👑 **Основатель:** {col[2]}\n👥 **Участников:** {members_count} чел.\n\n"
            m = types.InlineKeyboardMarkup(row_width=1)
            
            if col[1] == uid:
                c.execute("SELECT COUNT(*) FROM coalition_requests WHERE coalition_id = ?", (user_coalition_id,))
                req_count = c.fetchone()[0]
                text += f"🔔 Новых заявок: **{req_count}**"
                m.add(types.InlineKeyboardButton(f"📥 Управление заявками ({req_count})", callback_data="view_requests"))
                
            m.add(types.InlineKeyboardButton("❌ Выйти из Коалиции", callback_data="leave_coalition"))
            m.add(types.InlineKeyboardButton("🔙 Назад в меню", callback_data="back_to_menu"))
            await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text=text, reply_markup=m, parse_mode="Markdown")
        conn.close()

    elif call.data == "coalition_prem_info":
        await bot.answer_callback_query(call.id, "❌ Создание коалиций доступно только для Премиум игроков!", show_alert=True)

    elif call.data == "create_coalition":
        await bot.delete_message(cid, call.message.message_id)
        msg = await bot.send_message(cid, "📝 **Введите название для вашей Коалиции (до 20 символов):**\n_Отправьте текстовым сообщением в чат._", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_coalition_creation)

    elif call.data == "list_coalitions":
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT id, name, creator_name FROM coalitions LIMIT 10")
        all_cols = c.fetchall()
        conn.close()
        
        if not all_cols:
            await bot.answer_callback_query(call.id, "Ни одной коалиции ещё не создано!", show_alert=True)
            return
            
        text = "🔍 **Выберите Коалицию для отправки заявки:**"
        m = types.InlineKeyboardMarkup(row_width=1)
        for col in all_cols:
            m.add(types.InlineKeyboardButton(f"🛡️ {col[1]} (Лидер: {col[2]})", callback_data=f"req_join_{col[0]}"))
        m.add(types.InlineKeyboardButton("🔙 Назад", callback_data="open_coalitions"))
        await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text=text, reply_markup=m, parse_mode="Markdown")

    elif call.data.startswith("req_join_"):
        col_id = int(call.data.split("_")[-1])
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT id FROM coalition_requests WHERE coalition_id = ? AND user_id = ?", (col_id, uid))
        if c.fetchone():
            await bot.answer_callback_query(call.id, "⏳ Вы уже подали заявку сюда!", show_alert=True)
        else:
            c.execute("INSERT INTO coalition_requests (coalition_id, user_id, user_name) VALUES (?, ?, ?)", (col_id, uid, call.from_user.first_name))
            conn.commit()
            await bot.answer_callback_query(call.id, "🎉 Заявка отправлена лидеру!", show_alert=True)
        conn.close()

    elif call.data == "view_requests":
        u = get_user(uid, call.from_user.first_name, call.from_user.username)
        col_id = u[12]
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT id, user_id, user_name FROM coalition_requests WHERE coalition_id = ?", (col_id,))
        reqs = c.fetchall()
        conn.close()
        
        if not reqs:
            await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text="📥 Заявок пока нет.", reply_markup=types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Назад", callback_data="open_coalitions")))
            return
            
        req = reqs[0]
        text = f"📥 **Заявка на вступление**\n\nИгрок: `{req[2]}` хочет вступить в вашу Коалицию."
        m = types.InlineKeyboardMarkup(row_width=2)
        m.add(
            types.InlineKeyboardButton("✅ Принять", callback_data=f"accept_{req[0]}_{req[1]}"),
            types.InlineKeyboardButton("❌ Отклонить", callback_data=f"decline_{req[0]}")
        )
        m.add(types.InlineKeyboardButton("🔙 Выйти", callback_data="open_coalitions"))
        await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text=text, reply_markup=m, parse_mode="Markdown")

    elif call.data.startswith("accept_") or call.data.startswith("decline_"):
        parts = call.data.split("_")
        req_id = int(parts[1])
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        
        if parts[0] == "accept":
            target_user_id = int(parts[2])
            u = get_user(uid, call.from_user.first_name, call.from_user.username)
            col_id = u[12]
            c.execute("UPDATE users SET coalition_id = ? WHERE id = ?", (col_id, target_user_id))
            await bot.answer_callback_query(call.id, "Игрок принят!")
            try:
                await bot.send_message(target_user_id, "🎉 Ваша заявка в Коалицию была одобрена лидером!")
            except: pass
        else:
            await bot.answer_callback_query(call.id, "Заявка отклонена.")
            
        c.execute("DELETE FROM coalition_requests WHERE id = ?", (req_id,))
        conn.commit()
        conn.close()
        await handle_callbacks(types.CallbackQuery(id=call.id, from_user=call.from_user, chat_instance=call.chat_instance, message=call.message, data="view_requests"))

    elif call.data == "leave_coalition":
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT name, owner_id FROM coalitions WHERE owner_id = ?", (uid,))
        is_owner = c.fetchone()
        
        if is_owner:
            c.execute("SELECT id FROM coalitions WHERE owner_id = ?", (uid,))
            cid_col = c.fetchone()[0]
            c.execute("UPDATE users SET coalition_id = 0 WHERE coalition_id = ?", (cid_col,))
            c.execute("DELETE FROM coalitions WHERE id = ?", (cid_col,))
            c.execute("DELETE FROM coalition_requests WHERE coalition_id = ?", (cid_col,))
            await bot.answer_callback_query(call.id, "💥 Как создатель, вы распустили Коалицию.", show_alert=True)
        else:
            c.execute("UPDATE users SET coalition_id = 0 WHERE id = ?", (uid,))
            await bot.answer_callback_query(call.id, "🚪 Вы вышли из Коалиции.", show_alert=True)
            
        conn.commit()
        conn.close()
        await handle_callbacks(types.CallbackQuery(id=call.id, from_user=call.from_user, chat_instance=call.chat_instance, message=call.message, data="open_coalitions"))

    elif call.data == "open_rating":
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT first_name, eidos FROM users ORDER BY eidos DESC LIMIT 5")
        top_users = c.fetchall()
        conn.close()
        
        rating_text = "🏆 **ТОП-5 Путешественников по балансу Эйдосов:**\n\n"
        for i, user in enumerate(top_users, 1):
            rating_text += f"{i}. `{user[0]}` — {user[1]} 🔮\n"
        m = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Назад в меню", callback_data="back_to_menu"))
        await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text=rating_text, reply_markup=m, parse_mode="Markdown")

    elif call.data == "open_support":
        await bot.delete_message(cid, call.message.message_id)
        user_states[uid] = "waiting_for_support"  # Включаем режим ожидания текста
        await bot.send_message(
            cid, 
            "✍️ **Хроно-Поддержка и Отзывы**\n\n"
            "Нашел баг? Появилась крутая идея для нового персонажа или механики? Пиши сюда!\n\n"
            "🤫 **Это абсолютно анонимно.** Создатель получит только текст твоего сообщения. Ни твой ID, ни твой никнейм переданы не будут.\n\n"
            "_Отправь свой отзыв, баг или идею следующим сообщением в этот чат:_ ", 
            parse_mode="Markdown"
        )
        bot.register_next_step_handler(msg, process_anonymous_support)

    elif call.data == "back_to_menu":
        menu_text = (
            "⚙️ **Главное Меню Измерений**\n\n"
            "Здесь собраны продвинутые разделы игры.\n"
            "Выбери интересующую локацию:"
        )
        await bot.edit_message_text(chat_id=cid, message_id=call.message.message_id, text=menu_text, reply_markup=get_inline_menu(), parse_mode="Markdown")

    elif call.data.startswith("claim_"):
        mid = call.message.message_id  
        drop = active_drops.get(mid)   
        
        if not drop or drop["claimed"]: 
            await bot.answer_callback_query(call.id, "❌ Эта искра уже связана или устарела!", show_alert=True)
            return
            
        drop["claimed"] = True
        
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        
        rewards = {"1⭐ COMMON": 400, "2⭐ UNCOMMON": 1200, "3⭐ RARE": 3500, "4⭐ EPIC": 9000, "5⭐ LEGENDARY": 25000}
        pts = rewards.get(drop["rarity"], 500)
        
        c.execute("SELECT id, quantity FROM inventory WHERE user_id = ? AND card_name = ?", (uid, drop["name"]))
        existing = c.fetchone()
        
        if existing:
            c.execute("UPDATE inventory SET quantity = quantity + 1 WHERE id = ?", (existing[0],))
            c.execute("UPDATE users SET versiform = versiform + 1 WHERE id = ?", (uid,))
            cap = f"🎉 **Дубликат расщеплен!**\n\n👤 `{drop['name']}` добавлен в колоду (x{existing[1] + 1} шт). Получен `+1 🌀 Версиформ` для Алхимии."
        else:
            c.execute("INSERT INTO inventory (user_id, card_name, current_power, current_wealth, level, quantity) VALUES (?, ?, ?, ?, 1, 1)",
                      (uid, drop["name"], drop["pwr"], drop["wlh"]))
            cap = f"🎉 **Искры связаны!**\n\n👤 `{drop['name']}` добавлен в твою Хроно-Колоду! Получено +200 🔮 Эйдосов."
            c.execute("UPDATE users SET eidos = eidos + 200 WHERE id = ?", (uid,))
            
        c.execute("UPDATE users SET points = points + ? WHERE id = ?", (pts, uid))
        conn.commit()
        conn.close()
        
        if drop["img"]:
            await bot.edit_message_caption(chat_id=cid, message_id=mid, caption=cap, reply_markup=None, parse_mode="Markdown")
        else:
            await bot.edit_message_text(chat_id=cid, message_id=mid, text=cap, reply_markup=None, parse_mode="Markdown")
            
        active_drops.pop(mid, None)

async def send_arena_picking_menu(chat_id, message_id, user_id, cards):
    chosen_count = len(arena_lobby.get(user_id, []))
    text = f"⚔️ **Формирование Отряда Арены ({chosen_count}/3)**\n\nВыбери персонажей, которые представят тебя в поединке:"
    
    m = types.InlineKeyboardMarkup(row_width=1)
    for index, card in enumerate(cards):
        status = "🔒 " if card in arena_lobby.get(user_id, []) else "🃏 "
        m.add(types.InlineKeyboardButton(f"{status}{card[0]} (⚔️{card[1]} / 🔮{card[2]})", callback_data=f"pick_{index}"))
        
    m.add(types.InlineKeyboardButton("🔙 Отмена", callback_data="back_to_menu"))
    await bot.edit_message_text(chat_id=chat_id, message_id=message_id, text=text, reply_markup=m, parse_mode="Markdown")

async def run_arena_battle(chat_id, message_id, user_id, my_deck):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT name, base_power, base_wealth FROM card_pool ORDER BY RANDOM() LIMIT 3")
    bot_cards = c.fetchall()
    conn.close()
    
    arena_log = "⚔️ **МЕЖПРОСТРАНСТВЕННАЯ АРЕНА ДУЭЛЕЙ** ⚔️\n━━━━━━━━━━━━━━━━━━━━\n"
    my_wins, bot_wins = 0, 0
    
    for i in range(3):
        mode = random.choice(["Сила ⚔️", "Искра 🔮"])
        my_c, bot_c = my_deck[i], bot_cards[i]
        
        arena_log += f"**Раунд {i+1} — Состязание: {mode}**\n"
        arena_log += f"👤 Твой боец: `{my_c[0]}`\n🤖 Соперник: `{bot_c[0]}`\n"
        
        my_stat = my_c[1] if mode == "Сила ⚔️" else my_c[2]
        bot_stat = bot_c[1] if mode == "Сила ⚔️" else bot_c[2]
            
        if my_stat >= bot_stat:
            my_wins += 1
            arena_log += f"🏆 Победа за: `{my_c[0]}` ({my_stat} против {bot_stat})\n\n"
        else:
            bot_wins += 1
            arena_log += f"💀 Победа за: `{bot_c[0]}` ({bot_stat} против {my_stat})\n\n"
            
    current_time = int(time.time())
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    if my_wins > bot_wins:
        arena_log += "━━━━━━━━━━━━━━━━━━━━\n🎉 **ИТОГ: ТЫ ОДЕРЖАЛ ПОБЕДУ В ДУЭЛИ!**\n🎁 Награда: `+300 🔮` | `+50 XP`"
        c.execute("UPDATE users SET wins = wins + 1, eidos = eidos + 300, points = points + 50, last_arena_time = ? WHERE id = ?", (current_time, user_id))
    else:
        arena_log += "━━━━━━━━━━━━━━━━━━━━\n💀 **ИТОГ: ПОРАЖЕНИЕ! БОТ ОКАЗАЛСЯ СИЛЬНЕЕ.**\n💸 Утешительный бонус: `+50 🔮`"
        c.execute("UPDATE users SET losses = losses + 1, eidos = eidos + 50, last_arena_time = ? WHERE id = ?", (current_time, user_id))
        
    conn.commit()
    conn.close()
    
    arena_lobby[user_id] = []
    m = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("🔙 Главное Меню", callback_data="back_to_menu"))
    await bot.edit_message_text(chat_id=chat_id, message_id=message_id, text=arena_log, reply_markup=m, parse_mode="Markdown")

async def process_coalition_creation(message):
    uid = message.from_user.id
    name = message.text.strip()
    
    if len(name) > 20 or len(name) < 3:
        await bot.reply_to(message, "❌ Название должно быть от 3 до 20 символов! Начни создание заново из ⚙️ Меню.")
        return

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO coalitions (name, owner_id, creator_name) VALUES (?, ?, ?)", (name, uid, message.from_user.first_name))
        new_col_id = c.lastrowid
        c.execute("UPDATE users SET coalition_id = ? WHERE id = ?", (new_col_id, uid))
        conn.commit()
        await bot.send_message(message.chat.id, f"🎉 **Коалиция «{name}» успешно создана!**\nИгроки теперь могут подавать в неё заявки.", parse_mode="Markdown")
    except sqlite3.IntegrityError:
        await bot.send_message(message.chat.id, "❌ Коалиция с таким названием уже существует! Попробуй другое имя.")
    finally:
        conn.close()

async def process_anonymous_support(message):
    if message.text.startswith('/'):
        await bot.send_message(message.chat.id, "❌ Отправка отзыва отменена.")
        return

    review_text = message.text.strip()
    
    if len(review_text) < 5:
        await bot.send_message(message.chat.id, "❌ Сообщение слишком короткое! Напиши поподробнее.")
        return

    admin_message = (
        "🔔 **ПОЛУЧЕН НОВЫЙ АНОНИМНЫЙ ОТЗЫВ!**\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{review_text}\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🤫 _Отправитель скрыт межпространственным шифрованием._"
    )

    try:
        await bot.send_message(ADMIN_ID, admin_message, parse_mode="Markdown")
        await bot.send_message(
            message.chat.id, 
            "🎉 **Ваше сообщение успешно доставлено!**\n"
            "Оно передано создателю в полностью анонимном виде. Спасибо за помощь в улучшении LoLodeck! 🙏"
        )
    except Exception as e:
        await bot.send_message(message.chat.id, "❌ Ошибка отправки. Возможно, администратор еще не разу не запускал бота со своего аккаунта.")
        logging.error(f"Не удалось отправить анонимку админу: {e}")

@bot.pre_checkout_query_handler(func=lambda query: True)
async def checkout(pre_checkout_query):
    await bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@bot.message_handler(content_types=['successful_payment'])
async def got_payment(message):
    payment_info = message.successful_payment
    uid = message.from_user.id
    
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    if payment_info.invoice_payload == "buy_elite":
        await bot.send_message(message.chat.id, "🎉 Оплата прошла! Элитный пак скоро появится...")
        await generate_and_send_card(message.chat.id, uid, is_free=False, is_elite=True)
        
    elif payment_info.invoice_payload == "buy_premium":
        c.execute("UPDATE users SET is_premium = 1, premium_until = 0 WHERE id = ?", (uid,))
        conn.commit()
        await bot.send_message(message.chat.id, "👑 Поздравляем! Премиум статус активирован навсегда!")
        
    conn.close()

@bot.message_handler(content_types=['photo'])
async def handle_admin_photo(message):
    # Проверка на админа
    if message.from_user.id != ADMIN_ID:
        return

    name = message.caption  # В подписи к фото должно быть имя персонажа
    photo_id = message.photo[-1].file_id

    if not name:
        await bot.reply_to(message, "❌ Напиши в подписи имя персонажа для привязки фото!")
        return

    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        
        # Ищем персонажа в таблице card_pool (она у тебя создается в init_db)
        c.execute("SELECT id FROM card_pool WHERE name = ?", (name,))
        result = c.fetchone()
        
        if result:
            # Обновляем поле img_url для найденной карты
            c.execute("UPDATE card_pool SET img_url = ? WHERE name = ?", (photo_id, name))
            conn.commit()
            await bot.reply_to(message, f"✅ Фото успешно привязано к карте '{name}'!")
        else:
            await bot.reply_to(message, f"❌ Персонаж '{name}' не найден в таблице card_pool! Проверь правильность написания.")
            
        conn.close()
    except Exception as e:
        await bot.reply_to(message, f"❌ Ошибка базы данных: {e}")

# --- Обработчик добавления в группу ---
@bot.message_handler(content_types=['new_chat_members'])
async def on_group_join(message):
    for member in message.new_chat_members:
        if member.id == bot.get_me().id:  # Если добавили бота
            await bot.send_message(
                message.chat.id, 
                "✨ **Привет, путешественники!**\n\nЯ — бот по мультивселенной Лололошки! "
                "Теперь я буду помогать вам собирать карты прямо здесь, в группе!"
            )

async def main():
    init_db()
    seed_lololoshka_multiverse()
    await bot.delete_webhook(drop_pending_updates=True)
    await bot.infinity_polling()
 
if __name__ == '__main__':
    asyncio.run(main())
