import re
import statistics
from collections import defaultdict, Counter
from itertools import combinations

class FinalLotterySystem:
    def __init__(self):
        self.draws = []
        self.draw_numbers = {}
        
    def parse_lottery_data(self, text):
        """Parse lottery data from the provided text"""
        draws = []
        lines = text.split('\n')
        current_draw = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            draw_match = re.search(r'Тираж (\d+)', line)
            if draw_match:
                current_draw = int(draw_match.group(1))
                continue
                
            numbered_match = re.search(r'^(\d+):', line)
            if numbered_match:
                current_draw = int(numbered_match.group(1))
                numbers_text = line.split(':', 1)[1].strip()
                numbers = [int(x) for x in re.findall(r'\d+', numbers_text)]
                if numbers:
                    draws.append((current_draw, numbers))
                continue
            
            if current_draw is not None:
                numbers = [int(x) for x in re.findall(r'\b\d+\b', line) if 1 <= int(x) <= 90]
                if numbers:
                    if current_draw in self.draw_numbers:
                        self.draw_numbers[current_draw].extend(numbers)
                    else:
                        self.draw_numbers[current_draw] = numbers
        
        for draw_num, numbers in self.draw_numbers.items():
            unique_numbers = sorted(list(set(numbers)))
            valid_numbers = [n for n in unique_numbers if 1 <= n <= 90]
            if valid_numbers:
                draws.append((draw_num, valid_numbers))
        
        self.draws = sorted(draws, key=lambda x: x[0])
        return self.draws
    
    def find_transition_chains(self):
        """Find transition chains between consecutive draws"""
        chains = defaultdict(lambda: defaultdict(int))
        
        for i in range(1, len(self.draws)):
            prev_numbers = set(self.draws[i-1][1])
            curr_numbers = set(self.draws[i][1])
            
            # Direct transitions
            for prev_num in prev_numbers:
                for curr_num in curr_numbers:
                    chains[prev_num][curr_num] += 1
        
        return chains
    
    def find_mirror_magnetism(self):
        """Find mirror number attractions (91-n relationships)"""
        mirror_patterns = defaultdict(int)
        
        for i in range(1, len(self.draws)):
            prev_numbers = set(self.draws[i-1][1])
            curr_numbers = set(self.draws[i][1])
            
            for prev_num in prev_numbers:
                mirror = 91 - prev_num
                if mirror in curr_numbers and 1 <= mirror <= 90:
                    mirror_patterns[f"{prev_num}_attracts_{mirror}"] += 1
        
        return mirror_patterns
    
    def find_fibonacci_resonance(self):
        """Find Fibonacci distance attractions"""
        fibonacci_distances = [1, 2, 3, 5, 8, 13, 21, 34, 55]
        resonance_patterns = defaultdict(int)
        
        for i in range(1, len(self.draws)):
            prev_numbers = set(self.draws[i-1][1])
            curr_numbers = set(self.draws[i][1])
            
            for prev_num in prev_numbers:
                for curr_num in curr_numbers:
                    distance = abs(curr_num - prev_num)
                    if distance in fibonacci_distances:
                        resonance_patterns[f"fib_dist_{distance}"] += 1
                        resonance_patterns[f"{prev_num}_to_{curr_num}_fib_{distance}"] += 1
        
        return resonance_patterns
    
    def find_skip_patterns(self):
        """Find numbers that skip one draw and return"""
        skip_patterns = defaultdict(int)
        
        for i in range(2, len(self.draws)):
            two_ago = set(self.draws[i-2][1])
            prev = set(self.draws[i-1][1])
            curr = set(self.draws[i][1])
            
            # Numbers that skip one draw
            for num in curr:
                if num in two_ago and num not in prev:
                    skip_patterns[f"{num}_skips"] += 1
        
        return skip_patterns
    
    def find_sum_harmony(self):
        """Find harmonic sum relationships"""
        harmony_patterns = defaultdict(int)
        target_sums = [45, 90, 135, 180]  # Harmonic sums
        
        for i in range(1, len(self.draws)):
            prev_numbers = self.draws[i-1][1]
            curr_numbers = self.draws[i][1]
            
            for target_sum in target_sums:
                for prev_num in prev_numbers:
                    complement = target_sum - prev_num
                    if complement in curr_numbers and 1 <= complement <= 90:
                        harmony_patterns[f"sum_{target_sum}_{prev_num}_to_{complement}"] += 1
        
        return harmony_patterns
    
    def find_position_fields(self):
        """Find positional magnetic fields"""
        position_fields = defaultdict(int)
        
        for draw_num, numbers in self.draws:
            sorted_nums = sorted(numbers)
            
            # Analyze positions in sorted order
            for i, num in enumerate(sorted_nums):
                decade = num // 10
                position_in_decade = num % 10
                
                position_fields[f"decade_{decade}_pos_{i}"] += 1
                position_fields[f"digit_{position_in_decade}_pos_{i}"] += 1
        
        return position_fields
    
    def calculate_prediction_score(self, number, target_draw):
        """Calculate final prediction score for a number"""
        score = 0.0
        
        # Get recent context
        recent_draws = [d for d in self.draws if d[0] < target_draw][-3:]
        if not recent_draws:
            return 0.0
        
        last_numbers = set(recent_draws[-1][1])
        
        # 1. Transition chain analysis
        chains = self.find_transition_chains()
        transition_score = 0.0
        for last_num in last_numbers:
            if number in chains[last_num]:
                transition_count = chains[last_num][number]
                total_transitions = sum(chains[last_num].values())
                if total_transitions > 0:
                    transition_score += (transition_count / total_transitions) * 100
        score += transition_score * 0.25
        
        # 2. Mirror magnetism
        mirror_patterns = self.find_mirror_magnetism()
        mirror_score = 0.0
        for last_num in last_numbers:
            mirror = 91 - last_num
            if mirror == number:
                pattern_key = f"{last_num}_attracts_{number}"
                if pattern_key in mirror_patterns:
                    mirror_score += mirror_patterns[pattern_key] * 10
        score += mirror_score * 0.2
        
        # 3. Fibonacci resonance
        fibonacci_patterns = self.find_fibonacci_resonance()
        fib_score = 0.0
        for last_num in last_numbers:
            distance = abs(number - last_num)
            if distance in [1, 2, 3, 5, 8, 13, 21, 34, 55]:
                pattern_key = f"{last_num}_to_{number}_fib_{distance}"
                if pattern_key in fibonacci_patterns:
                    fib_score += fibonacci_patterns[pattern_key] * 5
        score += fib_score * 0.2
        
        # 4. Skip pattern analysis
        skip_patterns = self.find_skip_patterns()
        skip_score = 0.0
        if len(recent_draws) >= 2:
            two_draws_ago = set(recent_draws[-2][1])
            if number in two_draws_ago and number not in last_numbers:
                skip_key = f"{number}_skips"
                if skip_key in skip_patterns:
                    skip_score += skip_patterns[skip_key] * 15
        score += skip_score * 0.15
        
        # 5. Harmonic sum analysis
        harmony_patterns = self.find_sum_harmony()
        harmony_score = 0.0
        target_sums = [45, 90, 135, 180]
        for last_num in last_numbers:
            for target_sum in target_sums:
                complement = target_sum - last_num
                if complement == number:
                    pattern_key = f"sum_{target_sum}_{last_num}_to_{number}"
                    if pattern_key in harmony_patterns:
                        harmony_score += harmony_patterns[pattern_key] * 8
        score += harmony_score * 0.1
        
        # 6. Cyclical appearance pattern
        appearances = [d[0] for d in self.draws if number in d[1]]
        if len(appearances) >= 2:
            gaps = [appearances[i+1] - appearances[i] for i in range(len(appearances)-1)]
            if gaps:
                avg_gap = statistics.mean(gaps)
                last_appearance = appearances[-1]
                expected_gap = target_draw - last_appearance
                
                # Bonus if expected gap matches average
                if abs(expected_gap - avg_gap) <= 2:
                    score += 20
                
                # Bonus for consistent gaps
                if len(set(gaps)) <= 3:  # Low variance in gaps
                    score += 10
        
        # 7. Recent absence bonus (numbers that haven't appeared recently)
        if number not in last_numbers:
            recent_absence_count = 0
            for recent_draw in recent_draws:
                if number not in recent_draw[1]:
                    recent_absence_count += 1
            
            if recent_absence_count >= 2:
                score += recent_absence_count * 5
        
        return score
    
    def predict_final_draw(self, target_draw):
        """Generate final prediction for target draw"""
        predictions = []
        
        for number in range(1, 91):
            score = self.calculate_prediction_score(number, target_draw)
            if score > 0:
                predictions.append((number, score))
        
        # Sort by score
        predictions.sort(key=lambda x: x[1], reverse=True)
        
        return predictions

