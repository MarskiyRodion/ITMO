#!/usr/bin/env python3
"""
Демонстрационный скрипт для чат-бота магистратур ИТМО
Работает без Telegram API для демонстрации функциональности
"""

import sys
from knowledge_base import knowledge_base
from recommendations import recommendation_engine


class ChatBotDemo:
    def __init__(self):
        self.user_data = {}
        self.state = 'main_menu'
        print("🎓 Добро пожаловать в демо чат-бота магистратур ИТМО!")
        print("Я помогу выбрать между программами 'Искусственный интеллект' и 'ИИ в продуктовой разработке'")
        print("\nДоступные команды:")
        print("1. compare - Сравнить программы")
        print("2. ai - Информация о программе AI")
        print("3. ai_product - Информация о программе AI Product")
        print("4. recommend - Получить персональную рекомендацию")
        print("5. question - Задать вопрос")
        print("6. help - Показать справку")
        print("7. exit - Выйти")
        print("\nИли просто задавайте вопросы естественным языком!")
    
    def run(self):
        """Основной цикл демонстрации"""
        while True:
            try:
                print("\n" + "="*50)
                user_input = input("\n💬 Введите команду или вопрос: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit', 'выход']:
                    print("👋 До свидания!")
                    break
                
                self.process_input(user_input)
                
            except KeyboardInterrupt:
                print("\n👋 До свидания!")
                break
            except Exception as e:
                print(f"❌ Произошла ошибка: {e}")
    
    def process_input(self, user_input):
        """Обработка ввода пользователя"""
        command = user_input.lower().strip()
        
        # Обработка состояний диалога
        if self.state == 'getting_background':
            self.user_data['background'] = user_input
            self.state = 'getting_goals'
            print("\n🎯 Отлично! Теперь расскажите о ваших целях и интересах:")
            print("(например: 'Хочу заниматься исследованиями в области компьютерного зрения')")
            return
        
        elif self.state == 'getting_goals':
            self.user_data['goals'] = user_input
            self.state = 'main_menu'
            
            # Получаем рекомендацию программы
            background = self.user_data.get('background', '')
            goals = user_input
            
            print("\n" + "="*50)
            print("🎯 ПЕРСОНАЛЬНАЯ РЕКОМЕНДАЦИЯ")
            print("="*50)
            
            recommendation = knowledge_base.get_program_recommendation(background, goals)
            print(recommendation)
            
            # Показываем рекомендации по выборным дисциплинам
            print("\n" + "="*50)
            print("📚 РЕКОМЕНДАЦИИ ВЫБОРНЫХ ДИСЦИПЛИН")
            print("="*50)
            
            self.show_electives_recommendations()
            return
        
        # Обработка команд
        if command == 'compare':
            self.show_comparison()
        elif command == 'ai':
            self.show_program_info('ai')
        elif command == 'ai_product':
            self.show_program_info('ai_product')
        elif command == 'recommend':
            self.start_recommendation()
        elif command == 'question':
            self.ask_question()
        elif command == 'help':
            self.show_help()
        else:
            # Обрабатываем как обычный вопрос
            self.process_question(user_input)
    
    def show_comparison(self):
        """Показать сравнение программ"""
        print("\n" + "="*50)
        print("📊 СРАВНЕНИЕ ПРОГРАММ")
        print("="*50)
        comparison = knowledge_base.compare_programs()
        print(comparison)
    
    def show_program_info(self, program_key):
        """Показать информацию о программе"""
        program = knowledge_base.get_program_info(program_key)
        
        if not program:
            print("❌ Информация о программе не найдена.")
            return
        
        print(f"\n{'='*50}")
        print(f"📖 {program.get('title', 'ПРОГРАММА').upper()}")
        print("="*50)
        
        print(f"\n📝 Описание:")
        print(program.get('description', 'Описание недоступно'))
        
        print(f"\n⏱ Длительность: {program.get('duration', 'Не указано')}")
        print(f"🌐 Язык: {program.get('language', 'Не указано')}")
        print(f"📚 Формат: {program.get('format', 'Не указано')}")
        
        if program.get('key_areas'):
            print(f"\n🎯 Ключевые области:")
            for area in program['key_areas']:
                print(f"   • {area}")
        
        print(f"\n🏢 Карьерные перспективы:")
        print(program.get('career_prospects', 'Не указано'))
        
        print(f"\n📋 Требования:")
        print(program.get('requirements', 'Не указано'))
        
        # Показываем дисциплины
        required = program.get('required_subjects', [])
        if required:
            print(f"\n📚 Обязательные дисциплины:")
            for i, subject in enumerate(required, 1):
                credits = f" ({subject.get('credits', '')} кредитов)" if subject.get('credits') else ""
                print(f"   {i}. {subject.get('name', 'Неизвестно')}{credits}")
        
        electives = program.get('elective_subjects', [])
        if electives:
            print(f"\n🎯 Выборные дисциплины:")
            for i, elective in enumerate(electives, 1):
                credits = f" ({elective.get('credits', '')} кредитов)" if elective.get('credits') else ""
                print(f"   {i}. {elective.get('name', 'Неизвестно')}{credits}")
                if elective.get('description'):
                    print(f"      📖 {elective['description']}")
    
    def start_recommendation(self):
        """Начать процесс получения рекомендации"""
        self.state = 'getting_background'
        print("\n🎯 ПЕРСОНАЛЬНАЯ РЕКОМЕНДАЦИЯ ПРОГРАММЫ")
        print("="*50)
        print("Расскажите о своем образовании и опыте работы:")
        print("(например: 'Бакалавр информатики, 2 года работаю Python разработчиком')")
    
    def ask_question(self):
        """Режим вопросов"""
        print("\n❓ Задайте вопрос о программах магистратуры:")
        question = input("Ваш вопрос: ").strip()
        if question:
            self.process_question(question)
    
    def process_question(self, question):
        """Обработка вопроса"""
        # Проверяем релевантность
        if not knowledge_base.is_relevant_question(question):
            print("\n🤔 Извините, я отвечаю только на вопросы о магистерских программах ИТМО.")
            print("Попробуйте спросить о дисциплинах, требованиях, карьере или сравнении программ.")
            return
        
        # Ищем ответ
        results = knowledge_base.search_content(question)
        
        if not results:
            print("\n🤔 Не нашел точного ответа на ваш вопрос.")
            print("Попробуйте переформулировать или используйте команды для навигации.")
            return
        
        print(f"\n{'='*50}")
        print("🔍 РЕЗУЛЬТАТЫ ПОИСКА")
        print("="*50)
        
        for i, result in enumerate(results[:3], 1):
            print(f"\n{i}. ", end="")
            
            if result['type'] == 'comparison':
                print("Сравнение программ:")
                print(result['content'])
            elif result['type'] == 'subjects':
                print(f"Дисциплины программы '{result['program']}':")
                for subject in result['content'][:5]:
                    name = subject.get('name', 'Неизвестно')
                    credits = f" ({subject.get('credits', '')} кредитов)" if subject.get('credits') else ""
                    print(f"   • {name}{credits}")
            elif result['type'] == 'career':
                print(f"Карьерные перспективы '{result['program']}':")
                print(f"   {result['content']}")
            elif result['type'] == 'requirements':
                print(f"Требования '{result['program']}':")
                print(f"   {result['content']}")
            elif result['type'] == 'general':
                print(f"Информация о программе '{result['program']}':")
                for content_type, content in result['content']:
                    if content_type == 'description':
                        print(f"   {content[:200]}...")
                    elif content_type == 'key_area':
                        print(f"   • {content}")
    
    def show_electives_recommendations(self):
        """Показать рекомендации выборных дисциплин"""
        if not self.user_data.get('background') or not self.user_data.get('goals'):
            print("❌ Сначала пройдите опрос через команду 'recommend'")
            return
        
        background = self.user_data['background']
        goals = self.user_data['goals']
        
        # Получаем рекомендации для обеих программ
        ai_recs = recommendation_engine.get_recommendations(background, goals, 'ai')
        ai_product_recs = recommendation_engine.get_recommendations(background, goals, 'ai_product')
        
        if ai_recs.get('recommendations'):
            print("\n🤖 Для программы 'Искусственный интеллект':")
            for i, rec in enumerate(ai_recs['recommendations'], 1):
                subject = rec['subject']
                print(f"\n   {i}. {subject['name']} (релевантность: {rec['score']}/10)")
                print(f"      📖 {subject.get('description', '')}")
                if rec['reasons']:
                    print(f"      ✅ Почему подходит: {rec['reasons'][0]}")
        
        if ai_product_recs.get('recommendations'):
            print("\n📱 Для программы 'ИИ в продуктовой разработке':")
            for i, rec in enumerate(ai_product_recs['recommendations'], 1):
                subject = rec['subject']
                print(f"\n   {i}. {subject['name']} (релевантность: {rec['score']}/10)")
                print(f"      📖 {subject.get('description', '')}")
                if rec['reasons']:
                    print(f"      ✅ Почему подходит: {rec['reasons'][0]}")
        
        if not ai_recs.get('recommendations') and not ai_product_recs.get('recommendations'):
            print("🤔 К сожалению, не удалось найти подходящие рекомендации.")
    
    def show_help(self):
        """Показать справку"""
        print("\n" + "="*50)
        print("❓ СПРАВКА")
        print("="*50)
        print("Доступные команды:")
        print("• compare - Сравнить программы магистратуры")
        print("• ai - Подробная информация о программе 'Искусственный интеллект'")
        print("• ai_product - Информация о программе 'ИИ в продуктовой разработке'")
        print("• recommend - Получить персональную рекомендацию программы")
        print("• question - Задать вопрос в интерактивном режиме")
        print("• help - Показать эту справку")
        print("• exit - Выйти из программы")
        print("\nПримеры вопросов:")
        print("• Какие предметы изучают в магистратуре AI?")
        print("• Какие требования для поступления?")
        print("• Где работают выпускники?")
        print("• Сколько длится обучение?")
        print("• В чем разница между программами?")


def main():
    """Запуск демонстрации"""
    print("🚀 Запуск демонстрации чат-бота...")
    
    try:
        demo = ChatBotDemo()
        demo.run()
    except Exception as e:
        print(f"❌ Ошибка при запуске: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
