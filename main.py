import pygame
import time
import random
from PIL import Image
from queue import PriorityQueue

GRID_SIZE = 3
TILE_COUNT = GRID_SIZE * GRID_SIZE
TILE_SIZE = 250  # Each tile will be 250x250 pixels
WINDOW_SIZE = TILE_SIZE * GRID_SIZE
WIDTH, HEIGHT = 1100, 750
BUTTON_WIDTH = 300
BUTTON_HEIGHT = 100
GOAL_STATE = list(range(TILE_COUNT)) #0-8


def split_image_into_9(image_path):
    img = Image.open(image_path)
    # Ensure image is square or use the minimum dimension to create square crop
    img = img.crop((0, 0, min(img.size), min(img.size))) # Crop to a square if necessary
    img = img.resize((WINDOW_SIZE, WINDOW_SIZE))  

    tiles = []

    #crop image into 9 pieces
    for row in range(GRID_SIZE):
        for col in range(3):
            left = col * TILE_SIZE
            top = row * TILE_SIZE
            right = left + TILE_SIZE
            bottom = top + TILE_SIZE
            tile = img.crop((left, top, right, bottom))
            tiles.append(tile)

    dimmed_tile = dim_image(tiles[-1])

    return tiles, dimmed_tile

def pil_to_pygame(pil_image):
    """Converts a PIL Image to a Pygame surface."""
    mode = pil_image.mode
    size = pil_image.size
    data = pil_image.tobytes()
    if pil_image is None:
        return None
    return pygame.image.fromstring(data, size, mode)

def dim_image(pil_img, factor=0.5):
    """Returns a dimmed version of a PIL image."""
    return pil_img.point(lambda p: int(p * factor))

def shuffle_tiles(tile_order):
    # Perform random valid moves to shuffle
    dimmed_idx = tile_order.index(8)
    dimmed_pos = get_tile_position(dimmed_idx)

    for _ in range(100):  # Do 100 random valid moves
        neighbors = get_neighbors(dimmed_pos)
        move_pos = random.choice(neighbors)
        move_idx = get_index_from_pos(*move_pos)
        tile_order[dimmed_idx], tile_order[move_idx] = tile_order[move_idx], tile_order[dimmed_idx]
        dimmed_pos = move_pos
        dimmed_idx = get_index_from_pos(*dimmed_pos)

def get_tile_position(index):
    return index % GRID_SIZE, index // GRID_SIZE


def draw(solve_button, shuffle_button, font):
    WIN.fill((50, 50, 50))

    for i, tile_idx in enumerate(tile_order):
        x, y = get_tile_position(i)
        if tile_idx == dimmed_index:
            WIN.blit(dimmed_surface, (x * TILE_SIZE, y * TILE_SIZE))
        else:
            WIN.blit(tile_surfaces[tile_idx], (x * TILE_SIZE, y * TILE_SIZE))

    solve = pygame.draw.rect(WIN, (255, 100, 100), solve_button)
    text = font.render("Solve", True, (255, 255, 255))
    text_rect = text.get_rect(center=solve.center)
    WIN.blit(text, text_rect)
    shuffle = pygame.draw.rect(WIN, "orange", shuffle_button)
    text = font.render("Shuffle", True, (255, 255, 255))
    text_rect = text.get_rect(center=shuffle.center)
    WIN.blit(text, text_rect)

    pygame.display.flip()

def get_index_from_pos(x, y):
    return y * GRID_SIZE + x

def get_neighbors(pos):
    x, y = pos
    neighbors = []
    if x > 0: neighbors.append((x - 1, y))
    if x < GRID_SIZE - 1: neighbors.append((x + 1, y))
    if y > 0: neighbors.append((x, y - 1))
    if y < GRID_SIZE - 1: neighbors.append((x, y + 1))
    return neighbors

def is_adjacent(pos1, pos2):
    return pos2 in get_neighbors(pos1)

