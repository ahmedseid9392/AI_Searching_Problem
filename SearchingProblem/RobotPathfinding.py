import tkinter as tk
from tkinter import ttk, messagebox
import heapq
from collections import deque
import random

class RobotPathfinding:
    def __init__(self, root):
        self.root = root
        self.root.title("Robot Pathfinding - Grid Navigation")
        self.root.geometry("1300x800")
        self.root.configure(bg='#f0f0f0')
        
        # Grid settings
        self.grid_size = 8  # 8x8 grid
        self.cell_size = 50  # pixels
        self.start_pos = (0, 0)
        self.goal_pos = (7, 7)
        
        # Obstacles (blocked cells)
        self.obstacles = {
            (1, 1), (1, 2), (1, 3),  # Horizontal wall
            (3, 3), (4, 3), (5, 3),  # Vertical wall
            (2, 5), (3, 5), (4, 5),  # Another wall
            (5, 5), (5, 6),          # L-shaped obstacle
            (2, 2),                   # Single obstacle
            (6, 1), (6, 2)           # Bottom left obstacle
        }
        
        # Algorithm selection
        self.algorithm = tk.StringVar(value="A*")
        self.animation_speed = tk.StringVar(value="Fast")
        
        # Pathfinding variables
        self.current_path = []
        self.current_cost = 0
        self.nodes_explored = 0
        
        # Animation control
        self.animating = False
        self.animation_queue = []
        
        self.setup_ui()
        
    def setup_ui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_label = tk.Label(title_frame, 
                               text="🤖 Robot Pathfinding - Grid Navigation with Obstacles", 
                               font=('Arial', 18, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=20)
        
        # Main Content Frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left Panel for Controls
        left_panel = tk.Frame(main_frame, bg='#f0f0f0')
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Control Panel
        control_frame = tk.Frame(left_panel, bg='white', relief=tk.RAISED, bd=2)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(control_frame, text="🎮 Robot Controls", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Grid Size Selection
        tk.Label(control_frame, text="Grid Size:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        self.grid_size_var = tk.StringVar(value="8x8")
        grid_combo = ttk.Combobox(control_frame, textvariable=self.grid_size_var, 
                                  values=['6x6', '8x8', '10x10', '12x12'], 
                                  state='readonly', width=15)
        grid_combo.pack(pady=(0, 10), padx=20)
        grid_combo.bind('<<ComboboxSelected>>', self.change_grid_size)
        
        # Algorithm Selection
        tk.Label(control_frame, text="Search Algorithm:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        algorithms = ['BFS', 'DFS', 'A*', 'Greedy', 'Dijkstra (UCS)']
        algo_combo = ttk.Combobox(control_frame, textvariable=self.algorithm, 
                                  values=algorithms, state='readonly', width=20)
        algo_combo.pack(pady=(0, 10), padx=20)
        
        # Animation Speed
        tk.Label(control_frame, text="Animation Speed:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        speed_combo = ttk.Combobox(control_frame, textvariable=self.animation_speed, 
                                   values=['Slow', 'Normal', 'Fast', 'Instant'], 
                                   state='readonly', width=15)
        speed_combo.pack(pady=(0, 15), padx=20)
        
        # Buttons
        self.find_button = tk.Button(control_frame, text="🔍 FIND PATH", 
                                     command=self.find_path, font=('Arial', 11, 'bold'),
                                     bg='#27ae60', fg='white', padx=20, pady=8)
        self.find_button.pack(pady=(5, 5), padx=20, fill=tk.X)
        
        self.clear_button = tk.Button(control_frame, text="🗑️ CLEAR PATH", 
                                      command=self.clear_path, font=('Arial', 11, 'bold'),
                                      bg='#e74c3c', fg='white', padx=20, pady=8)
        self.clear_button.pack(pady=(5, 5), padx=20, fill=tk.X)
        
        self.reset_button = tk.Button(control_frame, text="🔄 RESET GRID", 
                                      command=self.reset_grid, font=('Arial', 11, 'bold'),
                                      bg='#3498db', fg='white', padx=20, pady=8)
        self.reset_button.pack(pady=(5, 15), padx=20, fill=tk.X)
        
        # Instructions Frame
        instructions_frame = tk.Frame(control_frame, bg='#ecf0f1', relief=tk.GROOVE, bd=1)
        instructions_frame.pack(pady=(10, 10), padx=20, fill=tk.X)
        
        tk.Label(instructions_frame, text="📖 Instructions:", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1').pack(pady=(10, 5), padx=10)
        
        instructions = """
        • 🟢 Green: Start Position (0,0)
        • 🟡 Yellow: Goal Position (7,7)
        • ⚫ Black: Obstacles (Blocked)
        • 🔵 Blue: Path found by robot
        • ⚪ White: Free space
        
        Click on grid to toggle obstacles
        """
        
        inst_text = tk.Text(instructions_frame, height=8, width=30, wrap=tk.WORD, 
                            font=('Arial', 9), bg='#ecf0f1', relief=tk.FLAT)
        inst_text.pack(pady=(5, 10), padx=10)
        inst_text.insert('1.0', instructions)
        inst_text.config(state=tk.DISABLED)
        
        # Results Panel
        results_frame = tk.Frame(left_panel, bg='white', relief=tk.RAISED, bd=2)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(results_frame, text="📊 Pathfinding Results", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(10, 5))
        
        # Path Display
        path_frame = tk.Frame(results_frame, bg='white')
        path_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(path_frame, text="📍 Path:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        self.path_display = tk.Text(path_frame, height=5, width=35, font=('Courier', 8), 
                                     wrap=tk.WORD, bg='#f8f9fa')
        self.path_display.pack(fill=tk.X, pady=(5, 5))
        
        # Metrics Display
        metrics_frame = tk.Frame(results_frame, bg='white')
        metrics_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(metrics_frame, text="📈 Metrics:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        
        self.metrics_text = tk.Text(metrics_frame, height=8, width=35, font=('Arial', 9), 
                                     wrap=tk.WORD, bg='#f8f9fa')
        self.metrics_text.pack(fill=tk.X, pady=(5, 10))
        
        # Right Panel for Grid
        right_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_panel, text="🗺️ Robot Navigation Grid", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(10, 5))
        
        # Create canvas for grid
        self.canvas_frame = tk.Frame(right_panel, bg='white')
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg='white', 
                                 width=self.grid_size * self.cell_size,
                                 height=self.grid_size * self.cell_size)
        self.canvas.pack()
        
        # Bind click events
        self.canvas.bind("<Button-1>", self.toggle_obstacle)
        
        # Draw initial grid
        self.draw_grid()
        
    def change_grid_size(self, event=None):
        """Change the grid size"""
        size_map = {'6x6': 6, '8x8': 8, '10x10': 10, '12x12': 12}
        new_size = size_map[self.grid_size_var.get()]
        
        if new_size != self.grid_size:
            self.grid_size = new_size
            self.cell_size = min(500 // self.grid_size, 50)
            self.start_pos = (0, 0)
            self.goal_pos = (self.grid_size - 1, self.grid_size - 1)
            
            # Clear obstacles
            self.obstacles.clear()
            
            # Add some default obstacles for new grid
            if self.grid_size >= 8:
                self.obstacles.update({(1, 1), (1, 2), (1, 3), (3, 3), (4, 3)})
            
            # Resize canvas
            self.canvas.config(width=self.grid_size * self.cell_size,
                              height=self.grid_size * self.cell_size)
            self.draw_grid()
            self.clear_path()
    
    def draw_grid(self):
        """Draw the grid with start, goal, obstacles, and path"""
        self.canvas.delete("all")
        
        # Calculate cell size
        self.cell_size = min(500 // self.grid_size, 50)
        
        # Draw grid lines
        for i in range(self.grid_size + 1):
            self.canvas.create_line(i * self.cell_size, 0, 
                                    i * self.cell_size, self.grid_size * self.cell_size,
                                    fill='gray', width=1)
            self.canvas.create_line(0, i * self.cell_size,
                                    self.grid_size * self.cell_size, i * self.cell_size,
                                    fill='gray', width=1)
        
        # Draw cells
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                x1 = col * self.cell_size
                y1 = row * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                
                # Determine cell color
                if (row, col) == self.start_pos:
                    color = '#2ecc71'  # Green for start
                elif (row, col) == self.goal_pos:
                    color = '#f1c40f'  # Yellow for goal
                elif (row, col) in self.obstacles:
                    color = '#2c3e50'  # Dark gray for obstacles
                elif self.current_path and (row, col) in self.current_path:
                    color = '#3498db'  # Blue for path
                else:
                    color = '#ecf0f1'  # Light gray for empty
                
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline='gray')
                
                # Add coordinates text
                if (row, col) == self.start_pos:
                    self.canvas.create_text(x1 + self.cell_size//2, y1 + self.cell_size//2,
                                           text="S", font=('Arial', 12, 'bold'), fill='white')
                elif (row, col) == self.goal_pos:
                    self.canvas.create_text(x1 + self.cell_size//2, y1 + self.cell_size//2,
                                           text="G", font=('Arial', 12, 'bold'), fill='white')
                elif self.cell_size >= 30 and (row, col) not in self.obstacles:
                    self.canvas.create_text(x1 + self.cell_size//2, y1 + self.cell_size//2,
                                           text=f"{row},{col}", font=('Arial', 7), fill='gray')
    
    def toggle_obstacle(self, event):
        """Toggle obstacle on click"""
        if self.animating:
            return
            
        col = event.x // self.cell_size
        row = event.y // self.cell_size
        
        if 0 <= row < self.grid_size and 0 <= col < self.grid_size:
            if (row, col) == self.start_pos or (row, col) == self.goal_pos:
                messagebox.showwarning("Invalid", "Cannot place obstacle on start or goal position!")
                return
            
            if (row, col) in self.obstacles:
                self.obstacles.remove((row, col))
            else:
                self.obstacles.add((row, col))
            
            self.clear_path()
            self.draw_grid()
    
    def heuristic(self, pos):
        """Manhattan distance heuristic for A*"""
        return abs(pos[0] - self.goal_pos[0]) + abs(pos[1] - self.goal_pos[1])
    
    def get_neighbors(self, pos):
        """Get valid neighboring cells (up, down, left, right)"""
        row, col = pos
        neighbors = []
        
        # 4-directional movement
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_row, new_col = row + dr, col + dc
            if (0 <= new_row < self.grid_size and 0 <= new_col < self.grid_size and
                (new_row, new_col) not in self.obstacles):
                neighbors.append((new_row, new_col))
        
        return neighbors
    
    def bfs(self):
        """Breadth-First Search"""
        queue = deque([(self.start_pos, [self.start_pos])])
        visited = {self.start_pos}
        nodes_explored = 0
        
        while queue:
            current, path = queue.popleft()
            nodes_explored += 1
            
            if current == self.goal_pos:
                return path, len(path) - 1, nodes_explored
            
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def dfs(self):
        """Depth-First Search (without recursion to avoid stack overflow)"""
        stack = [(self.start_pos, [self.start_pos])]
        visited = {self.start_pos}
        nodes_explored = 0
        
        while stack:
            current, path = stack.pop()
            nodes_explored += 1
            
            if current == self.goal_pos:
                return path, len(path) - 1, nodes_explored
            
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append((neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def dijkstra(self):
        """Dijkstra's Algorithm (Uniform Cost Search)"""
        pq = [(0, self.start_pos, [self.start_pos])]
        visited = {}
        nodes_explored = 0
        
        while pq:
            cost, current, path = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == self.goal_pos:
                return path, cost, nodes_explored
            
            if current in visited and visited[current] <= cost:
                continue
            
            visited[current] = cost
            
            for neighbor in self.get_neighbors(current):
                new_cost = cost + 1  # Each step costs 1
                if neighbor not in visited or new_cost < visited[neighbor]:
                    heapq.heappush(pq, (new_cost, neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def a_star(self):
        """A* Search Algorithm"""
        pq = [(self.heuristic(self.start_pos), 0, self.start_pos, [self.start_pos])]
        visited = {}
        nodes_explored = 0
        
        while pq:
            f_cost, g_cost, current, path = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == self.goal_pos:
                return path, g_cost, nodes_explored
            
            if current in visited and visited[current] <= g_cost:
                continue
            
            visited[current] = g_cost
            
            for neighbor in self.get_neighbors(current):
                new_g = g_cost + 1
                new_f = new_g + self.heuristic(neighbor)
                if neighbor not in visited or new_g < visited[neighbor]:
                    heapq.heappush(pq, (new_f, new_g, neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def greedy(self):
        """Greedy Best-First Search"""
        pq = [(self.heuristic(self.start_pos), self.start_pos, [self.start_pos], 0)]
        visited = set()
        nodes_explored = 0
        
        while pq:
            _, current, path, cost = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == self.goal_pos:
                return path, cost, nodes_explored
            
            if current in visited:
                continue
            
            visited.add(current)
            
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    heapq.heappush(pq, (self.heuristic(neighbor), neighbor, 
                                       path + [neighbor], cost + 1))
        
        return None, float('inf'), nodes_explored
    
    def animate_path(self, path):
        """Animate the robot moving along the path"""
        if not path:
            return
        
        self.animating = True
        self.animation_queue = path.copy()
        self.animate_step()
    
    def animate_step(self):
        """Animate one step of the robot"""
        if not self.animation_queue:
            self.animating = False
            return
        
        # Get speed delay
        speed_map = {'Slow': 500, 'Normal': 200, 'Fast': 50, 'Instant': 0}
        delay = speed_map[self.animation_speed.get()]
        
        if delay == 0:
            # Instant display
            self.draw_grid()
            self.animating = False
            return
        
        # Draw current step
        self.draw_grid()
        
        # Remove current position and schedule next
        self.animation_queue.pop(0)
        if self.animation_queue:
            self.root.after(delay, self.animate_step)
        else:
            self.animating = False
    
    def find_path(self):
        """Execute the selected search algorithm"""
        if self.animating:
            messagebox.showwarning("Busy", "Animation in progress. Please wait!")
            return
        
        algorithm = self.algorithm.get()
        
        # Clear previous results
        self.path_display.config(state=tk.NORMAL)
        self.path_display.delete('1.0', tk.END)
        self.metrics_text.config(state=tk.NORMAL)
        self.metrics_text.delete('1.0', tk.END)
        
        # Execute algorithm
        if algorithm == 'BFS':
            path, cost, nodes = self.bfs()
        elif algorithm == 'DFS':
            path, cost, nodes = self.dfs()
        elif algorithm == 'A*':
            path, cost, nodes = self.a_star()
        elif algorithm == 'Greedy':
            path, cost, nodes = self.greedy()
        elif algorithm == 'Dijkstra (UCS)':
            path, cost, nodes = self.dijkstra()
        else:
            messagebox.showerror("Error", "Unknown algorithm!")
            return
        
        # Display results
        if path:
            self.current_path = path
            self.current_cost = cost
            self.nodes_explored = nodes
            
            # Format path display
            path_str = " → ".join([f"({r},{c})" for r, c in path[:10]])
            if len(path) > 10:
                path_str += f" ... ({len(path)} steps total)"
            
            self.path_display.insert('1.0', path_str)
            
            # Calculate metrics
            is_optimal = algorithm in ['BFS', 'A*', 'Dijkstra (UCS)']
            
            metrics = f"""
Algorithm: {algorithm}
Start: {self.start_pos}
Goal: {self.goal_pos}
Steps: {cost} moves
Nodes Explored: {nodes}
Path Length: {len(path)} cells
Optimal: {'✓ Yes' if is_optimal else '✗ Not Guaranteed'}
Efficiency: {len(path)/nodes:.2%} if found
            """
            self.metrics_text.insert('1.0', metrics)
            
            # Draw path on grid
            self.draw_grid()
            
            # Animate if not instant
            if self.animation_speed.get() != 'Instant':
                self.animate_path(path)
            
            messagebox.showinfo("Success", 
                               f"Path found using {algorithm}!\n"
                               f"Steps: {cost} moves\n"
                               f"Nodes explored: {nodes}")
        else:
            self.path_display.insert('1.0', f"No path found from {self.start_pos} to {self.goal_pos}")
            messagebox.showwarning("No Path", 
                                  f"Could not find a path from {self.start_pos} to {self.goal_pos}\n"
                                  f"Obstacles are blocking all routes!")
        
        self.path_display.config(state=tk.DISABLED)
        self.metrics_text.config(state=tk.DISABLED)
    
    def clear_path(self):
        """Clear the current path"""
        self.current_path = []
        self.current_cost = 0
        self.nodes_explored = 0
        self.animating = False
        self.animation_queue = []
        self.draw_grid()
        
        self.path_display.config(state=tk.NORMAL)
        self.path_display.delete('1.0', tk.END)
        self.metrics_text.config(state=tk.NORMAL)
        self.metrics_text.delete('1.0', tk.END)
        self.path_display.config(state=tk.DISABLED)
        self.metrics_text.config(state=tk.DISABLED)
    
    def reset_grid(self):
        """Reset grid to default state"""
        self.obstacles.clear()
        
        # Add default obstacles for current grid size
        if self.grid_size >= 8:
            self.obstacles.update({(1, 1), (1, 2), (1, 3), (3, 3), (4, 3), (5, 3),
                                   (2, 5), (3, 5), (4, 5), (5, 5), (5, 6), (2, 2),
                                   (6, 1), (6, 2)})
        
        self.clear_path()
        messagebox.showinfo("Reset", "Grid has been reset to default configuration!")

def main():
    root = tk.Tk()
    app = RobotPathfinding(root)
    root.mainloop()

if __name__ == "__main__":
    main()