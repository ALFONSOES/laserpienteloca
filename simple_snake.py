#!/usr/bin/env python3
"""
Simple Terminal Snake Game
A simple Snake game that works on all terminals without special libraries.
Uses basic print statements and input handling.
"""

import os
import sys
import time
import random
import threading
from enum import Enum

class Direction(Enum):
    UP = (-1, 0)
    DOWN = (1, 0)
    LEFT = (0, -1)
    RIGHT = (0, 1)

class SimpleSnakeGame:
    def __init__(self, width=40, height=20):
        self.width = width
        self.height = height
        self.score = 0
        self.game_speed = 0.2
        
        # Initialize snake in the center
        center_y, center_x = height // 2, width // 2
        self.snake = [(center_y, center_x), (center_y, center_x - 1), (center_y, center_x - 2)]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        
        # Generate first food
        self.food = self.generate_food()
        
        # Game state
        self.running = True
        self.game_over = False
        
        # Input handling
        self.input_thread = None
        self.start_input_thread()
    
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def generate_food(self):
        """Generate food at a random position not occupied by the snake"""
        while True:
            food_y = random.randint(1, self.height - 2)
            food_x = random.randint(1, self.width - 2)
            if (food_y, food_x) not in self.snake:
                return (food_y, food_x)
    
    def draw_game(self):
        """Draw the entire game state"""
        # Create empty game board
        board = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        
        # Draw borders using ASCII box drawing characters
        # Top border
        board[0][0] = '┌'  # Top-left corner
        for x in range(1, self.width - 1):
            board[0][x] = '─'  # Horizontal line
        board[0][self.width - 1] = '┐'  # Top-right corner
        
        # Bottom border
        board[self.height - 1][0] = '└'  # Bottom-left corner
        for x in range(1, self.width - 1):
            board[self.height - 1][x] = '─'  # Horizontal line
        board[self.height - 1][self.width - 1] = '┘'  # Bottom-right corner
        
        # Left and right borders
        for y in range(1, self.height - 1):
            board[y][0] = '│'  # Left vertical line
            board[y][self.width - 1] = '│'  # Right vertical line
        
        # Draw snake
        for i, (y, x) in enumerate(self.snake):
            if 0 <= y < self.height and 0 <= x < self.width:
                if i == 0:  # Head
                    board[y][x] = 'O'
                else:  # Body
                    board[y][x] = 'o'
        
        # Draw food
        food_y, food_x = self.food
        if 0 <= food_y < self.height and 0 <= food_x < self.width:
            board[food_y][food_x] = '*'
        
        # Clear screen and print board
        self.clear_screen()
        
        # Print score and instructions
        print(f"Score: {self.score}")
        print("Use WASD to move, Q to quit")
        print()
        
        # Print the game board
        for row in board:
            print(''.join(row))
        
        if self.game_over:
            print()
            print("GAME OVER!")
            print(f"Final Score: {self.score}")
            print("Press R to restart or Q to quit")
    
    def handle_input(self):
        """Handle keyboard input in a separate thread"""
        try:
            if os.name == 'nt':  # Windows
                import msvcrt
                while self.running:
                    if msvcrt.kbhit():
                        key = msvcrt.getch().decode('utf-8').lower()
                        self.process_key(key)
                    time.sleep(0.01)
            else:  # Unix-like systems
                import termios
                import tty
                
                old_settings = termios.tcgetattr(sys.stdin)
                try:
                    tty.setraw(sys.stdin.fileno())
                    while self.running:
                        if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                            key = sys.stdin.read(1).lower()
                            self.process_key(key)
                        time.sleep(0.01)
                finally:
                    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        except:
            pass  # Ignore input errors
    
    def process_key(self, key):
        """Process a single key press"""
        if key == 'q':
            self.running = False
        elif key == 'r' and self.game_over:
            self.reset_game()
        elif not self.game_over:
            # Movement keys
            key_directions = {
                'w': Direction.UP,
                's': Direction.DOWN,
                'a': Direction.LEFT,
                'd': Direction.RIGHT,
            }
            
            if key in key_directions:
                new_direction = key_directions[key]
                # Prevent snake from going back into itself
                opposite_directions = {
                    Direction.UP: Direction.DOWN,
                    Direction.DOWN: Direction.UP,
                    Direction.LEFT: Direction.RIGHT,
                    Direction.RIGHT: Direction.LEFT,
                }
                
                if new_direction != opposite_directions.get(self.direction):
                    self.next_direction = new_direction
    
    def start_input_thread(self):
        """Start the input handling thread"""
        self.input_thread = threading.Thread(target=self.handle_input, daemon=True)
        self.input_thread.start()
    
    def move_snake(self):
        """Move the snake in the current direction"""
        # Update direction
        self.direction = self.next_direction
        
        head_y, head_x = self.snake[0]
        dy, dx = self.direction.value
        new_head = (head_y + dy, head_x + dx)
        
        # Check for collisions with walls
        if (new_head[0] <= 0 or new_head[0] >= self.height - 1 or
            new_head[1] <= 0 or new_head[1] >= self.width - 1):
            return False  # Game over
        
        # Check for collision with itself
        if new_head in self.snake:
            return False  # Game over
        
        # Add new head
        self.snake.insert(0, new_head)
        
        # Check if food was eaten
        if new_head == self.food:
            self.score += 10
            self.food = self.generate_food()
            # Increase speed slightly
            if self.game_speed > 0.05:
                self.game_speed *= 0.95
        else:
            # Remove tail if no food eaten
            self.snake.pop()
        
        return True  # Game continues
    
    def reset_game(self):
        """Reset the game to initial state"""
        center_y, center_x = self.height // 2, self.width // 2
        self.snake = [(center_y, center_x), (center_y, center_x - 1), (center_y, center_x - 2)]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.score = 0
        self.game_speed = 0.2
        self.food = self.generate_food()
        self.game_over = False
    
    def run(self):
        """Main game loop"""
        # Show welcome screen
        self.clear_screen()
        print("Welcome to Simple Terminal Snake!")
        print()
        print("Instructions:")
        print("- Use W/A/S/D keys to move")
        print("- Eat the food (*) to grow and increase score")
        print("- Don't hit the walls or yourself!")
        print("- Press Q to quit at any time")
        print("- Press R to restart after game over")
        print()
        print("Press any key to start...")
        
        # Wait for initial input
        if os.name == 'nt':
            import msvcrt
            msvcrt.getch()
        else:
            input()
        
        last_move_time = time.time()
        
        while self.running:
            current_time = time.time()
            
            # Move snake based on game speed
            if not self.game_over and current_time - last_move_time >= self.game_speed:
                if not self.move_snake():
                    self.game_over = True
                last_move_time = current_time
            
            # Draw the game
            self.draw_game()
            
            # Small delay to prevent excessive CPU usage
            time.sleep(0.05)

def main():
    """Main function to start the game"""
    try:
        game = SimpleSnakeGame()
        game.run()
    except KeyboardInterrupt:
        print("\nGame interrupted by user")
    except Exception as e:
        print(f"An error occurred: {e}")
        print("This version requires basic terminal support.")

if __name__ == "__main__":
    main()
