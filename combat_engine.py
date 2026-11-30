import random
from collections import Counter
import time

horiz_char = "="
vert_char = "|"

CRITICAL_ROLL = 20

SELECT_SCREEN_WIDTH = 48
SELECT_SCREEN_HEIGHT = 6
SLCT_MIDPOINT = SELECT_SCREEN_WIDTH // 2

GROUND = "."

GRID_WIDTH = 24
GRID_HEIGHT = 11

MIDPOINT = GRID_WIDTH // 2

ENEMY_COL = (MIDPOINT - 4) - 1
PLAYER_COL = (MIDPOINT + 5) - 1
STARTFROM_ROW = 2
CHAR_SPACING = 2


def generate_starting_positions(party, enemies):
    positions = {}

    for i, character in enumerate(party):
        row = STARTFROM_ROW + i * CHAR_SPACING
        positions[character] = (row, PLAYER_COL)

    for i, enemy in enumerate(enemies):
        row = STARTFROM_ROW + i * CHAR_SPACING
        positions[enemy] = (row, ENEMY_COL)

    return positions


def print_battle_grid(encounter):
    battle_grid = [[GROUND for i in range(GRID_WIDTH)] for i in range(GRID_HEIGHT)]

    for character in encounter.party + encounter.enemies:
        if character.alive == True:
            row, col = encounter.positions[character]
            battle_grid[row][col] = character.char

    for row in battle_grid:
        print(" " + " ".join(row))


def print_selection_screen(encounter):
    select_grid = [[" " for i in range(SELECT_SCREEN_WIDTH)] for i in range(SELECT_SCREEN_HEIGHT)]
    
    enemy_name1 = encounter.enemies[0].name
    enemy_name2 = encounter.enemies[1].name
    enemy_name3 = encounter.enemies[2].name
    enemy_name4 = encounter.enemies[3].name

    select_grid[0][1:1 + len(enemy_name1)] = list(enemy_name1)
    select_grid[1][1:1 + len(enemy_name2)] = list(enemy_name2)
    select_grid[2][1:1 + len(enemy_name3)] = list(enemy_name3)
    select_grid[3][1:1 + len(enemy_name4)] = list(enemy_name4)

    e1_hp_str = "hp: " + str(encounter.enemies[0].hp)
    e2_hp_str = "hp: " + str(encounter.enemies[1].hp)
    e3_hp_str = "hp: " + str(encounter.enemies[2].hp)
    e4_hp_str = "hp: " + str(encounter.enemies[3].hp)

    enemy_hp_offset = SLCT_MIDPOINT - 9
    select_grid[0][enemy_hp_offset:enemy_hp_offset + len(e1_hp_str)] = list(e1_hp_str)
    select_grid[1][enemy_hp_offset:enemy_hp_offset + len(e2_hp_str)] = list(e2_hp_str)
    select_grid[2][enemy_hp_offset:enemy_hp_offset + len(e3_hp_str)] = list(e3_hp_str)
    select_grid[3][enemy_hp_offset:enemy_hp_offset + len(e4_hp_str)] = list(e4_hp_str)

    ally_name1 = encounter.party[0].name
    ally_name2 = encounter.party[1].name
    ally_name3 = encounter.party[2].name
    ally_name4 = encounter.party[3].name

    rightside_offset = SLCT_MIDPOINT + 2
    select_grid[0][rightside_offset:rightside_offset + len(ally_name1)] = list(ally_name1)
    select_grid[1][rightside_offset:rightside_offset + len(ally_name2)] = list(ally_name2)
    select_grid[2][rightside_offset:rightside_offset + len(ally_name3)] = list(ally_name3)
    select_grid[3][rightside_offset:rightside_offset + len(ally_name4)] = list(ally_name4)

    p1_hp_str = "hp: " + str(encounter.party[0].hp)
    p2_hp_str = "hp: " + str(encounter.party[1].hp)
    p3_hp_str = "hp: " + str(encounter.party[2].hp)
    p4_hp_str = "hp: " + str(encounter.party[3].hp)

    party_hp_offset = SLCT_MIDPOINT + 15
    select_grid[0][party_hp_offset:party_hp_offset + len(p1_hp_str)] = list(p1_hp_str)
    select_grid[1][party_hp_offset:party_hp_offset + len(p2_hp_str)] = list(p2_hp_str)
    select_grid[2][party_hp_offset:party_hp_offset + len(p3_hp_str)] = list(p3_hp_str)
    select_grid[3][party_hp_offset:party_hp_offset + len(p4_hp_str)] = list(p4_hp_str)

    select_grid[0][SLCT_MIDPOINT] = "|"
    select_grid[1][SLCT_MIDPOINT] = "|"
    select_grid[2][SLCT_MIDPOINT] = "|"
    select_grid[3][SLCT_MIDPOINT] = "|"
    select_grid[4][SLCT_MIDPOINT] = "|"
    select_grid[5][SLCT_MIDPOINT] = "|"

    border = " " + horiz_char * SELECT_SCREEN_WIDTH
    print(border)

    for row in select_grid:
        print("|" + "".join(row) + "|")

    print(border)


