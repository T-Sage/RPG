#Document for defining all dialogue in the game. Overworld.py will call the functions as necessary. 

def dialogue(dialogue_tuple):
    lines = dialogue_tuple[1].splitlines()
    print(dialogue_tuple[0]) #dialogue_tuple[0] is the speaking character's name
    for line in lines:
        print(line, end = "")
        input() #press enter to continue dialogue
    print("Dialogue_complete") #debug

TEST_DIALOGUE = (
"King:",

"Hello Adventurer. This is a test Dialogue\n" +
"I am glad you have come to our kingdom to help us with our problem.\n" +
"For months, we have been attacked by bandits and beasts!! Right outside of our town's walls.\n" +
"Please help keep us safe by slaying those who mean to harm our citizens.\n" +
"Feel free to rest at the inn for free whenever you like as compensation."
)

KING_DIALOGUE = (
    "King:",

    "Welcome to our town, Adventurers!\n" +
    "Thank you for coming to help us.\n" +
    "Our lands have been plagued with monsters.\n" +
    "Our soldiers spotted a demon in the forest to the south, he must be to blame!\n" +
    "Please, find him and kill him!\n" +
    "Please! Save our land!" 
)

ALREADY_TALKED_TO_KING_DIALOGUE = (
    "King:",

    "That conniving demon in the south, he's ruining our land!"
)

CELEBRATION_DIALOGUE = (
    "King:",

    "Oh my dear adventurers, Thank you so much for defeating the evil Demon!\n" +
    "The kingdom is prospering once more! Please, take this gold as a reward.\n" +
    "You will go down in history as the great heroes of these lands!!\n" +
    "END OF GAME"
)

DEMON_LEAVE_DIALOGUE = (
    "Demon:",

    "Leave mortal, you are beneath me."
)

DEMON_FIGHT_DIALOGUE = (
    "Demon:",

    "Oh, you think you can kill me?\n" +
    "Oh please. If you want to throw your life away, be my guest."
)