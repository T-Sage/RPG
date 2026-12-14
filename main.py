import pygame
import sys
import overworld
import optionsmenu
import townmenu
import demon_menu
import locations
import combat_engine

SCREEN_WIDTH = 1520
SCREEN_HEIGHT = 820
DISPLAY_TILE_SIZE = 48
WORLD_TILE_ASSET_PATH = "assets/OverworldTileset.png"
PLAYER_CHAR_ASSETS = "assets/Sprites/PlayerCharacter.png"
MENU_BG_PATH = "assets/PlacementSample.png"
SOURCE_TILE_SIZE = 16

PLAYER_ANIMATION_SPEED = 100  # milliseconds per frame
PLAYER_MOVEMENT_SPEED = 150  # milliseconds per tile
PLAYER_FRAME_COUNT = 8

ENEMY_SPRITE_SIZE = DISPLAY_TILE_SIZE
ENEMY_SPRITE_DIR = "assets/Monsters/"

dt = 0

party = overworld.party
inventory = overworld.user_inventory


def cut_tile(tileset, column, row):
    rect = pygame.Rect(
        column * SOURCE_TILE_SIZE,
        row * SOURCE_TILE_SIZE,
        SOURCE_TILE_SIZE,
        SOURCE_TILE_SIZE,
    )
    tile = tileset.subsurface(rect).copy()
    return pygame.transform.scale(tile, (DISPLAY_TILE_SIZE, DISPLAY_TILE_SIZE))


def load_player_spritesheet(path):
    spritesheet = pygame.image.load(path).convert_alpha()

    animations = {"s": [], "w": [], "n": [], "e": []}

    for column in range(24):
        rect = pygame.Rect(
            column * SOURCE_TILE_SIZE, 0, SOURCE_TILE_SIZE, SOURCE_TILE_SIZE
        )

        frame = spritesheet.subsurface(rect).copy()
        frame = pygame.transform.scale(frame, (DISPLAY_TILE_SIZE, DISPLAY_TILE_SIZE))

        if column < 8:
            animations["s"].append(frame)
        elif column < 16:
            animations["w"].append(frame)
        else:
            animations["n"].append(frame)

    animations["e"] = [
        pygame.transform.flip(frame, True, False) for frame in animations["w"]
    ]

    return animations


def draw_overworld(screen, tiles, player_image=None):
    player_x = overworld.player_x_coordinate
    player_y = overworld.player_y_coordinate

    world_width = overworld.OVERWORLD_WIDTH * DISPLAY_TILE_SIZE
    world_height = overworld.OVERWORLD_HEIGHT * DISPLAY_TILE_SIZE

    camera_x = player_x * DISPLAY_TILE_SIZE + DISPLAY_TILE_SIZE // 2 - SCREEN_WIDTH // 2
    camera_y = (
        player_y * DISPLAY_TILE_SIZE + DISPLAY_TILE_SIZE // 2 - SCREEN_HEIGHT // 2
    )

    camera_x = max(0, min(camera_x, world_width - SCREEN_WIDTH))
    camera_y = max(0, min(camera_y, world_height - SCREEN_HEIGHT))

    start_x = camera_x // DISPLAY_TILE_SIZE
    start_y = camera_y // DISPLAY_TILE_SIZE
    end_x = min(
        overworld.OVERWORLD_WIDTH,
        (camera_x + SCREEN_WIDTH) // DISPLAY_TILE_SIZE + 1,
    )
    end_y = min(
        overworld.OVERWORLD_HEIGHT,
        (camera_y + SCREEN_HEIGHT) // DISPLAY_TILE_SIZE + 1,
    )

    for map_y in range(start_y, end_y):
        for map_x in range(start_x, end_x):
            location = overworld.overworldMap[map_y][map_x]
            tile = tiles.get(location.identifier) if location is not None else None

            screen_x = map_x * DISPLAY_TILE_SIZE - camera_x
            screen_y = map_y * DISPLAY_TILE_SIZE - camera_y

            if tile is not None:
                screen.blit(tile, (screen_x, screen_y))

    player_screen_x = player_x * DISPLAY_TILE_SIZE - camera_x
    player_screen_y = player_y * DISPLAY_TILE_SIZE - camera_y

    if player_image:
        screen.blit(player_image, (player_screen_x, player_screen_y))
    else:
        pygame.draw.rect(
            screen,
            (70, 130, 240),
            (player_screen_x, player_screen_y, DISPLAY_TILE_SIZE, DISPLAY_TILE_SIZE),
        )


