import pygame
import sys
import heapq
import time

pygame.init()
width, height = 600, 600
rows, cols = 16, 16
cell_size = width // rows

white = (255, 255, 255)
black = (0, 0, 0)
red = (255, 0, 0)
green = (0, 255, 0)

maze = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
]

player_pos = [1, 1]
exit_pos = [5, 14]

screen = pygame.display.set_mode((width, height))
pygame.display.set_caption('Maze Escape')

font = pygame.font.Font(None, 36)

def draw_grid():
    for row in range(rows):
        for col in range(cols):
            x, y = col * cell_size, row * cell_size
            color = black if maze[row][col] == 1 else white
            pygame.draw.rect(screen, color, (x, y, cell_size, cell_size))
            pygame.draw.rect(screen, black, (x, y, cell_size, cell_size), 1)

def draw_player():
    x, y = player_pos[1] * cell_size, player_pos[0] * cell_size
    pygame.draw.rect(screen, green, (x, y, cell_size, cell_size))

def draw_exit():
    x, y = exit_pos[1] * cell_size, exit_pos[0] * cell_size
    pygame.draw.rect(screen, red, (x, y, cell_size, cell_size))

def dijkstra(maze, start, end):
    rows, cols = len(maze), len(maze[0])
    distances = { (r, c): float('inf') for r in range(rows) for c in range(cols) if maze[r][c] == 0 }
    distances[tuple(start)] = 0
    priority_queue = [(0, tuple(start))]
    prev = {}
    
    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)
        
        if current_node == tuple(end):
            break
        
        r, c = current_node
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and maze[nr][nc] == 0:
                new_distance = current_distance + 1
                if new_distance < distances[(nr, nc)]:
                    distances[(nr, nc)] = new_distance
                    prev[(nr, nc)] = current_node
                    heapq.heappush(priority_queue, (new_distance, (nr, nc)))
    
    path = []
    node = tuple(end)
    while node in prev:
        path.append(node)
        node = prev[node]
    path.append(tuple(start))
    path.reverse()
    return path

def move_player(dx, dy):
    new_row = player_pos[0] + dx
    new_col = player_pos[1] + dy
    if 0 <= new_row < rows and 0 <= new_col < cols and maze[new_row][new_col] == 0:
        player_pos[0] = new_row
        player_pos[1] = new_col

running = True
path = dijkstra(maze, player_pos, exit_pos)
print("Dijkstra Path:", path)  

start_time = time.time()
timer_limit = 60  

while running:
    screen.fill(white)
    draw_grid()
    draw_player()
    draw_exit()

    elapsed_time = time.time() - start_time
    remaining_time = max(0, timer_limit - int(elapsed_time))

    timer_text = font.render(f"Time Left: {remaining_time}", True, red)
    screen.blit(timer_text, (10, 10))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                move_player(-1, 0)
            elif event.key == pygame.K_DOWN:
                move_player(1, 0)
            elif event.key == pygame.K_LEFT:
                move_player(0, -1)
            elif event.key == pygame.K_RIGHT:
                move_player(0, 1)
            time.sleep(0.1)  

    pygame.display.flip()

    if remaining_time == 0:
        print("Time's up! Game Over.")
        running = False
    elif player_pos == exit_pos:
        print("You Win!")
        running = False

pygame.quit()
sys.exit()
