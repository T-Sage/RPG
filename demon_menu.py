import pygame

button_width = 200
button_height = 60
button_x = 0
exit_button= pygame.Rect(button_x, 200, button_width, button_height)

class DemonMenu:
    def __init__(self, screen, game_state_manager, party, inventory):
        self.screen = screen
        self.game_state_manager = game_state_manager
        self.party = party
        self.inventory = inventory
        global button_x
        global exit_button
        button_x = self.screen.get_width() // 2 - button_width // 2
        exit_button = pygame.Rect(button_x, self.screen.get_height() // 2 - button_height // 2, button_width, button_height)


    def run(self):
        self.screen.fill((0, 0, 0))

        pygame.draw.rect(self.screen, (60, 60, 60), exit_button)

        button_font = pygame.font.Font("fonts/PressStart2P-Regular.ttf", 32)
        exit_button_text = button_font.render("Exit", True, (255, 255, 255))

        self.screen.blit(exit_button_text, exit_button_text.get_rect(center=exit_button.center))



    