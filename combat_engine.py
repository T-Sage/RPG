import random
from collections import Counter
import time
from character_creation import *
from monster_creation import *

horiz_char = "="
vert_char = "|"

CRITICAL_ROLL = 20
FLEE_DC = 10

SELECT_SCREEN_WIDTH = 48
SELECT_SCREEN_HEIGHT = 6
SLCT_MIDPOINT = SELECT_SCREEN_WIDTH // 2

# tile types for prototype_battle_grid
GROUND = "."
BARRIER = "#"

# information used by print_battle_grid 
GRID_WIDTH = 32 # must be an even number
GRID_HEIGHT = 17

MIDPOINT = GRID_WIDTH // 2

# information used by generate_starting_positions
ENEMY_COL = (MIDPOINT - 4) - 1
PLAYER_COL = (MIDPOINT + 5) - 1
STARTFROM_ROW = 4
CHAR_SPACING = 2

combat_log = []

def log(message):
    combat_log.append(message)

class Tile:
    def __init__(self, char, nostep):
        self.char = char
        self.nostep = nostep
        self.occupant = None

class Ground(Tile):
    def __init__(self):
        super().__init__(".", False)

class Barrier(Tile):
    def __init__(self):
        super().__init__("#", True)


# takes party and enemies as arguments, and returns their position on a 24x11 battle grid
def generate_starting_positions(party, enemies):
    positions = {}

    for i, character in enumerate(party):
        row = STARTFROM_ROW + i * CHAR_SPACING
        positions[character] = (row, PLAYER_COL)

    for i, enemy in enumerate(enemies):
        row = STARTFROM_ROW + (i % 4) * CHAR_SPACING
        col = ENEMY_COL if i < 4 else ENEMY_COL - 2
        positions[enemy] = (row, col)

    return positions

# takes encounter as an argument and then both creates and prints the battle grid
def generate_battle_grid(encounter):
    battle_grid = [
            [
                Barrier() if (row == 0 or row == GRID_HEIGHT - 1 or col == 0 or col == GRID_WIDTH - 1)
                else Ground() for col in range(GRID_WIDTH)
            ] 
            for row in range(GRID_HEIGHT)
        ]
    return battle_grid

def update_combatants(encounter):
    for row in encounter.battle_grid:
        for tile in row:
            tile.occupant = None

    for character in encounter.party + encounter.enemies:
        if character.alive == True:
            row, col = encounter.positions[character]
            tile = encounter.battle_grid[row][col]
            tile.occupant = character

def print_battle_grid(encounter):
    for row in encounter.battle_grid:
        print(" " + " ".join(
            tile.occupant.char if tile.occupant is not None else tile.char
            for tile in row
        ))

def print_selection_screen(encounter):
    row_count = max(len(encounter.enemies), len(encounter.party))
    select_grid = [[" " for i in range(SELECT_SCREEN_WIDTH)] for i in range(row_count)]
    border = " " + horiz_char * SELECT_SCREEN_WIDTH


    enemy_hp_offset = SLCT_MIDPOINT - 9
    rightside_offset = SLCT_MIDPOINT + 2
    party_hp_offset = SLCT_MIDPOINT + 15

    for i, enemy in enumerate(encounter.enemies):
        name = enemy.name
        hp = f"hp: {enemy.hp}"

        select_grid[i][1:1 + min(len(name), enemy_hp_offset - 1)] = list(
            name[:enemy_hp_offset - 1]
        )
        select_grid[i][enemy_hp_offset:enemy_hp_offset + len(hp)] = list(hp)

    for i, character in enumerate(encounter.party):
        name = character.name
        hp = f"hp: {character.hp}"

        select_grid[i][rightside_offset:rightside_offset + min(len(name), party_hp_offset - rightside_offset)] = list(
            name[:party_hp_offset - rightside_offset]
        )
        select_grid[i][party_hp_offset:party_hp_offset + len(hp)] = list(hp)

    print(border)

    for row in select_grid:
        row[SLCT_MIDPOINT] = "|"
        print("|" + "".join(row) + "|")

    print(border)


# char_select takes encounter as an argument, and returns a selected character
# user selects a character they'd like to make an action with using an input string
def char_select(encounter):
    # take input from user
    while True:
        char_selection = input("Select character to make an action:\n>").strip().casefold()
        conf_char_selection = None
        
        # if the input matches a character name in the party, lock in selection and proceed
        for character in encounter.party:
            if character.name.casefold() == char_selection:
                conf_char_selection = character
                break

        # error handling for outlier situations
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

