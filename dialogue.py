#Document for defining all dialogue in the game. Overworld.py will call the functions as necessary. 

def dialogue(dialogue_string):
    lines = dialogue_string.splitlines()
    for line in lines:
        print(line, end = "")
        input() #press enter to continue dialogue
    print("Dialogue_complete") #debug

TEST_DIALOGUE = (
"Hello Adventurer. This is a test Dialogue\n" +
"I am glad you have come to our kingdom to help us with our problem.\n" +
"For months, we have been attacked by bandits and beasts!! Right outside of our town's walls.\n" +
"Please help keep us safe by slaying those who mean to harm our citizens.\n" +
"Feel free to rest at the inn for free whenever you like as compensation."
)

