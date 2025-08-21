import json
import os
from typing import Dict, List, Any
import re


class KnowledgeBase:
    """Класс для работы с базой знаний о программах магистратуры"""
    
    def __init__(self):
        self.programs = {}
        self.load_programs()
    
    def load_programs(self):
        """Загрузка данных о программах из JSON файлов"""
        try:
            # Загружаем данные о программе AI
            with open('data/ai_program.json', 'r', encoding='utf-8') as f:
                self.programs['ai'] = json.load(f)
            
            # Загружаем данные о программе AI Product
            with open('data/ai_product_program.json', 'r', encoding='utf-8') as f:
                self.programs['ai_product'] = json.load(f)
                
            print("База знаний загружена успешно")
        except Exception as e:
            print(f"Ошибка при загрузке базы знаний: {e}")
            # Создаем базовую структуру в случае ошибки
            self.programs = {
                'ai': {'title': 'Искусственный интеллект', 'subjects': []},
                'ai_product': {'title': 'ИИ в продуктовой разработке', 'subjects': []}
            }
    
    def get_program_info(self, program_key: str) -> Dict[str, Any]:
        """Получить информацию о программе"""
        return self.programs.get(program_key, {})
    
    def get_all_programs(self) -> Dict[str, Dict[str, Any]]:
        """Получить информацию о всех программах"""
        return self.programs
    
    def compare_programs(self) -> str:
        """Сравнение программ магистратуры"""
        ai = self.programs.get('ai', {})
        ai_product = self.programs.get('ai_product', {})
        
        comparison = "🔍 **Сравнение программ магистратуры ИТМО:**\n\n"
        
        comparison += "**🤖 Искусственный интеллект:**\n"
        comparison += f"• Фокус: {', '.join(ai.get('key_areas', [])[:3])}\n"
        comparison += f"• Подходит для: {ai.get('target_audience', 'Технические специалисты')}\n"
        comparison += f"• Карьера: ML-инженер, Data Scientist, исследователь ИИ\n\n"
        
        comparison += "**📱 ИИ в продуктовой разработке:**\n"
        comparison += f"• Фокус: {', '.join(ai_product.get('key_areas', [])[:3])}\n"
        comparison += f"• Подходит для: {ai_product.get('target_audience', 'Продуктовые специалисты')}\n"
        comparison += f"• Карьера: Product Manager, основатель AI-стартапа, консультант\n\n"
        
        comparison += "**🎯 Главное различие:**\n"
        comparison += "• AI - глубокое изучение алгоритмов и технологий\n"
        comparison += "• AI Product - применение ИИ в бизнесе и продуктах"
        
        return comparison
    
    def recommend_electives(self, background: List[str], interests: List[str], program_key: str) -> List[Dict[str, Any]]:
        """Рекомендация выборных дисциплин на основе бэкграунда и интересов"""
        program = self.programs.get(program_key, {})
        electives = program.get('elective_subjects', [])
        
        recommendations = []
        
        for elective in electives:
            score = 0
            reasons = []
            
            # Проверяем соответствие бэкграунду
            background_match = elective.get('background_match', [])
            for bg in background:
                for match in background_match:
                    if bg.lower() in match.lower() or match.lower() in bg.lower():
                        score += 2
                        reasons.append(f"соответствует вашему опыту в {bg}")
            
            # Проверяем соответствие интересам
            elective_text = (elective.get('name', '') + ' ' + elective.get('description', '')).lower()
            for interest in interests:
                if interest.lower() in elective_text:
                    score += 1
                    reasons.append(f"связано с вашим интересом к {interest}")
            
            if score > 0:
                recommendations.append({
                    'elective': elective,
                    'score': score,
                    'reasons': reasons
                })
        
        # Сортируем по убыванию релевантности
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        
        return recommendations[:4]  # Возвращаем топ-4 рекомендации
    
    def search_content(self, query: str) -> List[Dict[str, Any]]:
        """Поиск информации по запросу"""
        query_lower = query.lower()
        results = []
        
        # Ключевые слова для разных тем
        keywords = {
            'subjects': ['предмет', 'дисциплин', 'курс', 'изуча', 'subject'],
            'career': ['работа', 'карьер', 'трудоустройство', 'профессия', 'career', 'job'],
            'requirements': ['требования', 'поступление', 'admission', 'requirement'],
            'duration': ['длительность', 'срок', 'семестр', 'год', 'duration'],
            'comparison': ['сравн', 'отличи', 'разниц', 'выбрать', 'compare', 'difference']
        }
        
        # Определяем тип запроса
        query_type = 'general'
        for topic, words in keywords.items():
            if any(word in query_lower for word in words):
                query_type = topic
                break
        
        # Поиск по программам
        for program_key, program_data in self.programs.items():
            program_name = program_data.get('title', '')
            
            if query_type == 'subjects':
                subjects = program_data.get('required_subjects', []) + program_data.get('elective_subjects', [])
                matching_subjects = [s for s in subjects if query_lower in s.get('name', '').lower()]
                if matching_subjects:
                    results.append({
                        'program': program_name,
                        'type': 'subjects',
                        'content': matching_subjects,
                        'relevance': len(matching_subjects)
                    })
            
            elif query_type == 'career':
                career_info = program_data.get('career_prospects', '')
                if career_info and any(word in career_info.lower() for word in keywords['career']):
                    results.append({
                        'program': program_name,
                        'type': 'career',
                        'content': career_info,
                        'relevance': 3
                    })
            
            elif query_type == 'requirements':
                req_info = program_data.get('requirements', '')
                if req_info:
                    results.append({
                        'program': program_name,
                        'type': 'requirements',
                        'content': req_info,
                        'relevance': 2
                    })
            
            elif query_type == 'comparison':
                return [{'type': 'comparison', 'content': self.compare_programs(), 'relevance': 5}]
            
            # Общий поиск по всему контенту
            else:
                content_score = 0
                matching_content = []
                
                # Поиск в описании
                description = program_data.get('description', '')
                if query_lower in description.lower():
                    content_score += 2
                    matching_content.append(('description', description))
                
                # Поиск в ключевых областях
                key_areas = program_data.get('key_areas', [])
                for area in key_areas:
                    if query_lower in area.lower():
                        content_score += 1
                        matching_content.append(('key_area', area))
                
                if content_score > 0:
                    results.append({
                        'program': program_name,
                        'type': 'general',
                        'content': matching_content,
                        'relevance': content_score
                    })
        
        # Сортируем по релевантности
        results.sort(key=lambda x: x['relevance'], reverse=True)
        return results
    
    def is_relevant_question(self, question: str) -> bool:
        """Проверка релевантности вопроса к программам магистратуры"""
        question_lower = question.lower()
        
        # Ключевые слова, связанные с образованием и программами
        relevant_keywords = [
            'магистратура', 'программа', 'обучение', 'курс', 'дисциплина',
            'итмо', 'университет', 'поступление', 'требования',
            'искусственный интеллект', 'ии', 'ai', 'машинное обучение',
            'продукт', 'карьера', 'работа', 'трудоустройство',
            'семестр', 'кредит', 'диплом', 'диссертация',
            'выборные', 'предмет', 'изучение', 'специализация'
        ]
        
        # Проверяем наличие ключевых слов
        return any(keyword in question_lower for keyword in relevant_keywords)
    
    def get_program_recommendation(self, background: str, goals: str) -> str:
        """Рекомендация программы на основе бэкграунда и целей"""
        background_lower = background.lower()
        goals_lower = goals.lower()
        
        ai_score = 0
        ai_product_score = 0
        
        # Анализ бэкграунда
        technical_bg = ['программирование', 'разработка', 'математика', 'физика', 'computer science']
        business_bg = ['менеджмент', 'бизнес', 'маркетинг', 'продукт', 'аналитика']
        
        for bg in technical_bg:
            if bg in background_lower:
                ai_score += 2
                ai_product_score += 1
        
        for bg in business_bg:
            if bg in background_lower:
                ai_product_score += 2
                ai_score += 1
        
        # Анализ целей
        research_goals = ['исследования', 'наука', 'алгоритмы', 'phd', 'кандидат наук']
        business_goals = ['продукт', 'стартап', 'бизнес', 'менеджмент', 'предпринимательство']
        
        for goal in research_goals:
            if goal in goals_lower:
                ai_score += 3
        
        for goal in business_goals:
            if goal in goals_lower:
                ai_product_score += 3
        
        # Формируем рекомендацию
        if ai_score > ai_product_score:
            return f"🤖 **Рекомендую программу 'Искусственный интеллект'**\n\nОснование: ваш технический бэкграунд и цели хорошо соответствуют исследовательской направленности программы. Вы сможете глубоко изучить алгоритмы ML и заниматься разработкой новых методов ИИ."
        elif ai_product_score > ai_score:
            return f"📱 **Рекомендую программу 'ИИ в продуктовой разработке'**\n\nОснование: ваш опыт и интересы больше соответствуют продуктовому направлению. Эта программа поможет вам создавать успешные AI-продукты и управлять командами разработки."
        else:
            return f"🤔 **Обе программы могут вам подойти!**\n\nРекомендую изучить подробности каждой программы. Если больше интересуют технические аспекты ИИ - выбирайте 'Искусственный интеллект'. Если хотите создавать продукты - 'ИИ в продуктовой разработке'."


# Создаем глобальный экземпляр базы знаний
knowledge_base = KnowledgeBase()
