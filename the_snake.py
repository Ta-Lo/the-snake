import random
import sys

try:
    import pygame
except ModuleNotFoundError:
    sys.stderr.write(
        'Ошибка: pygame не установлен.\n'
        'Активируйте виртуальное окружение и установите зависимости:\n'
        '  source .venv/bin/activate   (Linux/macOS)\n'
        '  .venv\\Scripts\\activate      (Windows)\n'
        '  python -m pip install pygame\n'
    )
    sys.exit(1)

# Константы игрового поля
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
CELL_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // CELL_SIZE  # 32 ячейки
GRID_HEIGHT = WINDOW_HEIGHT // CELL_SIZE  # 24 ячейки

# Цвета
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)

# Размеры шрифтов
FONT_SIZE = 48
SMALL_FONT_SIZE = 32


class GameObject:
    """Базовый класс для игровых объектов.

    Содержит общие атрибуты позиции и цвета, а также заготовку
    метода отрисовки.
    """

    def __init__(self, position=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)):
        """Инициализирует базовые атрибуты игрового объекта.

        Args:
            position: координаты объекта на игровом поле (по умолчанию —
                центр экрана).
        """
        self.position = position
        self.body_color = None

    def draw(self):
        """Отрисовывает объект на игровом поле.

        Абстрактный метод, предназначенный для переопределения
        в дочерних классах.
        """
        pass


class Apple(GameObject):
    """Класс яблока — объекта, который поедает змейка."""

    def __init__(self):
        """Инициализирует яблоко: задаёт цвет и случайную позицию."""
        super().__init__()
        self.body_color = RED
        self.randomize_position()

    def randomize_position(self):
        """Устанавливает случайное положение яблока на игровом поле."""
        self.position = (
            random.randint(0, GRID_WIDTH - 1) * CELL_SIZE,
            random.randint(0, GRID_HEIGHT - 1) * CELL_SIZE,
        )

    def draw(self, surface):
        """Отрисовывает яблоко на игровой поверхности.

        Args:
            surface: поверхность Pygame, на которой рисуется объект.
        """
        rect = pygame.Rect(
            (self.position[0], self.position[1]),
            (CELL_SIZE, CELL_SIZE),
        )
        pygame.draw.rect(surface, self.body_color, rect)


class Snake(GameObject):
    """Класс змейки, управляющей своим движением и отрисовкой."""

    def __init__(self):
        """Инициализирует начальное состояние змейки."""
        super().__init__()
        self.length = 1
        self.positions = [(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)]
        self.direction = (1, 0)  # движение вправо по умолчанию
        self.next_direction = None
        self.body_color = GREEN
        self.last = None

    def update_direction(self):
        """Обновляет направление движения змейки.

        Применяет отложенное направление (next_direction), если оно
        задано, и сбрасывает его.
        """
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Обновляет позицию змейки.

        Добавляет новую голову в начало списка positions и удаляет
        последний элемент, если длина змейки не увеличилась.
        """
        head_x, head_y = self.positions[0]
        dx, dy = self.direction

        new_head = (head_x + dx * CELL_SIZE, head_y + dy * CELL_SIZE)

        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def hit_wall(self):
        """Проверяет, вышла ли голова змейки за границы поля.

        Returns:
            True, если голова за пределами игрового поля, иначе False.
        """
        head_x, head_y = self.get_head_position()
        return (
            head_x < 0
            or head_x >= WINDOW_WIDTH
            or head_y < 0
            or head_y >= WINDOW_HEIGHT
        )

    def draw(self, surface):
        """Отрисовывает змейку на экране, затирая её след.

        Args:
            surface: поверхность Pygame, на которой рисуется объект.
        """
        # Затираем след от удалённого последнего сегмента
        if self.last is not None:
            last_rect = pygame.Rect(
                (self.last[0], self.last[1]),
                (CELL_SIZE, CELL_SIZE),
            )
            pygame.draw.rect(surface, BLACK, last_rect)

        # Отрисовываем все сегменты змейки
        for position in self.positions:
            rect = pygame.Rect(
                (position[0], position[1]),
                (CELL_SIZE, CELL_SIZE),
            )
            pygame.draw.rect(surface, self.body_color, rect)

    def get_head_position(self):
        """Возвращает позицию головы змейки.

        Returns:
            Кортеж с координатами первого элемента списка positions.
        """
        return self.positions[0]

    def reset(self):
        """Сбрасывает змейку в начальное состояние.

        Возвращает длину 1, помещает голову в центр экрана и задаёт
        направление движения вправо.
        """
        self.length = 1
        self.positions = [(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)]
        self.direction = (1, 0)
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш для изменения направления змейки.

    Args:
        game_object: экземпляр класса Snake, направление которого
            нужно изменить.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if (
                event.key == pygame.K_UP
                and game_object.direction != (0, 1)
            ):
                game_object.next_direction = (0, -1)
            elif (
                event.key == pygame.K_DOWN
                and game_object.direction != (0, -1)
            ):
                game_object.next_direction = (0, 1)
            elif (
                event.key == pygame.K_LEFT
                and game_object.direction != (1, 0)
            ):
                game_object.next_direction = (-1, 0)
            elif (
                event.key == pygame.K_RIGHT
                and game_object.direction != (-1, 0)
            ):
                game_object.next_direction = (1, 0)


def show_game_over(screen, score, font, small_font):
    """Показывает экран поражения со счётом и ждёт действия игрока.

    Args:
        screen: поверхность Pygame для отрисовки.
        score: количество набранных очков (съеденных яблок).
        font: крупный шрифт для надписи «Поражение».
        small_font: мелкий шрифт для счёта и подсказки.
    """
    screen.fill(BLACK)

    game_over_text = font.render('Поражение!', True, YELLOW)
    score_text = small_font.render(f'Счёт: {score}', True, WHITE)
    hint_text = small_font.render(
        'Нажмите любую клавишу для новой игры', True, WHITE
    )

    screen.blit(
        game_over_text,
        game_over_text.get_rect(
            center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 60)
        ),
    )
    screen.blit(
        score_text,
        score_text.get_rect(
            center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        ),
    )
    screen.blit(
        hint_text,
        hint_text.get_rect(
            center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 60)
        ),
    )
    pygame.display.update()

    # Ждём нажатия клавиши или закрытия окна
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            elif event.type == pygame.KEYDOWN:
                waiting = False
        pygame.time.Clock().tick(20)


def main():
    """Основной игровой цикл программы."""
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption('Изгиб Питона')
    clock = pygame.time.Clock()

    font = pygame.font.SysFont(None, FONT_SIZE)
    small_font = pygame.font.SysFont(None, SMALL_FONT_SIZE)

    snake = Snake()
    apple = Apple()

    while True:
        # Обработка событий клавиатуры
        handle_keys(snake)

        # Обновление направления движения
        snake.update_direction()

        # Движение змейки
        snake.move()

        # Проверка столкновения со стеной
        if snake.hit_wall():
            show_game_over(screen, snake.length - 1, font, small_font)
            snake.reset()
            apple.randomize_position()
            screen.fill(BLACK)
            continue

        # Проверка, съела ли змейка яблоко
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position()

        # Проверка столкновения змейки с самой собой
        if snake.get_head_position() in snake.positions[1:]:
            show_game_over(screen, snake.length - 1, font, small_font)
            snake.reset()
            apple.randomize_position()
            screen.fill(BLACK)

        # Отрисовка объектов
        snake.draw(screen)
        apple.draw(screen)

        # Обновление экрана
        pygame.display.update()
        clock.tick(20)


if __name__ == '__main__':
    main()
