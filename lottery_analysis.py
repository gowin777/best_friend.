import re
import numpy as np
from collections import defaultdict, Counter
from itertools import combinations
import pandas as pd

class LotteryAnalyzer:
    def __init__(self):
        self.draws = []
        self.draw_numbers = {}
        self.patterns = {}
        
    def parse_lottery_data(self, text):
        """Parse lottery data from the provided text"""
        draws = []
        
        # Parse different formats in the text
        lines = text.split('\n')
        current_draw = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Match draw numbers like "Тираж 259:", "Тираж 260:", etc.
            draw_match = re.search(r'Тираж (\d+)', line)
            if draw_match:
                current_draw = int(draw_match.group(1))
                continue
                
            # Match numbered draws like "298:", "299:"
            numbered_match = re.search(r'^(\d+):', line)
            if numbered_match:
                current_draw = int(numbered_match.group(1))
                numbers_text = line.split(':', 1)[1].strip()
                numbers = [int(x) for x in re.findall(r'\d+', numbers_text)]
                if numbers:
                    draws.append((current_draw, numbers))
                continue
            
            # Extract numbers from various formats
            if current_draw is not None:
                # Find all numbers in the line
                numbers = [int(x) for x in re.findall(r'\b\d+\b', line) if 1 <= int(x) <= 90]
                if numbers:
                    if current_draw in self.draw_numbers:
                        self.draw_numbers[current_draw].extend(numbers)
                    else:
                        self.draw_numbers[current_draw] = numbers
        
        # Convert to final format
        for draw_num, numbers in self.draw_numbers.items():
            # Remove duplicates and sort
            unique_numbers = sorted(list(set(numbers)))
            # Only keep numbers 1-90
            valid_numbers = [n for n in unique_numbers if 1 <= n <= 90]
            if valid_numbers:
                draws.append((draw_num, valid_numbers))
        
        self.draws = sorted(draws, key=lambda x: x[0])
        return self.draws
    
    def find_sequence_patterns(self):
        """Find patterns in number sequences across draws"""
        patterns = {
            'consecutive_pairs': defaultdict(list),
            'gap_patterns': defaultdict(list),
            'position_dependencies': defaultdict(list),
            'sum_relationships': defaultdict(list)
        }
        
        for i, (draw_num, numbers) in enumerate(self.draws):
            if i == 0:
                continue
                
            prev_draw_num, prev_numbers = self.draws[i-1]
            
            # Consecutive number pairs
            for j in range(len(numbers)-1):
                if numbers[j+1] - numbers[j] == 1:
                    patterns['consecutive_pairs'][f"{numbers[j]}-{numbers[j+1]}"].append(draw_num)
            
            # Gap patterns between draws
            common_numbers = set(numbers) & set(prev_numbers)
            new_numbers = set(numbers) - set(prev_numbers)
            
            if common_numbers and new_numbers:
                for common in common_numbers:
                    for new in new_numbers:
                        gap = abs(new - common)
                        patterns['gap_patterns'][f"gap_{gap}"].append((draw_num, common, new))
            
            # Sum relationships
            current_sum = sum(numbers)
            prev_sum = sum(prev_numbers)
            sum_diff = current_sum - prev_sum
            patterns['sum_relationships'][f"sum_diff_{sum_diff}"].append(draw_num)
        
        return patterns
    
    def find_cyclic_patterns(self):
        """Find cyclic patterns in number appearances"""
        cycles = {}
        
        for number in range(1, 91):
            appearances = []
            for draw_num, numbers in self.draws:
                if number in numbers:
                    appearances.append(draw_num)
            
            if len(appearances) > 2:
                gaps = [appearances[i+1] - appearances[i] for i in range(len(appearances)-1)]
                if gaps:
                    cycles[number] = {
                        'appearances': appearances,
                        'gaps': gaps,
                        'avg_gap': np.mean(gaps),
                        'gap_pattern': self.find_gap_pattern(gaps)
                    }
        
        return cycles
    
    def find_gap_pattern(self, gaps):
        """Find repeating patterns in gaps"""
        if len(gaps) < 3:
            return None
            
        # Look for repeating sequences
        for length in range(2, len(gaps)//2 + 1):
            for start in range(len(gaps) - 2*length + 1):
                pattern = gaps[start:start+length]
                next_seq = gaps[start+length:start+2*length]
                if pattern == next_seq:
                    return pattern
        return None
    
    def find_number_relationships(self):
        """Find relationships between specific numbers"""
        relationships = defaultdict(list)
        
        # Co-occurrence patterns
        for draw_num, numbers in self.draws:
            for pair in combinations(numbers, 2):
                relationships[f"pair_{min(pair)}_{max(pair)}"].append(draw_num)
        
        # Following patterns (if A appears, B appears in next draw)
        for i in range(len(self.draws)-1):
            current_numbers = set(self.draws[i][1])
            next_numbers = set(self.draws[i+1][1])
            
            for current_num in current_numbers:
                for next_num in next_numbers:
                    if current_num != next_num:
                        relationships[f"follows_{current_num}_{next_num}"].append(self.draws[i+1][0])
        
        return relationships
    
    def find_mathematical_patterns(self):
        """Find mathematical relationships between numbers"""
        math_patterns = {
            'fibonacci_like': [],
            'arithmetic_progressions': [],
            'geometric_relationships': [],
            'digit_sum_patterns': []
        }
        
        for draw_num, numbers in self.draws:
            sorted_nums = sorted(numbers)
            
            # Arithmetic progressions
            for length in range(3, min(6, len(sorted_nums)+1)):
                for start in range(len(sorted_nums) - length + 1):
                    sequence = sorted_nums[start:start+length]
                    diffs = [sequence[i+1] - sequence[i] for i in range(len(sequence)-1)]
                    if len(set(diffs)) == 1:  # All differences are the same
                        math_patterns['arithmetic_progressions'].append({
                            'draw': draw_num,
                            'sequence': sequence,
                            'diff': diffs[0]
                        })
            
            # Digit sum patterns
            digit_sums = [sum(int(d) for d in str(num)) for num in numbers]
            math_patterns['digit_sum_patterns'].append({
                'draw': draw_num,
                'digit_sums': digit_sums,
                'total_digit_sum': sum(digit_sums)
            })
        
        return math_patterns
    
    def predict_next_draw(self, target_draw):
        """Predict numbers for next draw based on found patterns"""
        predictions = defaultdict(float)
        
        # Get recent draws for context
        recent_draws = [d for d in self.draws if d[0] < target_draw][-5:]
        if not recent_draws:
            return []
        
        last_draw_nums = set(recent_draws[-1][1])
        
        # Pattern-based predictions
        cycles = self.find_cyclic_patterns()
        relationships = self.find_number_relationships()
        
        # Cycle-based predictions
        for number, cycle_info in cycles.items():
            if cycle_info['appearances']:
                last_appearance = cycle_info['appearances'][-1]
                avg_gap = cycle_info['avg_gap']
                expected_next = last_appearance + avg_gap
                
                if abs(expected_next - target_draw) <= 2:
                    predictions[number] += 0.3
        
        # Relationship-based predictions
        for last_num in last_draw_nums:
            # Find numbers that often follow this number
            follow_pattern = f"follows_{last_num}_"
            for key, occurrences in relationships.items():
                if key.startswith(follow_pattern):
                    following_num = int(key.split('_')[2])
                    strength = len(occurrences) / len(self.draws)
                    predictions[following_num] += strength * 0.5
        
        # Mathematical pattern predictions
        math_patterns = self.find_mathematical_patterns()
        recent_digit_sums = [p['total_digit_sum'] for p in math_patterns['digit_sum_patterns'][-3:]]
        if recent_digit_sums:
            avg_digit_sum = np.mean(recent_digit_sums)
            # Predict numbers that would achieve similar digit sum
            for num in range(1, 91):
                digit_sum = sum(int(d) for d in str(num))
                if abs(digit_sum - avg_digit_sum/len(recent_draws[-1][1])) < 2:
                    predictions[num] += 0.2
        
        # Sort predictions by strength
        sorted_predictions = sorted(predictions.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_predictions[:20]  # Return top 20 predictions

# Initialize and run analysis
analyzer = LotteryAnalyzer()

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
draws = analyzer.parse_lottery_data(lottery_text)
print(f"Parsed {len(draws)} lottery draws")

# Analyze patterns
print("\n=== UNIQUE PATTERN ANALYSIS ===")

# 1. Sequence patterns
sequence_patterns = analyzer.find_sequence_patterns()
print(f"\nFound {len(sequence_patterns['consecutive_pairs'])} consecutive pair patterns")
print(f"Found {len(sequence_patterns['gap_patterns'])} gap patterns")

# 2. Cyclic patterns
cycles = analyzer.find_cyclic_patterns()
print(f"\nFound cyclic patterns for {len(cycles)} numbers")

# 3. Number relationships
relationships = analyzer.find_number_relationships()
print(f"\nFound {len(relationships)} number relationships")

# 4. Mathematical patterns
math_patterns = analyzer.find_mathematical_patterns()
print(f"\nFound {len(math_patterns['arithmetic_progressions'])} arithmetic progressions")

# Predict next draw (300)
print("\n=== PREDICTION FOR DRAW 300 ===")
predictions = analyzer.predict_next_draw(300)

print("\nTop 20 predicted numbers for draw 300:")
for i, (number, strength) in enumerate(predictions, 1):
    print(f"{i:2d}. Number {number:2d} (strength: {strength:.3f})")

# Additional unique analysis
print("\n=== ADVANCED PATTERN ANALYSIS ===")

# Find numbers that appear in specific positions relative to each other
position_patterns = defaultdict(int)
for draw_num, numbers in draws:
    sorted_nums = sorted(numbers)
    for i in range(len(sorted_nums)-1):
        diff = sorted_nums[i+1] - sorted_nums[i]
        position_patterns[diff] += 1

print("\nMost common differences between consecutive numbers in draws:")
top_diffs = sorted(position_patterns.items(), key=lambda x: x[1], reverse=True)[:10]
for diff, count in top_diffs:
    print(f"Difference {diff}: appears {count} times")

# Find draw-to-draw transition patterns
transition_patterns = defaultdict(int)
for i in range(len(draws)-1):
    current_sum = sum(draws[i][1])
    next_sum = sum(draws[i+1][1])
    sum_category_current = "low" if current_sum < 1000 else "medium" if current_sum < 1500 else "high"
    sum_category_next = "low" if next_sum < 1000 else "medium" if next_sum < 1500 else "high"
    transition_patterns[f"{sum_category_current}_to_{sum_category_next}"] += 1

print("\nSum transition patterns between draws:")
for pattern, count in sorted(transition_patterns.items(), key=lambda x: x[1], reverse=True):
    print(f"{pattern}: {count} times")