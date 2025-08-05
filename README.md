# 🐍 LaserPienteLoca - Terminal Snake Games

**LaserPienteLoca** es una colección de juegos Snake para terminal desarrollados en Python. Este proyecto contiene dos versiones del clásico juego Snake optimizadas para la terminal:

## 🎮 Características Principales

- **Dos versiones del juego**: Una avanzada con gráficos a color y otra simple para máxima compatibilidad
- **Controles intuitivos**: Flechas del teclado o WASD
- **Bordes elegantes**: Utiliza caracteres ASCII de recuadro (┌─┐│└┘)
- **Dificultad progresiva**: La velocidad aumenta conforme crece tu puntuación
- **Compatible con Windows**: Optimizado para PowerShell y terminales Windows

## 1. Juego Snake Avanzado (`snake_game.py`)

Un juego Snake completo utilizando la librería `curses` de Python con:
- Gráficos coloridos (snake verde, comida roja, puntuación amarilla)
- Jugabilidad suave con controles de flechas o WASD
- Aumento progresivo de velocidad
- Visualización de puntuación en tiempo real
- Pantalla de juego terminado y funcionalidad de reinicio

### Prerequisites
- Python 3.x
- `windows-curses` package (automatically installed)

### How to Run
```bash
python snake_game.py
```

### Controls
- **Arrow Keys** or **WASD**: Move the snake
- **Q**: Quit the game
- **R**: Restart after game over

## 2. Simple Snake Game (`simple_snake.py`)

A basic Snake game using simple print statements for maximum compatibility:
- Works on all terminal types
- Uses basic ASCII characters
- WASD movement controls
- Compatible with older terminals

### Prerequisites
- Python 3.x only (no additional packages required)

### How to Run
```bash
python simple_snake.py
```

### Controls
- **W/A/S/D**: Move the snake (Up/Left/Down/Right)
- **Q**: Quit the game
- **R**: Restart after game over

## Game Rules

Both games follow the classic Snake rules:
1. Control the snake to eat food (*)
2. Each food eaten increases your score by 10 points
3. The snake grows longer after eating food
4. The game speeds up as your score increases
5. Don't hit the walls or the snake's own body
6. Try to achieve the highest score possible!

## Troubleshooting

If `snake_game.py` doesn't work properly:
1. Try running `simple_snake.py` instead
2. Make sure your terminal window is at least 20x10 characters
3. Ensure your terminal supports color output

Both games have been tested on Windows PowerShell and should work without any additional setup steps.

## Files Created

- `snake_game.py` - Advanced curses-based Snake game
- `simple_snake.py` - Simple cross-platform Snake game  
- `README.md` - This instruction file

Enjoy playing Snake in your terminal!
