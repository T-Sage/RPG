#The overworld's height, the overworld's width, and the number of tiles the party can see in any direction.
import dialogue
import sys
import random
import time
import monster_creation
import quest_flags
from overworldTemplate import overworldTemplate
from items import Item, Items, use_item
from locations import locations
from character_creation import *
from combat_engine import Encounter, combat
OVERWORLD_HEIGHT = 50
OVERWORLD_WIDTH = 50
PARTY_VISION_RANGE = 3
MAP_BOUNDARY = PARTY_VISION_RANGE    #The number of tiles away from the edge of the map the party must be. This is to prevent negative index lookups.
overworldMap = []
#TODO create an actual starting location other than the top left of the continent.
player_x_coordinate = 20
player_y_coordinate = 17
#these two variables are used to handle tutorial text that only gets said one time. the same index in both represent the same tutorial.
#i.e. tutorial_status[0] corresponds to TUTORIAL_TEXT[0]. tutorial_status = True indicates that the tutorial text needs to be printed the next time it is appropriate to do so.
tutorial_status = [True, True]
TUTORIAL_TEXT = ["To select what direction to move, type north, east, south, or west, or n, e, s, or w.", "At a town, you may buy, sell, rest, or exit. Additionally, you may talk with the leader of the town with the talk commmand."]
party = [Fighter(), Wizard(), Rogue(), Cleric()]
num_steps_no_combat = 0
game_difficulty = 3

class Inventory:
    def __init__(self):
        self.gold = 100
        self.items = [[3, Items.POTION], [2, Items.ANTIDOTE], [3, Items.BANDAGE]]

user_inventory = Inventory()

def setupMap():
    #instantiate overworldMap as an OVERWORLD_HEIGHT X OVERWORLD_WIDTH 2d array filled with None objects.
    for i in range(0,OVERWORLD_HEIGHT):
        overworldMap.append([])
        for j in range(0, OVERWORLD_WIDTH):
            overworldMap[i].append(None)
    
    #for every element in every row of the overworld template, fill overworldMap at the corresponding index with a pointer to the correct location based on the template
    for indexI, row in enumerate(overworldTemplate):
        for  indexJ, element in enumerate(row):
            result = -1
            if element == 'o':
                result = 0 #index 0 is ocean
            elif element == 'p':
                result = 1 #index 1 is plains
            elif element == 'f':
                result = 2 #index 2 is forest
            elif element == 'd':
                result = 3 #index 3 is desert
            elif element == 'm':
                result = 4 #index 4 is mountain
            elif element == 'T':
                result = 8 #index 8 is starter town
            elif element == 'D':
                result = 9 #index 9 is the demon
            elif element == "NW":
                result = 11
            elif element == "N":
                result = 12
            elif element == "NE":
                result = 13
            elif element == "W":
                result = 14
            elif element == "E":
                result = 15
            elif element == "SW":
                result = 16
            elif element == "S":
                result = 17
            elif element == "SE":
                result = 18

            else:
                break
            overworldMap[indexI][indexJ] = locations[result]

# print out a grid around the player location PARTY_VISION_RANGE away from the player in all directions
def player_view():
    for i in range(PARTY_VISION_RANGE * 2 + 1):
        for j in range(PARTY_VISION_RANGE * 2 + 1):
            if i == PARTY_VISION_RANGE and j == PARTY_VISION_RANGE:
                print("X ", end="")
            else:
                print(f"{overworldMap[player_y_coordinate - PARTY_VISION_RANGE + i][player_x_coordinate - PARTY_VISION_RANGE + j].displayChar} ", end="")
        print()

#debug function, print the entire overworld map.
def print_map():
    for index, row in enumerate(overworldMap):
        print(index, end=" ")
        for element in row:
            if element != None:
                print(f"{element.displayChar} ", end="")
            else:
                print(f"-", end="")
        print()

def printInventory():
    global user_inventory
    user_inventory.items = sorted(user_inventory.items, key=lambda x: x[1].name) #sort the inventory alphabetically before printing
    print(f"Inventory: \nGold: {user_inventory.gold}", end="")
    for item in user_inventory.items:
        print(f", {item[0]} {item[1].value.name}s", end="")
    print(".")

def printParty():
    for index, character in enumerate(party):
        print(f"{character.name}: HP: {character.hp}/{character.max_hp}", end="")
        if(index < len(party) -1):
            print(", ", end ="")
        else:
            print(".")

