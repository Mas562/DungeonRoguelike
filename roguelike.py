import pygame
import random
import sys
from enum import Enum

# Константы
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
TILE_SIZE = 32
MAP_WIDTH = 30
MAP_HEIGHT = 20
FPS = 60

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (50, 50, 50)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
PURPLE = (200, 0, 255)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)
DARK_GREEN = (0, 100, 0)


class TileType(Enum):
    WALL = 0
    FLOOR = 1
    DOOR = 2
    STAIRS = 3


class EntityType(Enum):
    PLAYER = 0
    SLIME = 1
    GOBLIN = 2
    ORC = 3
    TROLL = 4
    GHOST = 5
    DRAGON = 6
    CHEST = 7
    POTION_SMALL = 8
    POTION_HEALTH = 9
    POTION_MANA = 10
    TREASURE = 11
    STAIRS = 12


class Entity:
    def __init__(self, x, y, entity_type, name, level=1):
        self.x = x
        self.y = y
        self.type = entity_type
        self.name = name
        self.level = level

        # Характеристики для живых существ
        if entity_type in [EntityType.PLAYER, EntityType.SLIME, EntityType.GOBLIN,
                           EntityType.ORC, EntityType.TROLL, EntityType.GHOST, EntityType.DRAGON]:
            self.max_hp = 0
            self.hp = 0
            self.max_mp = 0
            self.mp = 0
            self.attack = 0
            self.defense = 0
            self.exp = 0
            self.exp_to_level = 0
            self.gold = 0
            self.inventory = []
            self.setup_stats()

    def setup_stats(self):
        """Настройка характеристик в зависимости от типа"""
        if self.type == EntityType.PLAYER:
            self.max_hp = 100
            self.hp = self.max_hp
            self.max_mp = 50
            self.mp = self.max_mp
            self.attack = 10
            self.defense = 5
            self.exp = 0
            self.exp_to_level = 100
            self.gold = 0
            self.inventory = []
        elif self.type == EntityType.SLIME:
            self.max_hp = 20 * self.level
            self.hp = self.max_hp
            self.attack = 3 * self.level
            self.defense = 1 * self.level
        elif self.type == EntityType.GOBLIN:
            self.max_hp = 30 * self.level
            self.hp = self.max_hp
            self.attack = 5 * self.level
            self.defense = 2 * self.level
        elif self.type == EntityType.ORC:
            self.max_hp = 50 * self.level
            self.hp = self.max_hp
            self.attack = 8 * self.level
            self.defense = 4 * self.level
        elif self.type == EntityType.TROLL:
            self.max_hp = 70 * self.level
            self.hp = self.max_hp
            self.attack = 10 * self.level
            self.defense = 8 * self.level
        elif self.type == EntityType.GHOST:
            self.max_hp = 40 * self.level
            self.hp = self.max_hp
            self.attack = 12 * self.level
            self.defense = 3 * self.level
        elif self.type == EntityType.DRAGON:
            self.max_hp = 200 * self.level
            self.hp = self.max_hp
            self.attack = 25 * self.level
            self.defense = 15 * self.level

    def level_up(self):
        """Повышение уровня игрока"""
        self.level += 1
        self.max_hp += 20
        self.hp = self.max_hp
        self.max_mp += 10
        self.mp = self.max_mp
        self.attack += 3
        self.defense += 2
        self.exp = 0
        self.exp_to_level = self.level * 100


