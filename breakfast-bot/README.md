# 🍳 Breakfast Bot — Telegram-бот для заказа завтраков

## Быстрый старт

### 1. Установи Python 3.11+
Скачай с [python.org](https://www.python.org/downloads/) и установи (проверь галочку "Add Python to PATH").

### 2. Установи зависимости
```bash
cd breakfast-bot
pip install -r requirements.txt
```

### 3. Настрой токен бота
1. Создай бота через [@BotFather](https://t.me/BotFather) (команда `/newbot`)
2. Скопируй токен
3. Заполни файл `.env`:
   ```
   BOT_TOKEN=123456:ABC-DEF...
   ADMIN_ID=твой_telegram_id
   ```
   ID своего профиля можно узнать через [@userinfobot](https://t.me/userinfobot).

### 4. Запусти бота
```bash
python main.py
```

## Что умеет бот
- 📋 Показывает меню завтраков (кнопки с ценами)
- 🛒 Оформление заказа: выбор блюда → количество → имя → телефон
- ✅ Подтверждение заказа и сохранение в базу (bot.db)
- 📋 Команда `/orders` — просмотр заказов (только для ADMIN_ID)
- 🔄 Отмена заказа

## Стек
- **Python 3.11+**
- **aiogram 3** — Telegram Bot API
- **SQLite** — хранение заказов
- **python-dotenv** — конфигурация

## Структура проекта
```
breakfast-bot/
├── .env              # конфиг (токен, id админа)
├── main.py           # точка входа
├── config.py         # загрузка конфига
├── database.py       # работа с SQLite
├── keyboards/        # клавиатуры
│   └── inline.py
├── handlers/         # обработчики
│   ├── start.py      # /start, /menu
│   └── order.py      # логика заказа (ФСМ)
└── bot.db            # база данных (создаётся автоматически)
```