#handles text input and player movement. Might want to split up text input and handling player movement in separate functions in the future.
def handle_input():
    global player_y_coordinate
    global player_x_coordinate
    global tutorial_status
    if tutorial_status[0] == True:
        print(TUTORIAL_TEXT[0])
        tutorial_status[0] = False
    while True:
        selection = input().strip().casefold()

        # menu options
        #if selection == "menu": print out a menu, or something like that.
        if selection == "quit":
            sys.exit(0)

        elif selection == "fight":
            initiate_combat(player_x_coordinate, player_y_coordinate)

        elif selection == "item" or selection == "use":
            handle_item_use()

        elif selection == "inventory" or selection == "bag":
            printInventory()
            
        elif selection == "status" or selection == "party":
            printParty()

        elif selection == "map":
            player_view()

        #debug commands
        elif selection == "dialogue":
            dialogue.dialogue(dialogue.TEST_DIALOGUE)
        elif selection == "damage":
            char_selection = input("Select character to damage:\n>").strip().casefold()
            conf_char_selection = None
            # if the input matches a character name in the party, lock in selection and proceed
            for character in party:
                if character.name.casefold() == char_selection:
                    conf_char_selection = character
                    break
            if conf_char_selection == None:
                print("selection invalid.")
                continue
            else:
                damage = int(input("select amount of damage: \n"))
                conf_char_selection.hp = conf_char_selection.hp - damage
                
                

        # movement options
        elif selection == "n" or selection == "north":
            if player_y_coordinate <= MAP_BOUNDARY: #if player is on the topmost boundary of the world
                print("Cannot enter the ocean.")
                continue #nonsuccessful move, so loop again
            else:
                player_y_coordinate = player_y_coordinate - 1
                break #successful move, leave loop
        elif selection == "e" or selection == "east":
            if player_x_coordinate >= OVERWORLD_WIDTH - MAP_BOUNDARY - 1: #if player is on the rightmost boundary of the world
                print("Cannot enter the ocean.")
                continue #nonsuccessful move, so loop again
            else:
                player_x_coordinate = player_x_coordinate + 1
                break
        elif selection == "s" or selection == "south":
            if player_y_coordinate >= OVERWORLD_HEIGHT - MAP_BOUNDARY - 1: #if player is on the bottommost boundary of the world
                print("Cannot enter the ocean.")
                continue #nonsuccessful move, so loop again
            else:
                player_y_coordinate = player_y_coordinate + 1
                break
        elif selection == "w" or selection == "west":
            if player_x_coordinate <= MAP_BOUNDARY: #if player is on the leftmmost boundary of the world
                print("Cannot enter the ocean.")
                continue #nonsuccessful move, so loop again
            else:
                player_x_coordinate = player_x_coordinate - 1
                break
        else:
            print("Invalid command, please try again.")
            continue #unsuccessful command, so loop again.
    player_view()
    check_new_position()

def move(selection):
    global player_x_coordinate
    global player_y_coordinate

    if selection == "n":
        if player_y_coordinate <= MAP_BOUNDARY:  # if player is on the topmost boundary of the world
            return "Cannot enter the ocean." # unsuccessful move, inform player and leave function call
        else:
            player_y_coordinate = player_y_coordinate - 1
            return ""  # successful move, update player and leave function call

    elif selection == "e":
        if player_x_coordinate >= OVERWORLD_WIDTH - MAP_BOUNDARY - 1:  # if player is on the rightmost boundary of the world
            return "Cannot enter the ocean."
        else:
            player_x_coordinate = player_x_coordinate + 1
            return ""

    elif selection == "s":
        if player_y_coordinate >= OVERWORLD_HEIGHT - MAP_BOUNDARY - 1:  # if player is on the bottommost boundary of the world
            return "Cannot enter the ocean."

        else:
            player_y_coordinate = player_y_coordinate + 1
            return ""
    elif selection == "w":
        if player_x_coordinate <= MAP_BOUNDARY:  # if player is on the leftmost boundary of the world
            return "Cannot enter the ocean."

        else:
            player_x_coordinate = player_x_coordinate - 1
            return ""

    return ""

