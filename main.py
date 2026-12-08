import pygame


screen = pygame.display.set_mode((1920,1080))

clock = pygame.time.Clock()



def main():
	pygame.init()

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
			if event.type == pygame.KEYDOWN:
				direction = key_directions.get(event.key)
				if direction:
					message = overworld.move_player(direction)
					if message:
						print(message) # Temporary

		screen.fill((0, 0, 0))
		draw_overworld(screen, font)

		pygame.display.flip() # Refresh on-screen display
		clock.tick(60)        # Wait until next frame (at 60 FPS)
		
	pygame.quit()

if __name__ == "__main__":
	main()
