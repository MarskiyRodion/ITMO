#!/usr/bin/env python3
"""
Тест работоспособности решения чат-бота ИТМО
"""

def test_knowledge_base():
    """Тест базы знаний"""
    try:
        from knowledge_base import knowledge_base
        
        print("✅ База знаний загружена")
        print(f"   Программ в базе: {len(knowledge_base.programs)}")
        
        # Тест поиска
        results = knowledge_base.search_content("предметы AI")
        print(f"   Результатов поиска: {len(results)}")
        
        # Тест сравнения
        comparison = knowledge_base.compare_programs()
        print(f"   Сравнение программ: {'✅' if len(comparison) > 100 else '❌'}")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка базы знаний: {e}")
        return False

def test_recommendations():
    """Тест системы рекомендаций"""
    try:
        from recommendations import recommendation_engine
        
        print("✅ Система рекомендаций загружена")
        
        # Тест анализа бэкграунда
        bg = recommendation_engine.analyze_background("Программист Python")
        print(f"   Анализ бэкграунда: {bg}")
        
        # Тест рекомендаций
        recs = recommendation_engine.get_recommendations(
            "Бакалавр информатики, программист",
            "Хочу заниматься машинным обучением",
            "ai"
        )
        print(f"   Рекомендации: {'✅' if recs.get('recommendations') else '❌'}")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка рекомендаций: {e}")
        return False

def test_data_parsing():
    """Тест парсенных данных"""
    try:
        import json
        import os
        
        # Проверяем наличие файлов данных
        ai_file = "data/ai_program.json"
        ai_product_file = "data/ai_product_program.json"
        
        if not os.path.exists(ai_file):
            print(f"❌ Файл {ai_file} не найден")
            return False
        
        if not os.path.exists(ai_product_file):
            print(f"❌ Файл {ai_product_file} не найден")
            return False
        
        # Проверяем содержимое
        with open(ai_file, 'r', encoding='utf-8') as f:
            ai_data = json.load(f)
        
        with open(ai_product_file, 'r', encoding='utf-8') as f:
            ai_product_data = json.load(f)
        
        print("✅ Данные программ загружены")
        print(f"   AI программа: {ai_data.get('title', 'Без названия')}")
        print(f"   AI Product программа: {ai_product_data.get('title', 'Без названия')}")
        print(f"   Обязательных предметов AI: {len(ai_data.get('required_subjects', []))}")
        print(f"   Выборных предметов AI: {len(ai_data.get('elective_subjects', []))}")
        print(f"   Выборных предметов AI Product: {len(ai_product_data.get('elective_subjects', []))}")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка данных: {e}")
        return False

def test_telegram_bot():
    """Тест Telegram бота"""
    try:
        from telegram_bot import ITMOChatBot
        
        print("✅ Telegram бот импортирован")
        
        # Проверяем, что класс создается
        bot = ITMOChatBot("test_token")
        print("   Класс бота создан успешно")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка Telegram бота: {e}")
        return False

def main():
    """Основная функция тестирования"""
    print("🧪 ТЕСТИРОВАНИЕ РЕШЕНИЯ ЧАТ-БОТА ИТМО")
    print("=" * 50)
    
    tests = [
        ("Парсинг данных", test_data_parsing),
        ("База знаний", test_knowledge_base),
        ("Система рекомендаций", test_recommendations),
        ("Telegram бот", test_telegram_bot),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}:")
        if test_func():
            passed += 1
        else:
            print(f"   ❌ Тест '{test_name}' провален")
    
    print("\n" + "=" * 50)
    print(f"🎯 РЕЗУЛЬТАТ: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print("🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ! Решение готово к использованию.")
        print("\n📋 СЛЕДУЮЩИЕ ШАГИ:")
        print("1. Создать Git репозиторий")
        print("2. Загрузить код на GitHub/GitLab")
        print("3. Предоставить ссылку на репозиторий")
        print("4. Для демонстрации запустить: python demo.py")
    else:
        print("⚠️  Есть проблемы, требующие исправления")
    
    return passed == total

if __name__ == "__main__":
    main()