def check_tile_event():
    tile = overworldMap[player_y_coordinate][player_x_coordinate]
    if tile.location_type == "geography":
        if random_combat_generation():
            return "combat"
        elif tile.location_type == "town":
            return "town"
        elif tile.location_type == "quest" and tile.identifier == "demon":
            return "demon"
        return None

#The function that handles what is supposed to happen when the player moves onto a new space. 
def check_new_position():
    new_position = overworldMap[player_y_coordinate][player_x_coordinate]
    #print(f"The identifier of the tile you stepped on is {new_position.identifier}.") #debug print statement
    if new_position.location_type == "geography":
        if random_combat_generation():
            initiate_combat(player_x_coordinate, player_y_coordinate)
        print(f"You entered a {new_position.identifier}") #if the player has landed on a generic piece of land
    elif new_position.location_type == "town": #if the player lands on a town
        entered_town(new_position)
    elif new_position.location_type == "quest":
        if new_position.identifier == "demon":
            demon_interaction()
    
# handles when a player enters a town
def entered_town(town):
    global tutorial_status

    while True:
        print(f"You are in {town.identifier}")
        if tutorial_status[1] == True:
            print(TUTORIAL_TEXT[1])
            tutorial_status[1] = False
        selection = input().strip().casefold()
        
        if selection == "buy":
            buy(town.items_for_sale)
            continue
        elif selection == "sell":
            sell()
            continue
        elif selection == "talk":
            king_interaction()
        elif selection == "rest":
            for character in party:
                character.hp = character.max_hp
                character.alive = True
            print("You rest at the inn. HP Restored.")
        elif selection == "exit":
            player_view()
            print("You leave the town.")
            break
        else:
            print("Invalid command, please try again.")
            continue #unsuccessful command, so loop again.

def buy(items_for_sale):
    #print out what items can be bought from the town
    print("Items for sale:", end = " ")
    for index, item in enumerate(items_for_sale):
        end = ""
        if index == len(items_for_sale) - 1:
            end = ".\n"
        else:
            end = ", "
        print(f"{item.value.name}: {item.value.value} gold", end=end)
    
    item_selection = input("Select item to buy:\n>").strip().casefold()
    conf_item_selection = None
    conf_item_index = None
    # if the input matches an item name in the inventory, lock in selection and proceed
    for index, item in enumerate(items_for_sale):
        if item.value.name.casefold() == item_selection:
            conf_item_selection = item
            conf_item_index = index
            break
    if conf_item_selection == None:
        print("selection invalid.")
        return
    else:
        num_to_buy = int(input(f"Select amount to buy: \n"))
        value = num_to_buy * conf_item_selection.value.value
        if value > user_inventory.gold:
            print(f"You do not have enough gold to buy {num_to_buy} {conf_item_selection.value.name}s.")
        else:
            #check if user_inventory already has the item
            user_has_item = False
            for item in user_inventory.items:
                if item[1] == conf_item_selection:
                    item[0] = item[0] + num_to_buy
                    user_inventory.gold = user_inventory.gold - value
                    user_has_item = True
            if(user_has_item == False):
                user_inventory.items.append([num_to_buy, conf_item_selection])
            print("Purchase complete.")
                

def sell():
    global user_inventory
    printInventory()
    item_selection = input("Select item to sell:\n>").strip().casefold()
    conf_item_selection = None
    conf_item_index = None
    # if the input matches an item name in the inventory, lock in selection and proceed
    for index, item in enumerate(user_inventory.items):
        if item[1].value.name.casefold() == item_selection:
            conf_item_selection = item
            conf_item_index = index
            break
                
    if conf_item_selection == None:
        print("selection invalid.")
        return
    else:
        num_to_sell = int(input(f"you have {item[0]}. Select amount to sell: \n"))
        if num_to_sell > item[0]: #if number to sell is higher than the amount owned
            print("Invalid amount.")
            return
        user_inventory.gold = user_inventory.gold + (item[1].value.value * num_to_sell)
        conf_item_selection[0] = conf_item_selection[0] - num_to_sell
        if conf_item_selection[0] <= 0: #if player now has 0 of the item
            del user_inventory.items[conf_item_index]
        print("Sale Complete.")

def random_combat_generation():
    global num_steps_no_combat
    if random.randint(1,10) == 10 or num_steps_no_combat >= 9: #10% chance for encounter, or guaranteed on the 10th step without fighting
        num_steps_no_combat = 0
        return True
        #initiate_combat(player_x_coordinate, player_y_coordinate)
    else:
        num_steps_no_combat = num_steps_no_combat + 1
        return False

                
