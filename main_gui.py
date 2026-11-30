import pygame
import sys
import random
from overworldTemplate import overworldTemplate
from items import Items, use_item
from locations import locations
from character_creation import Fighter, Wizard, Rogue, Cleric
import monster_creation
import combat_engine as ce

# --- PYGAME SETUP ---
pygame.init()
TILE_SIZE = 64
VISION_X = 5
VISION_Y = 3
VIEW_COLS = VISION_X * 2 + 1
VIEW_ROWS = VISION_Y * 2 + 1
MAP_W = VIEW_COLS * TILE_SIZE
MAP_H = VIEW_ROWS * TILE_SIZE
SIDE_PANEL_W = 380
HUD_HEIGHT = 170
SCREEN_W = MAP_W + SIDE_PANEL_W
SCREEN_H = MAP_H + HUD_HEIGHT

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption("Python RPG")
pygame.event.pump()
clock = pygame.time.Clock()
FONT = pygame.font.SysFont("consolas", 16)
FONT_BOLD = pygame.font.SysFont("consolas", 18, bold=True)

OVERWORLD_HEIGHT = 50
OVERWORLD_WIDTH = 50

TILE_COLORS = {
    "o": (30, 100, 200),
    "p": (110, 190, 90), 
    "f": (34, 120, 50),
    "d": (220, 200, 120),
    "m": (130, 130, 130),
    "T": (200, 140, 60),
}

# --- GAME STATE ---
overworldMap = []
player_x = 20
player_y = 16
party = [Fighter(), Wizard(), Rogue(), Cleric()]
gold = 100
inventory = [[3, Items.POTION], [2, Items.ANTIDOTE], [3, Items.BANDAGE]]

game_state = "OVERWORLD"  # OVERWORLD, TOWN, INVENTORY, COMBAT
log_lines = ["Use WASD/Arrows to move.", "[I] Inventory  [F] Fight  [Q] Quit"]
menu_idx = 0
sub_idx = 0
town_mode = "MENU"        # MENU, BUY, SELL
inv_mode = "ITEM"         # ITEM, TARGET
current_town = None

# Combat state variables
encounter = None
possible_drops = []
combat_phase = "SELECT_CHAR"  # SELECT_CHAR, SELECT_ACTION, MOVE_CHAR, SELECT_TARGET, ENEMY_TURN
active_char = None
enemy_turn_index = 0
enemy_action_timer = 0
ENEMY_ACTION_DELAY = 700  # milliseconds between each enemy's action


def log(msg):
    log_lines.append(msg)
    if len(log_lines) > 6:
        log_lines.pop(0)


def setup_map():
    char_map = {'o': 0, 'p': 1, 'f': 2, 'd': 3, 'm': 4, 'T': 8}
    for row in overworldTemplate:
        overworldMap.append([locations[char_map.get(c, 0)] for c in row])


def add_item(item_enum, qty=1):
    for entry in inventory:
        if entry[1] == item_enum:
            entry[0] += qty
            return
    inventory.append([qty, item_enum])


def move_overworld(dx, dy):
    global player_x, player_y, game_state, current_town, town_mode, menu_idx
    nx, ny = player_x + dx, player_y + dy
    if not (VISION_X <= nx < OVERWORLD_WIDTH - VISION_X and VISION_Y <= ny < OVERWORLD_HEIGHT - VISION_Y):
        log("Cannot enter the ocean.")
        return

    player_x, player_y = nx, ny
    tile = overworldMap[player_y][player_x]
    if tile.location_type == "town":
        current_town = tile
        town_mode = "MENU"
        menu_idx = 0
        game_state = "TOWN"
        log(f"Entered {tile.identifier}!")
    elif tile.location_type == "geography":
        log(f"Entered {tile.identifier}.")
        if random.randint(1, 5) == 5:
            start_combat()


def start_combat():
    global game_state, encounter, possible_drops, combat_phase, menu_idx
    zone_index = overworldMap[player_y][player_x].index
    if not (1 <= zone_index <= 4):
        log("No enemies to fight here.")
        return

    enemies = monster_creation.enemy_creation(zone_index, 1, 1)
    ce.enumerate_enemies(enemies)
    positions = ce.generate_starting_positions(party, enemies)

    possible_drops = []
    for e in enemies:
        possible_drops.extend(e.item_drops)

    for c in party:
        c.turn = c.alive
        c.defend = False
        c.moves_left = c.move_range

    encounter = ce.Encounter(party, enemies, positions)
    combat_phase = "SELECT_CHAR"
    menu_idx = 0
    game_state = "COMBAT"
    log("Ambush! Select a character.")


