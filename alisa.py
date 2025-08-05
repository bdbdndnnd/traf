from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import re
import sys
import asyncio
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import os

TOKEN = os.getenv('TOKEN')
if TOKEN is None:
    TOKEN = '7783631892:AAEDcT88AMPjCaxyUCMZc5X6bGJz70D40bM'  # Запасной токен

MANAGER_USERNAME = 'ssspjhgfdxb'  # Ник менеджера без @

# HTTP сервер для пинга
class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'Bot is alive')

    def log_message(self, format, *args):
        return  # отключаем лог

def run_ping_server():
    PORT = int(os.getenv('PORT', '10000'))
    print(f"Starting HTTP server on port {PORT}")
    server = HTTPServer(('0.0.0.0', PORT), SimpleHandler)
    server.serve_forever()

# Вытаскиваем возраст из текста
def extract_age(text):
    matches = re.findall(r'\b\d{1,2}\b', text)
    for match in matches:
        age = int(match)
        if 5 <= age <= 100:
            return age
    return None

# Стартовое сообщение
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [['Согласен', 'Несогласен']]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    text = (
        "— ВАС ПРИВЕТСТВУЕТ ICEBIT —\n\n"
        "…место, где начинается твоя финансовая независимость…\n\n"
        "   ✨ КАК ЗАРАБАТЫВАТЬ? ✨\n\n"
        "Этот проект создан для команды, которая занимается перепродажей NFT, монет и крипто коинов.\n\n"
        "И этой команде нужны помощники, так называемые посредники, так как в начале каждого месяца "
        "расходуется лимит по нашим банковским картам, и далее переводы осуществляются с огромной комиссией.\n\n"
        "Помимо этого, мы с помощью посредников избегаем блокировки карт. То есть достигли лимита по нашим картам, "
        "и по карте посредника, и никто не получил блокировки, и все заработали. При этом лимит обновляется ежемесячно.\n\n"
        "🔴В чем заключается работа посредника?\n\n"
        "Посредник принимает и отправляет денежные средства от продавца какой либо монеты к покупателю монеты.\n\n"
        "То есть посредник получает денежные средства на свою карту от покупателя монеты — человека, который покупает "
        "эту монету у одного из членов команды, а переводит продавцу монеты — человеку, у которого покупают эту монету.\n\n"
        "ПРИМЕР: Получил(а) на свою карту 15к за одну сделку, и 18к за вторую сделку, в общей сумме 33к, отправила по нужным "
        "реквизитам 30к, а остальные 3к оставил(а) себе.\n\n"
        "Заработок очень простой."
    )
    await update.message.reply_text(text, reply_markup=reply_markup)

# Обработка сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()

    if text == 'согласен':
        await update.message.reply_text(
            "Отлично! Напиши, пожалуйста, в ответ на это сообщение:\nсвой юзернейм, возраст и имя. 😊"
        )
        context.user_data['awaiting_info'] = True

    elif text == 'несогласен':
        await update.message.reply_text(
            "Жаль, что ты отказался. Если передумаешь — просто нажми /start 😊"
        )

    else:
        if context.user_data.get('awaiting_info'):
            age = extract_age(update.message.text)
            if age is None:
                await update.message.reply_text("Пожалуйста, укажи свой возраст числом.")
                return
            if age < 14:
                await update.message.reply_text("К сожалению, наш проект доступен только с 14 лет.")
            else:
                user = update.message.from_user
                username = user.username if user.username else "без юзернейма"
                message_to_manager = f"Заявка от @{username}:\n{update.message.text}"
                await context.bot.send_message(chat_id='@' + MANAGER_USERNAME, text=message_to_manager)
                await update.message.reply_text(
                    "✅ Для трудоустройства посредником напиши админу-Я от @trufffhh:\n\n"
                    "@ms_pony — принимает до 15.00 по МСК\n"
                    "@sovaice — принимает после 15.00 по МСК"
                )
            context.user_data['awaiting_info'] = False
        else:
            await update.message.reply_text("Пожалуйста, выбери 'Согласен' или 'Несогласен'.")

# Запуск
if __name__ == '__main__':
    if sys.platform.startswith("win"):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    threading.Thread(target=run_ping_server, daemon=True).start()

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot started")
    app.run_polling()