def char_select(encounter):
    while True:
        char_selection = input("Select character to make an action:\n>").strip().casefold()
        conf_char_selection = None
        
        for character in encounter.party:
            if character.name.casefold() == char_selection:
                conf_char_selection = character
                break

        if conf_char_selection is None:
            print("Character not found.")
            continue 
        if conf_char_selection.alive == False:
            print(f"{conf_char_selection.name} is dead!")
            continue
        if conf_char_selection.turn == False:
            print(f"{conf_char_selection.name} can't make an action twice in one round!")
            continue

        break

    return conf_char_selection


def enemy_select(encounter):
    while True:
        enemy_selection = input("Select enemy to attack:\n>").strip().casefold()
        conf_enemy_selection = None

        matches = [
            enemy for enemy in encounter.enemies
            if enemy.name.casefold().startswith(enemy_selection + " ")
        ]

        for enemy in encounter.enemies:
            if enemy.name.casefold() == enemy_selection:
                conf_enemy_selection = enemy
                break

        if conf_enemy_selection is None and matches:
            number = input(f"Which {enemy_selection}? Type a number:\n>").strip()

            if not number.isdigit():
                print("Enter a valid number.")
                continue

            enemy_selection = f"{enemy_selection} {number}"

            for enemy in encounter.enemies:
                if enemy.name.casefold() == enemy_selection:
                    conf_enemy_selection = enemy
                    break

        if conf_enemy_selection is None:
            print("Enemy not found.")
            continue

        if conf_enemy_selection.alive == False:
            print(f"{conf_enemy_selection.name} is dead!")
            continue

        break

    return conf_enemy_selection


def move(selected_char, encounter):
    print(selected_char.name + "'s position: " + str(encounter.positions[selected_char]))
    pos_tuple = list(encounter.positions[selected_char])

    while True:
        mv_selection = input("Input up, down, left, right to move\n>").strip().lower()

        if mv_selection in ("up", "down", "left", "right"):
            if mv_selection == "up":
                pos_tuple[0] -= 1
                encounter.positions[selected_char] = pos_tuple
            if mv_selection == "down":
                pos_tuple[0] += 1
                encounter.positions[selected_char] = pos_tuple
            if mv_selection == "left":
                pos_tuple[1] -= 1
                encounter.positions[selected_char] = pos_tuple
            if mv_selection == "right":
                pos_tuple[1] += 1
                encounter.positions[selected_char] = pos_tuple
            break
        else:
            print("Invalid input")
            continue

    print_battle_grid(encounter)
    print_selection_screen(encounter)
    return 0


