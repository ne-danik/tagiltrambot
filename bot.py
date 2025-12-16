import json
import logging
import config

from telegram import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Update
)
from telegram.ext import (
    Application,
    ContextTypes,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters
)

with open('data_tram.json', 'r', encoding='utf-8') as file:
    data_tram = json.load(file)
with open('data_bus.json', 'r', encoding='utf-8') as file:
    data_bus = json.load(file)

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)
logging.getLogger('httpx').setLevel(logging.WARNING)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    reply_keyboard = [
        [KeyboardButton("Расписание")],
        [KeyboardButton("Тарифы")],
        [KeyboardButton("Оплата")],
        [KeyboardButton("Информация")]
    ]
    reply_markup = ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True, one_time_keyboard=False)
    await update.message.reply_text(f'Вас приветствует бот «Тагильский трамвай»! 🚃\n\nДоступные команды:\n   /rasp - расписание\n   /rate - тарифы\n   /payment - оплата\n   /info - информация', reply_markup=reply_markup)


async def rate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f'🚃 *Тарифы на проезд в трамвае с 1 июля 2024 года:*\n\nБилет на одну поездку, полный тариф — 28 ₽\nБилет на одну поездку, льготный тариф — 20 ₽\nБилет на провоз одного места багажа — 28 ₽\nПроездной билет на один месяц для граждан — 1500 ₽\nПроездной билет на один месяц для организаций — 1680 ₽\nПроездной билет на половину месяца для граждан — 850 ₽\nПроездной билет на один день для граждан — 120 ₽\n\n🚌 *Тарифы на проезд в автобусе с 26 августа 2024 года:*\n\nБилет на одну поездку, только полный тариф — 28 ₽\nБилет на провоз одного места багажа — 28 ₽\nПроездные билеты и бесплатные пересадки не предоставляются. Льготного проезда в настоящий момент нет.\n\n[Подробнее о тарифах](https://tagiltram.ru/tarify-na-proezd)', parse_mode='Markdown')


async def payment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f'🚃 *Оплата в трамвае*\n\nПри оплате проезда безналичным способом (банковская карта, платёжный стикер, телефон, наручные часы, брелок) вы можете осуществить одну пересадку на трамвай любого *другого* маршрута и направления (за исключением маршрута, в котором оплачен проезд) без дополнительной платы. Пересаживаться бесплатно можно на любых удобных остановках.\n\nДействует один пересадочный тариф с лимитом бесплатного времени в количестве 50 минут. Это означает, что с момента прикладывания карты к терминалу кондуктора в первом трамвае начинается отсчёт указанного времени: в течение 50 минут прикладывание карты к терминалу в следующем трамвае бесплатно и дополнительное списание денег не произойдёт.\n\n[Подробнее о пересадочной системе](https://tagiltram.ru/pravila-polzovaniya-peresadochnoj-sistemoj)\n\n🚌 *Оплата в автобусе*\n\nВ каждом автобусе можно оплатить проезд безналичным способом: все водители работают на маршрутах с терминалом для приёма оплаты банковской картой или иным платёжным инструментом (мобильным телефоном, наручными часами, браслетом, брелоком или стикером). Также в ряде автобусов установлены стационарные терминалы возле первой двери.\n\nОплата проезда в автобусах производится у водителя *при входе в салон во время посадки*.', parse_mode='Markdown')


async def info(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f'Перевозчик: МУП «Тагильский трамвай»\n\nАдрес: 622013, Нижний Тагил, ул. Кулибина, 66, трамвайное депо\n\nДиспетчер депо "Новая Кушва": +7(3435)25-42-19\nДиспетчер депо "Вагонка": +7(3435)33-44-05\nЦентральный диспетчер: +7(3435)37-91-66\n\nТелефон для приема обращений: +7(3435)25-63-78\nПН-ЧТ с 8:00 до 16:45, ПТ с 8:00 до 15:30, перерыв с 12:00 до 12:30. Выходные дни: суббота, воскресенье\n\nАдрес электронной почты для приема обращений: tagiltram@mail.ru\n\nАдрес официального сайта: https://tagiltram.ru/')


async def rasp(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    inline_keyboard = [[
        InlineKeyboardButton('Автобус', callback_data='автобус'),
        InlineKeyboardButton('Трамвай', callback_data='трамвай')
    ]]
    inline_markup = InlineKeyboardMarkup(inline_keyboard)
    await update.message.reply_text('Выберите вид транспорта', reply_markup=inline_markup)


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.data == 'автобус':
        inline_keyboard = []
        row = []
        for i, bus in enumerate(data_bus):
            row.append(InlineKeyboardButton(bus['title'], callback_data=f'bus_{bus['id']}'))
            if len(row) == 2 or i == len(data_bus) - 1:
                inline_keyboard.append(row)
                row = []
        inline_keyboard.append([InlineKeyboardButton('⬅️  Назад', callback_data='назад')])
        inline_markup = InlineKeyboardMarkup(inline_keyboard)
        await query.edit_message_text(f'Выбран вид транспорта: {query.data}. Выберите номер маршрута:', reply_markup=inline_markup, parse_mode='Markdown')

    if query.data == 'трамвай':
        inline_keyboard = []
        row = []
        for i, tram in enumerate(data_tram):
            row.append(InlineKeyboardButton(tram['title'], callback_data=f'tram_{tram['id']}'))
            if len(row) == 2 or i == len(data_tram) - 1:
                inline_keyboard.append(row)
                row = []
        inline_keyboard.append([InlineKeyboardButton('⬅️  Назад', callback_data='назад')])
        inline_markup = InlineKeyboardMarkup(inline_keyboard)
        await query.edit_message_text(f'Выбран вид транспорта: {query.data}. Выберите номер маршрута:', reply_markup=inline_markup)

    if query.data.startswith('tram_'):
        item_id = query.data.split('_')[1]
        current_tram = next((item for item in data_tram if item['id'] == item_id), None)
        await query.edit_message_text(f'*{current_tram['title']}*\n\n{current_tram['desc']}', parse_mode='Markdown')

    elif query.data == 'назад':
        inline_keyboard = [[
            InlineKeyboardButton('Автобус', callback_data='автобус'),
            InlineKeyboardButton('Трамвай', callback_data='трамвай')
        ]]
        inline_markup = InlineKeyboardMarkup(inline_keyboard)
        await query.edit_message_text('Выберите вид транспорта', reply_markup=inline_markup)


def main() -> None:
    application = Application.builder().token(config.TOKEN).build()

    application.add_handler(CommandHandler(['start', 'go'], start))
    application.add_handler(CommandHandler(['rasp'], rasp))
    application.add_handler(CommandHandler(['rate'], rate))
    application.add_handler(CommandHandler(['payment'], payment))
    application.add_handler(CommandHandler(['info'], info))
    application.add_handler(MessageHandler(filters.Regex("Расписание"), rasp))
    application.add_handler(MessageHandler(filters.Regex("Тарифы"), rate))
    application.add_handler(MessageHandler(filters.Regex("Оплата"), payment))
    application.add_handler(MessageHandler(filters.Regex("Информация"), info))
    application.add_handler(CallbackQueryHandler(button))

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()