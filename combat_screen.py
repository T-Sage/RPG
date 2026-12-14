import pygame
import overworld
import combat_engine
from settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    DISPLAY_TILE_SIZE,
    SOURCE_TILE_SIZE,
    ENEMY_SPRITE_SIZE,
    ENEMY_SPRITE_DIR,
)

MOVE_KEYS = {
        pygame.K_UP: "up",
        pygame.K_DOWN: "down",
        pygame.K_LEFT: "left",
        pygame.K_RIGHT: "right"
}


class Combat:
    CELL = DISPLAY_TILE_SIZE
    GRID_COLS = combat_engine.GRID_WIDTH
    GRID_ROWS = combat_engine.GRID_HEIGHT
    GRID_OFFSET = (
        (SCREEN_WIDTH - GRID_COLS * CELL) // 2,
        (SCREEN_HEIGHT - GRID_ROWS * CELL) // 2,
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

        self.phase = "char"  # "char", "action", or "target"
        self.cursor = 0
        self.selected = None
        self.message = ""
        self.actions = ["Attack", "Defend", "Move"]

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

        for member in encounter.party:
            member.turn = True
            member.defend = False
        self.phase = "char"
        self.selected = None
        self.cursor = self.first_index(encounter.party, self.can_act)
        self.message = "Select a character."

    @staticmethod
    def can_act(character):
        return character.alive and character.turn

    @staticmethod
    def is_alive(character):
        return character.alive

    def first_index(self, items, ok):
        for i, item in enumerate(items):
            if ok(item):
                return i
        return 0

    def move_cursor(self, delta, items, ok=None):
        """Moves the cursor up/down, wrapping, and skipping items where ok() is False."""
        for _ in range(len(items)):
            self.cursor = (self.cursor + delta) % len(items)
            if ok is None or ok(items[self.cursor]):
                return

    def back_to_char(self):
        self.phase = "char"
        self.cursor = self.first_index(self.encounter.party, self.can_act)

    def handle_event(self, event):
        if self.encounter is None or event.type != pygame.KEYDOWN:
            return

        party = self.encounter.party
        enemies = self.encounter.enemies
        delta = {pygame.K_UP: -1, pygame.K_DOWN: 1}.get(event.key, 0)

        if self.phase == "char":
            if delta:
                self.move_cursor(delta, party, self.can_act)
            elif event.key == pygame.K_RETURN:
                character = party[self.cursor]
                if not character.alive:
                    self.message = f"{character.name} is dead!"
                elif not character.turn:
                    self.message = f"{character.name} has already acted this round."
                else:
                    self.selected = character
                    self.phase = "action"
                    self.cursor = 0
                    self.message = ""

        elif self.phase == "action":
            if delta:
                self.cursor = (self.cursor + delta) % len(self.actions)
            elif event.key == pygame.K_BACKSPACE:
                self.back_to_char()
            elif event.key == pygame.K_RETURN:
                choice = self.actions[self.cursor]
                if choice == "Attack":
                    self.phase = "target"
                    self.cursor = self.first_index(enemies, self.is_alive)
                    self.message = "Select a target."
                elif choice == "Defend":
                    combat_engine.defend(self.selected)
                    self.message = f"{self.selected.name} is defending!"
                    self.back_to_char()
                elif choice == "Move":
                    self.phase = "move"
                    self.message = "Use the arrow keys to move."

        elif self.phase == "target":
            if delta:
                self.move_cursor(delta, enemies, self.is_alive)
            elif event.key == pygame.K_BACKSPACE:
                self.phase = "action"
                self.cursor = 0
                self.message = ""
            elif event.key == pygame.K_RETURN:
                target = enemies[self.cursor]
                before = target.hp
                combat_engine.attack(self.selected, target, True)
                damage = before - target.hp
                if damage > 0:
                    self.message = f"{self.selected.name} hit {target.name} for {damage}."
                else:
                    self.message = f"{self.selected.name} missed {target.name}."
                # removes dead enemies from the grid
                combat_engine.update_combatants(self.encounter)
                self.back_to_char()

        elif self.phase == "move":
            if event.key in MOVE_KEYS:
                self.message = combat_engine.move(
                    self.selected, self.encounter, MOVE_KEYS[event.key]
                )
            elif event.key in (pygame.K_RETURN, pygame.K_BACKSPACE):
                self.phase = "action"
                self.cursor = self.actions.index("Move")
                self.message = ""

    def draw_hp_row(self, name, hp, max_hp, x, y, width, highlight=False):
        if highlight:
            pygame.draw.rect(
                self.screen, (255, 215, 0), (x - 8, y - 3, width + 16, 30), 2
            )

        alive = hp > 0
        color = (235, 235, 235) if alive else (110, 110, 110)

        self.screen.blit(self.font.render(name, True, color), (x, y))

        bar_x = x + 230
        bar_w = width - 230 - 100
        ratio = max(0, hp) / max_hp if max_hp else 0
        pygame.draw.rect(self.screen, (60, 20, 20), (bar_x, y + 4, bar_w, 16))
        pygame.draw.rect(
            self.screen, (60, 180, 80), (bar_x, y + 4, int(bar_w * ratio), 16)
        )
        pygame.draw.rect(self.screen, (140, 140, 140), (bar_x, y + 4, bar_w, 16), 1)

        hp_text = self.font.render(f"{max(0, hp)}/{max_hp}", True, color)
        self.screen.blit(hp_text, (bar_x + bar_w + 10, y))

    def draw_status(self):
        row_height = 40
        top = self.PANEL_TOP + 20
        half = SCREEN_WIDTH // 2

        for i, enemy in enumerate(self.encounter.enemies):
            self.draw_hp_row(
                enemy.name, enemy.hp, enemy.max_hp,
                40, top + i * row_height, half - 80,
                self.phase == "target" and i == self.cursor,
            )

        for i, member in enumerate(self.encounter.party):
            self.draw_hp_row(
                member.name, member.hp, member.max_hp,
                half + 40, top + i * row_height, half - 80,
                self.phase == "char" and i == self.cursor,
            )

    def outline(self, character, color):
        row, col = self.encounter.positions[character]
        ox, oy = self.GRID_OFFSET
        rect = pygame.Rect(
            ox + col * self.CELL, oy + row * self.CELL, self.CELL, self.CELL
        )
        pygame.draw.rect(self.screen, color, rect, 3)

    def draw_action_menu(self):
        overlay = pygame.Surface((SCREEN_WIDTH, self.PANEL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 15, 20, 245))
        self.screen.blit(overlay, (0, self.PANEL_TOP))

        title = self.font.render(
            f"{self.selected.name}: choose an action", True, (255, 215, 0)
        )
        self.screen.blit(title, (40, self.PANEL_TOP + 15))

        for i, action in enumerate(self.actions):
            y = self.PANEL_TOP + 55 + i * 40
            chosen = i == self.cursor
            color = (255, 215, 0) if chosen else (235, 235, 235)
            label = self.font.render(("> " if chosen else "   ") + action, True, color)
            self.screen.blit(label, (60, y))

    def run(self):
        self.screen.fill((20, 20, 28))
        if self.encounter is None:
            return

        # grid and characters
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

        # bottom panel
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

        if self.phase == "action":
            self.draw_action_menu()

        if self.message:
            text = self.font.render(self.message, True, (255, 255, 255))
            bg = text.get_rect(topleft=(20, self.PANEL_TOP - 36)).inflate(16, 8)
            pygame.draw.rect(self.screen, (15, 15, 20), bg)
            self.screen.blit(text, (bg.x + 8, bg.y + 4))
