import pygame
import locations
import quest_flags
button_width = 200
button_height = 60
button_x = 0
message_text_string = ""

class TownStateManager:
    def __init__(self, current_state):
        self.current_state = current_state

    def get_state(self):
        return self.current_state

    def set_state(self, state):
        self.current_state = state

class TownMenu:
    def __init__(self, screen, game_state_manager, party, inventory):
        self.screen = screen
        self.game_state_manager = game_state_manager
        self.party = party
        self.inventory = inventory
        global button_x
        button_y= self.screen.get_height() - button_height - self.screen.get_height()//12
        button_x = self.screen.get_width() // 2 - button_width // 2
        self.selected_option = 0  # 0: buy, 1: sell, 2: rest, 3, exit
        self.button_rects = []
        self.selected_item= 0
        self.screen_state_manager = TownStateManager('menu')
        self.title_font = pygame.font.SysFont("georgia", 96, bold=True)
        self.menu_font = pygame.font.SysFont("georgia", 48, bold=True)
        self.hint_font = pygame.font.SysFont("arial", 24)
        self.regular_font = pygame.font.SysFont("georgia", 30)
        self.num_to_sell = 0
        self.num_to_buy = 0
        self.already_set_demon_state = False
    
        self.confirmed_selected_item = None
    def trigger_menu_option(self):
        if self.selected_option == 0:
            self.screen_state_manager.set_state('buy')
            self.selected_item = 0
        elif self.selected_option == 1:
            self.selected_item = 0
            self.screen_state_manager.set_state('sell')
        elif self.selected_option == 2:
            self.rest()
        else:
            self.already_set_demon_state = False
            self.game_state_manager.set_state('overworld')
            
            
    def draw_button(self, text, center_x, is_selected, height=-1, btn_width = -1):
        if btn_width == -1: #if no btn_width passed
            btn_width = self.screen.get_width()//5
        btn_height = 75
        rect = pygame.Rect(0, 0, btn_width, btn_height)
        if height == -1: #if no height is input
            rect.center = (center_x, self.screen.get_height() - btn_height)
        else:
            rect.center = (center_x, height - btn_height)

        # Semi-transparent dark panel for readability over PlacementSample.png
        panel = pygame.Surface((btn_width, btn_height), pygame.SRCALPHA)
        if is_selected:
            panel.fill((30, 30, 40, 220))
            border_color = (255, 215, 0)  # Gold highlight
            text_color = (255, 215, 0)
        else:
            panel.fill((15, 15, 20, 170))
            border_color = (140, 140, 140)
            text_color = (235, 235, 235)

        self.screen.blit(panel, rect.topleft)
        pygame.draw.rect(self.screen, border_color, rect, width=3, border_radius=10)

        text_surf = self.menu_font.render(text, True, text_color)
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)

        return rect

    def handle_event(self, event):
        global message_text_string
        if self.screen_state_manager.get_state() == 'demon defeated':
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                message_text_string = ""
                self.screen_state_manager.set_state('menu')
        elif self.screen_state_manager.get_state() == 'menu':
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.selected_option = (self.selected_option - 1) % 4
                if event.key == pygame.K_RIGHT:
                    self.selected_option = (self.selected_option + 1) % 4
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.trigger_menu_option()

        elif self.screen_state_manager.get_state() == 'sell':
            if self.confirmed_selected_item == None:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        self.selected_item = (self.selected_item - 1) % len(self.inventory.items)
                    elif event.key == pygame.K_RIGHT:
                        self.selected_item = (self.selected_item + 1) % len(self.inventory.items)
                    elif event.key == pygame.K_RETURN:
                        self.confirmed_selected_item = self.inventory.items[self.selected_item]
                        self.num_to_sell = 0
                    elif event.key == pygame.K_ESCAPE:
                        self.selected_item = 0
                        self.screen_state_manager.set_state('menu')
            else:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP and self.num_to_sell < self.confirmed_selected_item[0]:
                        self.num_to_sell = self.num_to_sell + 1
                    if event.key == pygame.K_DOWN and self.num_to_sell > 0:
                        self.num_to_sell = self.num_to_sell - 1
                    if event.key == pygame.K_ESCAPE:
                        self.confirmed_selected_item = None
                        message_text_string = ""
                    if event.key == pygame.K_RETURN:
                        self.sell()

        elif self.screen_state_manager.get_state() == 'buy':
            if event.type == pygame.KEYDOWN:
                if self.confirmed_selected_item == None:
                    if event.key == pygame.K_LEFT:
                        self.selected_item = (self.selected_item - 1) % len(locations.locations[8].items_for_sale)
                    elif event.key == pygame.K_RIGHT:
                        self.selected_item = (self.selected_item + 1) % len(locations.locations[8].items_for_sale)
                    elif event.key == pygame.K_RETURN:
                        self.confirmed_selected_item = locations.locations[8].items_for_sale[self.selected_item]
                        self.num_to_buy = 0
                    elif event.key == pygame.K_ESCAPE:
                        self.selected_item = 0
                        self.screen_state_manager.set_state('menu')
                else:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP and (self.num_to_buy + 1) * self.confirmed_selected_item.value.value <= self.inventory.gold:
                            self.num_to_buy = self.num_to_buy + 1
                        if event.key == pygame.K_DOWN and self.num_to_buy > 0:
                            self.num_to_buy = self.num_to_buy - 1
                        if event.key == pygame.K_ESCAPE:
                            self.confirmed_selected_item = None
                            message_text_string = ""
                        if event.key == pygame.K_RETURN:
                            self.buy()
                    

    def buy(self):
        user_has_item = False
        for item in self.inventory.items:
            if item[1] == self.confirmed_selected_item:
                item[0] = item[0] + self.num_to_buy
                self.inventory.gold = self.inventory.gold - (self.confirmed_selected_item.value.value * self.num_to_buy)
                user_has_item = True
        if(user_has_item == False):
            self.inventory.items.append([self.num_to_buy, self.confirmed_selected_item])
        
        self.confirmed_selected_item = None
        self.selected_item =  0
        self.screen_state_manager.set_state('menu')
        global message_text_string
        message_text_string = ""

    def sell(self):
        self.inventory.gold = self.inventory.gold + (self.confirmed_selected_item[1].value.value * self.num_to_sell)
        self.confirmed_selected_item[0] = self.confirmed_selected_item[0] - self.num_to_sell
        if self.confirmed_selected_item[0] == 0: #if player now has 0 of the item
            del(self.inventory.items[self.selected_item])

        self.confirmed_selected_item = None
        self.selected_item = 0
        self.screen_state_manager.set_state('menu')
        global message_text_string
        message_text_string = ""
    
    def rest(self):
        for character in self.party:
            character.hp = character.max_hp
            character.alive = True
            if hasattr(character, "total_spell_slots"):
                character.remaining_spell_slots = character.total_spell_slots


    def run(self):
        if quest_flags.QuestFlagManager.defeated_demon == True and self.already_set_demon_state == False:
            self.screen_state_manager.set_state('demon defeated')
            self.already_set_demon_state = True
        global message_text_string
        self.screen.fill((0, 0, 0))

        if self.screen_state_manager.get_state() != 'demon defeated':
                
            # Menu options
            options = [
                "BUY",
                "SELL",
                "REST",
                "QUIT"
            ]

            self.button_rects = []
            if self.screen_state_manager.get_state() == 'sell':
                if self.confirmed_selected_item != None:
                    text = self.regular_font.render(f"How many {self.confirmed_selected_item[1].value.name}s do you want to sell: {self.num_to_sell}.", True,(235, 235, 235))
                    message_text_string = f"How many {self.confirmed_selected_item[1].value.name}s do you want to sell: {self.num_to_sell}."

                for i, item in enumerate(self.inventory.items):
                    rect_text = f"{item[1].value.name} {item[0]}x"
                    rect = self.draw_button(rect_text, self.screen.get_width() * (i + 0.5) / len(self.inventory.items), i == self.selected_item, height=300, btn_width=self.screen.get_width()//(len(self.inventory.items) + 1))
                    
            if self.screen_state_manager.get_state() == 'buy':
                if self.confirmed_selected_item != None:
                    message_text_string = f"How many {self.confirmed_selected_item.value.name}s do you want to buy: {self.num_to_buy}."

                    

                for i, item in enumerate(locations.locations[8].items_for_sale):
                    rect_text = f"{item.value.name}: {item.value.value} gold"
                    rect = self.draw_button(rect_text, self.screen.get_width() * (i + 0.5) / len(locations.locations[8].items_for_sale), i == self.selected_item, height=300, btn_width=self.screen.get_width()//(len(locations.locations[8].items_for_sale) + 1))

            for i, label in enumerate(options):
                rect = self.draw_button(label, self.screen.get_width() * (i + 0.5) / 4, i == self.selected_option)
                self.button_rects.append(rect)
            
            town_text = self.title_font.render("Town", True, (235,235,235))
            text_rect= town_text.get_rect(center=(self.screen.get_width()//2,50))
            self.screen.blit(town_text, text_rect)
            gold_text = self.menu_font.render(F"Gold: {self.inventory.gold}", True, (235,235,235))
            gold_text_rect = gold_text.get_rect(center=(150,50))
            self.screen.blit(gold_text, gold_text_rect)

            
            
        else:
            message_text_string = "Thank you so much for saving our kingdom, adventurers. You will go down in history! THE END"
        message_text = self.regular_font.render(message_text_string, True, (235,235,235))
        message_rect =  message_text.get_rect(center=(self.screen.get_width()//2, self.screen.get_height()//2))
        self.screen.blit(message_text, message_rect)

    