# Initialize the final system
system = FinalLotterySystem()

# Lottery data
lottery_text = """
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

Тираж 264:
59 56 44 10 71 3 61 23 48 50 75 30 35 14 66 37 39 42 33 18 72 19 82 51 80 13 63 28 41 27 24 8 21 16 52 74 47 45 29 12 73 9 77 34 4 5 58

Тираж 265:
72 74 3 46 45 48 85 43 67 50 36 62 84 52 18 58 47 53 59 38 61 16 37 75 27 25 73 15 1 11 26 9 29 34 20 30 51 89 57 35 2 12 7

Тираж 266:
86 58 29 56 55 83 14 65 30 72 59 16 69 1 51 48 34 90 24 53 77 32 89 47 61 50 82 27 62 87 70 68 12 11 44 75 41 37 19 35 76 42 5 31

Тираж 267:
70 44 23 33 90 31 20 41 76 15 80 39 60 89 69 6 82 74 34 61 9 77 11 37 73 57 12 3 5 35 26 48 10 16 53 58 85 6

Тираж 268:
13 54 26 6 48 86 29 51 70 67 2 33 64 49 82 38 8 21 76 57 56 88 28 60 63 45 4 79 44 62 24 53 35 90 11 85 20 71 83 72 16 36 39 25 59 69 65

Тираж 269:
66 14 80 67 38 23 61 33 89 41 6 72 30 10 48 9 63 83 40 75 25 1 85 7 12 57 39 17 77 73 22 15 74 53 18 86 43 81 78 71 5 3

Тираж 270:
49 40 88 41 87 31 70 63 24 33 74 29 57 43 8 56 47 82 28 10 15 52 69 23 37 78 48 26 55 51 76 53 12 73 9 32 75 83 89 25 62 67 42 7 20 4 81 38 65 68 50

Тираж 271:
90 58 73 10 36 2 25 19 26 8 35 81 69 28 89 32 12 42 63 45 20 68 80 53 16 43 54 29 13 17 22 57 21 71 72 86 3 87 27 84 46 34 61 76 78 82 30 62

Тираж 272:
28 24 71 59 8 57 44 32 54 78 18 83 13 90 41 89 34 7 60 79 81 75 45 30 22 43 58 19 38 47 12 2 9 39 5 56 17 25 85 51 40 68 36 53 11 31

Тираж 273:
60 16 51 81 35 29 86 13 47 33 4 8 52 42 10 43 3 74 72 57 49 50 78 24 90 54 7 85 75 89 88 67 14 66 68 80 41 77 38 40 6 79 73 46 22 65 61 48

Тираж 274:
15 60 52 16 32 34 25 20 81 12 9 49 36 67 23 78 38 75 89 13 64 33 39 63 79 19 85 21 4 44 71 46 10 22 69 54 40 82 87 83 84 73 68 5 2

Тираж 275:
23 47 65 82 27 84 79 83 55 43 6 15 5 75 7 31 22 39 61 76 13 63 21 18 10 90 49 45 62 8 46 52 32 19 72 66 14 24 48 53 40 60 9 30 85 89 35 74

Тираж 276:
23 76 84 79 89 59 6 40 65 56 63 43 18 70 9 52 71 54 30 15 28 55 1 19 21 86 35 16 67 69 34 24 20 73 77 80 48 88 33 22 81 17 4 3 50 31

Тираж 277:
38 76 22 8 64 41 84 27 82 71 70 56 83 13 30 68 72 54 78 29 25 47 49 6 10 11 52 19 37 9 90 57 85 43 24 53 62 63 77 32 17

Тираж 278:
71 81 82 73 87 2 5 34 83 1 41 60 16 70 38 49 24 30 39 66 89 10 59 77 51 36 26 48 29 88 11 43 84 18 17 44 64 23 4 78 8 3 47 12 28

Тираж 279:
16 22 18 20 30 80 77 51 86 59 64 75 43 74 9 11 15 33 4 6 60 32 57 13 78 81 40 66 36 73 27 65 83 24 14 26 48 29 49 41 17 7 70

Тираж 280:
37 27 67 5 35 33 42 10 38 40 62 57 70 75 69 3 53 88 61 18 78 20 60 2 45 73 80 23 58 8 29 65 11 12 64 15 87 83 86 79

Тираж 281:
68 31 11 15 40 21 4 61 86 87 1 84 14 49 22 43 83 50 10 19 65 78 37 28 69 8 13 71 41 26 12 35 46 52 24 39 17 56 20 74 54 64 67 27 18 30 42 16

Тираж 282:
62 40 6 67 79 51 76 1 45 46 82 19 54 20 57 61 78 75 44 68 80 90 32 58 48 87 85 8 65 13 70 34 16 26 49 52 66 71 14 3

Тираж 283:
42 27 83 3 55 36 15 28 35 89 75 67 45 61 68 21 56 90 9 30 23 5 58 65 34 25 13 29 86 76 4 40 17 84 66 81 47 2 52 51 59 10 1 77 16 48

Тираж 284:
41 51 27 13 7 79 44 52 20 64 54 22 34 45 46 88 66 24 33 71 78 59 50 32 19 5 72 35 86 63 21 87 81 75 8 29 31 80 11 74 43 17 2 53 10

Тираж 285:
70 16 14 44 11 47 78 2 73 68 85 84 36 61 63 19 3 41 17 18 55 15 22 34 24 60 77 72 5 90 76 37 43 74 58 49 31 56 64 57 75 7 33 88 26 82 45

Тираж 286:
3 90 79 50 29 33 16 75 80 65 32 37 36 74 51 35 19 83 61 1 45 8 67 14 23 44 12 88 47 28 49 62 86 85 34 10 89 6 64 21 68 82 7 87 39 73 48

Тираж 287:
17 79 8 29 83 18 86 43 56 11 41 12 34 85 48 51 71 31 36 72 73 21 55 22 32 49 46 82 47 10 39 65 81 60 5 23 6 52 69 61 45 44 9 27

Тираж 288:
29 56 4 40 13 18 64 61 46 68 6 44 77 87 5 23 30 70 43 14 59 8 36 85 83 50 72 55 37 27 7 2 67 69 88 76 62 78

Тираж 289:
22 89 47 61 68 16 85 36 73 59 63 77 69 10 11 48 32 51 49 34 21 55 24 67 45 25 29 9 75 86 58 44 20 87 14 52 33 37 60 27 12 7 38 82 53 31 40 84 81 90

Тираж 290:
59 71 58 75 39 62 38 7 50 46 85 48 80 18 30 47 27 44 64 21 54 81 37 33 77 56 4 28 1 72 65 10 8 15 83 25 29 49 6 36 14 19 43 69

Тираж 291:
29 45 71 63 9 56 4 2 82 36 80 38 13 90 83 75 87 41 49 37 28 55 12 7 5 57 32 25 67 79 73 78 54 35 40 27 61 74 84 24

Тираж 292:
72 80 8 20 10 29 87 68 73 70 56 60 21 18 57 79 19 44 2 84 52 51 11 48 1 12 77 36 88 30 27 85 16 83 24 22 58 46 3 67 26 38

Тираж 293:
58 18 41 72 73 49 6 59 62 51 40 4 17 80 76 22 7 39 43 55 48 8 53 64 50 28 56 82 65 32 45 27 1 77 54 47 9 23 26 19 74 60 16 57 87 35

Тираж 294:
24 73 49 75 68 5 71 32 33 86 37 16 83 20 1 87 78 60 39 25 10 58 15 79 7 42 17 53 3 80 13 54 47 45 23 61 26 18 55 72 14 38 67 70 56 74 85

Тираж 295:
66 18 33 60 82 20 32 58 76 26 37 24 88 62 78 36 35 86 12 22 46 28 47 2 79 75 73 65 42 30 71 25 72 67 54 11 68 44 53 31 59 4 52 29 64 48 41

Тираж 296:
39 46 77 86 13 29 30 33 10 64 54 6 35 65 83 23 53 49 34 85 55 48 58 38 40 73 31 8 76 47 25 24 66 45 62 32 90 79 52 7 20 81 9 72 59 4 74 70

Тираж 297:
56 67 22 89 1 52 2 62 58 47 15 11 44 19 75 24 70 38 9 53 82 74 87 30 20 83 40 14 60 41 90 63 73 76 37 55 48 29 4 51 12 88 80 68 21 79

298: 2,3,4,8,13,15,17,18,21,26,29,31,33,34,35,39,40,41,45,46,47,48,55,57,58,61,63,64,67,70,72,74,76,78,79,80,82,84,85,86,88
299: 74,26,5,43,40,84,45,52,22,60,58,47
"""