def finish_player_action():
    global combat_phase, menu_idx, game_state, enemy_turn_index, enemy_action_timer
    if all(not e.alive for e in encounter.enemies):
        encounter.win = True
        encounter.complete = True
        if possible_drops:
            drop = random.choice(possible_drops)
            add_item(drop, 1)
            log(f"Victory! Found 1 {drop.value.name}!")
        else:
            log("Victory!")
        game_state = "OVERWORLD"
        return

    if all((not c.turn) or (not c.alive) for c in encounter.party):
        combat_phase = "ENEMY_TURN"
        enemy_turn_index = 0
        enemy_action_timer = pygame.time.get_ticks()
        log("Enemy turn...")
        return

    combat_phase = "SELECT_CHAR"
    menu_idx = 0


# --- DRAWING HELPERS ---
def draw_text(text, x, y, color=(240, 240, 240), bold=False):
    surf = (FONT_BOLD if bold else FONT).render(text, True, color)
    screen.blit(surf, (x, y))


def draw_overworld():
    for i in range(VIEW_ROWS):
        for j in range(VIEW_COLS):
            tile = overworldMap[player_y - VISION_Y + i][player_x - VISION_X + j]
            color = TILE_COLORS.get(tile.displayChar, (180, 180, 180))
            rect = (j * TILE_SIZE, i * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, (20, 20, 20), rect, 1)

    cx = VISION_X * TILE_SIZE + TILE_SIZE // 2
    cy = VISION_Y * TILE_SIZE + TILE_SIZE // 2
    pygame.draw.circle(screen, (220, 50, 50), (cx, cy), TILE_SIZE // 3)
    tw, th = FONT_BOLD.size("P")
    draw_text("P", cx - tw // 2, cy - th // 2, (255, 255, 255), bold=True)


def draw_combat():
    cell_w = MAP_W / ce.GRID_WIDTH
    cell_h = MAP_H / ce.GRID_HEIGHT

    attacker_pos = None
    atk_range = 1
    if combat_phase == "SELECT_TARGET" and active_char is not None:
        attacker_pos = encounter.positions[active_char]
        atk_range = getattr(active_char, "attack_range", 1)

    for r in range(ce.GRID_HEIGHT):
        y1 = round(r * cell_h)
        y2 = round((r + 1) * cell_h)
        for c in range(ce.GRID_WIDTH):
            x1 = round(c * cell_w)
            x2 = round((c + 1) * cell_w)
            rect = (x1, y1, x2 - x1, y2 - y1)

            is_alt = (r + c) % 2 == 1
            tile_color = (42, 52, 42) if is_alt else (48, 58, 48)
            if attacker_pos is not None and 0 < ce.grid_distance(attacker_pos, (r, c)) <= atk_range:
                tile_color = (78, 72, 46) if is_alt else (86, 80, 50)

            pygame.draw.rect(screen, tile_color, rect)
            pygame.draw.rect(screen, (30, 35, 30), rect, 1)

    for unit in encounter.party + encounter.enemies:
        if unit.alive:
            r, c = encounter.positions[unit]
            is_ally = unit in encounter.party
            color = (70, 150, 255) if is_ally else (220, 70, 70)
            cx = round((c + 0.5) * cell_w)
            cy = round((r + 0.5) * cell_h)
            radius = int(min(cell_w, cell_h) * 0.44)
            pygame.draw.circle(screen, color, (cx, cy), radius)
            pygame.draw.circle(screen, (255, 255, 255), (cx, cy), radius, 1)
            tw, th = FONT_BOLD.size(unit.char)
            draw_text(unit.char, cx - tw // 2, cy - th // 2, (255, 255, 255), bold=True)


def draw_side_panel():
    panel_x = MAP_W
    pygame.draw.rect(screen, (28, 30, 38), (panel_x, 0, SIDE_PANEL_W, MAP_H))
    pygame.draw.line(screen, (90, 95, 110), (panel_x, 0), (panel_x, MAP_H), 2)
    x = panel_x + 18

    if game_state == "OVERWORLD":
        tile = overworldMap[player_y][player_x]
        draw_text(f"Location: {tile.identifier.title()}", x, 16, (255, 215, 0), bold=True)
        draw_text(f"Coords: ({player_x}, {player_y})", x, 42)
        draw_text("Controls:", x, 85, (150, 200, 255), bold=True)
        draw_text("WASD / Arrows : Move", x, 110)
        draw_text("I             : Inventory", x, 134)
        draw_text("F             : Trigger Fight", x, 158)
        draw_text("F11           : Toggle Fullscreen", x, 182)
        draw_text("Q             : Quit Game", x, 206)

    elif game_state == "INVENTORY":
        draw_text("INVENTORY (ESC to close)", x, 16, (150, 200, 255), bold=True)
        if not inventory:
            draw_text("Empty", x, 50)
        elif inv_mode == "ITEM":
            for i, entry in enumerate(inventory):
                prefix = "> " if i == menu_idx else "  "
                draw_text(f"{prefix}{entry[1].value.name} x{entry[0]}", x, 50 + i * 24)
        elif inv_mode == "TARGET":
            draw_text("Use on which party member?", x, 46, (255, 220, 120))
            for i, char in enumerate(party):
                prefix = "> " if i == sub_idx else "  "
                draw_text(f"{prefix}{char.name} ({char.hp}/{char.max_hp})", x, 76 + i * 24)

    elif game_state == "TOWN":
        draw_text(f"{current_town.identifier.upper()}", x, 16, (255, 215, 0), bold=True)
        if town_mode == "MENU":
            opts = ["Buy Items", "Sell Items", "Rest at Inn", "Leave Town"]
            for i, opt in enumerate(opts):
                prefix = "> " if i == menu_idx else "  "
                draw_text(f"{prefix}{opt}", x, 55 + i * 28)
        elif town_mode == "BUY":
            draw_text("BUY (Enter = Buy, ESC = Back)", x, 46, (150, 220, 150))
            for i, item in enumerate(current_town.items_for_sale):
                prefix = "> " if i == menu_idx else "  "
                draw_text(f"{prefix}{item.value.name} ({item.value.value}g)", x, 76 + i * 26)
        elif town_mode == "SELL":
            draw_text("SELL (Enter = Sell, ESC = Back)", x, 46, (255, 180, 120))
            for i, entry in enumerate(inventory):
                prefix = "> " if i == menu_idx else "  "
                draw_text(f"{prefix}{entry[1].value.name} x{entry[0]} ({entry[1].value.value}g)", x, 76 + i * 26)

    elif game_state == "COMBAT":
        draw_text("ENEMIES", x, 12, (255, 100, 100), bold=True)
        for i, e in enumerate(encounter.enemies):
            hp_txt = f"{e.hp}/{e.max_hp}" if e.alive else "DEAD"
            in_rng = ""
            if combat_phase == "SELECT_TARGET" and e.alive and active_char is not None:
                in_rng = " [IN RANGE]" if ce.in_attack_range(active_char, e, encounter) else " [FAR]"
            prefix = "> " if (combat_phase == "SELECT_TARGET" and i == sub_idx) else "  "
            draw_text(f"{prefix}{e.name}: {hp_txt}{in_rng}", x, 36 + i * 22)

        y_off = 145
        if combat_phase == "SELECT_CHAR":
            draw_text("SELECT CHARACTER:", x, y_off, (150, 200, 255), bold=True)
            for i, c in enumerate(encounter.party):
                status = f"Ready ({c.moves_left}mv)" if (c.alive and c.turn) else ("Dead" if not c.alive else "Done")
                prefix = "> " if i == menu_idx else "  "
                draw_text(f"{prefix}{c.name} [{status}]", x, y_off + 26 + i * 24)
        elif combat_phase == "SELECT_ACTION":
            atk_rng = getattr(active_char, "attack_range", 1)
            draw_text(f"{active_char.name.upper()} ACTION:", x, y_off, (255, 220, 120), bold=True)
            actions = [
                f"Attack (Range {atk_rng})",
                "Defend",
                f"Move ({active_char.moves_left} left)",
                "Back",
            ]
            for i, act in enumerate(actions):
                prefix = "> " if i == sub_idx else "  "
                draw_text(f"{prefix}{act}", x, y_off + 26 + i * 24)
        elif combat_phase == "MOVE_CHAR":
            draw_text(f"MOVE {active_char.name.upper()}:", x, y_off, (120, 255, 180), bold=True)
            draw_text(f"Moves left: {active_char.moves_left}/{active_char.move_range}", x, y_off + 26, (255, 220, 120))
            draw_text("WASD / Arrows : Step 1 tile", x, y_off + 52)
            draw_text("Enter / ESC   : Done moving", x, y_off + 76)
        elif combat_phase == "SELECT_TARGET":
            atk_rng = getattr(active_char, "attack_range", 1)
            draw_text(f"SELECT TARGET (Range {atk_rng}):", x, y_off, (255, 140, 140), bold=True)
            draw_text("Enter: Attack  |  ESC: Back", x, y_off + 26)
        elif combat_phase == "ENEMY_TURN":
            draw_text("ENEMY TURN IN PROGRESS...", x, y_off, (255, 120, 120), bold=True)
            if enemy_turn_index < len(encounter.enemies):
                draw_text(f"Acting: {encounter.enemies[enemy_turn_index].name}", x, y_off + 28)


def draw_hud():
    pygame.draw.rect(screen, (20, 20, 26), (0, MAP_H, SCREEN_W, HUD_HEIGHT))
    pygame.draw.line(screen, (90, 95, 110), (0, MAP_H), (SCREEN_W, MAP_H), 2)

    draw_text(f"GOLD: {gold}", 18, MAP_H + 12, (255, 215, 0), bold=True)
    for i, c in enumerate(party):
        col = (100, 240, 120) if c.alive else (140, 140, 140)
        draw_text(f"{c.name}: {max(0, c.hp)}/{c.max_hp} HP (AC {c.ac})", 18, MAP_H + 40 + i * 26, col)

    divider_x = 380
    pygame.draw.line(screen, (70, 75, 90), (divider_x, MAP_H + 8), (divider_x, SCREEN_H - 8), 1)
    for i, line in enumerate(log_lines):
        draw_text(line, divider_x + 18, MAP_H + 12 + i * 24, (230, 230, 230))


# --- MAIN LOOP ---
setup_map()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            elif event.key == pygame.K_q:
                pygame.quit()
                sys.exit()

            # 1. OVERWORLD INPUT
            if game_state == "OVERWORLD":
                if event.key in (pygame.K_w, pygame.K_UP):
                    move_overworld(0, -1)
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    move_overworld(0, 1)
                elif event.key in (pygame.K_a, pygame.K_LEFT):
                    move_overworld(-1, 0)
                elif event.key in (pygame.K_d, pygame.K_RIGHT):
                    move_overworld(1, 0)
                elif event.key == pygame.K_f:
                    start_combat()
                elif event.key == pygame.K_i:
                    menu_idx = 0
                    inv_mode = "ITEM"
                    game_state = "INVENTORY"

            # 2. INVENTORY INPUT
            elif game_state == "INVENTORY":
                if inv_mode == "ITEM":
                    if event.key == pygame.K_ESCAPE:
                        game_state = "OVERWORLD"
                    elif event.key == pygame.K_UP and inventory:
                        menu_idx = (menu_idx - 1) % len(inventory)
                    elif event.key == pygame.K_DOWN and inventory:
                        menu_idx = (menu_idx + 1) % len(inventory)
                    elif event.key == pygame.K_RETURN and inventory:
                        inv_mode = "TARGET"
                        sub_idx = 0
                elif inv_mode == "TARGET":
                    if event.key == pygame.K_ESCAPE:
                        inv_mode = "ITEM"
                    elif event.key == pygame.K_UP:
                        sub_idx = (sub_idx - 1) % len(party)
                    elif event.key == pygame.K_DOWN:
                        sub_idx = (sub_idx + 1) % len(party)
                    elif event.key == pygame.K_RETURN:
                        item_enum = inventory[menu_idx][1]
                        target_char = party[sub_idx]
                        old_hp = target_char.hp
                        if use_item(item_enum, target_char):
                            inventory[menu_idx][0] -= 1
                            log(f"Healed {target_char.name} for {target_char.hp - old_hp} HP.")
                            if inventory[menu_idx][0] <= 0:
                                inventory.pop(menu_idx)
                                menu_idx = max(0, menu_idx - 1)
                        else:
                            log(f"{item_enum.value.name} cannot be used yet.")
                        inv_mode = "ITEM"

            # 3. TOWN INPUT
            elif game_state == "TOWN":
                if town_mode == "MENU":
                    if event.key == pygame.K_UP:
                        menu_idx = (menu_idx - 1) % 4
                    elif event.key == pygame.K_DOWN:
                        menu_idx = (menu_idx + 1) % 4
                    elif event.key == pygame.K_ESCAPE:
                        game_state = "OVERWORLD"
                        log("You leave the town.")
                    elif event.key == pygame.K_RETURN:
                        if menu_idx == 0:
                            town_mode = "BUY"
                            menu_idx = 0
                        elif menu_idx == 1:
                            town_mode = "SELL"
                            menu_idx = 0
                        elif menu_idx == 2:
                            for c in party:
                                c.hp = c.max_hp
                                c.alive = True
                            log("Rested at inn. Party restored!")
                        elif menu_idx == 3:
                            game_state = "OVERWORLD"
                            log("You leave the town.")
                elif town_mode == "BUY":
                    shop = current_town.items_for_sale
                    if event.key == pygame.K_ESCAPE:
                        town_mode = "MENU"
                        menu_idx = 0
                    elif event.key == pygame.K_UP and shop:
                        menu_idx = (menu_idx - 1) % len(shop)
                    elif event.key == pygame.K_DOWN and shop:
                        menu_idx = (menu_idx + 1) % len(shop)
                    elif event.key == pygame.K_RETURN and shop:
                        chosen = shop[menu_idx]
                        if gold >= chosen.value.value:
                            gold -= chosen.value.value
                            add_item(chosen, 1)
                            log(f"Bought {chosen.value.name}.")
                        else:
                            log("Not enough gold!")
                elif town_mode == "SELL":
                    if event.key == pygame.K_ESCAPE:
                        town_mode = "MENU"
                        menu_idx = 0
                    elif event.key == pygame.K_UP and inventory:
                        menu_idx = (menu_idx - 1) % len(inventory)
                    elif event.key == pygame.K_DOWN and inventory:
                        menu_idx = (menu_idx + 1) % len(inventory)
                    elif event.key == pygame.K_RETURN and inventory:
                        entry = inventory[menu_idx]
                        gold += entry[1].value.value
                        entry[0] -= 1
                        log(f"Sold {entry[1].value.name}.")
                        if entry[0] <= 0:
                            inventory.pop(menu_idx)
                            menu_idx = max(0, menu_idx - 1)

            # 4. COMBAT INPUT
            elif game_state == "COMBAT":
                if combat_phase == "SELECT_CHAR":
                    if event.key == pygame.K_UP:
                        menu_idx = (menu_idx - 1) % len(encounter.party)
                    elif event.key == pygame.K_DOWN:
                        menu_idx = (menu_idx + 1) % len(encounter.party)
                    elif event.key == pygame.K_RETURN:
                        cand = encounter.party[menu_idx]
                        if cand.alive and cand.turn:
                            active_char = cand
                            sub_idx = 0
                            combat_phase = "SELECT_ACTION"
                        else:
                            log(f"{cand.name} cannot act right now.")

                elif combat_phase == "SELECT_ACTION":
                    if event.key == pygame.K_UP:
                        sub_idx = (sub_idx - 1) % 4
                    elif event.key == pygame.K_DOWN:
                        sub_idx = (sub_idx + 1) % 4
                    elif event.key == pygame.K_ESCAPE or (event.key == pygame.K_RETURN and sub_idx == 3):
                        combat_phase = "SELECT_CHAR"
                    elif event.key == pygame.K_RETURN:
                        if sub_idx == 0:    # Attack
                            sub_idx = 0
                            combat_phase = "SELECT_TARGET"
                        elif sub_idx == 1:  # Defend
                            ce.defend(active_char)
                            log(f"{active_char.name} is defending!")
                            finish_player_action()
                        elif sub_idx == 2:  # Move
                            if active_char.moves_left > 0:
                                combat_phase = "MOVE_CHAR"
                            else:
                                log(f"{active_char.name} has no moves left!")

                elif combat_phase == "MOVE_CHAR":
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                        combat_phase = "SELECT_ACTION"
                        sub_idx = 0
                    else:
                        dr, dc = 0, 0
                        if event.key in (pygame.K_w, pygame.K_UP):
                            dr = -1
                        elif event.key in (pygame.K_s, pygame.K_DOWN):
                            dr = 1
                        elif event.key in (pygame.K_a, pygame.K_LEFT):
                            dc = -1
                        elif event.key in (pygame.K_d, pygame.K_RIGHT):
                            dc = 1

                        if (dr, dc) != (0, 0):
                            if active_char.moves_left <= 0:
                                log(f"{active_char.name} has no moves left!")
                                combat_phase = "SELECT_ACTION"
                                sub_idx = 0
                            else:
                                r, c = encounter.positions[active_char]
                                nr, nc = r + dr, c + dc
                                occupied = {
                                    tuple(pos) for u, pos in encounter.positions.items() if u.alive
                                }
                                if 0 <= nr < ce.GRID_HEIGHT and 0 <= nc < ce.GRID_WIDTH and (nr, nc) not in occupied:
                                    encounter.positions[active_char] = (nr, nc)
                                    active_char.moves_left -= 1
                                    log(f"{active_char.name} moved ({active_char.moves_left} moves left).")
                                    if active_char.moves_left == 0:
                                        combat_phase = "SELECT_ACTION"
                                        sub_idx = 0
                                else:
                                    log("Blocked or out of bounds!")

                elif combat_phase == "SELECT_TARGET":
                    if event.key == pygame.K_ESCAPE:
                        combat_phase = "SELECT_ACTION"
                        sub_idx = 0
                    elif event.key == pygame.K_UP:
                        sub_idx = (sub_idx - 1) % len(encounter.enemies)
                    elif event.key == pygame.K_DOWN:
                        sub_idx = (sub_idx + 1) % len(encounter.enemies)
                    elif event.key == pygame.K_RETURN:
                        target = encounter.enemies[sub_idx]
                        if not target.alive:
                            log(f"{target.name} is already dead!")
                        elif not ce.in_attack_range(active_char, target, encounter):
                            atk_rng = getattr(active_char, "attack_range", 1)
                            log(f"Out of range! (Range: {atk_rng} tiles)")
                        else:
                            old_hp = target.hp
                            ce.attack(active_char, target)
                            dmg = old_hp - target.hp
                            if dmg > 0:
                                log(f"{active_char.name} hits {target.name} for {dmg} dmg!")
                            else:
                                log(f"{active_char.name} misses {target.name}!")
                            finish_player_action()

    # --- STEP THROUGH ENEMY ACTIONS WITH DELAY ---
    if game_state == "COMBAT" and combat_phase == "ENEMY_TURN":
        now = pygame.time.get_ticks()
        if now - enemy_action_timer >= ENEMY_ACTION_DELAY:
            while enemy_turn_index < len(encounter.enemies) and not encounter.enemies[enemy_turn_index].alive:
                enemy_turn_index += 1

            if enemy_turn_index < len(encounter.enemies):
                enemy = encounter.enemies[enemy_turn_index]
                for line in ce.enemy_single_step_gui(enemy, encounter):
                    log(line)
                enemy_turn_index += 1
                enemy_action_timer = now

                if all(not c.alive for c in encounter.party):
                    log("Party defeated! Game Over.")
                    game_state = "OVERWORLD"
            else:
                for c in encounter.party:
                    c.turn = True
                    c.defend = False
                    if hasattr(c, "move_range"):
                        c.moves_left = c.move_range
                for e in encounter.enemies:
                    e.turn = True
                    e.defend = False
                combat_phase = "SELECT_CHAR"
                menu_idx = 0
                log("Your turn! Select a character.")

    screen.fill((15, 15, 20))
    if game_state == "COMBAT":
        draw_combat()
    else:
        draw_overworld()

    draw_side_panel()
    draw_hud()
    pygame.display.flip()
    clock.tick(60)