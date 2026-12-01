from enum import Enum 
import random
class Item:
    def __init__(self, name, value, heal_amount=0, cure_poison=False):
        self.name = name
        self.value = value
        self.heal_amount = heal_amount
        self.cure_poison = cure_poison

class Items(Enum): #A set of constants, with every item and their relevant attributes. This is where all items within the game are defined. #TODO does this include equipment? maybe? maybe not
#it is worth noting that Items.POTION.value returns the Item object who has the name and value attributes as described in the Item Class. Therefore Items.POTION.value.value is how to
#receive the gold value of the potion item, and Items.POTION.value.name is to receive the name value. 
    POTION = Item("potion", 20, heal_amount=5)
    ANTIDOTE = Item("antidote", 50, cure_poison=True)
    BANDAGE = Item("bandage", 5, heal_amount=1)
    HI_POTION = Item(name="Hi-Potion", value=60, heal_amount=10)
    ELIXIR = Item(name="Elixir", value=150, heal_amount=20, cure_poison=True)
    SMOKE_BOMB = Item(name="Smoke Bomb", value=30)
    BONE_DUST = Item(name="Bone Dust", value=12)
    GOBLIN_EAR = Item(name="Goblin Ear", value=8)
    GOLD_POUCH = Item(name="Gold Pouch", value=40)
    CURSED_AMULET = Item(name="Cursed Amulet", value=75)
    DRAGON_SCALE = Item(name="Dragon Scale", value=120)

def use_item(item_used, character):
    old_health = character.hp
    if item_used.heal_amount > 0:
        healing = item_used.value.heal_amount
        character.hp = character.hp + healing
        if(character.hp > character.max_hp):
            character.hp = character.max_hp
        print(f"{character.name} was healed by {character.hp - old_health} hit points.")
        return True
    elif item_used.cure_poison:
        if character.poisoned:
            character.poisoned = False
            print(f"{character.name} is no longer poisoned.")
            return True
        else:
            print(f"{character.name} is not poisoned.")
            return False
    else:
        print("This item has no effect.")
        return False

    