class PlayerAnimation:
    def __init__(self, animations):
        self.animations = animations
        self.direction = "s"
        self.current_frame = 0
        self.animation_timer = 0

    def update(self, dt, moving):
        if not moving:
            self.current_frame = 0
            self.animation_timer = 0
            return

        self.animation_timer += dt

        if self.animation_timer >= PLAYER_ANIMATION_SPEED:
            self.animation_timer -= PLAYER_ANIMATION_SPEED
            self.current_frame = (self.current_frame + 1) % PLAYER_FRAME_COUNT

    def set_direction(self, direction):
        if self.direction != direction:
            self.direction = direction
            self.current_frame = 0
            self.animation_timer = 0

    def get_image(self):
        return self.animations[self.direction][self.current_frame]


class GameStateManager:
    def __init__(self, current_state):
        self.current_state = current_state

    def get_state(self):
        return self.current_state

    def set_state(self, state):
        self.current_state = state


class MainMenu:
    def __init__(self, screen, game_state_manager):
        self.screen = screen
        self.game_state_manager = game_state_manager

        # Load and scale background image
        try:
            raw_bg = pygame.image.load(MENU_BG_PATH).convert()
            self.background = pygame.transform.scale(
                raw_bg, (SCREEN_WIDTH, SCREEN_HEIGHT)
            )
        except FileNotFoundError:
            raw_bg = pygame.image.load("PlacementSample.png").convert()
            self.background = pygame.transform.scale(
                raw_bg, (SCREEN_WIDTH, SCREEN_HEIGHT)
            )

        # Fonts
        self.title_font = pygame.font.SysFont("georgia", 96, bold=True)
        self.menu_font = pygame.font.SysFont("georgia", 48, bold=True)
        self.hint_font = pygame.font.SysFont("arial", 24)

        # Difficulty settings (maps 1-5 to monster_creation.py difficulty_multiplier)
        self.difficulties = [
            ("Very Easy", 1),
            ("Easy", 2),
            ("Normal", 3),
            ("Hard", 4),
            ("Nightmare", 5),
        ]
        self.diff_index = 2  # Defaults to Normal (3)
        overworld.game_difficulty = self.get_difficulty_level()

        # Menu navigation state
        self.selected_option = 0  # 0: Play, 1: Difficulty, 2: Quit
        self.button_rects = []

    def get_difficulty_level(self):
        return self.difficulties[self.diff_index][1]

    def cycle_difficulty(self, direction=1):
        self.diff_index = (self.diff_index + direction) % len(self.difficulties)
        overworld.game_difficulty = self.get_difficulty_level()

    def handle_event(self, event):
        mouse_pos = pygame.mouse.get_pos()

        # Mouse hover detection
        if event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.button_rects):
                if rect.collidepoint(mouse_pos):
                    self.selected_option = i

        # Mouse click detection
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.button_rects):
                if rect.collidepoint(mouse_pos):
                    self.selected_option = i
                    self.trigger_option()

        # Keyboard navigation
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_option = (self.selected_option - 1) % 3
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_option = (self.selected_option + 1) % 3
            elif self.selected_option == 1 and event.key in (pygame.K_LEFT, pygame.K_a):
                self.cycle_difficulty(-1)
            elif self.selected_option == 1 and event.key in (
                pygame.K_RIGHT,
                pygame.K_d,
            ):
                self.cycle_difficulty(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.trigger_option()

    def trigger_option(self):
        if self.selected_option == 0:  # PLAY
            overworld.game_difficulty = self.get_difficulty_level()
            self.game_state_manager.set_state("overworld")
        elif self.selected_option == 1:  # DIFFICULTY
            self.cycle_difficulty(1)
        elif self.selected_option == 2:  # QUIT
            pygame.quit()
            sys.exit()

    def draw_button(self, text, center_y, is_selected):
        btn_width, btn_height = 760, 75
        rect = pygame.Rect(0, 0, btn_width, btn_height)
        rect.center = (SCREEN_WIDTH // 2, center_y)

        # Semi-transparent dark panel for readability over PlacementSample.png
        panel = pygame.Surface((btn_width, btn_height), pygame.SRCALPHA)
        if is_selected:
            panel.fill((30, 30, 40, 220))
            border_color = (255, 215, 0)  # Gold highlight
            text_color = (255, 215, 0)
        else:
            panel.fill((15, 15, 20, 170))
            border_color = (140, 140, 140)
            text_color = (235, 235, 235)

        self.screen.blit(panel, rect.topleft)
        pygame.draw.rect(self.screen, border_color, rect, width=3, border_radius=10)

        text_surf = self.menu_font.render(text, True, text_color)
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)

        return rect

    def run(self):
        self.screen.blit(self.background, (0, 0))

        # Slight dark overlay across the screen so UI pops cleanly
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 75))
        self.screen.blit(overlay, (0, 0))

        # Menu options
        diff_name = self.difficulties[self.diff_index][0]
        options = ["PLAY", f"DIFFICULTY: < {diff_name} >", "QUIT"]

        start_y = SCREEN_HEIGHT // 2 + 60
        spacing = 105
        self.button_rects = []

        for i, label in enumerate(options):
            rect = self.draw_button(
                label, start_y + i * spacing, i == self.selected_option
            )
            self.button_rects.append(rect)


