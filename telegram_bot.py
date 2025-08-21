import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from knowledge_base import knowledge_base
from recommendations import recommendation_engine
import json


# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)
logger = logging.getLogger(__name__)

# Состояния пользователей
user_states = {}

class ITMOChatBot:
    def __init__(self, token: str):
        self.token = token
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Настройка обработчиков команд и сообщений"""
        # Команды
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("programs", self.show_programs))
        self.application.add_handler(CommandHandler("compare", self.compare_programs))
        self.application.add_handler(CommandHandler("recommend", self.start_recommendation))
        
        # Callback запросы от inline кнопок
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        
        # Текстовые сообщения
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user_id = update.effective_user.id
        user_states[user_id] = {'state': 'main_menu'}
        
        welcome_text = (
            "🎓 **Добро пожаловать в чат-бот магистратур ИТМО!**\n\n"
            "Я помогу вам выбрать между двумя программами:\n"
            "🤖 Искусственный интеллект\n"
            "📱 ИИ в продуктовой разработке\n\n"
            "**Что я умею:**\n"
            "• Сравнивать программы\n"
            "• Отвечать на вопросы о дисциплинах\n"
            "• Рекомендовать выборные предметы\n"
            "• Давать советы по карьере\n\n"
            "Выберите действие:"
        )
        
        keyboard = [
            [InlineKeyboardButton("📊 Сравнить программы", callback_data="compare")],
            [InlineKeyboardButton("🤖 Программа AI", callback_data="program_ai")],
            [InlineKeyboardButton("📱 Программа AI Product", callback_data="program_ai_product")],
            [InlineKeyboardButton("🎯 Получить рекомендацию", callback_data="get_recommendation")],
            [InlineKeyboardButton("❓ Помощь", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = (
            "🔍 **Как пользоваться ботом:**\n\n"
            "**Команды:**\n"
            "/start - Главное меню\n"
            "/programs - Информация о программах\n"
            "/compare - Сравнение программ\n"
            "/recommend - Персональная рекомендация\n"
            "/help - Эта справка\n\n"
            "**Примеры вопросов:**\n"
            "• Какие предметы изучают в магистратуре AI?\n"
            "• Какие требования для поступления?\n"
            "• Где работают выпускники?\n"
            "• Какие выборные дисциплины лучше взять?\n"
            "• Сколько длится обучение?\n\n"
            "Просто задавайте вопросы естественным языком!"
        )
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def show_programs(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать информацию о программах"""
        keyboard = [
            [InlineKeyboardButton("🤖 Искусственный интеллект", callback_data="program_ai")],
            [InlineKeyboardButton("📱 ИИ в продуктовой разработке", callback_data="program_ai_product")],
            [InlineKeyboardButton("📊 Сравнить программы", callback_data="compare")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "Выберите программу для получения подробной информации:",
            reply_markup=reply_markup
        )
    
    async def compare_programs(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Сравнение программ"""
        comparison = knowledge_base.compare_programs()
        await update.message.reply_text(comparison, parse_mode='Markdown')
    
    async def start_recommendation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начать процесс получения рекомендации"""
        user_id = update.effective_user.id
        user_states[user_id] = {'state': 'getting_background'}
        
        await update.message.reply_text(
            "🎯 **Персональная рекомендация программы**\n\n"
            "Расскажите о своем образовании и опыте работы:\n"
            "(например: 'Бакалавр информатики, 2 года работаю Python разработчиком')"
        )
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик нажатий на inline кнопки"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data == "compare":
            comparison = knowledge_base.compare_programs()
            await query.edit_message_text(comparison, parse_mode='Markdown')
            
        elif data == "program_ai":
            await self.show_program_info(query, 'ai')
            
        elif data == "program_ai_product":
            await self.show_program_info(query, 'ai_product')
            
        elif data == "get_recommendation":
            user_id = query.from_user.id
            user_states[user_id] = {'state': 'getting_background'}
            await query.edit_message_text(
                "🎯 **Персональная рекомендация программы**\n\n"
                "Расскажите о своем образовании и опыте работы:\n"
                "(например: 'Бакалавр информатики, 2 года работаю Python разработчиком')"
            )
            
        elif data.startswith("electives_"):
            program_key = data.split("_")[1]
            await self.show_electives(query, program_key)
            
        elif data == "electives_recommendation":
            user_id = query.from_user.id
            user_data = user_states.get(user_id, {})
            if 'background' in user_data and 'goals' in user_data:
                await self.show_electives_recommendations(query, user_data)
            else:
                await query.edit_message_text(
                    "Для получения рекомендаций по выборным дисциплинам сначала пройдите опрос через /recommend"
                )
                
        elif data.startswith("subjects_"):
            program_key = data.split("_")[1]
            await self.show_subjects(query, program_key)
            
        elif data == "help":
            help_text = (
                "🔍 **Как пользоваться ботом:**\n\n"
                "**Команды:**\n"
                "/start - Главное меню\n"
                "/programs - Информация о программах\n"
                "/compare - Сравнение программ\n"
                "/recommend - Персональная рекомендация\n\n"
                "**Примеры вопросов:**\n"
                "• Какие предметы изучают?\n"
                "• Где работают выпускники?\n"
                "• Какие требования для поступления?\n\n"
                "Просто задавайте вопросы!"
            )
            await query.edit_message_text(help_text, parse_mode='Markdown')
    
    async def show_program_info(self, query, program_key):
        """Показать информацию о конкретной программе"""
        program = knowledge_base.get_program_info(program_key)
        
        if not program:
            await query.edit_message_text("Информация о программе не найдена.")
            return
        
        info_text = f"**{program.get('title', 'Программа')}**\n\n"
        info_text += f"📖 **Описание:**\n{program.get('description', 'Описание недоступно')}\n\n"
        info_text += f"⏱ **Длительность:** {program.get('duration', 'Не указано')}\n"
        info_text += f"🌐 **Язык:** {program.get('language', 'Не указано')}\n"
        info_text += f"📚 **Формат:** {program.get('format', 'Не указано')}\n\n"
        
        if program.get('key_areas'):
            info_text += "🎯 **Ключевые области:**\n"
            for area in program['key_areas'][:4]:  # Показываем первые 4
                info_text += f"• {area}\n"
            info_text += "\n"
        
        info_text += f"🏢 **Карьерные перспективы:**\n{program.get('career_prospects', 'Не указано')}\n\n"
        info_text += f"📋 **Требования:** {program.get('requirements', 'Не указано')}"
        
        # Кнопки для дополнительных действий
        keyboard = [
            [InlineKeyboardButton("📚 Посмотреть дисциплины", callback_data=f"subjects_{program_key}")],
            [InlineKeyboardButton("🎯 Выборные предметы", callback_data=f"electives_{program_key}")],
            [InlineKeyboardButton("🔙 Назад к выбору", callback_data="back_to_programs")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(info_text, parse_mode='Markdown', reply_markup=reply_markup)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user_id = update.effective_user.id
        message_text = update.message.text
        
        # Получаем состояние пользователя
        user_state = user_states.get(user_id, {}).get('state', 'main_menu')
        
        # Проверяем релевантность вопроса
        if not knowledge_base.is_relevant_question(message_text) and user_state == 'main_menu':
            await update.message.reply_text(
                "🤔 Извините, я отвечаю только на вопросы о магистерских программах ИТМО по искусственному интеллекту.\n\n"
                "Попробуйте спросить о:\n"
                "• Дисциплинах и учебных планах\n"
                "• Требованиях к поступлению\n"
                "• Карьерных перспективах\n"
                "• Выборных предметах\n"
                "• Сравнении программ\n\n"
                "Или используйте /help для получения справки."
            )
            return
        
        # Обработка состояний диалога
        if user_state == 'getting_background':
            user_states[user_id]['background'] = message_text
            user_states[user_id]['state'] = 'getting_goals'
            await update.message.reply_text(
                "Отлично! Теперь расскажите о ваших целях и интересах:\n"
                "(например: 'Хочу заниматься исследованиями в области компьютерного зрения' или 'Планирую создать свой AI-стартап')"
            )
            return
        
        elif user_state == 'getting_goals':
            background = user_states[user_id].get('background', '')
            goals = message_text
            
            # Сохраняем данные пользователя
            user_states[user_id]['goals'] = goals
            user_states[user_id]['state'] = 'main_menu'
            
            # Получаем рекомендацию программы
            recommendation = knowledge_base.get_program_recommendation(background, goals)
            
            await update.message.reply_text(recommendation, parse_mode='Markdown')
            
            # Предлагаем дополнительные действия
            keyboard = [
                [InlineKeyboardButton("📚 Рекомендации по выборным", callback_data="electives_recommendation")],
                [InlineKeyboardButton("📊 Сравнить программы", callback_data="compare")],
                [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "Что еще вас интересует?",
                reply_markup=reply_markup
            )
            return
        
        # Обычная обработка вопросов
        await self.process_question(update, message_text)
    
    async def process_question(self, update: Update, question: str):
        """Обработка вопросов пользователя"""
        # Поиск ответа в базе знаний
        results = knowledge_base.search_content(question)
        
        if not results:
            await update.message.reply_text(
                "🤔 Не нашел точного ответа на ваш вопрос. "
                "Попробуйте переформулировать или воспользуйтесь меню для навигации.",
                reply_markup=self.get_main_menu_keyboard()
            )
            return
        
        # Формируем ответ на основе найденных результатов
        response = "🔍 **Вот что я нашел:**\n\n"
        
        for result in results[:3]:  # Показываем топ-3 результата
            if result['type'] == 'comparison':
                response = result['content']
                break
            elif result['type'] == 'subjects':
                response += f"**📚 {result['program']} - Дисциплины:**\n"
                for subject in result['content'][:5]:  # Первые 5 предметов
                    name = subject.get('name', 'Неизвестно')
                    credits = subject.get('credits', '')
                    if credits:
                        response += f"• {name} ({credits} кредитов)\n"
                    else:
                        response += f"• {name}\n"
                response += "\n"
            elif result['type'] == 'career':
                response += f"**🏢 {result['program']} - Карьера:**\n{result['content']}\n\n"
            elif result['type'] == 'requirements':
                response += f"**📋 {result['program']} - Требования:**\n{result['content']}\n\n"
            elif result['type'] == 'general':
                response += f"**ℹ️ {result['program']}:**\n"
                for content_type, content in result['content'][:2]:
                    if content_type == 'description':
                        response += f"{content[:200]}...\n"
                    elif content_type == 'key_area':
                        response += f"• {content}\n"
                response += "\n"
        
        await update.message.reply_text(response, parse_mode='Markdown')
    
    def get_main_menu_keyboard(self):
        """Получить клавиатуру главного меню"""
        keyboard = [
            [InlineKeyboardButton("📊 Сравнить программы", callback_data="compare")],
            [InlineKeyboardButton("🤖 Программа AI", callback_data="program_ai")],
            [InlineKeyboardButton("📱 Программа AI Product", callback_data="program_ai_product")],
            [InlineKeyboardButton("🎯 Получить рекомендацию", callback_data="get_recommendation")]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    async def show_subjects(self, query, program_key):
        """Показать обязательные дисциплины программы"""
        program = knowledge_base.get_program_info(program_key)
        
        if not program:
            await query.edit_message_text("Информация о программе не найдена.")
            return
        
        subjects = program.get('required_subjects', [])
        
        text = f"**📚 {program['title']} - Обязательные дисциплины:**\n\n"
        
        if not subjects:
            text += "Информация о дисциплинах пока недоступна."
        else:
            for i, subject in enumerate(subjects, 1):
                name = subject.get('name', 'Неизвестно')
                credits = subject.get('credits', '')
                semester = subject.get('semester', '')
                
                text += f"**{i}. {name}**\n"
                if credits:
                    text += f"   💳 Кредиты: {credits}\n"
                if semester:
                    text += f"   📅 Семестр: {semester}\n"
                text += "\n"
        
        keyboard = [
            [InlineKeyboardButton("🎯 Выборные дисциплины", callback_data=f"electives_{program_key}")],
            [InlineKeyboardButton("🔙 Назад к программе", callback_data=f"program_{program_key}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, parse_mode='Markdown', reply_markup=reply_markup)
    
    async def show_electives(self, query, program_key):
        """Показать выборные дисциплины программы"""
        program = knowledge_base.get_program_info(program_key)
        
        if not program:
            await query.edit_message_text("Информация о программе не найдена.")
            return
        
        electives = program.get('elective_subjects', [])
        
        text = f"**🎯 {program['title']} - Выборные дисциплины:**\n\n"
        
        if not electives:
            text += "Информация о выборных дисциплинах пока недоступна."
        else:
            for i, elective in enumerate(electives, 1):
                name = elective.get('name', 'Неизвестно')
                description = elective.get('description', '')
                credits = elective.get('credits', '')
                
                text += f"**{i}. {name}**\n"
                if description:
                    text += f"   📖 {description[:100]}{'...' if len(description) > 100 else ''}\n"
                if credits:
                    text += f"   💳 Кредиты: {credits}\n"
                text += "\n"
        
        keyboard = [
            [InlineKeyboardButton("📚 Обязательные дисциплины", callback_data=f"subjects_{program_key}")],
            [InlineKeyboardButton("🔙 Назад к программе", callback_data=f"program_{program_key}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, parse_mode='Markdown', reply_markup=reply_markup)
    
    async def show_electives_recommendations(self, query, user_data):
        """Показать персональные рекомендации выборных дисциплин"""
        background = user_data.get('background', '')
        goals = user_data.get('goals', '')
        
        # Определяем рекомендуемую программу на основе предыдущего анализа
        ai_recommendations = recommendation_engine.get_recommendations(background, goals, 'ai')
        ai_product_recommendations = recommendation_engine.get_recommendations(background, goals, 'ai_product')
        
        # Выбираем программу с лучшими рекомендациями или показываем обе
        text = "🎯 **Персональные рекомендации выборных дисциплин:**\n\n"
        
        if ai_recommendations.get('recommendations'):
            text += "**🤖 Для программы 'Искусственный интеллект':**\n"
            for i, rec in enumerate(ai_recommendations['recommendations'][:2], 1):
                subject = rec['subject']
                text += f"{i}. **{subject['name']}**\n"
                text += f"   📖 {subject.get('description', '')[:80]}...\n"
                if rec['reasons']:
                    text += f"   ✅ {rec['reasons'][0]}\n"
                text += "\n"
        
        if ai_product_recommendations.get('recommendations'):
            text += "**📱 Для программы 'ИИ в продуктовой разработке':**\n"
            for i, rec in enumerate(ai_product_recommendations['recommendations'][:2], 1):
                subject = rec['subject']
                text += f"{i}. **{subject['name']}**\n"
                text += f"   📖 {subject.get('description', '')[:80]}...\n"
                if rec['reasons']:
                    text += f"   ✅ {rec['reasons'][0]}\n"
                text += "\n"
        
        if not ai_recommendations.get('recommendations') and not ai_product_recommendations.get('recommendations'):
            text += "К сожалению, не удалось найти подходящие рекомендации на основе вашего профиля."
        
        keyboard = [
            [InlineKeyboardButton("🤖 Подробнее по AI", callback_data="electives_ai")],
            [InlineKeyboardButton("📱 Подробнее по AI Product", callback_data="electives_ai_product")],
            [InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, parse_mode='Markdown', reply_markup=reply_markup)
    
    def run(self):
        """Запуск бота"""
        print("🤖 Бот запущен! Нажмите Ctrl+C для остановки.")
        self.application.run_polling()


def main():
    # Токен бота (в реальном проекте должен быть в переменных окружения)
    BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
    
    if BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
        print("⚠️ ВНИМАНИЕ: Установите токен бота в переменную окружения TELEGRAM_BOT_TOKEN")
        print("Или замените YOUR_BOT_TOKEN_HERE на реальный токен в коде")
        return
    
    # Создаем и запускаем бота
    bot = ITMOChatBot(BOT_TOKEN)
    bot.run()


if __name__ == '__main__':
    main()
