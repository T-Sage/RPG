import pygame
import overworld

SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
DISPLAY_TILE_SIZE = 48
ASSET_PATH = "assets/OverworldTileset.png"
SOURCE_TILE_SIZE = 16

def cut_tile(tileset, column, row):
	rect = pygame.Rect(
		column * SOURCE_TILE_SIZE,
		row * SOURCE_TILE_SIZE,
		SOURCE_TILE_SIZE,
		SOURCE_TILE_SIZE
	)
	tile = tileset.subsurface(rect).copy()
	return pygame.transform.scale(tile, (DISPLAY_TILE_SIZE, DISPLAY_TILE_SIZE))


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

def main():
	pygame.init()

	overworld.setupMap()

	tileset = pygame.image.load(ASSET_PATH)

	tile_positions = {
		"forest": (4, 2),
		"plains": (3, 1),
		"mountains": (6, 2),
		"ocean": (1, 5),
		"desert": (3, 0)
	}

	tiles = {
		name: cut_tile(tileset, column, row)
		for name, (column, row) in tile_positions.items()
	}
	clock = pygame.time.Clock()
	screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

	key_directions = {
		pygame.K_UP: "n",
		pygame.K_RIGHT: "e",
		pygame.K_DOWN: "s",
		pygame.K_LEFT: "w"
	}
	running = True
	while running:
		# Process Player inputs.
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				pygame.quit()
			if event.type == pygame.KEYDOWN:
				direction = key_directions.get(event.key)
				if direction:
					message = overworld.move(direction)
					if message:
						print(message) # Temporary

		screen.fill((0, 0, 0))
		draw_overworld(screen, tiles)

		pygame.display.flip() # Refresh on-screen display
		clock.tick(60)        # Wait until next frame (at 60 FPS)

	

if __name__ == "__main__":
	main()
