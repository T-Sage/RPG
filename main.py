import pygame
import overworld
import optionsmenu
import townmenu
import demon_menu
import locations
SCREEN_WIDTH = 1920 // 2
SCREEN_HEIGHT = 1080 // 2
DISPLAY_TILE_SIZE = 48
WORLD_TILE_ASSET_PATH = "assets/OverworldTileset.png"
PLAYER_CHAR_ASSETS = "assets/Sprites/PlayerCharacter.png"
SOURCE_TILE_SIZE = 16

PLAYER_ANIMATION_SPEED = 100 # milliseconds per frame
PLAYER_MOVEMENT_SPEED = 150 # milliseconds per tile
PLAYER_FRAME_COUNT = 8

dt = 0

party = overworld.party
inventory = overworld.user_inventory


def cut_tile(tileset, column, row):
	rect = pygame.Rect(
		column * SOURCE_TILE_SIZE,
		row * SOURCE_TILE_SIZE,
		SOURCE_TILE_SIZE,
		SOURCE_TILE_SIZE
	)
	tile = tileset.subsurface(rect).copy()
	return pygame.transform.scale(tile, (DISPLAY_TILE_SIZE, DISPLAY_TILE_SIZE))


def load_player_spritesheet(path):

    spritesheet = pygame.image.load(path).convert_alpha()

    animations = {
        "s": [],
        "w": [],
        "n": [],
        "e": []
    }

    for column in range(24):

        rect = pygame.Rect(
            column * SOURCE_TILE_SIZE,
            0,
            SOURCE_TILE_SIZE,
            SOURCE_TILE_SIZE
        )

        frame = spritesheet.subsurface(rect).copy()

        frame = pygame.transform.scale(
            frame,
            (DISPLAY_TILE_SIZE, DISPLAY_TILE_SIZE)
        )

        if column < 8:
            animations["s"].append(frame)

        elif column < 16:
            animations["w"].append(frame)

        else:
            animations["n"].append(frame)

    animations["e"] = [
        pygame.transform.flip(frame, True, False)
        for frame in animations["w"]
    ]

    return animations


def draw_overworld(screen, tiles, player_image=None):
	player_x = overworld.player_x_coordinate
	player_y = overworld.player_y_coordinate

	world_width = overworld.OVERWORLD_WIDTH * DISPLAY_TILE_SIZE
	world_height = overworld.OVERWORLD_HEIGHT * DISPLAY_TILE_SIZE

	camera_x = player_x * DISPLAY_TILE_SIZE + DISPLAY_TILE_SIZE // 2 - SCREEN_WIDTH // 2
	camera_y = player_y * DISPLAY_TILE_SIZE + DISPLAY_TILE_SIZE // 2 - SCREEN_HEIGHT // 2

	camera_x = max(0, min(camera_x, world_width - SCREEN_WIDTH))
	camera_y = max(0, min(camera_y, world_height - SCREEN_HEIGHT))

	start_x = camera_x // DISPLAY_TILE_SIZE
	start_y = camera_y // DISPLAY_TILE_SIZE
	end_x = min(
		overworld.OVERWORLD_WIDTH,
		(camera_x + SCREEN_WIDTH) // DISPLAY_TILE_SIZE + 1,
	)
	end_y = min(
		overworld.OVERWORLD_HEIGHT,
		(camera_y + SCREEN_HEIGHT) // DISPLAY_TILE_SIZE + 1,
	)

	for map_y in range(start_y, end_y):
		for map_x in range(start_x, end_x):
			location = overworld.overworldMap[map_y][map_x]
			tile = tiles.get(location.identifier) if location is not None else None

			screen_x = map_x * DISPLAY_TILE_SIZE - camera_x
			screen_y = map_y * DISPLAY_TILE_SIZE - camera_y

			if tile is not None:
				screen.blit(tile, (screen_x, screen_y))

	player_screen_x = player_x * DISPLAY_TILE_SIZE - camera_x
	player_screen_y = player_y * DISPLAY_TILE_SIZE - camera_y

	if player_image:
		screen.blit(player_image, (player_screen_x, player_screen_y))
	else:
		pygame.draw.rect(
			screen,
			(70, 130, 240),
			(player_screen_x, player_screen_y, DISPLAY_TILE_SIZE, DISPLAY_TILE_SIZE),
		)

