from typing import List, Dict, Any, Tuple
import re
from knowledge_base import knowledge_base


class RecommendationEngine:
    """Система рекомендаций выборных дисциплин"""
    
    def __init__(self):
        self.background_patterns = {
            'programming': ['программирование', 'разработка', 'coding', 'developer', 'python', 'java', 'javascript'],
            'mathematics': ['математика', 'статистика', 'алгебра', 'анализ', 'mathematics', 'statistics'],
            'business': ['бизнес', 'менеджмент', 'управление', 'business', 'management', 'продукт'],
            'design': ['дизайн', 'ux', 'ui', 'design', 'интерфейс', 'пользовательский опыт'],
            'analytics': ['аналитика', 'данные', 'анализ', 'analytics', 'data', 'bi'],
            'research': ['исследования', 'наука', 'research', 'science', 'phd'],
            'marketing': ['маркетинг', 'реклама', 'продвижение', 'marketing', 'advertising'],
            'finance': ['финансы', 'экономика', 'finance', 'economics', 'инвестиции'],
            'biology': ['биология', 'медицина', 'биоинформатика', 'biology', 'medicine'],
            'physics': ['физика', 'physics', 'квантовые', 'quantum'],
            'robotics': ['робототехника', 'автоматизация', 'robotics', 'automation'],
            'law': ['право', 'юриспруденция', 'law', 'legal', 'регулирование']
        }
        
        self.interest_patterns = {
            'startup': ['стартап', 'предпринимательство', 'startup', 'entrepreneurship', 'свой бизнес'],
            'research': ['исследования', 'наука', 'research', 'научная работа'],
            'product': ['продукт', 'product', 'пользователи', 'клиенты'],
            'technical': ['технический', 'алгоритмы', 'technical', 'algorithms'],
            'management': ['управление', 'команда', 'management', 'руководство'],
            'ethics': ['этика', 'социальные вопросы', 'ethics', 'social'],
            'international': ['международный', 'глобальный', 'international', 'global']
        }
    
    def analyze_background(self, text: str) -> List[str]:
        """Анализ бэкграунда пользователя"""
        text_lower = text.lower()
        detected_backgrounds = []
        
        for bg_type, patterns in self.background_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                detected_backgrounds.append(bg_type)
        
        return detected_backgrounds
    
    def analyze_interests(self, text: str) -> List[str]:
        """Анализ интересов пользователя"""
        text_lower = text.lower()
        detected_interests = []
        
        for interest_type, patterns in self.interest_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                detected_interests.append(interest_type)
        
        return detected_interests
    
    def get_recommendations(self, background_text: str, goals_text: str, program_key: str) -> Dict[str, Any]:
        """Получить рекомендации выборных дисциплин"""
        # Анализируем бэкграунд и интересы
        backgrounds = self.analyze_background(background_text)
        interests = self.analyze_interests(goals_text)
        
        # Получаем программу
        program = knowledge_base.get_program_info(program_key)
        if not program:
            return {'error': 'Программа не найдена'}
        
        electives = program.get('elective_subjects', [])
        if not electives:
            return {'error': 'Выборные дисциплины не найдены'}
        
        # Рассчитываем рекомендации
        recommendations = []
        
        for elective in electives:
            score = self.calculate_match_score(elective, backgrounds, interests)
            if score > 0:
                recommendations.append({
                    'subject': elective,
                    'score': score['total'],
                    'reasons': score['reasons'],
                    'background_match': score['background_match'],
                    'interest_match': score['interest_match']
                })
        
        # Сортируем по релевантности
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        
        return {
            'program': program['title'],
            'user_backgrounds': backgrounds,
            'user_interests': interests,
            'recommendations': recommendations[:4],  # Топ-4 рекомендации
            'total_electives': len(electives)
        }
    
    def calculate_match_score(self, elective: Dict[str, Any], backgrounds: List[str], interests: List[str]) -> Dict[str, Any]:
        """Рассчитать релевантность дисциплины"""
        name = elective.get('name', '').lower()
        description = elective.get('description', '').lower()
        background_match = elective.get('background_match', [])
        
        score = 0
        reasons = []
        bg_matches = []
        interest_matches = []
        
        # Проверяем соответствие бэкграунду
        for bg in backgrounds:
            bg_patterns = self.background_patterns.get(bg, [])
            
            # Проверяем в background_match дисциплины
            for match_item in background_match:
                if any(pattern in match_item.lower() for pattern in bg_patterns):
                    score += 3
                    bg_matches.append(bg)
                    reasons.append(f"Соответствует вашему опыту в области '{self.get_bg_name(bg)}'")
                    break
            
            # Проверяем в названии и описании
            if any(pattern in name + ' ' + description for pattern in bg_patterns):
                score += 2
                if bg not in bg_matches:
                    bg_matches.append(bg)
                    reasons.append(f"Связано с вашим бэкграундом в '{self.get_bg_name(bg)}'")
        
        # Проверяем соответствие интересам
        for interest in interests:
            interest_patterns = self.interest_patterns.get(interest, [])
            if any(pattern in name + ' ' + description for pattern in interest_patterns):
                score += 2
                interest_matches.append(interest)
                reasons.append(f"Соответствует вашему интересу к '{self.get_interest_name(interest)}'")
        
        # Дополнительные бонусы за ключевые слова
        bonus_keywords = {
            'практический': 1,
            'проект': 1,
            'кейс': 1,
            'реальный': 1,
            'индустрия': 1,
            'стартап': 2,
            'инновации': 1
        }
        
        for keyword, bonus in bonus_keywords.items():
            if keyword in name + ' ' + description:
                score += bonus
        
        return {
            'total': score,
            'reasons': reasons,
            'background_match': bg_matches,
            'interest_match': interest_matches
        }
    
    def get_bg_name(self, bg_key: str) -> str:
        """Получить читаемое название бэкграунда"""
        names = {
            'programming': 'программирование',
            'mathematics': 'математика',
            'business': 'бизнес',
            'design': 'дизайн',
            'analytics': 'аналитика',
            'research': 'исследования',
            'marketing': 'маркетинг',
            'finance': 'финансы',
            'biology': 'биология',
            'physics': 'физика',
            'robotics': 'робототехника',
            'law': 'право'
        }
        return names.get(bg_key, bg_key)
    
    def get_interest_name(self, interest_key: str) -> str:
        """Получить читаемое название интереса"""
        names = {
            'startup': 'стартапы и предпринимательство',
            'research': 'исследования',
            'product': 'продуктовая разработка',
            'technical': 'технические аспекты',
            'management': 'управление',
            'ethics': 'этические вопросы',
            'international': 'международная деятельность'
        }
        return names.get(interest_key, interest_key)
    
    def format_recommendations_text(self, recommendations_data: Dict[str, Any]) -> str:
        """Форматирование рекомендаций в текст для отправки"""
        if 'error' in recommendations_data:
            return f"❌ Ошибка: {recommendations_data['error']}"
        
        program = recommendations_data['program']
        recommendations = recommendations_data['recommendations']
        
        if not recommendations:
            return f"🤔 К сожалению, не нашел подходящих выборных дисциплин для программы '{program}' на основе вашего профиля."
        
        text = f"🎯 **Рекомендации выборных дисциплин**\n"
        text += f"**Программа:** {program}\n\n"
        
        for i, rec in enumerate(recommendations, 1):
            subject = rec['subject']
            score = rec['score']
            reasons = rec['reasons']
            
            text += f"**{i}. {subject['name']}**\n"
            text += f"📖 {subject.get('description', 'Описание недоступно')}\n"
            text += f"💳 Кредиты: {subject.get('credits', 'Не указано')}\n"
            
            if reasons:
                text += f"✅ **Почему подходит:**\n"
                for reason in reasons[:2]:  # Первые 2 причины
                    text += f"   • {reason}\n"
            
            text += f"📊 Релевантность: {score}/10\n\n"
        
        # Добавляем общую информацию
        backgrounds = recommendations_data.get('user_backgrounds', [])
        if backgrounds:
            bg_names = [self.get_bg_name(bg) for bg in backgrounds]
            text += f"👤 **Ваш профиль:** {', '.join(bg_names)}\n"
        
        interests = recommendations_data.get('user_interests', [])
        if interests:
            interest_names = [self.get_interest_name(interest) for interest in interests]
            text += f"🎯 **Ваши интересы:** {', '.join(interest_names)}\n"
        
        return text


# Создаем глобальный экземпляр системы рекомендаций
recommendation_engine = RecommendationEngine()
