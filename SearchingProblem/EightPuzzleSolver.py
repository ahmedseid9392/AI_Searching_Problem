import tkinter as tk
from tkinter import ttk, messagebox
import heapq
from collections import deque
import random
import copy
import time

class EightPuzzleSolver:
    def __init__(self, root):
        self.root = root
        self.root.title("8-Puzzle Solver - Sliding Tile Puzzle")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Goal state
        self.goal_state = [1, 2, 3, 4, 5, 6, 7, 8, 0]  # 0 represents empty space
        
        # Initial state (scrambled)
        self.initial_state = [1, 2, 3, 4, 5, 6, 7, 8, 0]  # Start from goal
        self.scramble_depth = 30  # Number of moves to scramble
        
        # Current state
        self.current_state = self.initial_state.copy()
        self.solution_path = []
        self.current_step = 0
        self.algorithm = tk.StringVar(value="A* (Misplaced Tiles)")
        self.searching = False
        self.animation_running = False
        
        self.setup_ui()
        self.scramble_puzzle()  # Scramble at start
        
    def setup_ui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_label = tk.Label(title_frame, 
                               text="🧩 8-Puzzle Solver - Sliding Tile Puzzle with AI Search", 
                               font=('Arial', 18, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=20)
        
        # Main Content Frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left Panel - Puzzle Display
        left_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(left_panel, text="🎯 Current Puzzle State", font=('Arial', 16, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Puzzle Canvas
        self.canvas_frame = tk.Frame(left_panel, bg='white')
        self.canvas_frame.pack(expand=True, padx=20, pady=20)
        
        self.canvas = tk.Canvas(self.canvas_frame, width=300, height=300, bg='white')
        self.canvas.pack()
        
        # Control buttons below puzzle
        button_frame = tk.Frame(left_panel, bg='white')
        button_frame.pack(pady=(0, 20))
        
        self.scramble_btn = tk.Button(button_frame, text="🔀 SCRAMBLE", 
                                      command=self.scramble_puzzle,
                                      font=('Arial', 11, 'bold'), bg='#e67e22', fg='white',
                                      padx=20, pady=5)
        self.scramble_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_btn = tk.Button(button_frame, text="🔄 RESET TO GOAL", 
                                   command=self.reset_to_goal,
                                   font=('Arial', 11, 'bold'), bg='#3498db', fg='white',
                                   padx=20, pady=5)
        self.reset_btn.pack(side=tk.LEFT, padx=5)
        
        # Right Panel - Controls and Results
        right_panel = tk.Frame(main_frame, bg='#f0f0f0')
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Algorithm Selection Frame
        algo_frame = tk.Frame(right_panel, bg='white', relief=tk.RAISED, bd=2)
        algo_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(algo_frame, text="🤖 Search Algorithm", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        algorithms = [
            'BFS (Breadth-First Search)',
            'IDDFS (Iterative Deepening DFS)',
            'A* (Misplaced Tiles)',
            'A* (Manhattan Distance)',
            'A* (Euclidean Distance)'
        ]
        
        self.algo_combo = ttk.Combobox(algo_frame, textvariable=self.algorithm, 
                                       values=algorithms, state='readonly', width=30)
        self.algo_combo.pack(pady=(0, 15), padx=20)
        
        # Heuristic Info
        self.heuristic_info = tk.Label(algo_frame, text="", bg='#ecf0f1', 
                                       font=('Arial', 9), wraplength=300)
        self.heuristic_info.pack(pady=(0, 15), padx=20)
        
        # Update heuristic info when algorithm changes
        def update_heuristic_info(*args):
            algo = self.algorithm.get()
            if 'Misplaced' in algo:
                self.heuristic_info.config(text="📊 Heuristic: Counts tiles in wrong position\n"
                                               "Admissible: ✓ Yes | Informed: Low")
            elif 'Manhattan' in algo:
                self.heuristic_info.config(text="📊 Heuristic: Sum of Manhattan distances\n"
                                               "Admissible: ✓ Yes | Informed: High")
            elif 'Euclidean' in algo:
                self.heuristic_info.config(text="📊 Heuristic: Euclidean distance to goal\n"
                                               "Admissible: ✓ Yes | Informed: Medium")
            else:
                self.heuristic_info.config(text="📊 No heuristic used (uninformed search)")
        
        self.algorithm.trace('w', update_heuristic_info)
        update_heuristic_info()
        
        # Solve Button
        self.solve_btn = tk.Button(algo_frame, text="🔍 SOLVE PUZZLE", 
                                   command=self.solve_puzzle,
                                   font=('Arial', 12, 'bold'), bg='#27ae60', fg='white',
                                   padx=30, pady=10)
        self.solve_btn.pack(pady=(0, 20))
        
        # Solution Navigation Frame
        nav_frame = tk.Frame(right_panel, bg='white', relief=tk.RAISED, bd=2)
        nav_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(nav_frame, text="🎬 Solution Navigation", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        nav_buttons_frame = tk.Frame(nav_frame, bg='white')
        nav_buttons_frame.pack(pady=(0, 15))
        
        self.prev_btn = tk.Button(nav_buttons_frame, text="◀ PREVIOUS", 
                                  command=self.previous_step,
                                  font=('Arial', 10, 'bold'), bg='#95a5a6', fg='white',
                                  padx=15, pady=5, state=tk.DISABLED)
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        self.next_btn = tk.Button(nav_buttons_frame, text="NEXT ▶", 
                                  command=self.next_step,
                                  font=('Arial', 10, 'bold'), bg='#95a5a6', fg='white',
                                  padx=15, pady=5, state=tk.DISABLED)
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        self.auto_btn = tk.Button(nav_buttons_frame, text="▶ AUTO PLAY", 
                                  command=self.auto_play,
                                  font=('Arial', 10, 'bold'), bg='#3498db', fg='white',
                                  padx=15, pady=5, state=tk.DISABLED)
        self.auto_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(nav_buttons_frame, text="⏹ STOP", 
                                  command=self.stop_auto,
                                  font=('Arial', 10, 'bold'), bg='#e74c3c', fg='white',
                                  padx=15, pady=5, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Step indicator
        self.step_label = tk.Label(nav_frame, text="Step: 0 / 0", 
                                   font=('Arial', 11), bg='white')
        self.step_label.pack(pady=(0, 15))
        
        # Results Frame
        results_frame = tk.Frame(right_panel, bg='white', relief=tk.RAISED, bd=2)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(results_frame, text="📊 Solution Metrics", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        self.metrics_text = tk.Text(results_frame, height=12, width=40, 
                                     font=('Courier', 10), bg='#f8f9fa', wrap=tk.WORD)
        self.metrics_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Draw initial puzzle
        self.draw_puzzle()
        
    def draw_puzzle(self):
        """Draw the current puzzle state"""
        self.canvas.delete("all")
        size = 300
        cell_size = size // 3
        
        for i in range(3):
            for j in range(3):
                x1 = j * cell_size
                y1 = i * cell_size
                x2 = x1 + cell_size
                y2 = y1 + cell_size
                
                tile_num = self.current_state[i * 3 + j]
                
                if tile_num == 0:
                    # Empty space
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill='#2c3e50', outline='white', width=2)
                else:
                    # Numbered tile
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill='#3498db', outline='white', width=2)
                    self.canvas.create_text(x1 + cell_size//2, y1 + cell_size//2,
                                           text=str(tile_num), font=('Arial', 24, 'bold'), fill='white')
        
        # Draw grid lines
        for i in range(4):
            self.canvas.create_line(0, i * cell_size, 300, i * cell_size, fill='white', width=2)
            self.canvas.create_line(i * cell_size, 0, i * cell_size, 300, fill='white', width=2)
    
    def get_empty_position(self, state):
        """Get the position of empty tile (0)"""
        idx = state.index(0)
        return idx // 3, idx % 3
    
    def get_possible_moves(self, state):
        """Get all possible moves from current state"""
        empty_row, empty_col = self.get_empty_position(state)
        moves = []
        
        # Up
        if empty_row > 0:
            new_state = state.copy()
            new_idx = (empty_row - 1) * 3 + empty_col
            new_state[empty_row * 3 + empty_col] = new_state[new_idx]
            new_state[new_idx] = 0
            moves.append(('Up', new_state))
        
        # Down
        if empty_row < 2:
            new_state = state.copy()
            new_idx = (empty_row + 1) * 3 + empty_col
            new_state[empty_row * 3 + empty_col] = new_state[new_idx]
            new_state[new_idx] = 0
            moves.append(('Down', new_state))
        
        # Left
        if empty_col > 0:
            new_state = state.copy()
            new_idx = empty_row * 3 + (empty_col - 1)
            new_state[empty_row * 3 + empty_col] = new_state[new_idx]
            new_state[new_idx] = 0
            moves.append(('Left', new_state))
        
        # Right
        if empty_col < 2:
            new_state = state.copy()
            new_idx = empty_row * 3 + (empty_col + 1)
            new_state[empty_row * 3 + empty_col] = new_state[new_idx]
            new_state[new_idx] = 0
            moves.append(('Right', new_state))
        
        return moves
    
    def state_to_tuple(self, state):
        """Convert state to tuple for hashing"""
        return tuple(state)
    
    def misplaced_tiles_heuristic(self, state):
        """Count number of tiles in wrong position"""
        count = 0
        for i in range(9):
            if state[i] != 0 and state[i] != self.goal_state[i]:
                count += 1
        return count
    
    def manhattan_distance_heuristic(self, state):
        """Calculate sum of Manhattan distances"""
        distance = 0
        for i in range(9):
            if state[i] != 0:
                current_row, current_col = i // 3, i % 3
                goal_idx = self.goal_state.index(state[i])
                goal_row, goal_col = goal_idx // 3, goal_idx % 3
                distance += abs(current_row - goal_row) + abs(current_col - goal_col)
        return distance
    
    def euclidean_distance_heuristic(self, state):
        """Calculate sum of Euclidean distances"""
        distance = 0
        for i in range(9):
            if state[i] != 0:
                current_row, current_col = i // 3, i % 3
                goal_idx = self.goal_state.index(state[i])
                goal_row, goal_col = goal_idx // 3, goal_idx % 3
                distance += ((current_row - goal_row) ** 2 + (current_col - goal_col) ** 2) ** 0.5
        return distance
    
    def bfs(self):
        """Breadth-First Search"""
        start_state = self.current_state
        if start_state == self.goal_state:
            return [], 0, 1
        
        queue = deque([(start_state, [], 0)])
        visited = {self.state_to_tuple(start_state)}
        nodes_explored = 0
        
        while queue:
            state, path, cost = queue.popleft()
            nodes_explored += 1
            
            for move, new_state in self.get_possible_moves(state):
                if self.state_to_tuple(new_state) not in visited:
                    if new_state == self.goal_state:
                        return path + [move], cost + 1, nodes_explored
                    
                    visited.add(self.state_to_tuple(new_state))
                    queue.append((new_state, path + [move], cost + 1))
        
        return None, float('inf'), nodes_explored
    
    def iddfs(self):
        """Iterative Deepening Depth-First Search"""
        def dls(state, path, depth, visited, nodes_explored):
            if state == self.goal_state:
                return path, True, nodes_explored
            
            if depth == 0:
                return None, False, nodes_explored
            
            nodes_explored += 1
            for move, new_state in self.get_possible_moves(state):
                if self.state_to_tuple(new_state) not in visited:
                    visited.add(self.state_to_tuple(new_state))
                    result, found, nodes_explored = dls(new_state, path + [move], 
                                                        depth - 1, visited, nodes_explored)
                    if found:
                        return result, True, nodes_explored
                    visited.remove(self.state_to_tuple(new_state))
            
            return None, False, nodes_explored
        
        for depth in range(1, 50):
            visited = {self.state_to_tuple(self.current_state)}
            result, found, nodes_explored = dls(self.current_state, [], depth, visited, 0)
            if found:
                return result, depth, nodes_explored
        
        return None, float('inf'), 0
    
    def a_star(self, heuristic_func):
        """A* Search with given heuristic"""
        start_state = self.current_state
        if start_state == self.goal_state:
            return [], 0, 1
        
        # Priority queue: (f_cost, g_cost, state, path, moves)
        h_start = heuristic_func(start_state)
        pq = [(h_start, 0, start_state, [], 0)]
        visited = {self.state_to_tuple(start_state): 0}
        nodes_explored = 0
        
        while pq:
            f_cost, g_cost, state, path, moves = heapq.heappop(pq)
            nodes_explored += 1
            
            if state == self.goal_state:
                return path, moves, nodes_explored
            
            if visited.get(self.state_to_tuple(state), float('inf')) < g_cost:
                continue
            
            for move, new_state in self.get_possible_moves(state):
                new_g = g_cost + 1
                new_h = heuristic_func(new_state)
                new_f = new_g + new_h
                
                if new_g < visited.get(self.state_to_tuple(new_state), float('inf')):
                    visited[self.state_to_tuple(new_state)] = new_g
                    heapq.heappush(pq, (new_f, new_g, new_state, path + [move], moves + 1))
        
        return None, float('inf'), nodes_explored
    
    def scramble_puzzle(self):
        """Scramble the puzzle by making random moves"""
        if self.searching or self.animation_running:
            return
        
        current = self.goal_state.copy()
        for _ in range(self.scramble_depth):
            moves = self.get_possible_moves(current)
            if moves:
                _, current = random.choice(moves)
        
        self.current_state = current
        self.solution_path = []
        self.current_step = 0
        self.update_navigation_buttons()
        self.draw_puzzle()
        self.metrics_text.delete(1.0, tk.END)
        
    def reset_to_goal(self):
        """Reset puzzle to goal state"""
        if self.searching or self.animation_running:
            return
        
        self.current_state = self.goal_state.copy()
        self.solution_path = []
        self.current_step = 0
        self.update_navigation_buttons()
        self.draw_puzzle()
        self.metrics_text.delete(1.0, tk.END)
        
    def solve_puzzle(self):
        """Solve the puzzle using selected algorithm"""
        if self.searching:
            messagebox.showwarning("Busy", "Search already in progress!")
            return
        
        if self.current_state == self.goal_state:
            messagebox.showinfo("Already Solved", "Puzzle is already in goal state!")
            return
        
        self.searching = True
        self.solve_btn.config(state=tk.DISABLED, text="⏳ SEARCHING...")
        self.scramble_btn.config(state=tk.DISABLED)
        self.reset_btn.config(state=tk.DISABLED)
        
        # Update GUI
        self.root.update()
        
        # Measure time
        start_time = time.time()
        
        # Execute selected algorithm
        algo = self.algorithm.get()
        
        if algo == 'BFS (Breadth-First Search)':
            path, cost, nodes = self.bfs()
            heuristic_name = "None"
        elif algo == 'IDDFS (Iterative Deepening DFS)':
            path, cost, nodes = self.iddfs()
            heuristic_name = "None"
        elif algo == 'A* (Misplaced Tiles)':
            path, cost, nodes = self.a_star(self.misplaced_tiles_heuristic)
            heuristic_name = "Misplaced Tiles"
        elif algo == 'A* (Manhattan Distance)':
            path, cost, nodes = self.a_star(self.manhattan_distance_heuristic)
            heuristic_name = "Manhattan Distance"
        elif algo == 'A* (Euclidean Distance)':
            path, cost, nodes = self.a_star(self.euclidean_distance_heuristic)
            heuristic_name = "Euclidean Distance"
        else:
            path = None
            cost = float('inf')
            nodes = 0
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        self.searching = False
        self.solve_btn.config(state=tk.NORMAL, text="🔍 SOLVE PUZZLE")
        self.scramble_btn.config(state=tk.NORMAL)
        self.reset_btn.config(state=tk.NORMAL)
        
        if path is not None:
            self.solution_path = path
            self.current_step = 0
            
            # Display metrics
            metrics = f"""
Algorithm: {algo}
Heuristic: {heuristic_name}

📊 Results:
├─ Solution Length: {len(path)} moves
├─ Nodes Explored: {nodes}
├─ Execution Time: {execution_time:.3f} seconds
├─ Branching Factor: {nodes ** (1/len(path)) if len(path) > 0 else 0:.2f}
└─ Effective Depth: {len(path)}

📈 Performance:
├─ Search Efficiency: {len(path)/nodes * 100:.2f}%
├─ Time per Node: {execution_time/nodes*1000:.3f} ms
└─ Memory Usage: {nodes * 72 / 1024:.2f} KB (approx)

🎯 Optimal Solution: {'✓ Yes' if len(path) <= self.scramble_depth else '⚠️ Unknown'}
            """
            
            self.metrics_text.delete(1.0, tk.END)
            self.metrics_text.insert(1.0, metrics)
            
            self.update_navigation_buttons()
            messagebox.showinfo("Solution Found!", 
                               f"Found solution in {len(path)} moves!\n"
                               f"Explored {nodes} states\n"
                               f"Time: {execution_time:.2f} seconds")
        else:
            messagebox.showerror("No Solution", "Could not find a solution!")
    
    def update_navigation_buttons(self):
        """Update navigation button states"""
        if self.solution_path:
            self.prev_btn.config(state=tk.NORMAL if self.current_step > 0 else tk.DISABLED)
            self.next_btn.config(state=tk.NORMAL if self.current_step < len(self.solution_path) else tk.DISABLED)
            self.auto_btn.config(state=tk.NORMAL)
            self.step_label.config(text=f"Step: {self.current_step} / {len(self.solution_path)}")
        else:
            self.prev_btn.config(state=tk.DISABLED)
            self.next_btn.config(state=tk.DISABLED)
            self.auto_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.DISABLED)
            self.step_label.config(text="Step: 0 / 0")
    
    def apply_move(self, move):
        """Apply a move to the current state"""
        empty_pos = self.get_empty_position(self.current_state)
        empty_row, empty_col = empty_pos
        
        if move == 'Up' and empty_row > 0:
            swap_row, swap_col = empty_row - 1, empty_col
        elif move == 'Down' and empty_row < 2:
            swap_row, swap_col = empty_row + 1, empty_col
        elif move == 'Left' and empty_col > 0:
            swap_row, swap_col = empty_row, empty_col - 1
        elif move == 'Right' and empty_col < 2:
            swap_row, swap_col = empty_row, empty_col + 1
        else:
            return False
        
        # Swap tiles
        current_idx = empty_row * 3 + empty_col
        swap_idx = swap_row * 3 + swap_col
        self.current_state[current_idx], self.current_state[swap_idx] = \
            self.current_state[swap_idx], self.current_state[current_idx]
        
        self.draw_puzzle()
        return True
    
    def previous_step(self):
        """Go to previous solution step"""
        if self.current_step > 0 and self.solution_path:
            # Reset to initial state
            self.current_state = self.current_state_initial if hasattr(self, 'current_state_initial') else self.current_state
            # Replay up to current_step - 1
            # For simplicity, we'll store the state at each step
            if not hasattr(self, 'solution_states'):
                self.solution_states = []
                state = self.current_state_initial if hasattr(self, 'current_state_initial') else self.current_state
                self.solution_states.append(state.copy())
                for move in self.solution_path:
                    empty_pos = self.get_empty_position(state)
                    empty_row, empty_col = empty_pos
                    if move == 'Up':
                        swap_idx = (empty_row - 1) * 3 + empty_col
                    elif move == 'Down':
                        swap_idx = (empty_row + 1) * 3 + empty_col
                    elif move == 'Left':
                        swap_idx = empty_row * 3 + (empty_col - 1)
                    else:  # Right
                        swap_idx = empty_row * 3 + (empty_col + 1)
                    
                    new_state = state.copy()
                    new_state[empty_row * 3 + empty_col] = new_state[swap_idx]
                    new_state[swap_idx] = 0
                    state = new_state
                    self.solution_states.append(state.copy())
            
            self.current_step -= 1
            self.current_state = self.solution_states[self.current_step].copy()
            self.draw_puzzle()
            self.update_navigation_buttons()
    
    def next_step(self):
        """Go to next solution step"""
        if self.current_step < len(self.solution_path) and self.solution_path:
            if not hasattr(self, 'current_state_initial'):
                self.current_state_initial = self.current_state.copy()
            
            if not hasattr(self, 'solution_states'):
                self.solution_states = []
                state = self.current_state_initial.copy()
                self.solution_states.append(state.copy())
                for move in self.solution_path:
                    empty_pos = self.get_empty_position(state)
                    empty_row, empty_col = empty_pos
                    if move == 'Up':
                        swap_idx = (empty_row - 1) * 3 + empty_col
                    elif move == 'Down':
                        swap_idx = (empty_row + 1) * 3 + empty_col
                    elif move == 'Left':
                        swap_idx = empty_row * 3 + (empty_col - 1)
                    else:  # Right
                        swap_idx = empty_row * 3 + (empty_col + 1)
                    
                    new_state = state.copy()
                    new_state[empty_row * 3 + empty_col] = new_state[swap_idx]
                    new_state[swap_idx] = 0
                    state = new_state
                    self.solution_states.append(state.copy())
            
            self.current_step += 1
            self.current_state = self.solution_states[self.current_step].copy()
            self.draw_puzzle()
            self.update_navigation_buttons()
    
    def auto_play(self):
        """Auto-play the solution"""
        if self.animation_running:
            return
        
        self.animation_running = True
        self.auto_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.prev_btn.config(state=tk.DISABLED)
        self.next_btn.config(state=tk.DISABLED)
        self.solve_btn.config(state=tk.DISABLED)
        self.scramble_btn.config(state=tk.DISABLED)
        self.reset_btn.config(state=tk.DISABLED)
        
        self.auto_step()
    
    def auto_step(self):
        """Perform one auto-play step"""
        if not self.animation_running:
            return
        
        if self.current_step < len(self.solution_path):
            self.next_step()
            self.root.after(500, self.auto_step)  # 500ms delay between steps
        else:
            self.stop_auto()
    
    def stop_auto(self):
        """Stop auto-play"""
        self.animation_running = False
        self.auto_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.prev_btn.config(state=tk.NORMAL if self.current_step > 0 else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if self.current_step < len(self.solution_path) else tk.DISABLED)
        self.solve_btn.config(state=tk.NORMAL)
        self.scramble_btn.config(state=tk.NORMAL)
        self.reset_btn.config(state=tk.NORMAL)

def main():
    root = tk.Tk()
    app = EightPuzzleSolver(root)
    root.mainloop()

if __name__ == "__main__":
    main()