class PlayerAnimation:

	def __init__(self, animations):
		self.animations = animations

		self.direction = "s"
		self.current_frame = 0
		self.animation_timer = 0

	def update(self, dt, moving):

		if not moving:
			self.current_frame = 0
			self.animation_timer = 0
			return

		self.animation_timer += dt

		if self.animation_timer >= PLAYER_ANIMATION_SPEED:

			self.animation_timer -= PLAYER_ANIMATION_SPEED

			self.current_frame = (
                self.current_frame + 1
			) % PLAYER_FRAME_COUNT

	def set_direction(self, direction):

		if self.direction != direction:
			self.direction = direction
			self.current_frame = 0
			self.animation_timer = 0

	def get_image(self):

		return self.animations[self.direction][self.current_frame]

class GameStateManager:
	def __init__(self, current_state):
		self.current_state = current_state
	
	def get_state(self):
		return self.current_state
	
	def set_state(self, state):
		self.current_state = state

#IMPORTANT INFO FOR SCREEN CLASSES (MAIN MENU, OVERWORLD, COMBAT)
#If you need a variable for a screen that exists only in that screen and it relies on pygame's initial setup (like the screen being available) it must be declared in the INIT function, see self.font in main menu
#self.font depends on pygame's screen being initalized. This works because screen initialization happens after pygame initialization. You will get errors about the screen not being initialized otherwise.
#Screen variables that don't require pygame initialization (see movement_timer in Overworld) can be made the normal way as just a class variable outside of the init function.

class MainMenu:
	def __init__(self, screen, game_state_manager):
		self.screen = screen
		self.game_state_manager = game_state_manager
		self.font = pygame.font.SysFont(None, 48)
		self.text_surface = self.font.render("This is the main menu. Hit enter to proceed.", True, (255, 255, 255))
		self.text_rect = self.text_surface.get_rect(center=(SCREEN_WIDTH/2,SCREEN_HEIGHT/2))

	def run(self):
		#All Main Menu Behavior is defined here
		

		self.screen.fill('black')
		self.screen.blit(self.text_surface, self.text_rect)	



class Overworld:
	movement_timer = 0
	last_direction = None


	key_directions = {
		pygame.K_UP: "n",
		pygame.K_RIGHT: "e",
		pygame.K_DOWN: "s",
		pygame.K_LEFT: "w"
	}

	def __init__(self, screen, game_state_manager, tiles, player):
		self.screen = screen
		self.game_state_manager = game_state_manager
		self.tiles = tiles
		self.player = player
	
	def run(self):
		#All overworld behavior is defined here
		# Check keyboard input
		keys = pygame.key.get_pressed()

		direction = next(
			(
				direction
				for key, direction in self.key_directions.items()
				if keys[key]
			),
			None
		)

		moving = direction is not None

		# Handle movement
		if moving:
			self.player.set_direction(direction)

			if direction != self.last_direction:
				self.movement_timer = 0

				message = overworld.move(direction)
				if overworld.player_x_coordinate == locations.LOCATIONDICT['town'][0] and overworld.player_y_coordinate == locations.LOCATIONDICT['town'][1]:
						self.game_state_manager.set_state('town menu')
				elif overworld.player_x_coordinate == locations.LOCATIONDICT['demon'][0] and overworld.player_y_coordinate == locations.LOCATIONDICT['demon'][1]:
						self.game_state_manager.set_state('demon menu')

				if message:
					print(message)

				self.last_direction = direction

			else:
				self.movement_timer += dt

				if self.movement_timer >= PLAYER_MOVEMENT_SPEED:
					self.movement_timer -= PLAYER_MOVEMENT_SPEED

					message = overworld.move(direction)
					if overworld.player_x_coordinate == locations.LOCATIONDICT['town'][0] and overworld.player_y_coordinate == locations.LOCATIONDICT['town'][1]:
						self.game_state_manager.set_state('town menu')
					elif overworld.player_x_coordinate == locations.LOCATIONDICT['demon'][0] and overworld.player_y_coordinate == locations.LOCATIONDICT['demon'][1]:
						self.game_state_manager.set_state('demon menu')

					if message:
						print(message)

		else:
			self.movement_timer = 0
			self.last_direction = None

		# Update player animation
		self.player.update(dt, moving)

		# Draw everything
		self.screen.fill((0, 0, 0))

		draw_overworld(self.screen, self.tiles, self.player.get_image())

