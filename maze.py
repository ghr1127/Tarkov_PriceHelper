import pygame
import random
import sys
from collections import deque

# -------------------- 常量设置 --------------------
CELL_SIZE = 30
ROWS = 21
COLS = 21
WIDTH = COLS * CELL_SIZE
HEIGHT = ROWS * CELL_SIZE
PANEL_WIDTH = 250
WINDOW_WIDTH = WIDTH + PANEL_WIDTH
WINDOW_HEIGHT = HEIGHT
MOVE_DELAY = 150
LOOP_PROB = 0.15

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
GREEN = (50, 205, 50)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
YELLOW = (255, 215, 0)
PURPLE = (160, 32, 240)
GOLD = (255, 215, 0)
ORANGE = (255, 165, 0)
BG_COLOR = (245, 245, 245)
WALL_COLOR = (30, 30, 30)
START_COLOR = (60, 180, 75)
END_COLOR = (255, 80, 80)

PLAYER_COLORS = [BLUE, YELLOW, PURPLE]
PLAYER_NAMES = ["Player 1", "Player 2", "Player 3"]

# -------------------- 迷宫生成 --------------------
def generate_maze(rows, cols, loop_prob=LOOP_PROB):
    maze = [[{'N': True, 'S': True, 'E': True, 'W': True} for _ in range(cols)] for _ in range(rows)]
    visited = [[False] * cols for _ in range(rows)]

    stack = [(0, 0)]
    visited[0][0] = True
    while stack:
        r, c = stack[-1]
        neighbors = []
        if r > 0 and not visited[r-1][c]: neighbors.append(('N', r-1, c))
        if r < rows-1 and not visited[r+1][c]: neighbors.append(('S', r+1, c))
        if c > 0 and not visited[r][c-1]: neighbors.append(('W', r, c-1))
        if c < cols-1 and not visited[r][c+1]: neighbors.append(('E', r, c+1))

        if neighbors:
            direction, nr, nc = random.choice(neighbors)
            if direction == 'N':
                maze[r][c]['N'] = False
                maze[nr][nc]['S'] = False
            elif direction == 'S':
                maze[r][c]['S'] = False
                maze[nr][nc]['N'] = False
            elif direction == 'E':
                maze[r][c]['E'] = False
                maze[nr][nc]['W'] = False
            elif direction == 'W':
                maze[r][c]['W'] = False
                maze[nr][nc]['E'] = False
            visited[nr][nc] = True
            stack.append((nr, nc))
        else:
            stack.pop()

    for r in range(rows):
        for c in range(cols):
            if c < cols - 1 and maze[r][c]['E'] and random.random() < loop_prob:
                maze[r][c]['E'] = False
                maze[r][c+1]['W'] = False
            if r < rows - 1 and maze[r][c]['S'] and random.random() < loop_prob:
                maze[r][c]['S'] = False
                maze[r+1][c]['N'] = False
    return maze

#BFS
def bfs_shortest_path(maze, start, end):
    rows, cols = len(maze), len(maze[0])
    queue = deque()
    queue.append(start)
    
    visited = [[False] * cols for _ in range(rows)]
    parent = [[None] * cols for _ in range(rows)]
    
    visited[start[0]][start[1]] = True
    directions = [(-1, 0, 'N'), (1, 0, 'S'), (0, -1, 'W'), (0, 1, 'E')]
    
    while queue:
        r, c = queue.popleft()
        
        if (r, c) == end:
            path = []
            current = end
            while current is not None:
                path.append(current)
                current = parent[current[0]][current[1]]
            path.reverse()
            return path, len(path) - 1
        
        for dr, dc, wall_dir in directions:
            nr, nc = r + dr, c + dc
            
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            if visited[nr][nc]:
                continue
            
            can_move = False
            if wall_dir == 'N' and not maze[r][c]['N']:
                can_move = True
            elif wall_dir == 'S' and not maze[r][c]['S']:
                can_move = True
            elif wall_dir == 'W' and not maze[r][c]['W']:
                can_move = True
            elif wall_dir == 'E' and not maze[r][c]['E']:
                can_move = True
            
            if can_move:
                visited[nr][nc] = True
                parent[nr][nc] = (r, c)
                queue.append((nr, nc))
    
    return [], 0

# -------------------- 绘制函数 --------------------
def draw_maze(screen, maze):
    for r in range(ROWS):
        for c in range(COLS):
            x, y = c * CELL_SIZE, r * CELL_SIZE
            if maze[r][c]['N']:
                pygame.draw.line(screen, WALL_COLOR, (x, y), (x + CELL_SIZE, y), 3)
            if maze[r][c]['W']:
                pygame.draw.line(screen, WALL_COLOR, (x, y), (x, y + CELL_SIZE), 3)
    for r in range(ROWS):
        x = COLS * CELL_SIZE
        pygame.draw.line(screen, WALL_COLOR, (x, r * CELL_SIZE), (x, (r+1) * CELL_SIZE), 3)
    for c in range(COLS):
        y = ROWS * CELL_SIZE
        pygame.draw.line(screen, WALL_COLOR, (c * CELL_SIZE, y), ((c+1) * CELL_SIZE, y), 3)