# enemy_select takes encounter as an argument, and returns a selected enemy
# the user selects an enemy to attack via user input
# the user must input an enemy name and a number if there are any duplicates
def enemy_select(encounter):
    # take input from user
    while True:
        enemy_selection = input("Select enemy to attack:\n>").strip().casefold()
        conf_enemy_selection = None

        # make a list of names that have a "'name' + #" format
        matches = [
            enemy for enemy in encounter.enemies
            if enemy.name.casefold().startswith(enemy_selection + " ")
        ]

        # if input matches an enemy in the list, proceed to attack phase
        for enemy in encounter.enemies:
            if enemy.name.casefold() == enemy_selection:
                conf_enemy_selection = enemy
                break

        # special case for when user inputs the name of an enemy with duplicates but not the number
        if conf_enemy_selection is None and matches:
            number = input(f"Which {enemy_selection}? Type a number:\n>").strip()

            # check if input is actually a number
            if not number.isdigit():
                print("Enter a valid number.")
                continue

            enemy_selection = f"{enemy_selection} {number}"

            # lock in corrected input and proceed to attack phase
            for enemy in encounter.enemies:
                if enemy.name.casefold() == enemy_selection:
                    conf_enemy_selection = enemy
                    break

        # case for mis-input
        if conf_enemy_selection is None:
            print("Enemy not found.")
            continue

        # case to handle dead enemy being targeted
        if conf_enemy_selection.alive == False:
            print(f"{conf_enemy_selection.name} is dead!")
            continue

        break

    return conf_enemy_selection


# TODO: make this function decriment a the movement speed of a character by 5 for every move,
# and disallow characters with an available movement speed of 0 from moving
# make it so it's not possible to occupy the same space as another character
# make it so it's not possible to melee attack an enemy unless you're adjacent to them
# solve map barriers. currently a character can cross the top of the map and appear at the bottom
# like pacman!
def move(selected_char, encounter, mv_selection):
    # characters positions are saved "upside-down" i.e.: (y, x)
    # for example figter's default position is (2, 16) zero indexed!
    # meaning the fighter's initial location is 3 down from the top, and 17 to the right 
    
    pos_tuple = list(encounter.positions[selected_char])

    new_row, new_col = pos_tuple

    if mv_selection == "up":
        new_row -= 1
    elif mv_selection == "down":
        new_row += 1
    elif mv_selection == "left":
        new_col -= 1
    elif mv_selection == "right":
        new_col += 1
    else:
        return "Invalid input"

    destination = encounter.battle_grid[new_row][new_col]

    if destination.nostep == True:
        return "Can't move there!"

    if destination.occupant is not None:
        return f"{destination.occupant.name} is standing there!"


    old_tile = encounter.battle_grid[pos_tuple[0]][pos_tuple[1]]
    old_tile.occupant = None
    destination.occupant = selected_char

    pos_tuple = [new_row, new_col]
    encounter.positions[selected_char] = tuple(pos_tuple)
    
    return ""

def action_select(selected_char, encounter):
    print(f"" + selected_char.name + "'s available actions:")
    print("Attack")
    print("Defend")
    print("Move")
    #print("Return") # return option should be made available in the future.

    while True:
        # take input from user
        selection = input(f"What will " + selected_char.name + " do?\n>").strip().casefold()

        # attack selection case
        if selection == "attack":
            # prompt user for the target of their attack
            target = enemy_select(encounter)
            #check for adjacency
            # if adjacent(selected_char, target, encounter):
            if True:
                # run attack method with user selections
                attack(selected_char, target, True)
                break
            else:
                print("Enemy Not Adjacent")
                break
        # defend selection case
        if selection == "defend":
            defend(selected_char)
            print(f"{selected_char.name} is defending!")
            break

        # move selection case
        if selection == "move":
            move(selected_char, encounter)
            break


        else:
            print("Selection not recognized")
            continue

