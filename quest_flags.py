class Quest_Flags():
    def __init__(self):
        self.talked_to_king = False
        self.defeated_demon = False

        self.dict = {
            'talked_to_king': 'talked_to_king',
            'defeated_demon': 'defeated_demon'
        }

    def set_flag(self, flag_str, result):
        flag = self.dict[flag_str]
        setattr(self, flag, result)

QuestFlagManager = Quest_Flags()