def h(current):
    #Manhatthan Distance every tile except tile 8 (the empty tile)
    distance = 0
    for i, tile in enumerate(current):
        if tile == 8:
            continue
        goal_pos = tile - 1
        distance += abs(i // GRID_SIZE - goal_pos // GRID_SIZE) + abs(i % GRID_SIZE - goal_pos % GRID_SIZE)
    return distance

def reconstruct(camefrom, current):
    path = [tuple(current)]

    while tuple(current) in camefrom:
        current = camefrom[tuple(current)]
        path.append(tuple(current))
    return path[::-1]

def get_neighbor_states(current):
    #Create a state for each neigbor of the dimmed (empty) tile
    dimmed_idx = current.index(dimmed_index)
    dimmed_pos = get_tile_position(dimmed_idx)
    neighbor_states = []

    for neighbor in get_neighbors(dimmed_pos):
        new_state = list(current)
        move_pos = neighbor
        move_idx = get_index_from_pos(*move_pos)
        new_state[dimmed_idx], new_state[move_idx] = new_state[move_idx], new_state[dimmed_idx]
        neighbor_states.append(new_state)


    return neighbor_states

def astr(start):
    open_set = PriorityQueue()
    open_set.put((h(start), 0, start)) #add the start to the priorityqueue with an f_score of h(start) and, and a g_score of 0
    camefrom = {}
    visited = set()

    g_score = {tuple(start): 0}
    print("testing")

    debug_count = 0

    while not open_set.empty():
        _, current_g, current = open_set.get()
        print(debug_count)
        debug_count += 1
        if tuple(current) == tuple(GOAL_STATE):
            print("we won")
            return reconstruct(camefrom, current)
        
        if tuple(current) in visited:
            print("visited")
            continue
        visited.add(tuple(current))
        
        for neighbor in get_neighbor_states(current):
            if tuple(neighbor) in visited:
                print("visited")
                continue

            tentative_g_score = g_score[tuple(current)] + 1

            if tuple(neighbor) not in g_score or tentative_g_score < g_score[tuple(neighbor)]:
                camefrom[tuple(neighbor)] = current
                g_score[tuple(neighbor)] = tentative_g_score
                f_score = tentative_g_score + h(neighbor)
                open_set.put((f_score, tentative_g_score, neighbor))


    return None

#save pieces into a list
try:
    pil_tiles, dimmed_tile = split_image_into_9("image.png")
except FileNotFoundError:
    print("No image was found, please place an image named 'image.png' in the same directory of the executable")
    time.sleep(1)
    print(f"Exiting in 5...")
    time.sleep(1)
    print(f"4")
    time.sleep(1)
    print(f"3")
    time.sleep(1)
    print(f"2")
    time.sleep(1)
    print(f"1")
    time.sleep(1)
    quit()

WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("8 Puzzle Game A* Search")

#Convert Images to Pygame surfaces
tile_surfaces = [pil_to_pygame(tile) for tile in pil_tiles]
dimmed_surface = pil_to_pygame(dimmed_tile)

# Setup tile order: indices 0–8, where the last one is dimmed
tile_order = list(range(TILE_COUNT))  # 0–8
dimmed_index = TILE_COUNT - 1

shuffle_tiles(tile_order)

solved = False

def main():
    pygame.font.init()
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 60, bold=True)
    run = True

    global solved
    global tile_order
    

    solve_button = pygame.Rect(GRID_SIZE * TILE_SIZE + 25, 25, BUTTON_WIDTH, BUTTON_HEIGHT)
    shuffle_button = pygame.Rect(GRID_SIZE * TILE_SIZE + 25, 50 + BUTTON_HEIGHT, BUTTON_WIDTH, BUTTON_HEIGHT)
    solution = None


    while run:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break
            #detect mouse click
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                if not solved:
                    if mx <= (GRID_SIZE * TILE_SIZE):
                        clicked_pos = (mx // TILE_SIZE, my // TILE_SIZE)
                        clicked_idx = get_index_from_pos(*clicked_pos)

                        dimmed_pos = get_tile_position(tile_order.index(dimmed_index))

                        if is_adjacent(clicked_pos, dimmed_pos):
                            # Swap clicked tile with "empty"
                            ei = tile_order.index(dimmed_index)
                            tile_order[ei], tile_order[clicked_idx] = tile_order[clicked_idx], tile_order[ei]
                            draw(solve_button, shuffle_button, font)
                    elif (mx > GRID_SIZE * TILE_SIZE + 25) and (mx < GRID_SIZE * TILE_SIZE + 25 + BUTTON_WIDTH) and (my > 25) and (my < 25 + BUTTON_HEIGHT):
                        text = font.render("Solving", True, (255, 255, 255))
                        text_rect = text.get_rect(center=(WINDOW_SIZE // 2, WINDOW_SIZE // 2))
                        WIN.blit(text, text_rect)
                        pygame.display.flip()
                        solution = astr(tile_order)
                        if solution:
                            for next_state in solution:
                                time.sleep(0.5)
                                tile_order = list(next_state)
                                draw(solve_button, shuffle_button, font)
                if (mx > GRID_SIZE * TILE_SIZE + 25) and (mx < GRID_SIZE * TILE_SIZE + 25 + BUTTON_WIDTH) and (my > 50 + BUTTON_HEIGHT) and (my < BUTTON_HEIGHT * 2 + 50):
                    shuffle_tiles(tile_order)
                    solved = False

        if tuple(tile_order) == tuple(GOAL_STATE): #if solved, celebrate :)
            if not solved:
                pygame.display.set_caption("🎉 Puzzle Solved! 🎉")
                solved = True
            # Draw celebration
            text = font.render("Solved!", True, (255, 255, 255))
            text_rect = text.get_rect(center=(WINDOW_SIZE // 2, WINDOW_SIZE // 2))
            WIN.blit(text, text_rect)
            pygame.display.update()
        else:
            draw(solve_button, shuffle_button, font)

    pygame.quit()

if __name__ == "__main__":
    main()