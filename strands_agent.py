#!/usr/bin/env python3
"""
Strands Agent - Automated solver for NY Times Strands puzzles
"""

import requests
import json
from typing import List, Tuple, Set, Dict
from dataclasses import dataclass
from colorama import init, Fore, Style
import time

init()  # Initialize colorama

@dataclass
class StrandsGrid:
    """Represents a Strands puzzle grid"""
    grid: List[List[str]]
    width: int
    height: int
    
    def __post_init__(self):
        self.width = len(self.grid[0]) if self.grid else 0
        self.height = len(self.grid)
    
    def get_letter(self, row: int, col: int) -> str:
        """Get letter at position, return empty string if out of bounds"""
        if 0 <= row < self.height and 0 <= col < self.width:
            return self.grid[row][col].upper()
        return ""
    
    def get_neighbors(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Get all valid neighboring positions (8-directional)"""
        neighbors = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < self.height and 0 <= new_col < self.width:
                    neighbors.append((new_row, new_col))
        return neighbors

class StrandsAgent:
    """Main agent class for solving Strands puzzles"""
    
    def __init__(self):
        self.dictionary = self._load_dictionary()
        self.found_words = set()
        self.spangram = None
        
    def _load_dictionary(self) -> Set[str]:
        """Load word dictionary for validation"""
        # Basic word list - in a real implementation, you'd load from a file
        common_words = {
            "APPLE", "BANANA", "CHERRY", "DATE", "ELDERBERRY",
            "FIG", "GRAPE", "HONEYDEW", "KIWI", "LEMON",
            "MANGO", "ORANGE", "PAPAYA", "QUINCE", "RASPBERRY"
        }
        return common_words
    
    def find_words_from_position(self, grid: StrandsGrid, start_row: int, start_col: int, 
                                min_length: int = 4) -> List[Tuple[str, List[Tuple[int, int]]]]:
        """Find all valid words starting from a given position"""
        found = []
        
        def dfs(row: int, col: int, path: List[Tuple[int, int]], word: str, visited: Set[Tuple[int, int]]):
            # Check if current word is valid
            if len(word) >= min_length and word in self.dictionary:
                found.append((word, path.copy()))
            
            # Stop if word is too long or we've found enough
            if len(word) >= 8 or len(found) >= 20:  # Limit search depth and results
                return
            
            for next_row, next_col in grid.get_neighbors(row, col):
                if (next_row, next_col) not in visited:
                    next_letter = grid.get_letter(next_row, next_col)
                    if next_letter:
                        new_word = word + next_letter
                        # Early pruning - check if any dictionary word starts with this prefix
                        has_prefix = any(w.startswith(new_word) for w in self.dictionary)
                        if has_prefix or new_word in self.dictionary:
                            visited.add((next_row, next_col))
                            path.append((next_row, next_col))
                            dfs(next_row, next_col, path, new_word, visited)
                            path.pop()
                            visited.remove((next_row, next_col))
        
        start_letter = grid.get_letter(start_row, start_col)
        if start_letter:
            visited = {(start_row, start_col)}
            dfs(start_row, start_col, [(start_row, start_col)], start_letter, visited)
        
        return found
    
    def solve_puzzle(self, grid: StrandsGrid, theme_hint: str = "") -> Dict:
        """Main solving method"""
        print(f"{Fore.CYAN}🧩 Starting Strands puzzle solver...{Style.RESET_ALL}")
        print(f"Grid size: {grid.height}x{grid.width}")
        if theme_hint:
            print(f"Theme hint: {theme_hint}")
        
        all_words = []
        
        # Search from every position
        for row in range(grid.height):
            for col in range(grid.width):
                words_from_pos = self.find_words_from_position(grid, row, col)
                all_words.extend(words_from_pos)
        
        # Remove duplicates and sort by length
        unique_words = {}
        for word, path in all_words:
            if word not in unique_words or len(path) > len(unique_words[word]):
                unique_words[word] = path
        
        sorted_words = sorted(unique_words.items(), key=lambda x: len(x[0]), reverse=True)
        
        print(f"\n{Fore.GREEN}Found {len(sorted_words)} valid words:{Style.RESET_ALL}")
        for word, path in sorted_words[:10]:  # Show top 10
            print(f"  {word} ({len(word)} letters)")
        
        return {
            "words": sorted_words,
            "spangram": self._find_spangram(sorted_words, grid),
            "theme_words": self._identify_theme_words(sorted_words, theme_hint)
        }
    
    def _find_spangram(self, words: List[Tuple[str, List[Tuple[int, int]]]], grid: StrandsGrid) -> Tuple[str, List[Tuple[int, int]]]:
        """Find the spangram (word that spans opposite edges)"""
        for word, path in words:
            if len(path) >= 6:  # Spangrams are typically longer
                # Check if path spans from one edge to opposite
                rows = [pos[0] for pos in path]
                cols = [pos[1] for pos in path]
                
                spans_vertically = (min(rows) == 0 and max(rows) == grid.height - 1)
                spans_horizontally = (min(cols) == 0 and max(cols) == grid.width - 1)
                
                if spans_vertically or spans_horizontally:
                    return (word, path)
        
        return None
    
    def _identify_theme_words(self, words: List[Tuple[str, List[Tuple[int, int]]]], theme_hint: str) -> List[Tuple[str, List[Tuple[int, int]]]]:
        """Identify words that match the theme"""
        # Simple implementation - in reality, this would use more sophisticated matching
        theme_words = []
        for word, path in words:
            if len(word) >= 4:  # Theme words are typically 4+ letters
                theme_words.append((word, path))
        
        return theme_words[:6]  # Strands typically has 6 theme words
    
    def display_solution(self, grid: StrandsGrid, solution: Dict):
        """Display the solution with visual formatting"""
        print(f"\n{Fore.YELLOW}{'='*50}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}SOLUTION{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}{'='*50}{Style.RESET_ALL}")
        
        if solution["spangram"]:
            word, path = solution["spangram"]
            print(f"\n{Fore.MAGENTA}🎯 SPANGRAM: {word}{Style.RESET_ALL}")
        
        print(f"\n{Fore.GREEN}🎨 THEME WORDS:{Style.RESET_ALL}")
        for i, (word, path) in enumerate(solution["theme_words"], 1):
            print(f"  {i}. {word}")

def create_sample_grid() -> StrandsGrid:
    """Create a sample grid for testing"""
    sample = [
        ['A', 'P', 'P', 'L', 'E'],
        ['B', 'A', 'N', 'A', 'N'],
        ['C', 'H', 'E', 'R', 'R'],
        ['D', 'A', 'T', 'E', 'Y'],
        ['F', 'I', 'G', 'S', 'O']
    ]
    return StrandsGrid(grid=sample, width=5, height=5)

def main():
    """Main execution function"""
    print(f"{Fore.BLUE}🎮 Strands Agent v1.0{Style.RESET_ALL}")
    print("Automated solver for NY Times Strands puzzles\n")
    
    # Create sample grid
    grid = create_sample_grid()
    agent = StrandsAgent()
    
    # Solve the puzzle
    solution = agent.solve_puzzle(grid, "Fruits")
    agent.display_solution(grid, solution)
    
    print(f"\n{Fore.CYAN}✨ Puzzle solving complete!{Style.RESET_ALL}")

if __name__ == "__main__":
    main()