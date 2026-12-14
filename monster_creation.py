import math
import random
from items import Items

# --- HELPER DERIVATION FUNCTIONS ---

def calc_mod(score: int) -> int:
    """Calculates ability modifier: floor((score - 10) / 2)"""
    return math.floor((score - 10) / 2)

def calc_pb(level: int) -> int:
    """Calculates proficiency bonus based on character level"""
    return math.ceil(1 + (level / 4))


class Bandit:
    sprite_id = 43
    def __init__(self, name: str = "Bandit", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 11, "DEX": 12, "CON": 12, "INT": 10, "WIS": 10, "CHA": 10}

        str_mod = calc_mod(scores["STR"])
        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 12
        self.max_hp = max(1, 9 + (2 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 6
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'B'
        self.item_drops = [Items.BANDAGE, Items.POTION]
        self.experience = 50
        self.max_move = 4
        self.remaining_move = self.max_move


class Bandit_Captain:
    sprite_id = 74
    def __init__(self, name: str = "Bandit Captain", level: int = 2, scores: dict = None):
        if scores is None:
            scores = {"STR": 15, "DEX": 16, "CON": 14, "INT": 14, "WIS": 11, "CHA": 14}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 15
        self.max_hp = max(1, 36 + (8 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 6
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'C'
        self.item_drops = [Items.POTION, Items.GOLD_POUCH]
        self.experience = 100
        self.max_move = 4
        self.remaining_move = self.max_move


class Bandit_Deceiver:
    sprite_id = 83
    def __init__(self, name: str = "Bandit Deceiver", level: int = 7, scores: dict = None):
        if scores is None:
            scores = {"STR": 8, "DEX": 16, "CON": 14, "INT": 17, "WIS": 12, "CHA": 16}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 16
        self.max_hp = max(1, 90 + (20 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 4
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'D'
        self.item_drops = [Items.SMOKE_BOMB, Items.HI_POTION]
        self.experience = 300
        self.max_move = 4
        self.remaining_move = self.max_move


class Bandit_Crime_Lord:
    sprite_id = 108
    def __init__(self, name: str = "Bandit Crime Lord", level: int = 11, scores: dict = None):
        if scores is None:
            scores = {"STR": 10, "DEX": 20, "CON": 14, "INT": 18, "WIS": 14, "CHA": 15}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 17
        self.max_hp = max(1, 117 + (26 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 6
        self.damage_bonus = dex_mod
        self.alive = True
        self.defend = False
        self.turn = True
        self.char = 'L'
        self.item_drops = [Items.ELIXIR, Items.GOLD_POUCH, Items.HI_POTION]
        self.experience = 500
        self.max_move = 4
        self.remaining_move = self.max_move

class Demon:
    sprite_id = 11
    def __init__(self, name: str = "Demon", level: int = 11, scores: dict = None):
        if scores is None:
            scores = {"STR": 20, "DEX": 12, "CON": 14, "INT": 14, "WIS": 14, "CHA": 18}
        strength_mod = calc_mod(scores["STR"])
        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 15
        self.max_hp = 30
        self.hp = self.max_hp
        self.atk_bonus = pb + strength_mod
        self.damage_die = 8
        self.damage_bonus = strength_mod
        self.alive = True
        self.defend = False
        self.turn = True
        self.char = 'D'
        self.item_drops = [Items.ELIXIR]
        self.experience = 500 # temp number
        self.max_move = 4
        self.remaining_move = self.max_move

class Ghoul:
    sprite_id = 32
    def __init__(self, name: str = "Ghoul", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 13, "DEX": 15, "CON": 10, "INT": 7, "WIS": 10, "CHA": 6}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 12
        self.max_hp = max(1, 22 + (5 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 6
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'G'
        self.item_drops = [Items.ANTIDOTE, Items.BONE_DUST]
        self.experience = 75
        self.max_move = 4
        self.remaining_move = self.max_move


class Lacedon_Ghoul:
    sprite_id = 67
    def __init__(self, name: str = "Lacedon Ghoul", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 13, "DEX": 15, "CON": 10, "INT": 7, "WIS": 10, "CHA": 6}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 12
        self.max_hp = max(1, 22 + (5 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 6
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'G'
        self.item_drops = [Items.ANTIDOTE, Items.POTION]
        self.experience = 100
        self.max_move = 4
        self.remaining_move = self.max_move


class Goblin_Minion:
    sprite_id = 25
    def __init__(self, name: str = "Goblin Minion", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 8, "DEX": 15, "CON": 10, "INT": 10, "WIS": 8, "CHA": 8}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 12
        self.max_hp = max(1, 7 + (2 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 4
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'M'
        self.item_drops = [Items.GOBLIN_EAR, Items.BANDAGE]
        self.experience = 25
        self.max_move = 4
        self.remaining_move = self.max_move


class Goblin_Warrior:
    sprite_id = 65
    def __init__(self, name: str = "Goblin Warrior", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 8, "DEX": 15, "CON": 10, "INT": 10, "WIS": 8, "CHA": 8}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 15
        self.max_hp = max(1, 10 + (3 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 6
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'W'
        self.item_drops = [Items.GOBLIN_EAR, Items.POTION]
        self.experience = 50
        self.max_move = 4
        self.remaining_move = self.max_move


class Goblin_Boss:
    sprite_id = 82
    def __init__(self, name: str = "Goblin Boss", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 10, "DEX": 15, "CON": 10, "INT": 10, "WIS": 8, "CHA": 10}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 17
        self.max_hp = max(1, 21 + (6 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 6
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'Q'
        self.item_drops = [Items.GOBLIN_EAR, Items.GOLD_POUCH, Items.POTION]
        self.experience = 150
        self.max_move = 4
        self.remaining_move = self.max_move


class Goblin_Hexer:
    sprite_id = 107
    def __init__(self, name: str = "Goblin Hexer", level: int = 3, scores: dict = None):
        if scores is None:
            scores = {"STR": 8, "DEX": 16, "CON": 12, "INT": 16, "WIS": 10, "CHA": 10}

        con_mod = calc_mod(scores["CON"])
        int_mod = calc_mod(scores["INT"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 13
        self.max_hp = max(1, 35 + (10 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + int_mod
        self.damage_die = 8
        self.damage_bonus = int_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'H'
        self.item_drops = [Items.ANTIDOTE, Items.HI_POTION, Items.CURSED_AMULET]
        self.experience = 200
        self.max_move = 4
        self.remaining_move = self.max_move


class Kobold_Warrior:
    sprite_id = 24
    def __init__(self, name: str = "Kobold Warrior", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 7, "DEX": 15, "CON": 9, "INT": 8, "WIS": 7, "CHA": 8}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 14
        self.max_hp = max(1, 10 + (3 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 4
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'K'
        self.item_drops = [Items.BANDAGE, Items.SMOKE_BOMB]
        self.experience = 50
        self.max_move = 4
        self.remaining_move = self.max_move


class Winged_Kobold:
    sprite_id = 5
    def __init__(self, name: str = "Winged Kobold", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 7, "DEX": 16, "CON": 9, "INT": 8, "WIS": 7, "CHA": 8}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 15
        self.max_hp = max(1, 14 + (4 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 6
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'P'
        self.item_drops = [Items.POTION, Items.DRAGON_SCALE]
        self.experience = 75
        self.max_move = 4
        self.remaining_move = self.max_move


class Skeleton:
    sprite_id = 12
    def __init__(self, name: str = "Skeleton", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 10, "DEX": 16, "CON": 15, "INT": 6, "WIS": 8, "CHA": 5}

        dex_mod = calc_mod(scores["DEX"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 14
        self.max_hp = max(1, 9 + (2 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + dex_mod
        self.damage_die = 6
        self.damage_bonus = dex_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'S'
        self.item_drops = [Items.BONE_DUST, Items.BANDAGE]
        self.experience = 50
        self.max_move = 4
        self.remaining_move = self.max_move


class Warhorse_Skeleton:
    sprite_id = 71
    def __init__(self, name: str = "Warhorse Skeleton", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 18, "DEX": 12, "CON": 15, "INT": 2, "WIS": 8, "CHA": 5}

        str_mod = calc_mod(scores["STR"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 13
        self.max_hp = max(1, 16 + (3 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + str_mod
        self.damage_die = 6
        self.damage_bonus = str_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'T'
        self.item_drops = [Items.BONE_DUST, Items.POTION]
        self.experience = 75
        self.max_move = 4
        self.remaining_move = self.max_move


class Minotaur_Skeleton:
    sprite_id = 33
    def __init__(self, name: str = "Minotaur Skeleton", level: int = 2, scores: dict = None):
        if scores is None:
            scores = {"STR": 18, "DEX": 11, "CON": 15, "INT": 6, "WIS": 8, "CHA": 5}

        str_mod = calc_mod(scores["STR"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 12
        self.max_hp = max(1, 33 + (6 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + str_mod
        self.damage_die = 10
        self.damage_bonus = str_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'M'
        self.item_drops = [Items.BONE_DUST, Items.HI_POTION]
        self.experience = 150
        self.max_move = 4
        self.remaining_move = self.max_move


class Flaming_Skeleton:
    sprite_id = 60
    def __init__(self, name: str = "Flaming Skeleton", level: int = 3, scores: dict = None):
        if scores is None:
            scores = {"STR": 10, "DEX": 14, "CON": 15, "INT": 10, "WIS": 15, "CHA": 8}

        con_mod = calc_mod(scores["CON"])
        wis_mod = calc_mod(scores["WIS"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 15
        self.max_hp = max(1, 45 + (10 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + wis_mod
        self.damage_die = 10
        self.damage_bonus = wis_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'F'
        self.item_drops = [Items.BONE_DUST, Items.CURSED_AMULET, Items.HI_POTION]
        self.experience = 200
        self.max_move = 4
        self.remaining_move = self.max_move


class Zombie:
    sprite_id = 31
    def __init__(self, name: str = "Zombie", level: int = 1, scores: dict = None):
        if scores is None:
            scores = {"STR": 13, "DEX": 6, "CON": 16, "INT": 3, "WIS": 6, "CHA": 5}

        str_mod = calc_mod(scores["STR"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 8
        self.max_hp = max(1, 9 + (2 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + str_mod
        self.damage_die = 8
        self.damage_bonus = str_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'Z'
        self.item_drops = [Items.BANDAGE, Items.ANTIDOTE]
        self.experience = 50
        self.max_move = 4
        self.remaining_move = self.max_move


class Ogre_Zombie:
    sprite_id = 26
    def __init__(self, name: str = "Ogre Zombie", level: int = 2, scores: dict = None):
        if scores is None:
            scores = {"STR": 19, "DEX": 6, "CON": 18, "INT": 3, "WIS": 6, "CHA": 5}

        str_mod = calc_mod(scores["STR"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 8
        self.max_hp = max(1, 49 + (9 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + str_mod
        self.damage_die = 8
        self.damage_bonus = str_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'O'
        self.item_drops = [Items.POTION, Items.HI_POTION]
        self.experience = 300
        self.max_move = 4
        self.remaining_move = self.max_move


class Beholder_Zombie:
    sprite_id = 17
    def __init__(self, name: str = "Beholder Zombie", level: int = 5, scores: dict = None):
        if scores is None:
            scores = {"STR": 14, "DEX": 8, "CON": 16, "INT": 3, "WIS": 8, "CHA": 5}

        str_mod = calc_mod(scores["STR"])
        con_mod = calc_mod(scores["CON"])
        pb = calc_pb(level)

        self.name = name
        self.ac = 15
        self.max_hp = max(1, 60 + (11 * con_mod))
        self.hp = self.max_hp
        self.atk_bonus = pb + str_mod
        self.damage_die = 6
        self.damage_bonus = str_mod
        self.alive = True
        self.turn = True
        self.defend = False
        self.char = 'B'
        self.item_drops = [Items.ELIXIR, Items.CURSED_AMULET, Items.DRAGON_SCALE]
        self.experience = 300
        self.max_move = 4
        self.remaining_move = self.max_move

#enemy_types [1] = Plains Biome
#enemy_types [2] = Forest Biome
#enemy_types [3] = Desert Biome
#enemy_types [4] = Mountain Biome

#enemy_types [1][0] = Plains Biome, difficulty 1
#enemy_types [1][1] = Plains Biome, difficulty 2
#enemy_types [1][2] = Plains Biome, difficulty 3

enemy_types = [
    [[None]],  # 0: Ocean (Unused)
    [  # 1: Plains Biome (Bandits, Goblins, basic Undead)
        [None],
        [Bandit, Goblin_Minion, Zombie],  # Difficulty 1
        [Bandit, Goblin_Warrior, Zombie, Skeleton],  # Difficulty 2
        [Bandit, Bandit_Captain, Goblin_Warrior, Goblin_Boss, Warhorse_Skeleton],  # Difficulty 3
        [Bandit_Captain, Bandit_Deceiver, Goblin_Boss, Goblin_Hexer, Ogre_Zombie],  # Difficulty 4
        [Bandit_Deceiver, Bandit_Crime_Lord, Goblin_Hexer, Beholder_Zombie],  # Difficulty 5
    ],
    [  # 2: Forest Biome (Goblins, Ghouls, Zombies)
        [None],
        [Goblin_Minion, Kobold_Warrior, Zombie],  # Difficulty 1
        [Goblin_Warrior, Ghoul, Zombie, Bandit],  # Difficulty 2
        [Goblin_Boss, Goblin_Hexer, Ghoul, Ogre_Zombie],  # Difficulty 3
        [Goblin_Hexer, Lacedon_Ghoul, Ogre_Zombie, Flaming_Skeleton],  # Difficulty 4
        [Goblin_Hexer, Ogre_Zombie, Flaming_Skeleton, Beholder_Zombie],  # Difficulty 5
    ],
    [  # 3: Desert Biome (Kobolds, Skeletons, Bandits)
        [None],
        [Kobold_Warrior, Skeleton, Bandit],  # Difficulty 1
        [Kobold_Warrior, Winged_Kobold, Skeleton, Zombie],  # Difficulty 2
        [Winged_Kobold, Bandit_Captain, Skeleton, Warhorse_Skeleton],  # Difficulty 3
        [Bandit_Captain, Bandit_Deceiver, Minotaur_Skeleton, Flaming_Skeleton],  # Difficulty 4
        [Bandit_Deceiver, Bandit_Crime_Lord, Minotaur_Skeleton, Beholder_Zombie],  # Difficulty 5
    ],
    [  # 4: Mountain Biome (Heavier Undead, Kobolds, Elite Bandits)
        [None],
        [Kobold_Warrior, Skeleton, Bandit],  # Difficulty 1
        [Winged_Kobold, Skeleton, Ghoul, Bandit_Captain],  # Difficulty 2
        [Warhorse_Skeleton, Minotaur_Skeleton, Bandit_Captain, Ogre_Zombie],  # Difficulty 3
        [Minotaur_Skeleton, Flaming_Skeleton, Bandit_Deceiver, Ogre_Zombie],  # Difficulty 4
        [Flaming_Skeleton, Minotaur_Skeleton, Bandit_Crime_Lord, Beholder_Zombie],  # Difficulty 5
    ],
]

# Index 0 is None so difficulty 1-5 maps directly to indices 1-5
difficulty_multiplier = [None, 0.85, 1.0, 1.15, 1.3, 1.5]

def enemy_creation(zone: int, difficulty: int, level: int) -> list:
    enemies = []
    temp = enemy_types[zone][level]
    #total_enemies = random.randint(1, 4)
    total_enemies = 4
    for i in range(total_enemies):
        enemy_class = random.choice(temp)
        enemies.append(enemy_class(level=level))

    for enemy in enemies:
        enemy.hp = math.ceil(enemy.hp * difficulty_multiplier[difficulty])
        enemy.max_hp = enemy.hp
        enemy.atk_bonus = math.ceil(enemy.atk_bonus * difficulty_multiplier[difficulty])
        enemy.damage_bonus = math.ceil(enemy.damage_bonus * difficulty_multiplier[difficulty]) 
    return enemies
