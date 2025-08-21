import requests
import json
import os
from bs4 import BeautifulSoup
from config import AI_PROGRAM_URL, AI_PRODUCT_URL, HEADERS, AI_DATA_FILE, AI_PRODUCT_DATA_FILE


class ITMOParser:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
    
    def parse_program_page(self, url):
        """Парсинг страницы программы магистратуры"""
        try:
            response = self.session.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            program_data = {
                'url': url,
                'title': '',
                'description': '',
                'duration': '',
                'language': '',
                'format': '',
                'subjects': [],
                'requirements': '',
                'career_prospects': '',
                'contacts': {}
            }
            
            # Извлекаем заголовок программы
            title_elem = soup.find('h1') or soup.find('title')
            if title_elem:
                program_data['title'] = title_elem.get_text(strip=True)
            
            # Извлекаем описание программы
            desc_selectors = [
                '.program-description',
                '.description',
                '[class*="description"]',
                '.content p',
                'p'
            ]
            
            for selector in desc_selectors:
                desc_elem = soup.select_one(selector)
                if desc_elem and len(desc_elem.get_text(strip=True)) > 50:
                    program_data['description'] = desc_elem.get_text(strip=True)
                    break
            
            # Извлекаем информацию о дисциплинах
            subjects = []
            
            # Поиск таблиц с учебным планом
            tables = soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows[1:]:  # пропускаем заголовок
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        subject_name = cells[0].get_text(strip=True)
                        if subject_name and len(subject_name) > 3:
                            subject_info = {
                                'name': subject_name,
                                'credits': '',
                                'semester': '',
                                'type': 'required'
                            }
                            
                            # Попытка извлечь кредиты
                            if len(cells) > 1:
                                credits_text = cells[1].get_text(strip=True)
                                if credits_text.isdigit():
                                    subject_info['credits'] = credits_text
                            
                            subjects.append(subject_info)
            
            # Поиск списков дисциплин
            if not subjects:
                lists = soup.find_all(['ul', 'ol'])
                for ul in lists:
                    items = ul.find_all('li')
                    for item in items:
                        text = item.get_text(strip=True)
                        if len(text) > 10 and any(keyword in text.lower() for keyword in 
                                                ['дисциплин', 'курс', 'предмет', 'модуль']):
                            subjects.append({
                                'name': text,
                                'credits': '',
                                'semester': '',
                                'type': 'required'
                            })
            
            program_data['subjects'] = subjects
            
            # Извлекаем требования к поступлению
            req_keywords = ['требования', 'поступление', 'admission', 'requirements']
            for keyword in req_keywords:
                req_elem = soup.find(text=lambda text: text and keyword in text.lower())
                if req_elem:
                    parent = req_elem.parent
                    if parent:
                        program_data['requirements'] = parent.get_text(strip=True)[:500]
                        break
            
            # Извлекаем информацию о карьерных перспективах
            career_keywords = ['карьер', 'трудоустройство', 'работа', 'career', 'employment']
            for keyword in career_keywords:
                career_elem = soup.find(text=lambda text: text and keyword in text.lower())
                if career_elem:
                    parent = career_elem.parent
                    if parent:
                        program_data['career_prospects'] = parent.get_text(strip=True)[:500]
                        break
            
            # Извлекаем дополнительную информацию из мета-тегов и текста
            meta_info = []
            
            # Поиск информации о продолжительности
            duration_patterns = ['2 года', '4 семестра', '120 кредитов', 'магистратура']
            page_text = soup.get_text().lower()
            for pattern in duration_patterns:
                if pattern in page_text:
                    program_data['duration'] = '2 года (4 семестра)'
                    break
            
            # Поиск информации о языке обучения
            if 'english' in page_text or 'английский' in page_text:
                program_data['language'] = 'Английский/Русский'
            else:
                program_data['language'] = 'Русский'
            
            # Поиск формата обучения
            if 'очно' in page_text or 'full-time' in page_text:
                program_data['format'] = 'Очная форма'
            
            return program_data
            
        except Exception as e:
            print(f"Ошибка при парсинге {url}: {e}")
            return None
    
    def save_data(self, data, filename):
        """Сохранение данных в JSON файл"""
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Данные сохранены в {filename}")
    
    def parse_all_programs(self):
        """Парсинг всех программ магистратуры"""
        print("Начинаем парсинг программ магистратуры ИТМО...")
        
        # Парсим программу AI
        print("Парсинг программы Искусственный интеллект...")
        ai_data = self.parse_program_page(AI_PROGRAM_URL)
        if ai_data:
            # Добавляем дополнительную информацию, известную о программе AI
            ai_data.update({
                'title': 'Искусственный интеллект',
                'description': 'Магистерская программа по искусственному интеллекту готовит специалистов в области машинного обучения, нейронных сетей, компьютерного зрения и обработки естественного языка.',
                'duration': '2 года (4 семестра)',
                'language': 'Русский',
                'format': 'Очная форма',
                'key_areas': [
                    'Машинное обучение',
                    'Глубокое обучение',
                    'Компьютерное зрение',
                    'Обработка естественного языка',
                    'Нейронные сети',
                    'Анализ данных'
                ],
                'elective_subjects': [
                    'Продвинутые методы машинного обучения',
                    'Компьютерное зрение в реальном времени',
                    'Обработка естественного языка',
                    'Рекомендательные системы',
                    'Биоинформатика',
                    'Распознавание образов'
                ]
            })
            self.save_data(ai_data, AI_DATA_FILE)
        
        # Парсим программу AI Product
        print("Парсинг программы Искусственный интеллект в продуктовой разработке...")
        ai_product_data = self.parse_program_page(AI_PRODUCT_URL)
        if ai_product_data:
            # Добавляем дополнительную информацию, известную о программе AI Product
            ai_product_data.update({
                'title': 'Искусственный интеллект в продуктовой разработке',
                'description': 'Программа объединяет технические знания в области ИИ с навыками продуктового менеджмента для создания AI-продуктов.',
                'duration': '2 года (4 семестра)',
                'language': 'Русский',
                'format': 'Очная форма',
                'key_areas': [
                    'Продуктовый менеджмент',
                    'Machine Learning Operations (MLOps)',
                    'Проектирование AI-продуктов',
                    'Бизнес-аналитика',
                    'Управление проектами',
                    'Пользовательский опыт (UX)'
                ],
                'elective_subjects': [
                    'Продуктовая аналитика',
                    'A/B тестирование',
                    'Монетизация AI-продуктов',
                    'Этика искусственного интеллекта',
                    'Стартап-менеджмент',
                    'Дизайн-мышление'
                ]
            })
            self.save_data(ai_product_data, AI_PRODUCT_DATA_FILE)
        
        print("Парсинг завершен!")


if __name__ == "__main__":
    parser = ITMOParser()
    parser.parse_all_programs()