class Overworld:
    movement_timer = 0
    last_direction = None

    key_directions = {
        pygame.K_UP: "n",
        pygame.K_RIGHT: "e",
        pygame.K_DOWN: "s",
        pygame.K_LEFT: "w",
    }

    def __init__(self, screen, game_state_manager, tiles, player):
        self.screen = screen
        self.game_state_manager = game_state_manager
        self.tiles = tiles
        self.player = player
        self.combat_state = None

    def start_combat(self):
        enemies = overworld.start_encounter(
                overworld.player_x_coordinate, overworld.player_y_coordinate
        )
        if enemies:
            self.combat_state.start(enemies)
            self.game_state_manager.set_state("combat")

    def run(self):
        # All overworld behavior is defined here
        # Check keyboard input
        keys = pygame.key.get_pressed()

        direction = next(
            (direction for key, direction in self.key_directions.items() if keys[key]),
            None,
        )

        moving = direction is not None

        # Handle movement
        if moving:
            self.player.set_direction(direction)

            if direction != self.last_direction:
                self.movement_timer = 0

                message = overworld.move(direction)
                if (
                    overworld.player_x_coordinate == locations.LOCATIONDICT["town"][0]
                    and overworld.player_y_coordinate
                    == locations.LOCATIONDICT["town"][1]
                ):
                    self.game_state_manager.set_state("town menu")
                elif (
                    overworld.player_x_coordinate == locations.LOCATIONDICT["demon"][0]
                    and overworld.player_y_coordinate
                    == locations.LOCATIONDICT["demon"][1]
                ):
                    self.game_state_manager.set_state("demon menu")
                elif not message and overworld.check_tile_event() == "combat":
                    self.start_combat()


                if message:
                    print(message)

                self.last_direction = direction

            else:
                self.movement_timer += dt

                if self.movement_timer >= PLAYER_MOVEMENT_SPEED:
                    self.movement_timer -= PLAYER_MOVEMENT_SPEED

                    message = overworld.move(direction)
                    if (
                        overworld.player_x_coordinate
                        == locations.LOCATIONDICT["town"][0]
                        and overworld.player_y_coordinate
                        == locations.LOCATIONDICT["town"][1]
                    ):
                        self.game_state_manager.set_state("town menu")
                    elif (
                        overworld.player_x_coordinate
                        == locations.LOCATIONDICT["demon"][0]
                        and overworld.player_y_coordinate
                        == locations.LOCATIONDICT["demon"][1]
                    ):
                        self.game_state_manager.set_state("demon menu")
                    elif not message and overworld.check_tile_event() == "combat":
                        self.start_combat()

                    if message:
                        print(message)

        else:
            self.movement_timer = 0
            self.last_direction = None

        # Update player animation
        self.player.update(dt, moving)

        # Draw everything
        self.screen.fill((0, 0, 0))

        draw_overworld(self.screen, self.tiles, self.player.get_image())