# Parse the data
draws = system.parse_lottery_data(lottery_text)
print(f"ФИНАЛЬНАЯ СИСТЕМА АНАЛИЗА")
print(f"Проанализировано {len(draws)} тиражей (259-299)")

# Analyze patterns
print("\n=== АНАЛИЗ УНИКАЛЬНЫХ ВЗАИМОСВЯЗЕЙ ===")

# Transition chains
chains = system.find_transition_chains()
total_transitions = sum(len(chain_dict) for chain_dict in chains.values())
print(f"Построено {total_transitions} переходных связей между числами")

# Mirror magnetism
mirror_patterns = system.find_mirror_magnetism()
print(f"Обнаружено {len(mirror_patterns)} зеркальных притяжений")

# Fibonacci resonance
fib_patterns = system.find_fibonacci_resonance()
print(f"Найдено {len(fib_patterns)} фибоначчи-резонансов")

# Skip patterns
skip_patterns = system.find_skip_patterns()
print(f"Выявлено {len(skip_patterns)} паттернов пропуска")

# Harmonic sums
harmony_patterns = system.find_sum_harmony()
print(f"Обнаружено {len(harmony_patterns)} гармонических связей")

# Generate final prediction
print("\n=== ФИНАЛЬНЫЙ ПРОГНОЗ ДЛЯ ТИРАЖА 300 ===")
final_predictions = system.predict_final_draw(300)

