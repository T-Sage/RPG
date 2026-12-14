import pygame
import partymenu
import itemmenu

button_width = 200
button_height = 60
button_x = 0
party_button = pygame.Rect(button_x, 200, button_width, button_height)
item_button = pygame.Rect(button_x, 300, button_width, button_height)


class OptionsStateManager:
    def __init__(self, current_state):
        self.current_state = current_state
    
    def get_state(self):
        return self.current_state
    
    def set_state(self, state):
        self.current_state = state

options_state_manager = OptionsStateManager('party screen')

class OptionsMenu:

    def __init__(self, screen, game_state_manager, party, inventory):
        self.screen = screen
        self.game_state_manager = game_state_manager
        self.party = party
        self.inventory = inventory
        self.party_menu = partymenu.PartyMenu(self.screen, self.game_state_manager, self.party)
        self.item_menu = itemmenu.ItemMenu(self.screen, self.game_state_manager, self.party, self.inventory)
        self.title_font = pygame.font.SysFont("georgia", 96, bold=True)
        self.menu_font = pygame.font.SysFont("georgia", 48, bold=True)
        self.hint_font = pygame.font.SysFont("arial", 24)
        self.regular_font = pygame.font.SysFont("georgia", 30)
        self.states = {'party screen':self.party_menu, 'item screen':self.item_menu}
        self.selected_option = 0
        global button_x
        global party_button
        global item_button
        button_x = self.screen.get_width() // 2 + 100
        button_width = self.screen.get_width() //2 - 200
        party_button = pygame.Rect(button_x, 100, button_width, button_height)
        item_button = pygame.Rect(button_x, 200, button_width, button_height)
        button_list = [party_button,item_button]
        self.selected_item = 0
        self.NUM_OPTIONS = 2

    def handle__option_state_change(self):
        if self.selected_option == 0:
            options_state_manager.set_state('party screen')
        if self.selected_option == 1:
            options_state_manager.set_state('item screen')

    def handle_event(self,event):
                    
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % self.NUM_OPTIONS
                self.handle__option_state_change()
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % self.NUM_OPTIONS
                self.handle__option_state_change()
            if event.key == pygame.K_ESCAPE:
                self.game_state_manager.set_state("overworld")
            

    def draw_button(self, text, center_y, is_selected, height=-1, btn_width = -1):
        btn_height = 75
        rect = pygame.Rect(0, 0, btn_width, btn_height)
        if height == -1: #if no height is input
            rect.center = ((self.screen.get_width()//4) *3, center_y) 
        else:
            rect.center = (center_y, height - btn_height)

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


    def run(self):
        self.screen.fill((0, 0, 0))
        # Button settings

        options = [
            "PARTY",
            "ITEMS",
        ]

        self.button_rects = []
    
        for i, label in enumerate(options):
            rect = self.draw_button(label, 100 + 100 * i, i == self.selected_option, btn_width = self.screen.get_width() //2 - 200)
            self.button_rects.append(rect)




        self.states[options_state_manager.get_state()].run()