def action_select(selected_char, encounter):
    print(f"" + selected_char.name + "'s available actions:")
    print("Attack")
    print("Defend")
    print("Move")

    while True:
        selection = input(f"What will " + selected_char.name + " do?\n>").strip().casefold()

        if selection == "attack":
            target = enemy_select(encounter)
            if in_attack_range(selected_char, target, encounter):
                attack(selected_char, target)
                break
            else:
                print(f"Enemy out of range! (Range: {getattr(selected_char, 'attack_range', 1)} tiles)")
                break
        if selection == "defend":
            defend(selected_char)
            print(f"{selected_char.name} is defending!")
            break
        if selection == "move":
            move(selected_char, encounter)
            break
        if selection == "win":
            encounter.win = True
            encounter.complete = True
            break
        else:
            print("Selection not recognized")
            continue


def grid_distance(pos1, pos2):
    # Chebyshev distance (allows orthogonal + diagonal distance up to range)
    return max(abs(pos1[0] - pos2[0]), abs(pos1[1] - pos2[1]))


def in_attack_range(attacker, target, encounter):
    atk_range = getattr(attacker, "attack_range", 1)
    dist = grid_distance(encounter.positions[attacker], encounter.positions[target])
    return 0 < dist <= atk_range


def adjacent(character_1, character_2, encounter):
    return grid_distance(encounter.positions[character_1], encounter.positions[character_2]) == 1


def defend(character):
    character.defend = True
    character.turn = False


def attack(attacker, defender):
    attacker.turn = False
    atk_roll = random.randint(1, 20)

    if defender.defend == True:
        print(f"{attacker.name} has disadvantage!")
        atk_roll2 = random.randint(1, 20)

        if atk_roll2 < atk_roll:
            atk_roll = atk_roll2

    if atk_roll == CRITICAL_ROLL:
        damage_roll1 = random.randint(1, attacker.damage_die)
        damage_roll2 = random.randint(1, attacker.damage_die)
        final_damage = damage_roll1 + damage_roll2 + attacker.damage_bonus

        defender.hp -= final_damage
        print(f"{attacker.name} rolled a {atk_roll}! Critical hit! Damage: {damage_roll1} + {damage_roll2} + {attacker.damage_bonus} = {final_damage}")
        if defender.hp <= 0:
            defender.alive = False
            print(f"{defender.name} is dead!")
    
    elif atk_roll + attacker.atk_bonus >= defender.ac:
        damage = random.randint(1, attacker.damage_die)
        final_damage = damage + attacker.damage_bonus
        defender.hp -= final_damage
        print(f"{attacker.name} rolled a {atk_roll} + {attacker.atk_bonus}! Hit! Damage: {damage} + {attacker.damage_bonus} = {final_damage}")
        if defender.hp <= 0:
            defender.alive = False
            print(f"{defender.name} is dead!")

    else:
        print(f"{attacker.name} rolled a {atk_roll}! Miss!")


def move_enemy_toward(enemy, target, encounter):
    steps = getattr(enemy, "move_range", 3)
    moved = 0

    for _ in range(steps):
        if in_attack_range(enemy, target, encounter):
            break

        er, ec = encounter.positions[enemy]
        tr, tc = encounter.positions[target]

        occupied = {
            tuple(pos) for u, pos in encounter.positions.items()
            if u.alive and u is not enemy
        }

        best_pos = None
        best_dist = grid_distance((er, ec), (tr, tc))

        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = er + dr, ec + dc
                if 0 <= nr < GRID_HEIGHT and 0 <= nc < GRID_WIDTH and (nr, nc) not in occupied:
                    dist = grid_distance((nr, nc), (tr, tc))
                    if dist < best_dist:
                        best_dist = dist
                        best_pos = (nr, nc)

        if best_pos is not None:
            encounter.positions[enemy] = best_pos
            moved += 1
        else:
            break

    return moved


