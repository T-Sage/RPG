import pygame
class ItemMenu:
    def __init__(self, screen, game_state_manager, party, inventory):
        self.screen = screen
        self.game_state_manager = game_state_manager
        self.party = party
        self.inventory = inventory
	
    def run(self):
        # Font
        font = pygame.font.Font("fonts/PressStart2P-Regular.ttf", 16)
        title_font = pygame.font.Font("fonts/PressStart2P-Regular.ttf", 42)

        # Colors
        WHITE = (255, 255, 255)
        GRAY = (40, 40, 40)
        GOLD = (220, 180, 70)

        # Title
        title = title_font.render("INVENTORY", True, GOLD)
        self.screen.blit(title, (50, 30))

        # Display Gold
        gold_text = font.render(f"GOLD: {self.inventory.gold}", True, GOLD)
        self.screen.blit(gold_text, (50, 100))

        # Inventory rows
        start_x = 50
        start_y = 150
        row_width = self.screen.get_width() // 2 - 75
        row_height = 50
        row_spacing = 10

        for i, item in enumerate(self.inventory.items):

            x = start_x
            y = start_y + i * (row_height + row_spacing)

            # Draw row background
            item_rect = pygame.Rect(x, y, row_width, row_height)
            pygame.draw.rect(self.screen, GRAY, item_rect)

            # Get item information
            quantity = item[0]
            item_name = item[1].value.name

            # Render item information
            name_text = font.render(item_name, True, WHITE)
            quantity_text = font.render(f"x{quantity}", True, GOLD)

            # Display item information
            self.screen.blit(name_text, (x + 15, y + 15))
            self.screen.blit(
                quantity_text,
                (x + row_width - 75, y + 15)
            )