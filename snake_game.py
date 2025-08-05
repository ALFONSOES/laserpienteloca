#!/usr/bin/env python3
"""
Terminal Snake Game
A classic Snake game implementation for the terminal using Python curses.
Use arrow keys to control the snake, eat food to grow and increase score.
Press 'q' to quit the game.
"""

import curses
import random
import time
from enum import Enum

class Direction(Enum):
    UP = (-1, 0)
    DOWN = (1, 0)
    LEFT = (0, -1)
    RIGHT = (0, 1)

class SnakeGame:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.height, self.width = stdscr.getmaxyx()
        
        # Game settings
        self.game_speed = 0.1  # seconds between moves
        self.score = 0
        
        # Initialize snake in the center
        center_y, center_x = self.height // 2, self.width // 2
        self.snake = [(center_y, center_x), (center_y, center_x - 1), (center_y, center_x - 2)]
        self.direction = Direction.RIGHT
        
        # Generate first food
        self.food = self.generate_food()
        
        # Setup curses
        curses.curs_set(0)  # Hide cursor
        stdscr.nodelay(1)   # Non-blocking input
        stdscr.timeout(100) # Timeout for getch()
        
        # Initialize color pairs if colors are supported
        if curses.has_colors():
            curses.start_color()
            curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)  # Snake
            curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)    # Food
            curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK) # Score
            curses.init_pair(4, curses.COLOR_WHITE, curses.COLOR_RED)    # Game Over
    
    def generate_food(self):
        """Generate food at a random position not occupied by the snake"""
        while True:
            food_y = random.randint(1, self.height - 2)
            food_x = random.randint(1, self.width - 2)
            if (food_y, food_x) not in self.snake:
                return (food_y, food_x)
    
    def draw_border(self):
        """Draw the game border using ASCII box drawing characters"""
        try:
            # Top border
            if self.width > 2:
                self.stdscr.addch(0, 0, '┌')  # Top-left corner
                for x in range(1, self.width - 1):
                    self.stdscr.addch(0, x, '─')  # Horizontal line
                self.stdscr.addch(0, self.width - 1, '┐')  # Top-right corner
            
            # Bottom border
            if self.height > 1 and self.width > 2:
                self.stdscr.addch(self.height - 1, 0, '└')  # Bottom-left corner
                for x in range(1, self.width - 1):
                    self.stdscr.addch(self.height - 1, x, '─')  # Horizontal line
                self.stdscr.addch(self.height - 1, self.width - 1, '┘')  # Bottom-right corner
            
            # Left and right borders
            for y in range(1, self.height - 1):
                self.stdscr.addch(y, 0, '│')  # Left vertical line
                if self.width > 1:
                    self.stdscr.addch(y, self.width - 1, '│')  # Right vertical line
        except curses.error:
            pass  # Ignore drawing errors at screen edges
    
    def draw_snake(self):
        """Draw the snake on the screen"""
        for i, (y, x) in enumerate(self.snake):
            if 0 <= y < self.height - 1 and 0 <= x < self.width - 1:
                try:
                    if i == 0:  # Head
                        if curses.has_colors():
                            self.stdscr.addch(y, x, 'O', curses.color_pair(1) | curses.A_BOLD)
                        else:
                            self.stdscr.addch(y, x, 'O')
                    else:  # Body
                        if curses.has_colors():
                            self.stdscr.addch(y, x, 'o', curses.color_pair(1))
                        else:
                            self.stdscr.addch(y, x, 'o')
                except curses.error:
                    pass  # Ignore drawing errors
    
    def draw_food(self):
        """Draw the food on the screen"""
        y, x = self.food
        if 0 <= y < self.height and 0 <= x < self.width:
            if curses.has_colors():
                self.stdscr.addch(y, x, '*', curses.color_pair(2) | curses.A_BOLD)
            else:
                self.stdscr.addch(y, x, '*')
    
    def draw_score(self):
        """Draw the current score"""
        score_text = f"Score: {self.score}"
        if curses.has_colors():
            self.stdscr.addstr(0, 2, score_text, curses.color_pair(3) | curses.A_BOLD)
        else:
            self.stdscr.addstr(0, 2, score_text)
    
    def draw_instructions(self):
        """Draw game instructions"""
        instructions = "Use arrow keys to move, 'q' to quit"
        max_x = self.width - len(instructions) - 2
        if max_x > 0:
            self.stdscr.addstr(0, max_x, instructions)
    
    def handle_input(self):
        """Handle user input for snake direction"""
        key = self.stdscr.getch()
        
        if key == ord('q') or key == ord('Q'):
            return False  # Quit game
        
        # Arrow key mappings
        key_directions = {
            curses.KEY_UP: Direction.UP,
            curses.KEY_DOWN: Direction.DOWN,
            curses.KEY_LEFT: Direction.LEFT,
            curses.KEY_RIGHT: Direction.RIGHT,
            ord('w'): Direction.UP,
            ord('s'): Direction.DOWN,
            ord('a'): Direction.LEFT,
            ord('d'): Direction.RIGHT,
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
                self.direction = new_direction
        
        return True  # Continue game
    
    def move_snake(self):
        """Move the snake in the current direction"""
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
    
    def draw_game_over(self):
        """Draw game over screen"""
        self.stdscr.clear()
        
        game_over_text = "GAME OVER!"
        final_score_text = f"Final Score: {self.score}"
        restart_text = "Press 'r' to restart or 'q' to quit"
        
        # Center the text
        center_y, center_x = self.height // 2, self.width // 2
        
        if curses.has_colors():
            self.stdscr.addstr(center_y - 1, center_x - len(game_over_text) // 2, 
                             game_over_text, curses.color_pair(4) | curses.A_BOLD)
        else:
            self.stdscr.addstr(center_y - 1, center_x - len(game_over_text) // 2, game_over_text)
        
        self.stdscr.addstr(center_y, center_x - len(final_score_text) // 2, final_score_text)
        self.stdscr.addstr(center_y + 1, center_x - len(restart_text) // 2, restart_text)
        
        self.stdscr.refresh()
    
    def reset_game(self):
        """Reset the game to initial state"""
        center_y, center_x = self.height // 2, self.width // 2
        self.snake = [(center_y, center_x), (center_y, center_x - 1), (center_y, center_x - 2)]
        self.direction = Direction.RIGHT
        self.score = 0
        self.game_speed = 0.1
        self.food = self.generate_food()
    
    def run(self):
        """Main game loop"""
        last_move_time = time.time()
        
        while True:
            current_time = time.time()
            
            # Handle input
            if not self.handle_input():
                break  # User quit
            
            # Move snake based on game speed
            if current_time - last_move_time >= self.game_speed:
                if not self.move_snake():
                    # Game over
                    while True:
                        self.draw_game_over()
                        key = self.stdscr.getch()
                        if key == ord('q') or key == ord('Q'):
                            return  # Quit completely
                        elif key == ord('r') or key == ord('R'):
                            self.reset_game()
                            break  # Restart game
                
                last_move_time = current_time
            
            # Clear screen and draw everything
            self.stdscr.clear()
            self.draw_border()
            self.draw_snake()
            self.draw_food()
            self.draw_score()
            self.draw_instructions()
            self.stdscr.refresh()
            
            # Small delay to prevent excessive CPU usage
            time.sleep(0.01)

def main(stdscr):
    """Main function to start the game"""
    # Check if terminal is large enough
    height, width = stdscr.getmaxyx()
    if height < 10 or width < 20:
        stdscr.addstr(0, 0, "Terminal too small! Please resize to at least 20x10")
        stdscr.refresh()
        stdscr.getch()
        return
    
    # Show welcome screen
    stdscr.clear()
    welcome_text = "Welcome to Terminal Snake!"
    instructions = [
        "Use arrow keys or WASD to move",
        "Eat the food (*) to grow and increase score",
        "Don't hit the walls or yourself!",
        "Press 'q' to quit at any time",
        "",
        "Press any key to start..."
    ]
    
    center_y, center_x = height // 2, width // 2
    stdscr.addstr(center_y - 3, center_x - len(welcome_text) // 2, welcome_text)
    
    for i, instruction in enumerate(instructions):
        stdscr.addstr(center_y - 1 + i, center_x - len(instruction) // 2, instruction)
    
    stdscr.refresh()
    stdscr.getch()  # Wait for user input
    
    # Start the game
    game = SnakeGame(stdscr)
    game.run()

if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        print("\nGame interrupted by user")
    except Exception as e:
        print(f"An error occurred: {e}")
        print("Make sure your terminal supports curses and is large enough (at least 20x10)")
