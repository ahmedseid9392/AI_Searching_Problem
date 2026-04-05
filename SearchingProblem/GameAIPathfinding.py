import tkinter as tk
from tkinter import ttk, messagebox
import heapq
from collections import deque
import random
import time

class GameAIPathfinding:
    def __init__(self, root):
        self.root = root
        self.root.title("Game AI Pathfinding - Character Navigation")
        self.root.geometry("1400x850")
        self.root.configure(bg='#f0f0f0')
        
        # Game grid settings
        self.grid_size = 15  # 15x15 grid
        self.cell_size = 35  # pixels
        
        # Game entities
        self.start_pos = (1, 1)
        self.goal_pos = (13, 13)
        
        # Terrain types with movement costs
        self.terrain_types = {
            'path': {'color': '#f0f0f0', 'cost': 1, 'name': 'Path', 'symbol': '·'},
            'grass': {'color': '#90EE90', 'cost': 2, 'name': 'Grass', 'symbol': '~'},
            'forest': {'color': '#228B22', 'cost': 4, 'name': 'Forest', 'symbol': '🌲'},
            'water': {'color': '#4169E1', 'cost': 8, 'name': 'Water', 'symbol': '💧'},
            'mountain': {'color': '#8B4513', 'cost': 10, 'name': 'Mountain', 'symbol': '⛰️'},
            'sand': {'color': '#F4A460', 'cost': 3, 'name': 'Sand', 'symbol': '🏜️'},
            'swamp': {'color': '#8FBC8F', 'cost': 6, 'name': 'Swamp', 'symbol': '🐊'},
            'lava': {'color': '#FF4500', 'cost': 15, 'name': 'Lava', 'symbol': '🌋'}
        }
        
        # Create terrain grid
        self.terrain_grid = self.create_terrain_grid()
        
        # Obstacles (walls)
        self.obstacles = self.create_obstacles()
        
        # Algorithm selection
        self.algorithm = tk.StringVar(value="A* (Optimal)")
        self.animation_speed = tk.StringVar(value="Normal")
        
        # State variables
        self.searching = False
        self.current_path = []
        self.current_cost = 0
        self.nodes_explored = 0
        self.animation_queue = []
        self.animating = False
        
        self.setup_ui()
        
    def create_terrain_grid(self):
        """Create varied terrain for the game map"""
        grid = []
        for i in range(self.grid_size):
            row = []
            for j in range(self.grid_size):
                # Create natural terrain variation
                if (i + j) % 7 == 0:
                    terrain = 'water'
                elif (i * j) % 11 == 0:
                    terrain = 'mountain'
                elif (i - j) % 5 == 0:
                    terrain = 'forest'
                elif (i + j) % 4 == 0:
                    terrain = 'grass'
                elif random.random() < 0.05:
                    terrain = random.choice(['sand', 'swamp', 'lava'])
                else:
                    terrain = 'path'
                row.append(terrain)
            grid.append(row)
        
        # Ensure start and goal are paths
        grid[self.start_pos[0]][self.start_pos[1]] = 'path'
        grid[self.goal_pos[0]][self.goal_pos[1]] = 'path'
        
        return grid
    
    def create_obstacles(self):
        """Create walls and obstacles"""
        obstacles = set()
        
        # Add some walls
        for i in range(5, 8):
            obstacles.add((i, 5))
            obstacles.add((i, 9))
        
        for j in range(3, 12):
            obstacles.add((10, j))
        
        # Add a maze-like structure
        for i in range(2, 6):
            obstacles.add((i, 3))
        
        for i in range(8, 12):
            obstacles.add((i, 11))
        
        return obstacles
    
    def setup_ui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_label = tk.Label(title_frame, 
                               text="🎮 Game AI Pathfinding - Character Navigation", 
                               font=('Arial', 18, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=(20, 5))
        
        subtitle_label = tk.Label(title_frame,
                                 text="Navigate through different terrains using BFS, DFS, Greedy, and A* algorithms",
                                 font=('Arial', 10), bg='#2c3e50', fg='#ecf0f1')
        subtitle_label.pack(pady=(0, 20))
        
        # Main Content Frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left Panel - Controls
        left_panel = tk.Frame(main_frame, bg='#f0f0f0')
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Control Panel
        control_frame = tk.Frame(left_panel, bg='white', relief=tk.RAISED, bd=2)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(control_frame, text="🎮 Game Controls", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Algorithm Selection
        tk.Label(control_frame, text="Pathfinding Algorithm:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        algorithms = ['BFS (Unweighted)', 'DFS (Depth-First)', 'Greedy Best-First', 'A* (Optimal)', 'Dijkstra (UCS)']
        algo_combo = ttk.Combobox(control_frame, textvariable=self.algorithm,
                                  values=algorithms, state='readonly', width=25)
        algo_combo.pack(pady=(5, 10), padx=20)
        
        # Animation Speed
        tk.Label(control_frame, text="Animation Speed:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        speed_combo = ttk.Combobox(control_frame, textvariable=self.animation_speed,
                                   values=['Slow', 'Normal', 'Fast', 'Instant'], 
                                   state='readonly', width=25)
        speed_combo.pack(pady=(5, 15), padx=20)
        
        # Find Path Button
        self.find_btn = tk.Button(control_frame, text="🎯 FIND PATH", 
                                  command=self.find_path,
                                  font=('Arial', 12, 'bold'), bg='#27ae60', fg='white',
                                  padx=20, pady=10)
        self.find_btn.pack(pady=(10, 10), padx=20, fill=tk.X)
        
        # Reset Button
        self.reset_btn = tk.Button(control_frame, text="🔄 RESET", 
                                   command=self.reset_game,
                                   font=('Arial', 11, 'bold'), bg='#3498db', fg='white',
                                   padx=20, pady=5)
        self.reset_btn.pack(pady=(0, 20), padx=20, fill=tk.X)
        
        # Terrain Legend
        legend_frame = tk.Frame(control_frame, bg='#ecf0f1', relief=tk.GROOVE, bd=1)
        legend_frame.pack(pady=(10, 20), padx=20, fill=tk.X)
        
        tk.Label(legend_frame, text="🗺️ Terrain Legend", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1').pack(pady=(10, 5))
        
        legend_text = ""
        for terrain, info in self.terrain_types.items():
            legend_text += f"{info['symbol']} {info['name']}: Cost {info['cost']}\n"
        
        legend_display = tk.Label(legend_frame, text=legend_text, 
                                  font=('Arial', 8), bg='#ecf0f1', justify=tk.LEFT)
        legend_display.pack(pady=(5, 10), padx=10)
        
        # Algorithm Info
        info_frame = tk.Frame(control_frame, bg='#ecf0f1', relief=tk.GROOVE, bd=1)
        info_frame.pack(pady=(10, 20), padx=20, fill=tk.X)
        
        tk.Label(info_frame, text="📚 Algorithm Info", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1').pack(pady=(10, 5))
        
        self.info_text = tk.Text(info_frame, height=10, width=30, wrap=tk.WORD,
                                 font=('Arial', 9), bg='#ecf0f1', relief=tk.FLAT)
        self.info_text.pack(pady=(5, 10), padx=10)
        self.update_algorithm_info()
        
        self.algorithm.trace('w', lambda *args: self.update_algorithm_info())
        
        # Middle Panel - Game Grid
        middle_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        middle_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(middle_panel, text="🎮 Game World Map", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Canvas for game grid
        self.canvas_frame = tk.Frame(middle_panel, bg='white')
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.game_canvas = tk.Canvas(self.canvas_frame, bg='white', 
                                      width=self.grid_size * self.cell_size,
                                      height=self.grid_size * self.cell_size,
                                      highlightthickness=1, highlightbackground='gray')
        self.game_canvas.pack()
        
        # Path info display
        path_frame = tk.Frame(middle_panel, bg='white')
        path_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(path_frame, text="📏 Path Details:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        self.path_display = tk.Text(path_frame, height=5, width=45, font=('Courier', 9),
                                    wrap=tk.WORD, bg='#f8f9fa')
        self.path_display.pack(fill=tk.X, pady=(5, 10))
        
        # Right Panel - Statistics
        right_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_panel, text="📊 Performance Metrics", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        self.stats_text = tk.Text(right_panel, height=18, width=35, font=('Courier', 9),
                                  wrap=tk.WORD, bg='#f8f9fa')
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(right_panel, variable=self.progress_var,
                                            maximum=100, length=300)
        self.progress_bar.pack(pady=(0, 15), padx=15)
        
        # Draw initial game grid
        self.draw_game_grid()
    
    def update_algorithm_info(self):
        """Update algorithm information"""
        algo = self.algorithm.get()
        info_text = ""
        
        if algo == 'BFS (Unweighted)':
            info_text = """
🔍 BFS (Breadth-First Search)

• Ignores terrain costs
• Finds fewest steps
• Not optimal for weighted
• Best for: Uniform terrain
            """
        elif algo == 'DFS (Depth-First)':
            info_text = """
🔍 DFS (Depth-First Search)

• Explores deep paths first
• May find long paths
• Memory efficient
• Best for: Mazes
            """
        elif algo == 'Greedy Best-First':
            info_text = """
🔍 Greedy Best-First

• Uses only heuristic
• Fast but not optimal
• May ignore terrain costs
• Best for: Quick paths
            """
        elif algo == 'A* (Optimal)':
            info_text = """
🔍 A* Search Algorithm

• Considers cost + heuristic
• Guarantees optimal path
• Best for weighted terrain
• Best for: Complex terrain
            """
        else:  # Dijkstra
            info_text = """
🔍 Dijkstra (UCS)

• Considers terrain costs
• Guarantees optimal path
• Slower than A*
• Best for: Unknown terrain
            """
        
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info_text)
        self.info_text.config(state=tk.DISABLED)
    
    def get_terrain_cost(self, pos):
        """Get movement cost for a position"""
        if pos in self.obstacles:
            return float('inf')
        terrain = self.terrain_grid[pos[0]][pos[1]]
        return self.terrain_types[terrain]['cost']
    
    def heuristic(self, pos):
        """Manhattan distance heuristic for A*"""
        return abs(pos[0] - self.goal_pos[0]) + abs(pos[1] - self.goal_pos[1])
    
    def get_neighbors(self, pos):
        """Get valid neighboring cells (4-directional)"""
        row, col = pos
        neighbors = []
        
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_row, new_col = row + dr, col + dc
            if (0 <= new_row < self.grid_size and 0 <= new_col < self.grid_size and
                (new_row, new_col) not in self.obstacles):
                neighbors.append((new_row, new_col))
        
        return neighbors
    
    def bfs_unweighted(self, start, goal):
        """BFS ignoring terrain costs"""
        queue = deque([(start, [start], 0)])
        visited = {start}
        nodes_explored = 0
        
        while queue:
            current, path, steps = queue.popleft()
            nodes_explored += 1
            
            if current == goal:
                # Calculate actual cost based on terrain
                total_cost = sum(self.get_terrain_cost(p) for p in path)
                return path, total_cost, nodes_explored
            
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor], steps + 1))
        
        return None, float('inf'), nodes_explored
    
    def dfs_pathfinding(self, start, goal, max_depth=100):
        """DFS for pathfinding"""
        stack = [(start, [start], 0)]
        visited = set()
        nodes_explored = 0
        
        while stack:
            current, path, depth = stack.pop()
            
            if current in visited:
                continue
            
            visited.add(current)
            nodes_explored += 1
            
            if current == goal:
                total_cost = sum(self.get_terrain_cost(p) for p in path)
                return path, total_cost, nodes_explored
            
            if depth < max_depth:
                for neighbor in self.get_neighbors(current):
                    if neighbor not in visited:
                        stack.append((neighbor, path + [neighbor], depth + 1))
        
        return None, float('inf'), nodes_explored
    
    def greedy_best_first(self, start, goal):
        """Greedy Best-First Search"""
        pq = [(self.heuristic(start), start, [start], 0)]
        visited = set()
        nodes_explored = 0
        
        while pq:
            _, current, path, cost = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == goal:
                total_cost = sum(self.get_terrain_cost(p) for p in path)
                return path, total_cost, nodes_explored
            
            if current in visited:
                continue
            
            visited.add(current)
            
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    new_cost = cost + self.get_terrain_cost(neighbor)
                    heapq.heappush(pq, (self.heuristic(neighbor), neighbor, 
                                       path + [neighbor], new_cost))
        
        return None, float('inf'), nodes_explored
    
    def a_star_pathfinding(self, start, goal):
        """A* with terrain costs"""
        pq = [(self.heuristic(start), 0, start, [start])]
        visited = {}
        nodes_explored = 0
        
        while pq:
            f_cost, g_cost, current, path = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == goal:
                return path, g_cost, nodes_explored
            
            if current in visited and visited[current] <= g_cost:
                continue
            
            visited[current] = g_cost
            
            for neighbor in self.get_neighbors(current):
                terrain_cost = self.get_terrain_cost(neighbor)
                if terrain_cost != float('inf'):
                    new_g = g_cost + terrain_cost
                    new_f = new_g + self.heuristic(neighbor)
                    if neighbor not in visited or new_g < visited.get(neighbor, float('inf')):
                        heapq.heappush(pq, (new_f, new_g, neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def dijkstra_pathfinding(self, start, goal):
        """Dijkstra's algorithm with terrain costs"""
        pq = [(0, start, [start])]
        visited = {}
        nodes_explored = 0
        
        while pq:
            cost, current, path = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == goal:
                return path, cost, nodes_explored
            
            if current in visited and visited[current] <= cost:
                continue
            
            visited[current] = cost
            
            for neighbor in self.get_neighbors(current):
                terrain_cost = self.get_terrain_cost(neighbor)
                if terrain_cost != float('inf'):
                    new_cost = cost + terrain_cost
                    if neighbor not in visited or new_cost < visited.get(neighbor, float('inf')):
                        heapq.heappush(pq, (new_cost, neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def draw_game_grid(self, highlight_path=None, current_pos=None):
        """Draw the game grid with terrain and path"""
        self.game_canvas.delete("all")
        
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                x1 = col * self.cell_size
                y1 = row * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                
                # Determine cell color
                if (row, col) == self.start_pos:
                    color = '#2ecc71'  # Green for start
                    symbol = '🏁'
                elif (row, col) == self.goal_pos:
                    color = '#f1c40f'  # Yellow for goal
                    symbol = '⭐'
                elif (row, col) in self.obstacles:
                    color = '#2c3e50'  # Dark for obstacles
                    symbol = '🧱'
                elif highlight_path and (row, col) in highlight_path:
                    color = '#e74c3c'  # Red for path
                    terrain = self.terrain_grid[row][col]
                    symbol = self.terrain_types[terrain]['symbol']
                else:
                    terrain = self.terrain_grid[row][col]
                    color = self.terrain_types[terrain]['color']
                    symbol = self.terrain_types[terrain]['symbol']
                
                # Draw rectangle
                self.game_canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='gray', width=1)
                
                # Draw symbol
                if self.cell_size >= 25:
                    self.game_canvas.create_text(x1 + self.cell_size//2, y1 + self.cell_size//2,
                                                text=symbol, font=('Arial', 12))
        
        # Add labels
        self.game_canvas.create_text(10, 10, text="Start", anchor=tk.NW, 
                                     font=('Arial', 8, 'bold'), fill='#2ecc71')
        self.game_canvas.create_text(self.grid_size * self.cell_size - 10, 10, 
                                     text="Goal", anchor=tk.NE, 
                                     font=('Arial', 8, 'bold'), fill='#f1c40f')
    
    def animate_path(self, path):
        """Animate the character following the path"""
        if not path:
            return
        
        self.animating = True
        self.animation_queue = path.copy()
        self.animate_step()
    
    def animate_step(self):
        """Animate one step of the character"""
        if not self.animation_queue:
            self.animating = False
            return
        
        # Get speed delay
        speed_map = {'Slow': 400, 'Normal': 200, 'Fast': 50, 'Instant': 0}
        delay = speed_map[self.animation_speed.get()]
        
        if delay == 0:
            self.draw_game_grid(highlight_path=self.current_path)
            self.animating = False
            return
        
        # Draw current step
        current_pos = self.animation_queue[0]
        self.draw_game_grid(highlight_path=self.current_path, current_pos=current_pos)
        
        # Remove current position and schedule next
        self.animation_queue.pop(0)
        if self.animation_queue:
            self.root.after(delay, self.animate_step)
        else:
            self.animating = False
    
    def find_path(self):
        """Execute pathfinding algorithm"""
        if self.searching or self.animating:
            messagebox.showwarning("Busy", "Pathfinding in progress!")
            return
        
        start = self.start_pos
        goal = self.goal_pos
        algorithm = self.algorithm.get()
        
        self.searching = True
        self.find_btn.config(state=tk.DISABLED, text="⏳ SEARCHING...")
        
        # Start timing
        start_time = time.time()
        
        # Execute algorithm
        if algorithm == 'BFS (Unweighted)':
            path, cost, nodes = self.bfs_unweighted(start, goal)
        elif algorithm == 'DFS (Depth-First)':
            path, cost, nodes = self.dfs_pathfinding(start, goal)
        elif algorithm == 'Greedy Best-First':
            path, cost, nodes = self.greedy_best_first(start, goal)
        elif algorithm == 'A* (Optimal)':
            path, cost, nodes = self.a_star_pathfinding(start, goal)
        else:  # Dijkstra
            path, cost, nodes = self.dijkstra_pathfinding(start, goal)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        self.searching = False
        self.find_btn.config(state=tk.NORMAL, text="🎯 FIND PATH")
        
        if path:
            self.current_path = path
            self.current_cost = cost
            self.nodes_explored = nodes
            
            # Calculate metrics
            steps = len(path) - 1
            avg_cost = cost / steps if steps > 0 else 0
            
            # Analyze terrain types in path
            terrain_counts = {}
            for pos in path:
                terrain = self.terrain_grid[pos[0]][pos[1]]
                terrain_counts[terrain] = terrain_counts.get(terrain, 0) + 1
            
            terrain_analysis = "\n".join([f"  {self.terrain_types[t]['name']}: {count}" 
                                         for t, count in terrain_counts.items()])
            
            # Display path
            path_str = " → ".join([f"({p[0]},{p[1]})" for p in path[:10]])
            if len(path) > 10:
                path_str += f"... ({steps} steps total)"
            
            self.path_display.config(state=tk.NORMAL)
            self.path_display.delete(1.0, tk.END)
            self.path_display.insert(1.0, f"Path: {path_str}\n\nSteps: {steps} | Total Cost: {cost}")
            self.path_display.config(state=tk.DISABLED)
            
            # Display statistics
            stats = f"""
{'='*40}
PATHFINDING STATISTICS
{'='*40}

Algorithm: {algorithm}
Start: {start}
Goal: {goal}

✅ PATH FOUND!
├─ Total Cost: {cost}
├─ Steps: {steps}
├─ Average Cost/Step: {avg_cost:.2f}
├─ Nodes Explored: {nodes}
├─ Time Taken: {execution_time:.3f} seconds
└─ Search Speed: {nodes/execution_time:.1f} nodes/sec

📈 PERFORMANCE:
├─ Path Efficiency: {steps/nodes*100:.1f}%
├─ Cost Efficiency: {cost/steps:.2f}/step
├─ Optimal Path: {'✓ Yes' if algorithm in ['A* (Optimal)', 'Dijkstra (UCS)'] else '⚠️ Not Guaranteed'}
└─ Terrain Diversity: {len(terrain_counts)} types

🗺️ TERRAIN BREAKDOWN:
{terrain_analysis}

🎮 GAME METRICS:
├─ Total Map Size: {self.grid_size}x{self.grid_size}
├─ Obstacles: {len(self.obstacles)}
├─ Reachable Area: {(self.grid_size**2 - len(self.obstacles))}
└─ Path Coverage: {steps/self.grid_size**2*100:.1f}% of map
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            # Draw path
            self.draw_game_grid(highlight_path=path)
            
            # Animate if not instant
            if self.animation_speed.get() != 'Instant':
                self.animate_path(path)
            
            self.progress_var.set(100)
            
            messagebox.showinfo("Path Found!", 
                               f"✅ Found path from start to goal!\n\n"
                               f"📊 Total Cost: {cost}\n"
                               f"🚶 Steps: {steps}\n"
                               f"⏱️ Time: {execution_time:.3f} seconds")
        else:
            self.path_display.config(state=tk.NORMAL)
            self.path_display.delete(1.0, tk.END)
            self.path_display.insert(1.0, "No path found! Obstacles block all routes.")
            self.path_display.config(state=tk.DISABLED)
            
            stats = f"""
{'='*40}
PATHFINDING STATISTICS
{'='*40}

Algorithm: {algorithm}
Start: {start}
Goal: {goal}

❌ NO PATH FOUND!
├─ Nodes Explored: {nodes}
├─ Time Taken: {execution_time:.3f} seconds
└─ Search Speed: {nodes/execution_time:.1f} nodes/sec

⚠️ The goal is unreachable from the start position.
Possible reasons:
• Goal is completely surrounded by obstacles
• No valid path exists in current terrain
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            messagebox.showwarning("No Path", 
                                  f"❌ Could not find path from {start} to {goal}\n"
                                  f"📊 Explored {nodes} nodes in {execution_time:.2f} seconds")
    
    def reset_game(self):
        """Reset the game display"""
        self.current_path = []
        self.current_cost = 0
        self.nodes_explored = 0
        self.animating = False
        self.animation_queue = []
        self.progress_var.set(0)
        
        self.draw_game_grid()
        
        self.path_display.config(state=tk.NORMAL)
        self.path_display.delete(1.0, tk.END)
        self.path_display.config(state=tk.DISABLED)
        
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.config(state=tk.DISABLED)

def main():
    root = tk.Tk()
    app = GameAIPathfinding(root)
    root.mainloop()

if __name__ == "__main__":
    main()