class Combat:
	def __init__(self, screen, game_state_manager):
		self.screen = screen
		self.game_state_manager = game_state_manager
	
	def run(self):
		self.screen.fill('red')
		#All Combat screen behavior is defined here


def main():
	pygame.init()
	pygame.display.init()

	screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

	overworld.setupMap()

	tileset = pygame.image.load(WORLD_TILE_ASSET_PATH)

	tile_positions = {
		"forest": (4, 2),
		"plains": (3, 1),
		"mountain": (6, 2),
		"ocean": (1, 5),
		"desert": (3, 0)
	}

	tiles = {
		name: cut_tile(tileset, column, row)
		for name, (column, row) in tile_positions.items()
	}

	player_animations = load_player_spritesheet(PLAYER_CHAR_ASSETS)
	player = PlayerAnimation(player_animations)

	clock = pygame.time.Clock()



	running = True

	game_state_manager = GameStateManager('main menu') #currently hardcoded to start at overworld. Will want to start at main menu eventually
	main_menu_state = MainMenu(screen, game_state_manager)
	overworld_state = Overworld(screen, game_state_manager, tiles, player)
	combat_state = Combat(screen, game_state_manager)
	option_menu_state = optionsmenu.OptionsMenu(screen, game_state_manager, party, inventory)
	town_menu_state = townmenu.TownMenu(screen, game_state_manager, party, inventory)
	demon_menu_state = demon_menu.DemonMenu(screen, game_state_manager, party, inventory)
	states = {'main menu':main_menu_state, 'overworld':overworld_state, 'combat':combat_state, 'option menu':option_menu_state,'town menu':town_menu_state, 'demon menu': demon_menu_state}

	while running:
		global dt 
		dt = clock.tick(60)
		#note, never use break command. If multiple events are available in the same frame only the ones before the break command is done get handled.
		#this causes the game to not close because closing the game shoots out multiple events in the same frame.
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False
			elif event.type == pygame.KEYDOWN and game_state_manager.get_state() == 'main menu': #keypresses on main menu
				if event.key == pygame.K_RETURN:
					game_state_manager.set_state('overworld') #set state to overworld
			elif event.type == pygame.KEYDOWN and game_state_manager.get_state() == 'overworld':
				if event.key == pygame.K_ESCAPE:
					game_state_manager.set_state('option menu')
			elif event.type == pygame.KEYDOWN and game_state_manager.get_state() == 'option menu':
				if event.key == pygame.K_ESCAPE:
					game_state_manager.set_state('overworld')
			elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and game_state_manager.get_state() == 'option menu':
				if optionsmenu.party_button.collidepoint(event.pos):
					optionsmenu.options_state_manager.set_state('party screen')

				elif optionsmenu.item_button.collidepoint(event.pos):
					optionsmenu.options_state_manager.set_state('item screen')
			elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and game_state_manager.get_state() == 'town menu':
				if townmenu.exit_button.collidepoint(event.pos):
					game_state_manager.set_state('overworld')
			elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and game_state_manager.get_state() == 'demon menu':
					game_state_manager.set_state('overworld')
			else:
				# print(event.type)
				None #just need a line of valid code to not get a syntax error here.

		if not running:
			break

		states[game_state_manager.get_state()].run() #runs the logic for the screen that is currently active
		pygame.display.flip()
	pygame.quit()

	


if __name__ == "__main__":
	main()

