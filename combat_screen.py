import pygame
import overworld
import combat_engine
import quest_flags
from items import use_item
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

BACK_KEYS = [pygame.K_ESCAPE]

CHAR_SPRITE_COORDS = {
    "Fighter": ("CHAR_01.png", 7, 0),
    "Rogue": ("CHAR_01.png", 2, 4),
    "Cleric": ("CHAR_02.png", 1, 0),
    "Wizard": ("CHAR_03.png", 10, 4),
}


class Combat:
    CELL = DISPLAY_TILE_SIZE
    GRID_COLS = combat_engine.GRID_WIDTH
    GRID_ROWS = combat_engine.GRID_HEIGHT
    GRID_OFFSET = (
        (SCREEN_WIDTH - GRID_COLS * CELL) // 2,
        (SCREEN_HEIGHT - GRID_ROWS * CELL) // 2,
    )
    PANEL_HEIGHT = 220
    PANEL_TOP = SCREEN_HEIGHT - PANEL_HEIGHT

    LOG_LINES = 5
    RESULT_TITLES = {"victory": "VICTORY", "defeat": "DEFEAT", "escaped": "ESCAPED"}

    def __init__(self, screen, game_state_manager, tiles, player_animations):
        self.screen = screen
        self.game_state_manager = game_state_manager
        self.encounter = None
        self.font = pygame.font.SysFont("arial", 22, bold=True)
        self.enemy_sprites = {}
        self.char_sprites = {}
        self._sheet_cache = {}
        self.floor_tile = tiles["plains"]
        self.barrier_tile = tiles["mountain"]
        self.party_sprite = player_animations["w"][0]
        self.load_character_sprites()

        self.phase = "char"  # "char", "action", or "target"
        self.cursor = 0
        self.selected = None
        self.message = ""
        self.actions = ["Attack", "Defend", "Move", "Use Item", "Cast Spell", "Flee"]
        self.item_choice = None
        self.spell_choice = None
        self.result = None
        self.title_font = pygame.font.SysFont("georgia", 72, bold=True)
        self.result_lines = []
        self.flag = None

        self.show_log = False
        self.log_scroll = 0

    def get_sheet(self, filename):
        if filename not in self._sheet_cache:
            path = f"assets/Sprites/{filename}"
            try:
                self._sheet_cache[filename] = pygame.image.load(path).convert_alpha()
            except (FileNotFoundError, pygame.error):
                print(f"Missing character sprite sheet: {path}")
                self._sheet_cache[filename] = None
        return self._sheet_cache[filename]

    def load_character_sprites(self):
        sprite_px = 48
        sprite_py = 64
        for class_name, (sheet_name, col, row) in CHAR_SPRITE_COORDS.items():
            sheet = self.get_sheet(sheet_name)
            if sheet is None:
                continue
            rect = pygame.Rect(col * sprite_px, row * sprite_py, sprite_px, sprite_py)
            try:
                frame = sheet.subsurface(rect).copy()
                self.char_sprites[class_name] = pygame.transform.scale(
                    frame, (self.CELL, self.CELL)
                )
            except ValueError:
                print(f"Invalid sprite rect {rect} for {class_name} in {sheet_name}")

    def get_party_sprite(self, character):
        class_name = type(character).__name__
        return self.char_sprites.get(class_name, self.party_sprite)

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

    def start(self, enemies, flag = None):
        self.flag = flag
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
            member.remaining_movement = member.total_movement
        self.phase = "char"
        self.selected = None
        self.cursor = self.first_index(encounter.party, self.can_act)
        self.message = "Select a character."
        self.show_log = False
        self.log_scroll = 0
        self.result = None
        self.result_lines = []
        combat_engine.combat_log.clear()

    @staticmethod
    def can_act(character):
        return character.alive and character.turn

    @staticmethod
    def usable_items():
        return [e for e in overworld.user_inventory.items if e[1].value.heal_amount > 0]

    def spell_targets(self):
        # returns (list of possible targets, function saying which are valid)
        if self.spell_choice == "Magic Missile":
            return self.encounter.enemies, self.is_alive
        if self.spell_choice == "Revive":
            return self.encounter.party, lambda c: not c.alive
        return self.encounter.party, self.is_alive

    @staticmethod
    def can_select(item):
        # selectable menu items
        return item == "log" or (item.alive and item.turn)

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
    
    def check_outcome(self):
        enemies = self.encounter.enemies
        party = self.encounter.party

        
        if all(not enemy.alive for enemy in enemies):
            lines = overworld.apply_victory_rewards(enemies)
            for line in lines:
                combat_engine.log(line)
            self.end_fight("victory", lines)
            return True

        
        if not any(character.alive for character in party):
            self.end_fight(
                "defeat",
                ["You have met your demise.", "Your party will be restored"]
            )
            return True

        return False

    def check_round_end(self):
        party = self.encounter.party
        if all(not character.turn or not character.alive for character in party):
            combat_engine.enemy_round(self.encounter)
            combat_engine.update_combatants(self.encounter)
            for character in party:
                character.defend = False
                character.remaining_movement = character.total_movement

    def after_action(self):
        if self.check_outcome():
            return
        self.check_round_end()
        if self.check_outcome():
            return
        self.back_to_char()

    def flee(self):
        # if fleeing is successful, trigger done
        if combat_engine.attempt_flee(self.encounter):
            self.end_fight("escaped", ["You fled the battle!"])
            return
        # on failed flee attempt, set everyone's turn flag to False
        for character in self.encounter.party:
            character.turn = False
        self.message = ""
        self.after_action()

    def end_fight(self, result, lines):
        if result == 'victory' and self.flag != None:
            quest_flags.QuestFlagManager.set_flag(self.flag, True)
        self.phase = "done"
        self.result = result
        self.result_lines = lines
        self.message = "" 

    def finish_fight(self):
        if self.result == "defeat":
            for character in self.encounter.party:
                character.hp = character.max_hp
                character.alive = True
            self.game_state_manager.set_state("main menu")
        else:
            self.game_state_manager.set_state("overworld")

    def handle_event(self, event):
        if self.encounter is None or event.type != pygame.KEYDOWN:
            return

        party = self.encounter.party
        enemies = self.encounter.enemies
        delta = {pygame.K_UP: -1, pygame.K_DOWN: 1}.get(event.key, 0)
        
        if self.show_log:
            max_scroll = max(0, len(combat_engine.combat_log) - self.LOG_LINES)
            if event.key == pygame.K_UP:
                self.log_scroll = min(self.log_scroll + 1, max_scroll)
            elif event.key == pygame.K_DOWN:
                self.log_scroll = max(self.log_scroll - 1, 0)
            elif event.key in BACK_KEYS:
                self.show_log = False
            return

        if self.phase == "char":
            if delta:
                self.move_cursor(delta, party + ["log"], self.can_select)
            elif event.key == pygame.K_RETURN:
                if self.cursor == len(party):
                    self.show_log = True
                    self.log_scroll = 0
                    return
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
            elif event.key in BACK_KEYS:
                self.back_to_char()
            elif event.key == pygame.K_RETURN:
                choice = self.actions[self.cursor]
                if choice == "Attack":
                    self.phase = "target"
                    self.cursor = self.first_index(enemies, self.is_alive)
                    self.message = "Select a target."
                elif choice == "Defend":
                    combat_engine.defend(self.selected)
                    combat_engine.log(f"{self.selected.name} is defending!")
                    self.message = ""
                    self.after_action()
                elif choice == "Move":
                    self.phase = "move"
                    self.message = "Use the arrow keys to move."
                elif choice == "Use Item":
                    if not self.usable_items():
                        self.message = "No usable items."
                    else:
                        self.phase = "item"
                        self.cursor = 0
                        self.message = ""
                elif choice == "Cast Spell":
                    if not getattr(self.selected, "spells", None):
                        self.message = f"{self.selected.name} has no spells."
                    else:
                        self.phase = "spell"
                        self.cursor = 0
                        self.message = ""
                elif choice == "Flee":
                    self.flee()

        elif self.phase == "target":
            if delta:
                self.move_cursor(delta, enemies, self.is_alive)
            elif event.key in BACK_KEYS:
                self.phase = "action"
                self.cursor = 0
                self.message = ""
            elif event.key == pygame.K_RETURN:
                target = enemies[self.cursor]
                before = target.hp
                if combat_engine.adjacent(self.selected,target,self.encounter) or self.selected.has_ranged_attack:
                    combat_engine.attack(self.selected, target, True)
                    damage = before - target.hp
                    combat_engine.update_combatants(self.encounter)
                    self.message = ""
                    self.after_action()
                else:
                    self.message = "attack not in range!"

        elif self.phase == "item":
            usable = self.usable_items()
            if delta and usable:
                self.cursor = (self.cursor + delta) % len(usable)
            elif event.key in BACK_KEYS:
                self.phase = "action"
                self.cursor = self.actions.index("Use Item")
                self.message = ""
            elif event.key == pygame.K_RETURN and usable:
                self.item_choice = usable[self.cursor]
                self.phase = "item_target"
                self.cursor = party.index(self.selected)
                self.message = "Select who to use it on."

        elif self.phase == "item_target":
            if delta:
                self.move_cursor(delta, party, self.is_alive)
            elif event.key in BACK_KEYS:
                self.phase = "item"
                self.cursor = self.usable_items().index(self.item_choice)
                self.message = ""
            elif event.key == pygame.K_RETURN:
                self.use_selected_item(party[self.cursor])

        elif self.phase == "spell":
            spells = self.selected.spells
            if delta:
                self.cursor = (self.cursor + delta) % len(spells)
            elif event.key in BACK_KEYS:
                self.phase = "action"
                self.cursor = self.actions.index("Cast Spell")
                self.message = ""
            elif event.key == pygame.K_RETURN:
                if self.selected.remaining_spell_slots <= 0:
                    self.message = "No spell slots left."
                else:
                    self.spell_choice = spells[self.cursor]
                    targets, ok = self.spell_targets()
                    self.phase = "spell_target"
                    self.cursor = self.first_index(targets, ok)
                    self.message = "Select a target."

        elif self.phase == "spell_target":
            targets, ok = self.spell_targets()
            if delta:
                self.move_cursor(delta, targets, ok)
            elif event.key in BACK_KEYS:
                self.phase = "spell"
                self.cursor = self.selected.spells.index(self.spell_choice)
                self.message = ""
            elif event.key == pygame.K_RETURN:
                target = targets[self.cursor]
                if not ok(target):
                    self.message = "Can't target that."
                else:
                    combat_engine.cast_spell(self.selected, self.spell_choice, target)
                    combat_engine.update_combatants(self.encounter)
                    self.message = ""
                    self.after_action()

        elif self.phase == "move":
            if event.key in MOVE_KEYS:
                if self.selected.remaining_movement > 0:
                    self.message = combat_engine.move(
                        self.selected, self.encounter, MOVE_KEYS[event.key]
                    )
                    if self.message == "":
                        self.selected.remaining_movement -= 1
                else:
                    self.message = f"{self.selected.name} cannot move any further."
            elif event.key in (pygame.K_RETURN, *BACK_KEYS):
                self.phase = "action"
                self.cursor = self.actions.index("Move")
                self.message = ""

        elif self.phase == "done":
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self.finish_fight()

    def use_selected_item(self, target):
        entry = self.item_choice
        if not use_item(entry[1], target, combat_engine.log):
            self.message = ""
            return
        entry[0] -= 1
        if entry[0] <= 0:
            overworld.user_inventory.items.remove(entry)
        self.selected.turn = False
        self.message = ""
        self.after_action()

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
        row_height = 34
        top = self.PANEL_TOP + 12
        half = SCREEN_WIDTH // 2

        for i, enemy in enumerate(self.encounter.enemies):
            self.draw_hp_row(
                enemy.name, enemy.hp, enemy.max_hp,
                40, top + i * row_height, half - 80,
                (self.phase == "target" or (self.phase == "spell_target" and self.spell_choice == "Magic Missile")) and i == self.cursor,
            )

        for i, member in enumerate(self.encounter.party):
            self.draw_hp_row(
                member.name, member.hp, member.max_hp,
                half + 40, top + i * row_height, half - 80,
                (self.phase in ("char", "item_target") or (self.phase == "spell_target" and self.spell_choice != "Magic Missile")) and i == self.cursor,
            )

        x = half + 40
        y = top + len(self.encounter.party) * row_height
        if self.phase == "char" and self.cursor == len(self.encounter.party):
            pygame.draw.rect(
                self.screen, (255, 215, 0), (x - 8, y - 3, half - 80 + 16, 30), 2
            )
        self.screen.blit(self.font.render("Log", True, (235, 235, 235)), (x, y))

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
            y = self.PANEL_TOP + 45 + i * 28
            chosen = i == self.cursor
            color = (255, 215, 0) if chosen else (235, 235, 235)
            label = self.font.render(("> " if chosen else "   ") + action, True, color)
            self.screen.blit(label, (60, y))

    def draw_item_menu(self):
        overlay = pygame.Surface((SCREEN_WIDTH, self.PANEL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 15, 20, 245))
        self.screen.blit(overlay, (0, self.PANEL_TOP))

        title = self.font.render("Choose an item", True, (255, 215, 0))
        self.screen.blit(title, (40, self.PANEL_TOP + 15))

        usable = self.usable_items()
        visible = 4
        start = max(0, min(self.cursor - visible + 1, len(usable) - visible))
        for row, i in enumerate(range(start, min(start + visible, len(usable)))):
            entry = usable[i]
            chosen = i == self.cursor
            color = (255, 215, 0) if chosen else (235, 235, 235)
            text = f"{entry[1].value.name} x{entry[0]}"
            label = self.font.render(("> " if chosen else "   ") + text, True, color)
            self.screen.blit(label, (60, self.PANEL_TOP + 45 + row * 34))

    def draw_spell_menu(self):
        overlay = pygame.Surface((SCREEN_WIDTH, self.PANEL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 15, 20, 245))
        self.screen.blit(overlay, (0, self.PANEL_TOP))

        slots = self.selected.remaining_spell_slots
        title = self.font.render(f"Choose a spell ({slots} slots left)", True, (255, 215, 0))
        self.screen.blit(title, (40, self.PANEL_TOP + 15))

        for i, spell in enumerate(self.selected.spells):
            chosen = i == self.cursor
            color = (255, 215, 0) if chosen else (235, 235, 235)
            label = self.font.render(("> " if chosen else "   ") + spell, True, color)
            self.screen.blit(label, (60, self.PANEL_TOP + 45 + i * 34))

    def draw_log_view(self):
        overlay = pygame.Surface((SCREEN_WIDTH, self.PANEL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 15, 20, 250))
        self.screen.blit(overlay, (0, self.PANEL_TOP))

        title = self.font.render("Combat Log:", True, (255, 215, 0))
        self.screen.blit(title, (40, self.PANEL_TOP + 10))

        log = combat_engine.combat_log
        end = len(log) - self.log_scroll
        lines = log[max(0, end - self.LOG_LINES):end]
        
        for i, line in enumerate(lines):
            text = self.font.render(line, True, (230, 230, 230))
            self.screen.blit(text, (40, self.PANEL_TOP + 44 + i * 28))

    def draw_result_overlay(self):
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        self.screen.blit(dim, (0, 0))

        box = pygame.Rect(0, 0, 900, 500)
        box.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        panel = pygame.Surface(box.size, pygame.SRCALPHA)
        panel.fill((15, 15, 20, 235))
        self.screen.blit(panel, box.topleft)
        pygame.draw.rect(self.screen, (255, 215, 0), box, width=3, border_radius=10)

        title = self.title_font.render(
            self.RESULT_TITLES[self.result], True, (255, 215, 0)
        )
        self.screen.blit(title, title.get_rect(midtop=(box.centerx, box.top + 30)))

        for i, line in enumerate(self.result_lines[:7]):
            text = self.font.render(line, True, (235, 235, 235))
            self.screen.blit(
                text, text.get_rect(midtop=(box.centerx, box.top + 150 + i * 32))
            )

        button = pygame.Rect(0, 0, 320, 60)
        button.midbottom = (box.centerx, box.bottom - 30)
        pygame.draw.rect(self.screen, (30, 30, 40), button, border_radius=10)
        pygame.draw.rect(self.screen, (255, 215, 0), button, width=3, border_radius=10)
        label = self.font.render("Continue", True, (255, 215, 0))
        self.screen.blit(label, label.get_rect(center=button.center))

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
                    self.screen.blit(self.get_party_sprite(occupant), rect.topleft)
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

        if self.show_log:
            self.draw_log_view()
        elif self.phase == "action":
            self.draw_action_menu()
        elif self.phase == "item":
            self.draw_item_menu()
        elif self.phase == "spell":
            self.draw_spell_menu()

        latest = combat_engine.combat_log[-1] if combat_engine.combat_log else ""
        shown = self.message or latest
        if shown:
            text = self.font.render(shown, True, (255, 255, 255))
            bg = text.get_rect(topleft=(20, self.PANEL_TOP - 36)).inflate(16, 8)
            pygame.draw.rect(self.screen, (15, 15, 20), bg)
            self.screen.blit(text, (bg.x + 8, bg.y + 4))

        if self.phase == "done":
            self.draw_result_overlay()