def start_encounter(x, y, enemies=None):

    if not enemies: #if not passed a list of enemies, aka a random encounter
        zone_index = overworldMap[y][x].index
        if not (1 <= zone_index <= 4):
            print("There are no enemies to fight here.")
            return None
        enemies = monster_creation.enemy_creation(zone_index, game_difficulty, 1)
    return enemies

def apply_victory_rewards(enemies):
    messages = []
    total_xp = sum(e.experience for e in enemies)
    xp_per_member = total_xp // len(party)
    messages.append(f"Victory! Total XP earned: {total_xp} ({xp_per_member}) per member")
    for character in party:
        character.xp += xp_per_member
        level_up_check(character)

    possible_drops = [d for e in enemies for d in e.item_drops]
    if possible_drops:
        for _ in range(random.randint(0, 2)):
            item = random.choice(possible_drops)
            for entry in user_inventory.items:
                if entry[1] == item:
                    entry[0] += 1
                    break
            else:
                user_inventory.items.append([1, item])
            messages.append(f"Found 1 {item.value.name}")
    return messages

def initiate_combat(x, y, enemies=None):
    enemies = start_encounter(x, y, enemies)
    if enemies is None:
        print("No enemies to fight here")
        return

    print("You are being attacked!")
    time.sleep(2)

    victory = combat(Encounter(party, enemies, positions={}, battle_grid={}))
    if victory:
        for line in apply_victory_rewards(enemies):
            print(line)
        player_view()
    return(victory)

def level_up_check(character):
        if character.xp >= character.level * 100:
            character.xp -= character.level * 100
            character.level += 1
            character.max_hp += 10
            if character.alive == True:
                character.hp = character.max_hp
            print(f"{character.name} has leveled up to level {character.level}! HP increased to {character.max_hp}.")

def handle_item_use():
    printInventory()
    selection = input("Please Select an Item to use: ").strip().casefold()
    conf_item_selection = None
    conf_item_index = None
    for index, item in enumerate(user_inventory.items):
        if item[1].value.name.casefold() == selection:
            conf_item_selection = item
            conf_item_index = index
            break
    if conf_item_selection == None:
        print("selection invalid.")
        return
    else:
        char_selection = input("Select character to use item on:\n>").strip().casefold()
        conf_char_selection = None
        # if the input matches a character name in the party, lock in selection and proceed
        for character in party:
            if character.name.casefold() == char_selection:
                conf_char_selection = character
                break
        if conf_char_selection == None:
            print("selection invalid.")
            return
        else:
            success = use_item(conf_item_selection[1],conf_char_selection) #send the item constant to the function to tell it which item to use, and then also which character to use it on
            if(success == True):
                conf_item_selection[0] = conf_item_selection[0] - 1
                if conf_item_selection[0] <= 0:
                    del user_inventory.items[conf_item_index]
            else:
                print("item use error")

def demon_interaction():
    if quest_flags.talked_to_king == False:
        dialogue.dialogue(dialogue.DEMON_LEAVE_DIALOGUE)
    else:
        dialogue.dialogue(dialogue.DEMON_FIGHT_DIALOGUE)
        num_steps_no_combat = 0
        enemies = [monster_creation.Demon(), monster_creation.Goblin_Minion(),monster_creation.Goblin_Minion(),monster_creation.Goblin_Minion()]
        victory = initiate_combat(0,0,enemies)
        if victory == True:
            quest_flags.defeated_demon = True
            for location in overworldMap:
                if location.identifier == "demon":
                    location = locations[2]
        
def king_interaction():
    if quest_flags.talked_to_king == True and quest_flags.defeated_demon == False:
            dialogue.dialogue(dialogue.ALREADY_TALKED_TO_KING_DIALOGUE)
    elif quest_flags.talked_to_king == True and quest_flags.defeated_demon == True:
        dialogue.dialogue(dialogue.CELEBRATION_DIALOGUE)
        user_inventory.gold = user_inventory.gold + 1000
    else:
        dialogue.dialogue(dialogue.KING_DIALOGUE)
        quest_flags.talked_to_king = True

def main():
    setupMap()
    player_view()
    while True:
        handle_input() # handle player movement

if __name__ == "__main__":
    main()
