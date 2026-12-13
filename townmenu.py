import pygame
button_width = 200
button_height = 60
button_x = 0
exit_button= pygame.Rect(button_x, 200, button_width, button_height)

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
		global exit_button
		button_y= self.screen.get_height() - button_height - self.screen.get_height()//12
		button_x = self.screen.get_width() // 2 - button_width // 2
		exit_button = pygame.Rect(button_x, button_y, button_width, button_height)
		self.selected_option = 0  # 0: buy, 1: sell, 2: rest, 3, exit
		self.button_rects = []

		self.screen_state_manager = TownStateManager('menu')
		self.title_font = pygame.font.SysFont("georgia", 96, bold=True)
		self.menu_font = pygame.font.SysFont("georgia", 48, bold=True)
		self.hint_font = pygame.font.SysFont("arial", 24)

	
	
	def trigger_option(self):
		if self.screen_state_manager.get_state() == 'menu':
			if self.selected_option == 0:
				self.buy()
			elif self.selected_option == 1:
				self.sell()
			elif self.selected_option == 2:
				self.rest()
			else:
				self.game_state_manager.set_state('overworld')
			
	def draw_button(self, text, center_x, is_selected):
		btn_width, btn_height = self.screen.get_width()//5, 75
		rect = pygame.Rect(0, 0, btn_width, btn_height)
		rect.center = (center_x, self.screen.get_height() - btn_height)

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
		if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			if exit_button.collidepoint(event.pos):
				self.game_state_manager.set_state('overworld')
		if self.screen_state_manager.get_state() == 'menu':
			if event.type == pygame.KEYDOWN:
				if event.key == pygame.K_LEFT:
					self.selected_option = (self.selected_option - 1) % 4
				if event.key == pygame.K_RIGHT:
					self.selected_option= (self.selected_option + 1) % 4
				elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
					self.trigger_option()

	def buy(self):
		print("buy")

	def sell(self):
		print("sell")
	
	def rest(self):
		print("rest")


	def run(self):
		self.screen.fill((0, 0, 0))

		# Menu options
		options = [
			"BUY",
			"SELL",
			"REST",
			"QUIT"
		]

		self.button_rects = []

		for i, label in enumerate(options):
			rect = self.draw_button(label, self.screen.get_width() * (i + 0.5) / 4, i == self.selected_option)
			self.button_rects.append(rect)



	