class Combat:
    CELL = DISPLAY_TILE_SIZE
    GRID_COLS = combat_engine.GRID_WIDTH
    GRID_ROWS = combat_engine.GRID_HEIGHT
    GRID_OFFSET = (
            (SCREEN_WIDTH - GRID_COLS * CELL) // 2,
            (SCREEN_HEIGHT - GRID_ROWS * CELL) // 2 
    )
    PANEL_HEIGHT = 200
    PANEL_TOP = SCREEN_HEIGHT - PANEL_HEIGHT

    def __init__(self, screen, game_state_manager, tiles, player_animations):
        self.screen = screen
        self.game_state_manager = game_state_manager
        self.encounter = None
        self.font = pygame.font.SysFont("arial", 22, bold=True)
        self.enemy_sprites = {}
        self.floor_tile = tiles["plains"]
        self.barrier_tile = tiles["mountain"]
        self.party_sprite = player_animations["w"][0]

    def get_enemy_sprite(self, enemy):
        number = getattr(enemy, "sprite_id", None)
        if number is None:
            return None
        if number not in self.enemy_sprites:
            name = f"Monster_{number:02d}"
            path = f"{ENEMY_SPRITE_DIR}{name}/{name.lower()}_sheet.png"
            try:
                sheet = pygame.image.load(path).convert_alpha()
                frame = sheet.subsurface(
                        pygame.Rect(0, 0, SOURCE_TILE_SIZE, SOURCE_TILE_SIZE)
                ).copy()
                self.enemy_sprites[number] = pygame.transform.scale(
                    frame, (ENEMY_SPRITE_SIZE, ENEMY_SPRITE_SIZE)
                )
            except (FileNotFoundError, pygame.error):
                print(f"Missing enemy sprite: {path}")
                self.enemy_sprites[number] = None
        return self.enemy_sprites[number]
    
    def start(self, enemies):
        encounter = combat_engine.Encounter(overworld.party, enemies, {}, {})
        combat_engine.enumerate_enemies(encounter.enemies)
        encounter.positions = combat_engine.generate_starting_positions(
            encounter.party, encounter.enemies
        )
        encounter.battle_grid = combat_engine.generate_battle_grid(encounter)
        combat_engine.update_combatants(encounter)
        self.encounter = encounter

    def draw_hp_row(self, name, hp, max_hp, x, y, width):
        alive = hp > 0
        color = (235, 235, 235) if alive else (110, 110, 110)

        self.screen.blit(self.font.render(name, True, color), (x, y))

        bar_x = x + 230
        bar_w = width - 230 - 100
        ratio = max(0, hp) / max_hp if max_hp else 0
        pygame.draw.rect(self.screen, (60, 20, 20), (bar_x, y + 4, bar_w, 16))
        pygame.draw.rect(self.screen, (60, 180, 80), (bar_x, y + 4, int(bar_w * ratio), 16))
        pygame.draw.rect(self.screen, (140, 140, 140), (bar_x, y + 4, bar_w, 16), 1)

        hp_text = self.font.render(f"{max(0, hp)}/{max_hp}", True, color)
        self.screen.blit(hp_text, (bar_x + bar_w + 10, y))

    def draw_status(self):
        row_height = 40
        top = self.PANEL_TOP + 20
        half = SCREEN_WIDTH // 2

        for i, member in enumerate(self.encounter.party):
            self.draw_hp_row(member.name, member.hp, member.max_hp,
                             half + 40, top + i * row_height, half - 80)

        for i, enemy in enumerate(self.encounter.enemies):
            self.draw_hp_row(enemy.name, enemy.hp, enemy.max_hp,
                             40, top + i * row_height, half - 80)

    def run(self):
        self.screen.fill((20, 20, 28))
        if self.encounter is None:
            return

        ox, oy = self.GRID_OFFSET
        for r, row in enumerate(self.encounter.battle_grid):
            for c, tile in enumerate(row):
                rect = pygame.Rect(
                    ox + c * self.CELL, oy + r * self.CELL, self.CELL, self.CELL
                )

                texture = self.barrier_tile if tile.nostep else self.floor_tile
                self.screen.blit(texture, rect.topleft)

                occupant = tile.occupant
                if occupant is None:
                    continue

                if occupant in self.encounter.party:
                    self.screen.blit(self.party_sprite, rect.topleft)
                else:
                    sprite = self.get_enemy_sprite(occupant)
                    if sprite is not None:
                        self.screen.blit(sprite, rect.topleft)
                    else:
                        pygame.draw.rect(
                            self.screen, (200, 60, 60), rect.inflate(-6, -6)
                        )

        panel = pygame.Surface((SCREEN_WIDTH, self.PANEL_HEIGHT), pygame.SRCALPHA)
        panel.fill((15, 15, 20, 220))
        self.screen.blit(panel, (0, self.PANEL_TOP))
        pygame.draw.line(
            self.screen,
            (140, 140, 140),
            (0, self.PANEL_TOP),
            (SCREEN_WIDTH, self.PANEL_TOP),
            2,
        )
        self.draw_status()