def adjacent(character_1, character_2, encounter):
    return (
        (encounter.positions[character_2][0] == encounter.positions[character_1][0] -1 and encounter.positions[character_2][1] == encounter.positions[character_1][1]) or  #char 2 above char 1
        (encounter.positions[character_2][0] == encounter.positions[character_1][0] +1 and encounter.positions[character_2][1] == encounter.positions[character_1][1]) or #char 2 below char 1
        (encounter.positions[character_2][1] == encounter.positions[character_1][1] -1 and encounter.positions[character_2][0] == encounter.positions[character_1][0]) or #char 2 left of char 1
        (encounter.positions[character_2][1] == encounter.positions[character_1][1] +1 and encounter.positions[character_2][0] == encounter.positions[character_1][0]) or #char 2 right of char 1
        (encounter.positions[character_2][0] == encounter.positions[character_1][0] -1 and encounter.positions[character_2][1] == encounter.positions[character_1][1] +1) or #char 2 northeast of char 1
        (encounter.positions[character_2][0] == encounter.positions[character_1][0] -1 and encounter.positions[character_2][1] == encounter.positions[character_1][1] -1) or #char 2 northwest of char 1
        (encounter.positions[character_2][0] == encounter.positions[character_1][0] +1 and encounter.positions[character_2][1] == encounter.positions[character_1][1] +1) or #char 2 southeast of char 1
        (encounter.positions[character_2][0] == encounter.positions[character_1][0] +1 and encounter.positions[character_2][1] == encounter.positions[character_1][1] -1) #char 2 southwest of char 1
    )

def defend(character):
    character.defend = True
    character.turn = False

