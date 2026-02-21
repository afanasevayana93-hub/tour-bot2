import logging
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler

# Загружаем переменные из .env
load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')
AGENT_CHAT_ID = int(os.getenv('AGENT_CHAT_ID'))

# Включаем логирование
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Этапы диалога
ASKING_NAME, ASKING_DESTINATION, ASKING_BUDGET, ASKING_DATES, ASKING_PEOPLE = range(5)

# ==== КОМАНДЫ ====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
 await update.message.reply_text(
 ' Здравствуйте! Я помогу вам оформить заявку на подбор тура.\n'
 'Начнем с вашего имени. Как вас зовут?'
 )
 return ASKING_NAME

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
 await update.message.reply_text('Я бот для сбора заявок. Просто начните с команды /start.')

# ==== ОБРАБОТКА ОТВЕТОВ ====
async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
 user_name = update.message.text
 context.user_data['name'] = user_name
 await update.message.reply_text(f'Отлично, {user_name}! Куда хотите поехать?')
 return ASKING_DESTINATION

async def get_destination(update: Update, context: ContextTypes.DEFAULT_TYPE):
 context.user_data['destination'] = update.message.text
 await update.message.reply_text('Какой бюджет на человека (в рублях)?')
 return ASKING_BUDGET

async def get_budget(update: Update, context: ContextTypes.DEFAULT_TYPE):
 context.user_data['budget'] = update.message.text
 await update.message.reply_text('На какие даты планируете поездку (пример: 10-20 августа)?')
 return ASKING_DATES

async def get_dates(update: Update, context: ContextTypes.DEFAULT_TYPE):
 context.user_data['dates'] = update.message.text
 await update.message.reply_text('На сколько человек подбираем тур?')
 return ASKING_PEOPLE

async def get_people(update: Update, context: ContextTypes.DEFAULT_TYPE):
 context.user_data['people'] = update.message.text

 # Формируем текст заявки
 request_text = (
 ' *НОВАЯ ЗАЯВКА ОТ КЛИЕНТА*\n'
 '-----------------------------\n'
 f'*Имя:* {context.user_data.get("name", "Не указано")}\n'
 f'*Направление:* {context.user_data.get("destination", "Не указано")}\n'
 f'*Бюджет на человека:* {context.user_data.get("budget", "Не указан")} руб.\n'
 f'*Даты:* {context.user_data.get("dates", "Не указаны")}\n'
 f'*Количество человек:* {context.user_data.get("people", "Не указано")}\n'
 f'*ID чата клиента:* `{update.effective_chat.id}`'
 )

 # Отправляем заявку агенту
 await context.bot.send_message(
 chat_id=AGENT_CHAT_ID,
 text=request_text,
 parse_mode='Markdown'
 )

 # Подтверждаем клиенту
 await update.message.reply_text(
 ' Спасибо! Ваша заявка передана менеджеру. '
 'С вами свяжутся в ближайшее время.\n\n'
 'Для новой заявки нажмите /start'
 )
 return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
 await update.message.reply_text('Заявка отменена. Чтобы начать заново, нажмите /start')
 return ConversationHandler.END

# ==== ЗАПУСК БОТА ====
def main():
 application = Application.builder().token(BOT_TOKEN).build()

 conv_handler = ConversationHandler(
 entry_points=[CommandHandler('start', start)],
 states={
 ASKING_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
 ASKING_DESTINATION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_destination)],
 ASKING_BUDGET: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_budget)],
 ASKING_DATES: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_dates)],
 ASKING_PEOPLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_people)],
 },
 fallbacks=[CommandHandler('cancel', cancel)],
 )

 application.add_handler(conv_handler)
 application.add_handler(CommandHandler("help", help_command))

 print('Бот запущен...')
 application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
 main()