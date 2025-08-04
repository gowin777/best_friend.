#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import math
from collections import defaultdict, Counter
from itertools import combinations
import json

class UniqueLotterySystem:
    def __init__(self):
        self.draws = []
        self.number_frequency = defaultdict(int)
        self.pair_frequency = defaultdict(int)
        self.triplet_frequency = defaultdict(int)
        self.sequence_patterns = defaultdict(int)
        self.gap_patterns = defaultdict(int)
        self.sum_patterns = defaultdict(int)
        self.parity_patterns = defaultdict(int)
        self.range_patterns = defaultdict(int)
        self.modulo_patterns = defaultdict(lambda: defaultdict(int))
        self.temporal_patterns = defaultdict(list)
        self.position_patterns = defaultdict(lambda: defaultdict(int))
        self.conditional_patterns = defaultdict(lambda: defaultdict(int))
        
    def parse_draw_data(self, data_text):
        """Парсинг данных тиражей"""
        lines = data_text.strip().split('\n')
        current_draw = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            draw_match = re.search(r'Тираж\s+(\d+)', line)
            if draw_match:
                if current_draw:
                    self.draws.append(current_draw)
                current_draw = {
                    'number': int(draw_match.group(1)),
                    'numbers': [],
                    'date': None,
                    'raw_text': line
                }
                continue
                
            date_match = re.search(r'(\d{2}\.\d{2}\.\d{4})', line)
            if date_match and current_draw:
                current_draw['date'] = date_match.group(1)
                
            numbers = re.findall(r'\b(\d{1,2})\b', line)
            if numbers and current_draw:
                valid_numbers = [int(n) for n in numbers if 1 <= int(n) <= 90]
                if valid_numbers:
                    current_draw['numbers'] = list(set(valid_numbers))
                    
        if current_draw:
            self.draws.append(current_draw)
            
    def analyze_all_patterns(self):
        """Комплексный анализ всех паттернов"""
        for draw in self.draws:
            numbers = draw['numbers']
            if not numbers:
                continue
                
            # Частота отдельных номеров
            for num in numbers:
                self.number_frequency[num] += 1
                
            # Частота пар
            for pair in combinations(sorted(set(numbers)), 2):
                self.pair_frequency[pair] += 1
                
            # Частота троек
            for triplet in combinations(sorted(set(numbers)), 3):
                self.triplet_frequency[triplet] += 1
                
            # Паттерны последовательностей
            sorted_nums = sorted(numbers)
            for i in range(len(sorted_nums) - 1):
                gap = sorted_nums[i+1] - sorted_nums[i]
                self.gap_patterns[gap] += 1
                
            # Паттерны сумм
            total_sum = sum(numbers)
            self.sum_patterns[total_sum] += 1
            
            # Паттерны четности
            even_count = len([n for n in numbers if n % 2 == 0])
            odd_count = len(numbers) - even_count
            self.parity_patterns[(even_count, odd_count)] += 1
            
            # Паттерны диапазонов
            num_range = max(numbers) - min(numbers)
            self.range_patterns[num_range] += 1
            
            # Анализ по модулю
            for modulo in [3, 5, 7, 10]:
                modulo_counts = defaultdict(int)
                for num in numbers:
                    modulo_counts[num % modulo] += 1
                self.modulo_patterns[modulo][tuple(sorted(modulo_counts.items()))] += 1
                
            # Временные паттерны
            for num in numbers:
                self.temporal_patterns[num].append(draw['number'])
                
            # Позиционные паттерны
            sorted_nums = sorted(numbers)
            for pos, num in enumerate(sorted_nums):
                self.position_patterns[pos][num] += 1
                
            # Условные паттерны
            for num1 in numbers:
                for num2 in numbers:
                    if num1 != num2:
                        self.conditional_patterns[num1][num2] += 1
                        
    def find_unique_correlations(self):
        """Поиск уникальных корреляций"""
        correlations = []
        
        for num1 in range(1, 91):
            for num2 in range(num1+1, 91):
                # Вычисляем силу корреляции
                correlation_strength = self.pair_frequency.get((num1, num2), 0)
                if correlation_strength >= 3:  # Минимальный порог
                    correlations.append((num1, num2, correlation_strength))
                    
        return sorted(correlations, key=lambda x: x[2], reverse=True)
        
    def analyze_temporal_cycles(self):
        """Анализ временных циклов"""
        cycles = {}
        
        for num in range(1, 91):
            appearances = self.temporal_patterns[num]
            if len(appearances) >= 3:
                intervals = [appearances[i+1] - appearances[i] for i in range(len(appearances)-1)]
                if intervals:
                    avg_interval = sum(intervals) / len(intervals)
                    variance = sum((x - avg_interval) ** 2 for x in intervals) / len(intervals)
                    std_interval = math.sqrt(variance)
                    
                    cycles[num] = {
                        'appearances': appearances,
                        'intervals': intervals,
                        'avg_interval': avg_interval,
                        'std_interval': std_interval,
                        'regularity': 1.0 - (std_interval / avg_interval) if avg_interval > 0 else 0
                    }
                    
        return cycles
        
    def find_mathematical_patterns(self):
        """Поиск математических паттернов"""
        fibonacci_numbers = {1, 2, 3, 5, 8, 13, 21, 34, 55, 89}
        prime_numbers = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89}
        square_numbers = {1, 4, 9, 16, 25, 36, 49, 64, 81}
        
        patterns = {
            'fibonacci': defaultdict(int),
            'prime': defaultdict(int),
            'square': defaultdict(int),
            'even_odd_ratio': defaultdict(int)
        }
        
        for draw in self.draws:
            numbers = draw['numbers']
            if not numbers:
                continue
                
            fib_count = len([n for n in numbers if n in fibonacci_numbers])
            prime_count = len([n for n in numbers if n in prime_numbers])
            square_count = len([n for n in numbers if n in square_numbers])
            even_count = len([n for n in numbers if n % 2 == 0])
            odd_count = len(numbers) - even_count
            
            patterns['fibonacci'][fib_count] += 1
            patterns['prime'][prime_count] += 1
            patterns['square'][square_count] += 1
            patterns['even_odd_ratio'][(even_count, odd_count)] += 1
            
        return patterns
        
    def generate_unique_predictions(self, num_predictions=10):
        """Генерация уникальных предсказаний"""
        predictions = []
        
        # Анализ последних тиражей
        recent_draws = self.draws[-5:] if len(self.draws) >= 5 else self.draws
        
        # Собираем статистику последних тиражей
        recent_numbers = []
        for draw in recent_draws:
            recent_numbers.extend(draw['numbers'])
            
        number_counts = Counter(recent_numbers)
        
        # Находим сильные корреляции
        strong_correlations = self.find_unique_correlations()
        
        # Анализируем циклические паттерны
        temporal_cycles = self.analyze_temporal_cycles()
        
        # Анализируем математические паттерны
        math_patterns = self.find_mathematical_patterns()
        
        for _ in range(num_predictions):
            prediction = set()
            
            # Добавляем номера на основе частоты в последних тиражах
            for num, count in number_counts.most_common(20):
                if len(prediction) < 10 and count >= 1:
                    prediction.add(num)
                    
            # Добавляем номера на основе сильных корреляций
            for num1, num2, strength in strong_correlations[:15]:
                if len(prediction) < 15:
                    if num1 in prediction and num2 not in prediction:
                        prediction.add(num2)
                    elif num2 in prediction and num1 not in prediction:
                        prediction.add(num1)
                        
            # Добавляем номера на основе циклических паттернов
            for num, pattern in temporal_cycles.items():
                if len(prediction) < 20 and pattern['regularity'] > 0.6:
                    prediction.add(num)
                    
            # Добавляем номера на основе математических паттернов
            for num in range(1, 91):
                if len(prediction) < 25:
                    # Проверяем баланс четных и нечетных чисел
                    even_count = len([n for n in prediction if n % 2 == 0])
                    odd_count = len(prediction) - even_count
                    
                    if (num % 2 == 0 and even_count < 12) or (num % 2 == 1 and odd_count < 13):
                        prediction.add(num)
                        
            predictions.append(sorted(list(prediction)))
            
        return predictions
        
    def create_unique_analysis_report(self):
        """Создание уникального отчета анализа"""
        self.analyze_all_patterns()
        
        # Анализируем все паттерны
        correlations = self.find_unique_correlations()
        temporal_cycles = self.analyze_temporal_cycles()
        math_patterns = self.find_mathematical_patterns()
        
        # Находим самые частые номера
        most_frequent = sorted(self.number_frequency.items(), key=lambda x: x[1], reverse=True)[:20]
        
        # Анализируем распределения сумм
        sums = list(self.sum_patterns.keys())
        if sums:
            mean_sum = sum(sums) / len(sums)
            variance = sum((x - mean_sum) ** 2 for x in sums) / len(sums)
            std_sum = math.sqrt(variance)
            sum_analysis = {
                'mean': mean_sum,
                'std': std_sum,
                'min': min(sums),
                'max': max(sums),
                'most_common': max(self.sum_patterns.items(), key=lambda x: x[1])
            }
        else:
            sum_analysis = None
            
        # Преобразуем кортежи в строки для JSON сериализации
        gap_patterns_json = [(str(gap), freq) for gap, freq in sorted(self.gap_patterns.items(), key=lambda x: x[1], reverse=True)[:10]]
        parity_patterns_json = [(f"{even}-{odd}", freq) for (even, odd), freq in sorted(self.parity_patterns.items(), key=lambda x: x[1], reverse=True)[:10]]
        range_patterns_json = [(str(rng), freq) for rng, freq in sorted(self.range_patterns.items(), key=lambda x: x[1], reverse=True)[:10]]
        
        report = {
            'total_draws': len(self.draws),
            'most_frequent_numbers': most_frequent,
            'strong_correlations': [(str(num1), str(num2), strength) for num1, num2, strength in correlations],
            'temporal_cycles': {str(num): {
                'avg_interval': pattern['avg_interval'],
                'regularity': pattern['regularity']
            } for num, pattern in temporal_cycles.items()},
            'mathematical_patterns': {
                'fibonacci': {str(k): v for k, v in math_patterns['fibonacci'].items()},
                'prime': {str(k): v for k, v in math_patterns['prime'].items()},
                'square': {str(k): v for k, v in math_patterns['square'].items()}
            },
            'sum_analysis': sum_analysis,
            'gap_patterns': gap_patterns_json,
            'parity_patterns': parity_patterns_json,
            'range_patterns': range_patterns_json,
            'predictions': self.generate_unique_predictions()
        }
        
        return report