class DungeonGenerator:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.map = [[TileType.WALL for _ in range(width)] for _ in range(height)]
        self.rooms = []

    def generate(self):
        """Генерация подземелья"""
        # Генерируем комнаты
        num_rooms = random.randint(5, 8)

        for _ in range(num_rooms):
            w = random.randint(4, 8)
            h = random.randint(4, 8)
            x = random.randint(1, self.width - w - 1)
            y = random.randint(1, self.height - h - 1)

            new_room = pygame.Rect(x, y, w, h)

            # Проверка пересечения с существующими комнатами
            failed = False
            for room in self.rooms:
                if new_room.colliderect(room):
                    failed = True
                    break

            if not failed:
                self.create_room(new_room)
                self.rooms.append(new_room)

        # Соединяем комнаты коридорами
        for i in range(len(self.rooms) - 1):
            self.create_corridor(self.rooms[i], self.rooms[i + 1])

        return self.map, self.rooms

    def create_room(self, room):
        """Создание комнаты"""
        for y in range(room.top, room.bottom):
            for x in range(room.left, room.right):
                self.map[y][x] = TileType.FLOOR

    def create_corridor(self, room1, room2):
        """Создание коридора между комнатами"""
        x1, y1 = room1.center
        x2, y2 = room2.center

        # Горизонтальный коридор
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= y1 < self.height and 0 <= x < self.width:
                self.map[y1][x] = TileType.FLOOR

        # Вертикальный коридор
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 <= y < self.height and 0 <= x2 < self.width:
                self.map[y][x2] = TileType.FLOOR


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("⚔️ Dungeon Roguelike")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 18)
        self.font_large = pygame.font.Font(None, 48)

        self.running = True
        self.game_over = False
        self.dungeon_level = 1
        self.messages = []

        self.init_game()

    def init_game(self):
        """Инициализация новой игры"""
        self.game_over = False
        self.dungeon_level = 1
        self.messages = []
        self.generate_level()
        self.add_message("Добро пожаловать в подземелье!", GREEN)

    def generate_level(self):
        """Генерация нового уровня"""
        generator = DungeonGenerator(MAP_WIDTH, MAP_HEIGHT)
        self.map, rooms = generator.generate()

        # Размещение игрока
        start_room = rooms[0]
        player_x, player_y = start_room.center

        if hasattr(self, 'player') and self.player:
            # Сохраняем статы игрока при переходе на новый уровень
            old_player = self.player
            self.player = Entity(player_x, player_y, EntityType.PLAYER, "Герой", old_player.level)
            self.player.hp = old_player.hp
            self.player.mp = old_player.mp
            self.player.max_hp = old_player.max_hp
            self.player.max_mp = old_player.max_mp
            self.player.attack = old_player.attack
            self.player.defense = old_player.defense
            self.player.exp = old_player.exp
            self.player.exp_to_level = old_player.exp_to_level
            self.player.gold = old_player.gold
            self.player.inventory = old_player.inventory
        else:
            self.player = Entity(player_x, player_y, EntityType.PLAYER, "Герой")

        # Размещение лестницы
        end_room = rooms[-1]
        stairs_x, stairs_y = end_room.center
        self.stairs = Entity(stairs_x, stairs_y, EntityType.STAIRS, "Лестница вниз")

        # Размещение врагов и предметов
        self.enemies = []
        self.items = []

        for room in rooms[1:-1]:  # Не в первой и последней комнате
            # Враги
            if random.random() < 0.7:
                x = random.randint(room.left + 1, room.right - 2)
                y = random.randint(room.top + 1, room.bottom - 2)

                enemy_type = self.get_random_enemy_type()
                enemy_name = self.get_enemy_name(enemy_type)
                enemy = Entity(x, y, enemy_type, enemy_name, self.dungeon_level)
                self.enemies.append(enemy)

            # Сундуки с предметами
            if random.random() < 0.4:
                x = random.randint(room.left + 1, room.right - 2)
                y = random.randint(room.top + 1, room.bottom - 2)

                item_type = random.choice([
                    EntityType.POTION_SMALL,
                    EntityType.POTION_HEALTH,
                    EntityType.POTION_MANA,
                    EntityType.TREASURE
                ])
                item_name = self.get_item_name(item_type)
                item = Entity(x, y, item_type, item_name)
                self.items.append(item)

    def get_random_enemy_type(self):
        """Случайный тип врага в зависимости от уровня"""
        if self.dungeon_level <= 2:
            return random.choice([EntityType.SLIME, EntityType.GOBLIN])
        elif self.dungeon_level <= 5:
            return random.choice([EntityType.SLIME, EntityType.GOBLIN, EntityType.ORC])
        elif self.dungeon_level <= 8:
            return random.choice([EntityType.GOBLIN, EntityType.ORC, EntityType.TROLL, EntityType.GHOST])
        else:
            return random.choice([EntityType.ORC, EntityType.TROLL, EntityType.GHOST, EntityType.DRAGON])

    def get_enemy_name(self, enemy_type):
        """Получение имени врага"""
        names = {
            EntityType.SLIME: "Слайм",
            EntityType.GOBLIN: "Гоблин",
            EntityType.ORC: "Орк",
            EntityType.TROLL: "Тролль",
            EntityType.GHOST: "Призрак",
            EntityType.DRAGON: "Дракон"
        }
        return names.get(enemy_type, "Враг")

    def get_item_name(self, item_type):
        """Получение имени предмета"""
        names = {
            EntityType.POTION_SMALL: "Малое зелье здоровья",
            EntityType.POTION_HEALTH: "Зелье здоровья",
            EntityType.POTION_MANA: "Зелье маны",
            EntityType.TREASURE: "Сокровище"
        }
        return names.get(item_type, "Предмет")

    def add_message(self, text, color=WHITE):
        """Добавление сообщения в лог"""
        self.messages.append((text, color))
        if len(self.messages) > 5:
            self.messages.pop(0)

    def handle_input(self):
        """Обработка ввода"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.init_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                else:
                    dx, dy = 0, 0

                    if event.key in [pygame.K_w, pygame.K_UP]:
                        dy = -1
                    elif event.key in [pygame.K_s, pygame.K_DOWN]:
                        dy = 1
                    elif event.key in [pygame.K_a, pygame.K_LEFT]:
                        dx = -1
                    elif event.key in [pygame.K_d, pygame.K_RIGHT]:
                        dx = 1
                    elif event.key == pygame.K_e:
                        self.pick_up_item()
                        return
                    elif event.key == pygame.K_SPACE:
                        self.enemy_turn()
                        return
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                        return
                    elif pygame.K_1 <= event.key <= pygame.K_9:
                        slot = event.key - pygame.K_1
                        self.use_item(slot)
                        return

                    if dx != 0 or dy != 0:
                        self.move_player(dx, dy)

    def move_player(self, dx, dy):
        """Движение игрока"""
        new_x = self.player.x + dx
        new_y = self.player.y + dy

        # Проверка границ
        if not (0 <= new_x < MAP_WIDTH and 0 <= new_y < MAP_HEIGHT):
            return

        # Проверка стен
        if self.map[new_y][new_x] == TileType.WALL:
            return

        # Проверка врагов
        for enemy in self.enemies:
            if enemy.x == new_x and enemy.y == new_y:
                self.attack_enemy(enemy)
                self.enemy_turn()
                return

        # Проверка лестницы
        if self.stairs.x == new_x and self.stairs.y == new_y:
            self.dungeon_level += 1
            self.add_message(f"Вы спускаетесь на уровень {self.dungeon_level}!", YELLOW)
            self.generate_level()
            return

        # Движение
        self.player.x = new_x
        self.player.y = new_y

        # Ход врагов
        self.enemy_turn()

    def attack_enemy(self, enemy):
        """Атака врага"""
        damage = max(1, self.player.attack - enemy.defense)
        enemy.hp -= damage

        self.add_message(f"Вы атакуете {enemy.name} и наносите {damage} урона!", YELLOW)

        if enemy.hp <= 0:
            self.add_message(f"Вы убили {enemy.name}!", GREEN)
            exp_gain = enemy.level * 10
            self.player.exp += exp_gain
            self.add_message(f"+{exp_gain} опыта!", BLUE)

            # Проверка повышения уровня
            if self.player.exp >= self.player.exp_to_level:
                self.player.level_up()
                self.add_message(f"УРОВЕНЬ ПОВЫШЕН! Теперь уровень {self.player.level}!", GREEN)

            self.enemies.remove(enemy)

    def enemy_turn(self):
        """Ход врагов"""
        for enemy in self.enemies[:]:
            # Проверка расстояния до игрока
            distance = abs(enemy.x - self.player.x) + abs(enemy.y - self.player.y)

            if distance <= 6:  # Дальность обнаружения
                # Движение к игроку
                dx = 0 if enemy.x == self.player.x else (1 if self.player.x > enemy.x else -1)
                dy = 0 if enemy.y == self.player.y else (1 if self.player.y > enemy.y else -1)

                new_x = enemy.x + dx
                new_y = enemy.y + dy

                # Проверка атаки игрока
                if new_x == self.player.x and new_y == self.player.y:
                    damage = max(1, enemy.attack - self.player.defense)
                    self.player.hp -= damage
                    self.add_message(f"{enemy.name} атакует вас и наносит {damage} урона!", RED)

                    if self.player.hp <= 0:
                        self.game_over = True
                        self.add_message("ВЫ ПОГИБЛИ!", RED)
                    continue

                # Проверка можно ли идти
                if (0 <= new_x < MAP_WIDTH and 0 <= new_y < MAP_HEIGHT and
                        self.map[new_y][new_x] != TileType.WALL):
                    # Проверка других врагов
                    blocked = False
                    for other in self.enemies:
                        if other != enemy and other.x == new_x and other.y == new_y:
                            blocked = True
                            break

                    if not blocked:
                        enemy.x = new_x
                        enemy.y = new_y

    def pick_up_item(self):
        """Подбор предмета"""
        for item in self.items[:]:
            if item.x == self.player.x and item.y == self.player.y:
                if item.type == EntityType.TREASURE:
                    gold = random.randint(10, 50)
                    self.player.gold += gold
                    self.add_message(f"Вы нашли {gold} золота!", YELLOW)
                else:
                    if len(self.player.inventory) < 9:
                        self.player.inventory.append(item.type)
                        self.add_message(f"Вы подобрали {item.name}!", GREEN)
                    else:
                        self.add_message("Инвентарь полон!", RED)
                        return

                self.items.remove(item)
                self.enemy_turn()
                return

        self.add_message("Здесь нечего подбирать!", GRAY)

    def use_item(self, slot):
        """Использование предмета из инвентаря"""
        if slot >= len(self.player.inventory):
            return

        item_type = self.player.inventory[slot]

        if item_type == EntityType.POTION_SMALL:
            heal = 30
            self.player.hp = min(self.player.max_hp, self.player.hp + heal)
            self.add_message(f"Вы восстановили {heal} HP!", GREEN)
        elif item_type == EntityType.POTION_HEALTH:
            heal = 50
            self.player.hp = min(self.player.max_hp, self.player.hp + heal)
            self.add_message(f"Вы восстановили {heal} HP!", GREEN)
        elif item_type == EntityType.POTION_MANA:
            mana = 30
            self.player.mp = min(self.player.max_mp, self.player.mp + mana)
            self.add_message(f"Вы восстановили {mana} MP!", BLUE)

        self.player.inventory.pop(slot)
        self.enemy_turn()

    def draw(self):
        """Отрисовка игры"""
        self.screen.fill(BLACK)

        # Отрисовка карты
        camera_x = self.player.x - MAP_WIDTH // 2
        camera_y = self.player.y - MAP_HEIGHT // 2

        for y in range(MAP_HEIGHT):
            for x in range(MAP_WIDTH):
                screen_x = (x - camera_x) * TILE_SIZE
                screen_y = (y - camera_y) * TILE_SIZE

                if not (0 <= screen_x < MAP_WIDTH * TILE_SIZE and 0 <= screen_y < MAP_HEIGHT * TILE_SIZE):
                    continue

                # Fog of war (видимость в радиусе 7)
                distance = abs(x - self.player.x) + abs(y - self.player.y)
                if distance > 7:
                    continue

                tile = self.map[y][x]

                if tile == TileType.WALL:
                    pygame.draw.rect(self.screen, DARK_GRAY, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                elif tile == TileType.FLOOR:
                    pygame.draw.rect(self.screen, BROWN, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))

        # Отрисовка лестницы
        if abs(self.stairs.x - self.player.x) + abs(self.stairs.y - self.player.y) <= 7:
            screen_x = (self.stairs.x - camera_x) * TILE_SIZE
            screen_y = (self.stairs.y - camera_y) * TILE_SIZE
            pygame.draw.rect(self.screen, WHITE, (screen_x + 8, screen_y + 8, 16, 16))

        # Отрисовка предметов
        for item in self.items:
            if abs(item.x - self.player.x) + abs(item.y - self.player.y) <= 7:
                screen_x = (item.x - camera_x) * TILE_SIZE
                screen_y = (item.y - camera_y) * TILE_SIZE

                if item.type == EntityType.POTION_SMALL:
                    color = GREEN
                elif item.type == EntityType.POTION_HEALTH:
                    color = RED
                elif item.type == EntityType.POTION_MANA:
                    color = BLUE
                else:
                    color = YELLOW

                pygame.draw.circle(self.screen, color, (screen_x + 16, screen_y + 16), 8)

        # Отрисовка врагов
        for enemy in self.enemies:
            if abs(enemy.x - self.player.x) + abs(enemy.y - self.player.y) <= 7:
                screen_x = (enemy.x - camera_x) * TILE_SIZE
                screen_y = (enemy.y - camera_y) * TILE_SIZE

                if enemy.type == EntityType.SLIME:
                    color = GREEN
                elif enemy.type == EntityType.GOBLIN:
                    color = DARK_GREEN
                elif enemy.type == EntityType.ORC:
                    color = RED
                elif enemy.type == EntityType.TROLL:
                    color = ORANGE
                elif enemy.type == EntityType.GHOST:
                    color = BLUE
                else:  # DRAGON
                    color = PURPLE

                pygame.draw.circle(self.screen, color, (screen_x + 16, screen_y + 16), 12)

        # Отрисовка игрока
        screen_x = (self.player.x - camera_x) * TILE_SIZE
        screen_y = (self.player.y - camera_y) * TILE_SIZE
        pygame.draw.circle(self.screen, YELLOW, (screen_x + 16, screen_y + 16), 14)

        # UI панель справа
        ui_x = MAP_WIDTH * TILE_SIZE + 20
        ui_y = 20

        # Характеристики
        stats_text = [
            f"⚔️ Уровень: {self.player.level}",
            f"❤️ HP: {self.player.hp}/{self.player.max_hp}",
            f"💙 MP: {self.player.mp}/{self.player.max_mp}",
            f"⚔️ ATK: {self.player.attack}",
            f"🛡️ DEF: {self.player.defense}",
            f"⭐ EXP: {self.player.exp}/{self.player.exp_to_level}",
            f"💰 Золото: {self.player.gold}",
            f"🗺️ Этаж: {self.dungeon_level}"
        ]

        for i, text in enumerate(stats_text):
            surface = self.font.render(text, True, WHITE)
            self.screen.blit(surface, (ui_x, ui_y + i * 30))

        # HP бар
        hp_bar_width = 200
        hp_bar_height = 20
        hp_ratio = self.player.hp / self.player.max_hp
        pygame.draw.rect(self.screen, RED, (ui_x, ui_y + 250, hp_bar_width, hp_bar_height))
        pygame.draw.rect(self.screen, GREEN, (ui_x, ui_y + 250, hp_bar_width * hp_ratio, hp_bar_height))
        pygame.draw.rect(self.screen, WHITE, (ui_x, ui_y + 250, hp_bar_width, hp_bar_height), 2)

        # Инвентарь
        inv_y = ui_y + 300
        inv_text = self.font.render("🎒 Инвентарь:", True, WHITE)
        self.screen.blit(inv_text, (ui_x, inv_y))

        for i, item_type in enumerate(self.player.inventory):
            item_name = self.get_item_name(item_type)
            text = self.font_small.render(f"{i + 1}. {item_name}", True, WHITE)
            self.screen.blit(text, (ui_x, inv_y + 30 + i * 25))

        # Сообщения
        msg_y = SCREEN_HEIGHT - 150
        for i, (text, color) in enumerate(self.messages):
            surface = self.font_small.render(text, True, color)
            self.screen.blit(surface, (20, msg_y + i * 25))

        # Game Over экран
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))

            game_over_text = self.font_large.render("ВЫ ПОГИБЛИ!", True, RED)
            rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(game_over_text, rect)

            stats_text = self.font.render(
                f"Уровень: {self.player.level} | Этаж: {self.dungeon_level} | Золото: {self.player.gold}",
                True, WHITE
            )
            rect = stats_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(stats_text, rect)

            restart_text = self.font.render("Нажмите R для новой игры или ESC для выхода", True, YELLOW)
            rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(restart_text, rect)

        pygame.display.flip()

    def run(self):
        """Главный игровой цикл"""
        while self.running:
            self.handle_input()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()