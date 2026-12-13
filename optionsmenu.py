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

        self.states = {'party screen':self.party_menu, 'item screen':self.item_menu}

        global button_x
        global party_button
        global item_button
        button_x = self.screen.get_width() // 2 + 100
        party_button = pygame.Rect(button_x, 200, button_width, button_height)
        item_button = pygame.Rect(button_x, 300, button_width, button_height)
    def run(self):
        self.screen.fill((0, 0, 0))
        # Button settings




        # Draw buttons
        pygame.draw.rect(self.screen, (60, 60, 60), party_button)
        pygame.draw.rect(self.screen, (60, 60, 60), item_button)

        # Button text
        button_font = pygame.font.Font(None, 32)

        party_text = button_font.render("Party", True, (255, 255, 255))
        item_text = button_font.render("Items", True, (255, 255, 255))

        self.screen.blit(party_text, party_text.get_rect(center=party_button.center))
        self.screen.blit(item_text, item_text.get_rect(center=item_button.center))

        # Handle button clicks

        self.states[options_state_manager.get_state()].run()