def draw_shortest_path(screen, path):
    if len(path) < 2:
        return
    
    points = []
    for r, c in path:
        x = c * CELL_SIZE + CELL_SIZE // 2
        y = r * CELL_SIZE + CELL_SIZE // 2
        points.append((x, y))
    
    pygame.draw.lines(screen, (255, 200, 100), False, points, 6)
    pygame.draw.lines(screen, GOLD, False, points, 3)
    
    for i, (r, c) in enumerate(path):
        x = c * CELL_SIZE + CELL_SIZE // 2
        y = r * CELL_SIZE + CELL_SIZE // 2
        if i == 0:
            color = START_COLOR
        elif i == len(path) - 1:
            color = END_COLOR
        else:
            color = GOLD
        pygame.draw.circle(screen, color, (x, y), 5)

def draw_start_end(screen):
    start_rect = pygame.Rect(2, 2, CELL_SIZE-4, CELL_SIZE-4)
    pygame.draw.rect(screen, START_COLOR, start_rect)
    end_rect = pygame.Rect((COLS-1)*CELL_SIZE+2, (ROWS-1)*CELL_SIZE+2, CELL_SIZE-4, CELL_SIZE-4)
    pygame.draw.rect(screen, END_COLOR, end_rect)

def draw_players(screen, players):
    for p in players:
        r, c = p['pos']
        center = (c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2)
        radius = CELL_SIZE // 2 - 3
        pygame.draw.circle(screen, p['color'], center, radius)
        if p['finished']:
            pygame.draw.circle(screen, WHITE, center, radius, 3)