print("\nТОП-20 ЧИСЕЛ ПО СИСТЕМНОМУ АНАЛИЗУ:")
for i, (number, score) in enumerate(final_predictions[:20], 1):
    print(f"{i:2d}. Число {number:2d} (системный балл: {score:.1f})")

# Show last draw analysis
last_draw = draws[-1][1]  # Draw 299
print(f"\nПоследний тираж 299: {sorted(last_draw)}")

# Show specific pattern analysis
print("\n=== ДЕТАЛЬНЫЙ АНАЛИЗ ЛУЧШИХ КАНДИДАТОВ ===")
top_5 = final_predictions[:5]

for i, (number, score) in enumerate(top_5, 1):
    print(f"\n{i}. ЧИСЛО {number} (балл: {score:.1f})")
    
    # Mirror analysis
    mirrors = [91 - n for n in last_draw if 91 - n == number and 1 <= 91 - n <= 90]
    if mirrors:
        print(f"   • Зеркальное притяжение от чисел: {mirrors}")
    
    # Fibonacci distances
    fib_distances = []
    for last_num in last_draw:
        distance = abs(number - last_num)
        if distance in [1, 2, 3, 5, 8, 13, 21, 34, 55]:
            fib_distances.append((last_num, distance))
    if fib_distances:
        print(f"   • Фибоначчи-расстояния: {fib_distances}")
    
    # Skip pattern check
    recent_draws = draws[-3:]
    if len(recent_draws) >= 2 and number in recent_draws[-2][1] and number not in last_draw:
        print(f"   • Паттерн пропуска: число пропустило тираж 299")
    
    # Harmonic complements
    harmonics = []
    for last_num in last_draw:
        for target_sum in [45, 90, 135, 180]:
            if target_sum - last_num == number:
                harmonics.append((last_num, target_sum))
    if harmonics:
        print(f"   • Гармонические дополнения: {harmonics}")

print("\n=== СИСТЕМНЫЕ ПРИНЦИПЫ ===")
print("1. ПЕРЕХОДНЫЕ ЦЕПИ: Анализ вероятностей появления после конкретных чисел")
print("2. ЗЕРКАЛЬНЫЙ МАГНЕТИЗМ: Притяжение чисел к их зеркальным отражениям (91-n)")
print("3. ФИБОНАЧЧИ-РЕЗОНАНС: Числа притягиваются на фибоначчи-расстояниях")
print("4. ПАТТЕРНЫ ПРОПУСКА: Числа с тенденцией возвращаться после пропуска")
print("5. ГАРМОНИЧЕСКИЕ СУММЫ: Числа стремятся к математической гармонии")
print("6. ЦИКЛИЧЕСКАЯ ПАМЯТЬ: Учет индивидуальных ритмов появления чисел")

print(f"\n=== ИТОГОВАЯ РЕКОМЕНДАЦИЯ ===")
top_12 = [num for num, _ in final_predictions[:12]]
print(f"ЛУЧШИЕ 12 ЧИСЕЛ ДЛЯ ТИРАЖА 300: {top_12}")
print("Система основана на анализе 100% взаимосвязей без классических методов.")