# casts a spell, costs one spell slot and the caster's turn
def cast_spell(caster, spell, target):
    caster.remaining_spell_slots -= 1
    caster.turn = False

    if spell == "Magic Missile":
        # 3 darts, 1d4+1 each, never misses
        damage = sum(random.randint(1, 4) + 1 for _ in range(3))
        target.hp -= damage
        log(f"{caster.name} casts Magic Missile on {target.name} for {damage} damage!")
        if target.hp <= 0:
            target.alive = False
            log(f"{target.name} is dead!")

    elif spell == "Heal":
        old_hp = target.hp
        amount = max(1, random.randint(1, 8) + caster.damage_bonus)
        target.hp = min(target.hp + amount, target.max_hp)
        log(f"{caster.name} casts Heal. {target.name} recovers {target.hp - old_hp} HP.")

    elif spell == "Revive":
        target.alive = True
        target.hp = max(1, target.max_hp // 2)
        log(f"{caster.name} casts Revive. {target.name} is back on their feet!")

# rolls for the whole party to escape, returns True on success, and False on failure
def attempt_flee(encounter):
    roll = random.randint(1, 20)
    if roll >= FLEE_DC:
        log("Fled to safety!")
        return True
    log("Can't get away!")
    return False

# attack takes two characters as input, one attacker and one defender. first, the function sets 
# the attacker's turn to false, then the function rolls a random number 1-20.
# if the roll is 20, the attacker critically hits. else if the roll is under 20 
# but still exceeds defender's ac, the attack hits. else the roll is less than the defender's ac
# and the attacker misses
def attack(attacker, defender, is_player_character):
    if is_player_character: #if attacker is a player character
        attack_bonus = attacker.get_total_attack_bonus()
        damage_bonus = attacker.get_total_damage_bonus()
        damage_die = attacker.weapon.damage_die
    else:
        attack_bonus = attacker.atk_bonus
        damage_bonus = attacker.damage_bonus
        damage_die = attacker.damage_die
    
    attacker.turn = False
    atk_roll = random.randint(1, 20)

    # hack-ish system for disadvantage. strongly considering adding seperate methods to handle d20 rolls and 
    # d20 rolls with disadvantage to keep the attack method a little cleaner
    if defender.defend == True:
        log(f"{attacker.name} has disadvantage!")
        atk_roll2 = random.randint(1, 20)

        if atk_roll2 < atk_roll:
            atk_roll = atk_roll2

    if atk_roll == CRITICAL_ROLL:
        damage_roll1 = random.randint(1, damage_die)
        damage_roll2 = random.randint(1, damage_die)
        final_damage = damage_roll1 + damage_roll2 + damage_bonus

        defender.hp -= final_damage
        log(f"{attacker.name} rolled a {atk_roll}! Critical hit! Damage: {damage_roll1} + {damage_roll2} + {damage_bonus} = {final_damage}")
        if defender.hp <= 0:
            defender.alive = False
            log(f"{defender.name} is dead!")
    
    elif atk_roll + attack_bonus >= defender.ac:
        damage = random.randint(1, damage_die)
        final_damage = damage + damage_bonus
        defender.hp -= final_damage
        log(f"{attacker.name} rolled a {atk_roll} + {attack_bonus}! Hit! Damage: {damage} + {damage_bonus} = {final_damage}")
        if defender.hp <= 0:
            defender.alive = False
            log(f"{defender.name} is dead!")

    else:
        log(f"{attacker.name} rolled a {atk_roll}! Miss!")


#enemy_round iterates through each enemy in the encounter enemy list, decides a random target for them to attack, and then has the enemy attack that target.
#After all enemies attack, the round restarts, and the .turn property of all characters and enemies are reset to true.
def enemy_round(encounter):
    log(f"The enemies take their turn.")
    #every enemy is going to make an attack
    for enemy in encounter.enemies:
        if enemy.alive == True and enemy.turn == True:
            #find the closest player character
            closest_player = None
            distance_dict = {}
            for character in encounter.party:
                if character.alive == True:
                    distance_x = abs(encounter.positions[character][1] - encounter.positions[enemy][1])
                    distance_y = abs(encounter.positions[character][0] - encounter.positions[enemy][0])
                    total_distance = distance_x + distance_y
                    distance_dict[character] = total_distance
            closest_player_distance = -1
            for character in distance_dict:
                if closest_player_distance == -1: #first character in dict
                    closest_player = character
                    closest_player_distance = distance_dict[character]
                elif distance_dict[character] < closest_player_distance:
                    closest_player = character
                    closest_player_distance = distance_dict[character]
            #now closest_player points to the closest player in the party to the enemy
            if adjacent(enemy, closest_player, encounter):
                attack(enemy, closest_player, False)
            else:
                while enemy.remaining_move > 0: #until enemy is out of moves
                    distance_x = encounter.positions[closest_player][1] - encounter.positions[enemy][1]
                    distance_y = encounter.positions[closest_player][0] - encounter.positions[enemy][0]
                    if abs(distance_x) > abs(distance_y): #if the closest player is further on the x axis than the y axis
                        if distance_x > 0: #closest character is to the right of the enemy
                            # encounter.positions[enemy][1] = encounter.positions[enemy][1] + 1
                            move(enemy, encounter, 'right')
                        else: #closest character is to the left of the enemy
                            # encounter.positions[enemy][1] = encounter.positions[enemy][1] - 1
                            move(enemy, encounter, 'left')
                    else: #closest player is further on the y axis than the x axis
                        if distance_y > 0: #closest player is below enemy
                            # encounter.positions[enemy][0] = encounter.positions[enemy][0] + 1
                            move(enemy, encounter, 'down')
                        else:
                            # encounter.positions[enemy][0] = encounter.positions[enemy][0] + -1
                            move(enemy, encounter, 'up')
                    enemy.remaining_move = enemy.remaining_move - 1
                    if adjacent(enemy, closest_player, encounter): #get out of the loop if you are now adjacent
                        break 
                if adjacent(enemy, closest_player, encounter): #Try to attack after moving
                    attack(enemy, closest_player, False)

    #reset variables after end of enemy turn
    for character in encounter.party:
        character.turn = True
    for enemy in encounter.enemies:
        enemy.turn = True
        enemy.remaining_move = enemy.max_move


# enumerate_enemies adds a space followed by an integer to the name string of an enemy
# for each duplicate enemy in the list of enemies of an encounter, starting from 1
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
            enemy.char = str(seen[enemy_type])

class Encounter:
    def __init__(self, party, enemies, positions, battle_grid):
        self.party = party
        self.enemies = enemies
        self.positions = positions
        self.battle_grid = battle_grid
        self.win = False
        self.complete = False

#takes in an encounter object
def combat(encounter):
    # load encounter and enumerate duplicate enemies
    enumerate_enemies(encounter.enemies)
    encounter.positions = generate_starting_positions(encounter.party, encounter.enemies)
    encounter.battle_grid = generate_battle_grid(encounter)
    update_combatants(encounter)
    

    # core game loop
    while True:
        
        for character in encounter.party:
            character.turn = True

        # check if the encounter is complete. If it is, break
        if encounter.complete == True:
            break

        # print the screens
        print(encounter.battle_grid[0][0].nostep)
        print_battle_grid(encounter)
        print_selection_screen(encounter)

        # attack and defend loop. at any point in the loop if all enemies are dead,
        # set encounter to complete and break
        while True:
            if all(enemies.alive == False for enemies in encounter.enemies):
                encounter.win = True
                encounter.complete = True
                break
            # select a character, and then an action for the selected character
            selected_char = char_select(encounter)
            action_select(selected_char, encounter)

            # if all party members have taken their turn, proceed to enemy round
            if all(characters.turn == False or characters.alive == False for characters in encounter.party):
                break
        # win condition check
        if all(enemies.alive == False for enemies in encounter.enemies):
            encounter.win = True
            encounter.complete = True
            return True
        # enemy round
        enemy_round(encounter)

        for character in encounter.party:
            character.defend = False

    if encounter.win == True:
        print("You win!")
    else:
        print("You Lose.")