def draw_panel(screen, players, font, game_over=False, shortest_path_steps=None):
    panel_x = WIDTH + 10
    title = font.render("Maze Race", True, BLACK)
    screen.blit(title, (panel_x, 20))
    
    # 更新后的按键提示
    hints = [
        "P1: Arrow keys",
        "P2: T F G H",
        "P3: Num: 8 5 4 6",
        "",
        "R: New Maze",
        "ESC: Quit"
    ]
    small_font = pygame.font.Font(None, 22)
    for i, hint in enumerate(hints):
        text = small_font.render(hint, True, GRAY)
        screen.blit(text, (panel_x, 50 + i * 22))

    for i, p in enumerate(players):
        y_offset = 200 + i * 60
        pygame.draw.rect(screen, p['color'], (panel_x, y_offset, 20, 20))
        status = "Finished!" if p['finished'] else "Moving..."
        name_text = small_font.render(f"{PLAYER_NAMES[i]}: {p['steps']} steps", True, BLACK)
        status_text = small_font.render(status, True, GRAY)
        screen.blit(name_text, (panel_x + 30, y_offset))
        screen.blit(status_text, (panel_x + 30, y_offset + 22))

    if game_over and shortest_path_steps is not None:
        y_offset = 200 + 3 * 60 + 20
        pygame.draw.line(screen, GRAY, (panel_x, y_offset), (panel_x + PANEL_WIDTH - 20, y_offset), 2)
        y_offset += 10
        
        bfs_text = small_font.render(f"Shortest Path:", True, BLACK)
        bfs_steps = font.render(f"{shortest_path_steps} steps", True, ORANGE)
        screen.blit(bfs_text, (panel_x, y_offset))
        screen.blit(bfs_steps, (panel_x, y_offset + 22))

    if game_over:
        min_steps = min(p['steps'] for p in players)
        winners = [i for i, p in enumerate(players) if p['steps'] == min_steps]
        
        if min_steps == shortest_path_steps:
            win_text = "PERFECT! " + ", ".join([PLAYER_NAMES[i] for i in winners])
        else:
            win_text = "Winner: " + ", ".join([PLAYER_NAMES[i] for i in winners])
        
        if len(winners) > 1:
            win_text += " (Tie)"
        
        win_surface = font.render(win_text, True, RED)
        bg_rect = pygame.Rect(
            WIDTH//2 - win_surface.get_width()//2 - 10,
            HEIGHT//2 - 40,
            win_surface.get_width() + 20,
            60
        )
        pygame.draw.rect(screen, (255, 255, 255), bg_rect)
        pygame.draw.rect(screen, RED, bg_rect, 2)
        screen.blit(win_surface, (WIDTH//2 - win_surface.get_width()//2, HEIGHT//2 - 30))
        
        if shortest_path_steps is not None:
            compare_text = small_font.render(
                f"Your steps: {min_steps} | Optimal: {shortest_path_steps}",
                True, BLACK
            )
            screen.blit(compare_text, (WIDTH//2 - compare_text.get_width()//2, HEIGHT//2 + 5))

# -------------------- 主游戏逻辑 --------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("迷宫大冒险")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)

    maze = generate_maze(ROWS, COLS)
    players = [
        {'pos': (0, 0), 'steps': 0, 'color': PLAYER_COLORS[0], 'finished': False, 'last_move': 0, 'move_dir': (0, 0)},
        {'pos': (0, 0), 'steps': 0, 'color': PLAYER_COLORS[1], 'finished': False, 'last_move': 0, 'move_dir': (0, 0)},
        {'pos': (0, 0), 'steps': 0, 'color': PLAYER_COLORS[2], 'finished': False, 'last_move': 0, 'move_dir': (0, 0)}
    ]
    game_over = False
    shortest_path = []
    shortest_path_steps = None
    path_calculated = False

    pygame.key.set_repeat(1, 50)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_r:
                    maze = generate_maze(ROWS, COLS)
                    for p in players:
                        p['pos'] = (0, 0)
                        p['steps'] = 0
                        p['finished'] = False
                        p['last_move'] = 0
                        p['move_dir'] = (0, 0)
                    game_over = False
                    shortest_path = []
                    shortest_path_steps = None
                    path_calculated = False
                
                if not game_over:
                    # 玩家1: 方向键
                    if event.key == pygame.K_UP:        players[0]['move_dir'] = (-1, 0)
                    elif event.key == pygame.K_DOWN:    players[0]['move_dir'] = (1, 0)
                    elif event.key == pygame.K_LEFT:    players[0]['move_dir'] = (0, -1)
                    elif event.key == pygame.K_RIGHT:   players[0]['move_dir'] = (0, 1)
                    
                    # 玩家2: TFGH (上左下右)
                    if event.key == pygame.K_t:         players[1]['move_dir'] = (-1, 0)  # 上
                    elif event.key == pygame.K_g:       players[1]['move_dir'] = (1, 0)   # 下
                    elif event.key == pygame.K_f:       players[1]['move_dir'] = (0, -1)  # 左
                    elif event.key == pygame.K_h:       players[1]['move_dir'] = (0, 1)   # 右
                    
                    # 玩家3: 数字小键盘 8 5 4 6 (需要NumLock开启)
                    if event.key == pygame.K_KP8:       players[2]['move_dir'] = (-1, 0)  # 上
                    elif event.key == pygame.K_KP5:     players[2]['move_dir'] = (1, 0)   # 下
                    elif event.key == pygame.K_KP4:     players[2]['move_dir'] = (0, -1)  # 左
                    elif event.key == pygame.K_KP6:     players[2]['move_dir'] = (0, 1)   # 右
            
            if event.type == pygame.KEYUP:
                if not game_over:
                    # 玩家1 松开方向键
                    if event.key in [pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT]:
                        players[0]['move_dir'] = (0, 0)
                    # 玩家2 松开 TFGH
                    if event.key in [pygame.K_t, pygame.K_g, pygame.K_f, pygame.K_h]:
                        players[1]['move_dir'] = (0, 0)
                    # 玩家3 松开数字小键盘
                    if event.key in [pygame.K_KP8, pygame.K_KP5, pygame.K_KP4, pygame.K_KP6]:
                        players[2]['move_dir'] = (0, 0)

        if not game_over:
            now = pygame.time.get_ticks()
            
            for p in players:
                if p['finished'] or p['move_dir'] == (0, 0):
                    continue
                
                if now - p['last_move'] < MOVE_DELAY:
                    continue
                
                dx, dy = p['move_dir']
                r, c = p['pos']
                nr, nc = r + dx, c + dy
                
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    can_move = False
                    if dx == -1 and not maze[r][c]['N']:
                        can_move = True
                    elif dx == 1 and not maze[r][c]['S']:
                        can_move = True
                    elif dy == -1 and not maze[r][c]['W']:
                        can_move = True
                    elif dy == 1 and not maze[r][c]['E']:
                        can_move = True
                    
                    if can_move:
                        p['pos'] = (nr, nc)
                        p['steps'] += 1
                        p['last_move'] = now
                        
                        if p['pos'] == (ROWS - 1, COLS - 1):
                            p['finished'] = True
                            p['move_dir'] = (0, 0)

            if all(p['finished'] for p in players):
                game_over = True
                if not path_calculated:
                    start = (0, 0)
                    end = (ROWS - 1, COLS - 1)
                    shortest_path, shortest_path_steps = bfs_shortest_path(maze, start, end)
                    path_calculated = True

        screen.fill(BG_COLOR)
        draw_maze(screen, maze)
        draw_start_end(screen)
        
        if game_over and shortest_path:
            draw_shortest_path(screen, shortest_path)
        
        draw_players(screen, players)
        draw_panel(screen, players, font, game_over, shortest_path_steps)

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()