def main():
    global dt

    pygame.init()
    pygame.display.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("RPG Adventure")

    overworld.setupMap()

    tileset = pygame.image.load(WORLD_TILE_ASSET_PATH).convert_alpha()

    tile_positions = {
        "forest": (4, 2),
        "plains": (3, 1),
        "mountain": (6, 2),
        "ocean": (1, 5),
        "desert": (3, 0),
    }

    tiles = {
        name: cut_tile(tileset, column, row)
        for name, (column, row) in tile_positions.items()
    }

    player_animations = load_player_spritesheet(PLAYER_CHAR_ASSETS)
    player = PlayerAnimation(player_animations)

    clock = pygame.time.Clock()
    running = True

    game_state_manager = GameStateManager("main menu")
    main_menu_state = MainMenu(screen, game_state_manager)
    overworld_state = Overworld(screen, game_state_manager, tiles, player)
    combat_state = Combat(screen, game_state_manager, tiles, player_animations)
    overworld_state.combat_state = combat_state
    option_menu_state = optionsmenu.OptionsMenu(
        screen, game_state_manager, party, inventory
    )
    town_menu_state = townmenu.TownMenu(screen, game_state_manager, party, inventory)
    demon_menu_state = demon_menu.DemonMenu(
        screen, game_state_manager, party, inventory
    )

    states = {
        "main menu": main_menu_state,
        "overworld": overworld_state,
        "combat": combat_state,
        "option menu": option_menu_state,
        "town menu": town_menu_state,
        "demon menu": demon_menu_state,
    }

    while running:
        dt = clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                continue

            current_state = game_state_manager.get_state()

            if current_state == "main menu":
                main_menu_state.handle_event(event)

            elif current_state == "overworld":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game_state_manager.set_state("option menu")

            elif current_state == 'combat':
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game_state_manager.set_state('overworld')

            elif current_state == "option menu":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game_state_manager.set_state("overworld")
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if optionsmenu.party_button.collidepoint(event.pos):
                        optionsmenu.options_state_manager.set_state("party screen")
                    elif optionsmenu.item_button.collidepoint(event.pos):
                        optionsmenu.options_state_manager.set_state("item screen")

            elif current_state == "town menu":
                town_menu_state.handle_event(event)

            elif current_state == "demon menu":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if demon_menu.exit_button.collidepoint(event.pos):
                        game_state_manager.set_state("overworld")

        if not running:
            break

        states[game_state_manager.get_state()].run()
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