def enemy_round(encounter):
    print("The enemies take their turn.")
    time.sleep(1)

    for enemy in encounter.enemies:
        if enemy.alive == True and enemy.turn == True:
            living_party = [c for c in encounter.party if c.alive == True]
            if not living_party:
                break

            target = min(
                living_party,
                key=lambda c: grid_distance(encounter.positions[enemy], encounter.positions[c])
            )

            moved = move_enemy_toward(enemy, target, encounter)
            if moved > 0:
                print(f"{enemy.name} moves {moved} tile(s) toward {target.name}.")
                time.sleep(1)

            if in_attack_range(enemy, target, encounter):
                print(f"{enemy.name} is attacking {target.name}")
                time.sleep(1)
                attack(enemy, target)
                time.sleep(1)
            else:
                print(f"{enemy.name} is out of range to attack!")
                enemy.turn = False
                time.sleep(1)

    for character in encounter.party:
        character.turn = True
        character.defend = False
        if hasattr(character, "move_range"):
            character.moves_left = character.move_range
    for enemy in encounter.enemies:
        enemy.turn = True
        enemy.defend = False

    print("Enemy turn over.")
    time.sleep(1)


def enemy_single_step_gui(enemy, encounter):
    logs = []
    if not (enemy.alive and enemy.turn):
        return logs

    living_party = [c for c in encounter.party if c.alive]
    if not living_party:
        return logs

    target = min(
        living_party,
        key=lambda c: grid_distance(encounter.positions[enemy], encounter.positions[c])
    )

    moved = move_enemy_toward(enemy, target, encounter)
    if moved > 0:
        logs.append(f"{enemy.name} moves {moved} tile(s) toward {target.name}.")

    if in_attack_range(enemy, target, encounter):
        old_hp = target.hp
        attack(enemy, target)
        dmg = old_hp - target.hp
        if dmg > 0:
            logs.append(f"{enemy.name} hits {target.name} for {dmg} dmg!")
        else:
            logs.append(f"{enemy.name} misses {target.name}!")
    else:
        enemy.turn = False
        logs.append(f"{enemy.name} is out of range of {target.name}.")

    return logs


def enemy_round_gui(encounter):
    logs = []
    for enemy in encounter.enemies:
        logs.extend(enemy_single_step_gui(enemy, encounter))

    for c in encounter.party:
        c.turn = True
        c.defend = False
        if hasattr(c, "move_range"):
            c.moves_left = c.move_range
    for e in encounter.enemies:
        e.turn = True
        e.defend = False

    return logs


def enumerate_enemies(enemies):
    counts = Counter(type(enemy).__name__ for enemy in enemies)
    seen = Counter()

    for enemy in enemies:
        enemy_type = type(enemy).__name__
        seen[enemy_type] += 1

        if counts[enemy_type] == 1:
            enemy.name = enemy_type
        else:
            enemy.name = f"{enemy_type} {seen[enemy_type]}"
            enemy.char = f"{enemy.char}{seen[enemy_type]}"


class Encounter:
    def __init__(self, party, enemies, positions):
        self.party = party
        self.enemies = enemies
        self.positions = positions
        self.win = False
        self.complete = False


def test_encounter():
    party = [Fighter(), Wizard(), Rogue(), Cleric()]
    enemies = [Bandit(), Bandit(), Bandit(), Bandit()]
    positions = generate_starting_positions(party, enemies)

    return Encounter(party, enemies, positions)


class Bandit:
    def __init__(self):
        self.name = "Bandit"
        self.ac = 12
        self.max_hp = 11
        self.hp = self.max_hp
        self.atk_bonus = 3
        self.damage_die = 6
        self.damage_bonus = 1
        self.alive = True
        self.turn = True
        self.char = "B"
        self.defend = False
        self.move_range = 3
        self.attack_range = 1


class Fighter:
    def __init__(self):
        self.name = "Fighter"
        self.ac = 16
        self.max_hp = 13
        self.hp = self.max_hp
        self.atk_bonus = 5
        self.damage_die = 8
        self.damage_bonus = 5
        self.alive = True
        self.turn = True
        self.char = "F"
        self.defend = False
        self.move_range = 3
        self.moves_left = self.move_range
        self.attack_range = 1


