import pygame
class PartyMenu:
	def __init__(self, screen, game_state_manager, party):
		self.screen = screen
		self.game_state_manager = game_state_manager
		self.party = party
	
	def run(self):
		self.screen.fill((0, 0, 0))

		# Font
		font = pygame.font.Font("fonts/PressStart2P-Regular.ttf", 16)
		title_font = pygame.font.Font("fonts/PressStart2P-Regular.ttf", 42)

		# Colors
		WHITE = (255, 255, 255)
		GRAY = (40, 40, 40)
		GOLD = (220, 180, 70)

		# Title
		title = title_font.render("PARTY STATUS", True, GOLD)
		self.screen.blit(title, (50, 30))

		# Character panels
		start_y = 80
		panel_height = 100
		panel_width = 500

		for i, character in enumerate(self.party):
			x = 50
			y = start_y + (i * (panel_height + 15))

			# Draw panel background
			pygame.draw.rect(
				self.screen,
				GRAY,
				(x, y, panel_width, panel_height)
			)

			# Draw character stats
			name = font.render(f"{character.name} - Level {character.level}", True, GOLD)
			hp = font.render(
				f"HP: {character.hp} / {character.max_hp}",
				True,
				WHITE
			)
			ac = font.render(f"AC: {character.ac}", True, WHITE)
			xp = font.render(f"XP: {character.xp}", True, WHITE)

			# Display text
			self.screen.blit(name, (x + 15, y + 10))
			self.screen.blit(hp, (x + 15, y + 40))
			self.screen.blit(ac, (x + 220, y + 40))
			self.screen.blit(xp, (x + 220, y + 70))

		pygame.display.flip()