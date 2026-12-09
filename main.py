import pygame
import overworld

SCREEN_WIDTH = 1920 // 2
SCREEN_HEIGHT = 1080 // 2
DISPLAY_TILE_SIZE = 48
WORLD_TILE_ASSET_PATH = "assets/OverworldTileset.png"
PLAYER_CHAR_ASSETS = "assets/Sprites/PlayerCharacter.png"
SOURCE_TILE_SIZE = 16

PLAYER_ANIMATION_SPEED = 100 # milliseconds per frame
PLAYER_MOVEMENT_SPEED = 150 # milliseconds per tile
PLAYER_FRAME_COUNT = 8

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

	key_directions = {
		pygame.K_UP: "n",
		pygame.K_RIGHT: "e",
		pygame.K_DOWN: "s",
		pygame.K_LEFT: "w"
	}

	movement_timer = 0
	last_direction = None

	running = True

	while running:
		dt = clock.tick(60)

		for event in pygame.event.get():
			if event.type == pygame.QUIT:

				running = False

		if not running:
			break

		# Check keyboard input
		keys = pygame.key.get_pressed()

		direction = next(
			(
				direction
				for key, direction in key_directions.items()
				if keys[key]
			),
			None
		)

		moving = direction is not None

		# Handle movement
		if moving:
			player.set_direction(direction)

			if direction != last_direction:
				movement_timer = 0

				message = overworld.move(direction)

				if message:
					print(message)

				last_direction = direction

			else:
				movement_timer += dt

				if movement_timer >= PLAYER_MOVEMENT_SPEED:
					movement_timer -= PLAYER_MOVEMENT_SPEED

					message = overworld.move(direction)

					if message:
						print(message)

		else:
			movement_timer = 0
			last_direction = None

		# Update player animation
		player.update(dt, moving)

		# Draw everything
		screen.fill((0, 0, 0))

		draw_overworld(screen, tiles, player.get_image())


		pygame.display.flip()
	pygame.quit()

	


if __name__ == "__main__":
	main()