class Rogue:
    def __init__(self):
        self.name = "Rogue"
        self.ac = 14
        self.max_hp = 10
        self.hp = self.max_hp
        self.atk_bonus = 5
        self.damage_die = 6
        self.damage_bonus = 5
        self.alive = True
        self.turn = True
        self.char = "R"
        self.defend = False
        self.move_range = 4
        self.moves_left = self.move_range
        self.attack_range = 1


class Wizard:
    def __init__(self):
        self.name = "Wizard"
        self.ac = 12
        self.max_hp = 8
        self.hp = self.max_hp
        self.atk_bonus = 2
        self.damage_die = 6
        self.damage_bonus = 0
        self.alive = True
        self.turn = True
        self.char = "W"
        self.defend = False
        self.move_range = 3
        self.moves_left = self.move_range
        self.attack_range = 6


class Cleric:
    def __init__(self):
        self.name = "Cleric"
        self.ac = 16
        self.max_hp = 10
        self.hp = self.max_hp
        self.atk_bonus = 4
        self.damage_die = 6
        self.damage_bonus = 2
        self.alive = True
        self.turn = True
        self.char = "C"
        self.defend = False
        self.move_range = 2
        self.moves_left = self.move_range
        self.attack_range = 1


class Weapon:
    def __init__(self, name, bonus_atk, bonus_dmg_die, bonus_dmg):
        self.name = name
        self.bonus_atk = bonus_atk
        self.bonus_dmg_die = bonus_dmg_die
        self.bonus_dmg = bonus_dmg


class IronSword(Weapon):
    def __init__(self):
        super().__init__("Iron Sword", 0, 10, 5)


class WoodenStaff(Weapon):
    def __init__(self):
        super().__init__("Wooden Staff", 0, 10, 2)


class Dagger(Weapon):
    def __init__(self):
        super().__init__("Dagger", 0, 10, 4)


def equip_weapon(character, weapon):
    character.atk_bonus += weapon.bonus_atk
    character.damage_die = weapon.bonus_dmg_die
    character.damage_bonus += weapon.bonus_dmg
    print(f"{character.name} equipped the {weapon.name}!")


def combat(encounter):
    enumerate_enemies(encounter.enemies)
    encounter.positions = generate_starting_positions(encounter.party, encounter.enemies)
    
    while True:
        if encounter.complete == True:
            break

        print_battle_grid(encounter)
        print_selection_screen(encounter)

        while True:
            if all(enemies.alive == False for enemies in encounter.enemies):
                encounter.win = True
                encounter.complete = True
                break
            selected_char = char_select(encounter)
            action_select(selected_char, encounter)

            if all(characters.turn == False or characters.alive == False for characters in encounter.party):
                break
        if all(enemies.alive == False for enemies in encounter.enemies):
            encounter.win = True
            encounter.complete = True
            return True
        enemy_round(encounter)

        for character in encounter.party:
            character.turn = True
            character.defend = False

    if encounter.win == True:
        print("You win!")
    else:
        print("You Lose.")


def main():
    encounter = test_encounter()
    enumerate_enemies(encounter.enemies)
    
    while True:
        if encounter.complete == True:
            break

        print_battle_grid(encounter)
        print_selection_screen(encounter)

        while True:
            if all(enemies.alive == False for enemies in encounter.enemies):
                encounter.win = True
                encounter.complete = True
                break

            selected_char = char_select(encounter)
            action_select(selected_char, encounter)

            if all(characters.turn == False or characters.alive == False for characters in encounter.party):
                break

        if all(enemies.alive == False for enemies in encounter.enemies):
            encounter.win = True
            encounter.complete = True
            break

        enemy_round(encounter)

        for character in encounter.party:
            character.turn = True
            character.defend = False

    if encounter.win == True:
        print("You win!")
        return True
    else:
        print("You Lose.")
        return False


if __name__ == "__main__":
    main()