def main():
    # Полные данные тиражей
    lottery_data = """
Тираж 259:
1 тур: 33 25 52 56 71 88 24 14 17 65
2 тур: 75 84 8 5 76 85 37 1 68 79 13 59 41 82 53 39 18 80 35 15
3 тур: 23 28 64 19 72 3
Финальный тур: 69 30 86 55 74 21 32 26 58 49 29 4 77

Тираж 260:
43 63 78 66 23 56 29 33 84 16 65 81 62 11 14 42 49 47 73 76 41 75 48 88 64 60 25 27 87 39 26 35 72 80 74 30 57 10 2 90 46 37 53 20

Тираж 261:
75 73 17 22 5 45 62 40 13 41 68 79 42 86 87 27 43 56 50 38 9 26 55 66 15 88 57 70 76 81 7 21 24 49 4 16 31 69 29 53 34 12 35 46 19 30 48 80

Тираж 262:
41 78 56 76 44 31 36 71 46 85 8 68 83 2 69 27 10 5 25 18 62 86 20 9 47 34 28 33 21 81 39 52 77 1 16 48 38 19 89 65 61 67 30 12 7 63 84 43

Тираж 263:
48 69 33 62 11 7 6 50 53 31 56 46 44 20 29 14 90 25 24 42 45 87 39 3 37 57 65 88 68 1 85 36 23 10 52 83 34 51 76 72 15 32 71 74 27 26 77

Тираж 264 (11.02.2024):
59 56 44 10 71 3 61 23 48 50 75 30 35 14 66 37 39 42 33 18 72 19 82 51 80 13 63 28 41 27 24 8 21 16 52 74 47 45 29 12 73 9 77 34 4 5 58

Тираж 265 (18.02.2024):
72 74 3 46 45 48 85 43 67 50 36 62 84 52 18 58 47 53 59 38 61 16 37 75 27 25 73 15 1 11 26 9 29 34 20 30 51 89 57 35 2 12 7

Тираж 266 (25.02.2024):
86 58 29 56 55 83 14 65 30 72 59 16 69 1 51 48 34 90 24 53 77 32 89 47 61 50 82 27 62 87 70 68 12 11 44 75 41 37 19 35 76 42 5 31

Тираж 267 (03.03.2024):
70 44 23 33 90 31 20 41 76 15 80 39 60 89 69 6 82 74 34 61 9 77 11 37 73 57 12 3 5 35 26 48 10 16 53 58 85 6

Тираж 268 (10.03.2024):
13 54 26 6 48 86 29 51 70 67 2 33 64 49 82 38 8 21 76 57 56 88 28 60 63 45 4 79 44 62 24 53 35 90 11 85 20 71 83 72 16 36 39 25 59 69 65

Тираж 269 (17.03.2024):
66 14 80 67 38 23 61 33 89 41 6 72 30 10 48 9 63 83 40 75 25 1 85 7 12 57 39 17 77 73 22 15 74 53 18 86 43 81 78 71 5 3

Тираж 270 (24.03.2024):
49 40 88 41 87 31 70 63 24 33 74 29 57 43 8 56 47 82 28 10 15 52 69 23 37 78 48 26 55 51 76 53 12 73 9 32 75 83 89 25 62 67 42 7 20 4 81 38 65 68 50

Тираж 271 (31.03.2024):
90 58 73 10 36 2 25 19 26 8 35 81 69 28 89 32 12 42 63 45 20 68 80 53 16 43 54 29 13 17 22 57 21 71 72 86 3 87 27 84 46 34 61 76 78 82 30 62

Тираж 272 (07.04.2024):
28 24 71 59 8 57 44 32 54 78 18 83 13 90 41 89 34 7 60 79 81 75 45 30 22 43 58 19 38 47 12 2 9 39 5 56 17 25 85 51 40 68 36 53 11 31

Тираж 273 (14.04.2024):
60 16 51 81 35 29 86 13 47 33 4 8 52 42 10 43 3 74 72 57 49 50 78 24 90 54 7 85 75 89 88 67 14 66 68 80 41 77 38 40 6 79 73 46 22 65 61 48

Тираж 274 (21.04.2024):
15 60 52 16 32 34 25 20 81 12 9 49 36 67 23 78 38 75 89 13 64 33 39 63 79 19 85 21 4 44 71 46 10 22 69 54 40 82 87 83 84 73 68 5 2

Тираж 275 (28.04.2024):
23 47 65 82 27 84 79 83 55 43 6 15 5 75 7 31 22 39 61 76 13 63 21 18 10 90 49 45 62 8 46 52 32 19 72 66 14 24 48 53 40 60 9 30 85 89 35 74

Тираж 276 (05.05.2024):
23 76 84 79 89 59 6 40 65 56 63 43 18 70 9 52 71 54 30 15 28 55 1 19 21 86 35 16 67 69 34 24 20 73 77 80 48 88 33 22 81 17 4 3 50 31

Тираж 277 (12.05.2024):
38 76 22 8 64 41 84 27 82 71 70 56 83 13 30 68 72 54 78 29 25 47 49 6 10 11 52 19 37 9 90 57 85 43 24 53 62 63 77 32 17

Тираж 278 (19.05.2024):
71 81 82 73 87 2 5 34 83 1 41 60 16 70 38 49 24 30 39 66 89 10 59 77 51 36 26 48 29 88 11 43 84 18 17 44 64 23 4 78 8 3 47 12 28

Тираж 279 (26.05.2024):
16 22 18 20 30 80 77 51 86 59 64 75 43 74 9 11 15 33 4 6 60 32 57 13 78 81 40 66 36 73 27 65 83 24 14 26 48 29 49 41 17 7 70

Тираж 280 (02.06.2024):
37 27 67 5 35 33 42 10 38 40 62 57 70 75 69 3 53 88 61 18 78 20 60 2 45 73 80 23 58 8 29 65 11 12 64 15 87 83 86 79

Тираж 281 (09.06.2024):
68 31 11 15 40 21 4 61 86 87 1 84 14 49 22 43 83 50 10 19 65 78 37 28 69 8 13 71 41 26 12 35 46 52 24 39 17 56 20 74 54 64 67 27 18 30 42 16

Тираж 282 (16.06.2024):
62 40 6 67 79 51 76 1 45 46 82 19 54 20 57 61 78 75 44 68 80 90 32 58 48 87 85 8 65 13 70 34 16 26 49 52 66 71 14 3

Тираж 283 (23.06.2024):
42 27 83 3 55 36 15 28 35 89 75 67 45 61 68 21 56 90 9 30 23 5 58 65 34 25 13 29 86 76 4 40 17 84 66 81 47 2 52 51 59 10 1 77 16 48

Тираж 284 (30.06.2024):
41 51 27 13 7 79 44 52 20 64 54 22 34 45 46 88 66 24 33 71 78 59 50 32 19 5 72 35 86 63 21 87 81 75 8 29 31 80 11 74 43 17 2 53 10

Тираж 285 (07.07.2024):
70 16 14 44 11 47 78 2 73 68 85 84 36 61 63 19 3 41 17 18 55 15 22 34 24 60 77 72 5 90 76 37 43 74 58 49 31 56 64 57 75 7 33 88 26 82 45

Тираж 286 (14.07.2024):
3 90 79 50 29 33 16 75 80 65 32 37 36 74 51 35 19 83 61 1 45 8 67 14 23 44 12 88 47 28 49 62 86 85 34 10 89 6 64 21 68 82 7 87 39 73 48

Тираж 287 (21.07.2024):
17 79 8 29 83 18 86 43 56 11 41 12 34 85 48 51 71 31 36 72 73 21 55 22 32 49 46 82 47 10 39 65 81 60 5 23 6 52 69 61 45 44 9 27

Тираж 288 (28.07.2024):
29 56 4 40 13 18 64 61 46 68 6 44 77 87 5 23 30 70 43 14 59 8 36 85 83 50 72 55 37 27 7 2 67 69 88 76 62 78

Тираж 289 (04.08.2024):
22 89 47 61 68 16 85 36 73 59 63 77 69 10 11 48 32 51 49 34 21 55 24 67 45 25 29 9 75 86 58 44 20 87 14 52 33 37 60 27 12 7 38 82 53 31 40 84 81 90

Тираж 290 (11.08.2024):
59 71 58 75 39 62 38 7 50 46 85 48 80 18 30 47 27 44 64 21 54 81 37 33 77 56 4 28 1 72 65 10 8 15 83 25 29 49 6 36 14 19 43 69

Тираж 291 (18.08.2024):
29 45 71 63 9 56 4 2 82 36 80 38 13 90 83 75 87 41 49 37 28 55 12 7 5 57 32 25 67 79 73 78 54 35 40 27 61 74 84 24

Тираж 292 (25.08.2024):
72 80 8 20 10 29 87 68 73 70 56 60 21 18 57 79 19 44 2 84 52 51 11 48 1 12 77 36 88 30 27 85 16 83 24 22 58 46 3 67 26 38

Тираж 293 (01.09.2024):
58 18 41 72 73 49 6 59 62 51 40 4 17 80 76 22 7 39 43 55 48 8 53 64 50 28 56 82 65 32 45 27 1 77 54 47 9 23 26 19 74 60 16 57 87 35

Тираж 294 (08.09.2024):
24 73 49 75 68 5 71 32 33 86 37 16 83 20 1 87 78 60 39 25 10 58 15 79 7 42 17 53 3 80 13 54 47 45 23 61 26 18 55 72 14 38 67 70 56 74 85

Тираж 295 (15.09.2024):
66 18 33 60 82 20 32 58 76 26 37 24 88 62 78 36 35 86 12 22 46 28 47 2 79 75 73 65 42 30 71 25 72 67 54 11 68 44 53 31 59 4 52 29 64 48 41

Тираж 296 (22.09.2024):
39 46 77 86 13 29 30 33 10 64 54 6 35 65 83 23 53 49 34 85 55 48 58 38 40 73 31 8 76 47 25 24 66 45 62 32 90 79 52 7 20 81 9 72 59 4 74 70

Тираж 297 (29.09.2024):
56 67 22 89 1 52 2 62 58 47 15 11 44 19 75 24 70 38 9 53 82 74 87 30 20 83 40 14 60 41 90 63 73 76 37 55 48 29 4 51 12 88 80 68 21 79

Тираж 298:
2 3 4 8 13 15 17 18 21 26 29 31 33 34 35 39 40 41 45 46 47 48 55 57 58 61 63 64 67 70 72 74 76 78 79 80 82 84 85 86 88

Тираж 299:
74 26 5 43 40 84 45 52 22 60 58 47
"""
    
    system = UniqueLotterySystem()
    system.parse_draw_data(lottery_data)
    
    # Получаем уникальный отчет анализа
    report = system.create_unique_analysis_report()
    
    # Выводим результаты
    print("=== УНИКАЛЬНАЯ СИСТЕМА АНАЛИЗА ЛОТЕРЕИ ===\n")
    
    print(f"Всего проанализировано тиражей: {report['total_draws']}\n")
    
    print("=== САМЫЕ ЧАСТЫЕ НОМЕРА ===")
    for num, freq in report['most_frequent_numbers'][:15]:
        print(f"Номер {num:2d}: {freq:2d} раз")
    
    print("\n=== СИЛЬНЕЙШИЕ ВЗАИМОСВЯЗИ ===")
    for num1, num2, strength in report['strong_correlations'][:15]:
        print(f"Номера {num1:>2}-{num2:>2}: сила связи {strength:2d}")
    
    print("\n=== ЦИКЛИЧЕСКИЕ ПАТТЕРНЫ ===")
    for num, pattern in list(report['temporal_cycles'].items())[:10]:
        print(f"Номер {num:>2}: интервал {pattern['avg_interval']:.1f}, регулярность {pattern['regularity']:.2f}")
    
    print("\n=== МАТЕМАТИЧЕСКИЕ ПАТТЕРНЫ ===")
    math_patterns = report['mathematical_patterns']
    print(f"Числа Фибоначчи: {dict(math_patterns['fibonacci'])}")
    print(f"Простые числа: {dict(math_patterns['prime'])}")
    print(f"Квадратные числа: {dict(math_patterns['square'])}")
    
    print("\n=== ПАТТЕРНЫ РАЗНОСТИ ===")
    for gap, freq in report['gap_patterns'][:8]:
        print(f"Разность {gap:>2}: {freq:2d} раз")
    
    print("\n=== ПАТТЕРНЫ ЧЕТНОСТИ ===")
    for pattern, freq in report['parity_patterns'][:5]:
        even, odd = pattern.split('-')
        print(f"Четных: {even}, нечетных: {odd} - {freq:2d} раз")
    
    print("\n=== АНАЛИЗ СУММ ===")
    if report['sum_analysis']:
        sum_analysis = report['sum_analysis']
        print(f"Средняя сумма: {sum_analysis['mean']:.1f}")
        print(f"Стандартное отклонение: {sum_analysis['std']:.1f}")
        print(f"Диапазон: {sum_analysis['min']} - {sum_analysis['max']}")
        print(f"Самая частая сумма: {sum_analysis['most_common']}")
    
    print("\n=== ПРЕДСКАЗАНИЯ СЛЕДУЮЩЕГО ТИРАЖА ===")
    for i, prediction in enumerate(report['predictions'][:5], 1):
        print(f"Вариант {i}: {prediction}")
    
    # Сохраняем результаты
    with open('unique_lottery_analysis.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\nРезультаты сохранены в файл: unique_lottery_analysis.json")

if __name__ == "__main__":
    main()