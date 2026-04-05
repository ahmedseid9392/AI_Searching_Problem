import tkinter as tk
from tkinter import ttk, messagebox
import heapq
from collections import deque
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class CityMapNavigation:
    def __init__(self, root):
        self.root = root
        self.root.title("City Map Navigation - Route Planner with Graph Visualization")
        self.root.geometry("1300x800")
        self.root.configure(bg='#f0f0f0')
        
        # Romania map data (cities and distances)
        self.romania_map = {
            'Arad': {'Zerind': 75, 'Sibiu': 140, 'Timisoara': 118},
            'Zerind': {'Arad': 75, 'Oradea': 71},
            'Oradea': {'Zerind': 71, 'Sibiu': 151},
            'Sibiu': {'Arad': 140, 'Oradea': 151, 'Fagaras': 99, 'Rimnicu Vilcea': 80},
            'Timisoara': {'Arad': 118, 'Lugoj': 111},
            'Lugoj': {'Timisoara': 111, 'Mehadia': 70},
            'Mehadia': {'Lugoj': 70, 'Drobeta': 75},
            'Drobeta': {'Mehadia': 75, 'Craiova': 120},
            'Craiova': {'Drobeta': 120, 'Rimnicu Vilcea': 146, 'Pitesti': 138},
            'Rimnicu Vilcea': {'Sibiu': 80, 'Craiova': 146, 'Pitesti': 97},
            'Fagaras': {'Sibiu': 99, 'Bucharest': 211},
            'Pitesti': {'Rimnicu Vilcea': 97, 'Craiova': 138, 'Bucharest': 101},
            'Bucharest': {'Fagaras': 211, 'Pitesti': 101, 'Giurgiu': 90, 'Urziceni': 85},
            'Giurgiu': {'Bucharest': 90},
            'Urziceni': {'Bucharest': 85, 'Hirsova': 98, 'Vaslui': 142},
            'Hirsova': {'Urziceni': 98, 'Eforie': 86},
            'Eforie': {'Hirsova': 86},
            'Vaslui': {'Urziceni': 142, 'Iasi': 92},
            'Iasi': {'Vaslui': 92, 'Neamt': 87},
            'Neamt': {'Iasi': 87}
        }
        
        # Heuristic: straight-line distance to Bucharest (estimated)
        self.heuristics = {
            'Arad': 366, 'Bucharest': 0, 'Craiova': 160, 'Drobeta': 242,
            'Eforie': 161, 'Fagaras': 176, 'Giurgiu': 77, 'Hirsova': 151,
            'Iasi': 226, 'Lugoj': 244, 'Mehadia': 241, 'Neamt': 234,
            'Oradea': 380, 'Pitesti': 100, 'Rimnicu Vilcea': 193, 'Sibiu': 253,
            'Timisoara': 329, 'Urziceni': 80, 'Vaslui': 199, 'Zerind': 374
        }
        
        # City coordinates for graph layout (approximate positions)
        self.city_coords = {
            'Arad': (50, 80), 'Zerind': (70, 60), 'Oradea': (95, 55),
            'Sibiu': (90, 95), 'Timisoara': (40, 105), 'Lugoj': (55, 120),
            'Mehadia': (60, 140), 'Drobeta': (70, 155), 'Craiova': (90, 155),
            'Rimnicu Vilcea': (100, 115), 'Fagaras': (115, 95), 'Pitesti': (115, 130),
            'Bucharest': (130, 120), 'Giurgiu': (130, 145), 'Urziceni': (150, 115),
            'Hirsova': (175, 110), 'Eforie': (195, 125), 'Vaslui': (160, 90),
            'Iasi': (145, 70), 'Neamt': (130, 55)
        }
        
        self.cities = sorted(list(self.romania_map.keys()))
        self.start_city = tk.StringVar(value="Arad")
        self.goal_city = tk.StringVar(value="Bucharest")
        self.algorithm = tk.StringVar(value="A*")
        
        self.current_path = None
        self.current_cost = 0
        
        self.setup_ui()
        
    def setup_ui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_label = tk.Label(title_frame, text="City Map Navigation - Route Planning with Graph Visualization", 
                               font=('Arial', 18, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=20)
        
        # Main Content Frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left Panel for Controls and Results
        left_panel = tk.Frame(main_frame, bg='#f0f0f0')
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Control Panel
        control_frame = tk.Frame(left_panel, bg='white', relief=tk.RAISED, bd=2)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Start City Selection
        tk.Label(control_frame, text="Start City:", font=('Arial', 12, 'bold'), 
                bg='white').pack(pady=(20,5), padx=20)
        start_combo = ttk.Combobox(control_frame, textvariable=self.start_city, 
                                   values=self.cities, state='readonly', width=20)
        start_combo.pack(pady=(0,15), padx=20)
        
        # Goal City Selection
        tk.Label(control_frame, text="Goal City:", font=('Arial', 12, 'bold'), 
                bg='white').pack(pady=(5,5), padx=20)
        goal_combo = ttk.Combobox(control_frame, textvariable=self.goal_city, 
                                  values=self.cities, state='readonly', width=20)
        goal_combo.pack(pady=(0,15), padx=20)
        
        # Algorithm Selection
        tk.Label(control_frame, text="Search Algorithm:", font=('Arial', 12, 'bold'), 
                bg='white').pack(pady=(5,5), padx=20)
        algorithms = ['BFS', 'UCS', 'A*', 'Greedy', 'Bidirectional']
        algo_combo = ttk.Combobox(control_frame, textvariable=self.algorithm, 
                                  values=algorithms, state='readonly', width=20)
        algo_combo.pack(pady=(0,20), padx=20)
        
        # Find Path Button
        self.find_button = tk.Button(control_frame, text="FIND SHORTEST PATH", 
                                     command=self.find_path, font=('Arial', 12, 'bold'),
                                     bg='#27ae60', fg='white', padx=20, pady=10)
        self.find_button.pack(pady=(10,20), padx=20)
        
        # Reset View Button
        self.reset_button = tk.Button(control_frame, text="RESET GRAPH VIEW", 
                                      command=self.reset_graph, font=('Arial', 10, 'bold'),
                                      bg='#3498db', fg='white', padx=20, pady=5)
        self.reset_button.pack(pady=(0,20), padx=20)
        
        # Algorithm Info Frame
        info_frame = tk.Frame(control_frame, bg='#ecf0f1', relief=tk.GROOVE, bd=1)
        info_frame.pack(pady=(10,20), padx=20, fill=tk.X)
        
        tk.Label(info_frame, text="📚 Algorithm Guide:", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1').pack(pady=(10,5), padx=10)
        
        algo_info = {
            'BFS': 'Breadth-First Search\nFinds shortest path (unweighted)\nExplores level by level\nTime: O(V+E)',
            'UCS': 'Uniform Cost Search\nOptimal for weighted graphs\nAlways expands lowest cost node\nLike Dijkstra',
            'A*': 'A* Search\nOptimal + Efficient\nUses path cost + heuristic\nBest for this problem',
            'Greedy': 'Greedy Best-First\nFast but may not be optimal\nUses only heuristic\nNot guaranteed optimal',
            'Bidirectional': 'Bidirectional Search\nSearches from both ends\nVery fast for large graphs\nTime: O(b^(d/2))'
        }
        
        self.info_text = tk.Text(info_frame, height=12, width=30, wrap=tk.WORD, 
                                  font=('Arial', 9), bg='#ecf0f1', relief=tk.FLAT)
        self.info_text.pack(pady=(5,10), padx=10)
        self.info_text.insert('1.0', algo_info[self.algorithm.get()])
        self.info_text.config(state=tk.DISABLED)
        
        # Update info when algorithm changes
        def update_info(*args):
            self.info_text.config(state=tk.NORMAL)
            self.info_text.delete('1.0', tk.END)
            self.info_text.insert('1.0', algo_info[self.algorithm.get()])
            self.info_text.config(state=tk.DISABLED)
        
        self.algorithm.trace('w', update_info)
        
        # Results Panel
        results_frame = tk.Frame(left_panel, bg='white', relief=tk.RAISED, bd=2)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(results_frame, text="📊 Search Results", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(10,5))
        
        # Path Display
        path_frame = tk.Frame(results_frame, bg='white')
        path_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(path_frame, text="📍 Shortest Path:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        self.path_display = tk.Text(path_frame, height=4, width=35, font=('Courier', 9), 
                                     wrap=tk.WORD, bg='#f8f9fa')
        self.path_display.pack(fill=tk.X, pady=(5,5))
        
        # Metrics Display
        metrics_frame = tk.Frame(results_frame, bg='white')
        metrics_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(metrics_frame, text="📈 Metrics:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        
        self.metrics_text = tk.Text(metrics_frame, height=7, width=35, font=('Arial', 9), 
                                     wrap=tk.WORD, bg='#f8f9fa')
        self.metrics_text.pack(fill=tk.X, pady=(5,10))
        
        # Right Panel for Graph
        right_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_panel, text="🗺️ City Map Graph Visualization", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(10,5))
        
        # Create matplotlib figure
        self.fig, self.ax = plt.subplots(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_panel)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Draw initial graph
        self.draw_graph()
        
    def draw_graph(self, highlight_path=None):
        """Draw the city graph with optional highlighted path"""
        self.ax.clear()
        
        # Create graph
        G = nx.Graph()
        for city, neighbors in self.romania_map.items():
            for neighbor, distance in neighbors.items():
                G.add_edge(city, neighbor, weight=distance)
        
        # Get positions (scaled for better visualization)
        pos = self.city_coords
        
        # Scale positions for better display
        max_x = max(p[0] for p in pos.values())
        max_y = max(p[1] for p in pos.values())
        scaled_pos = {city: (x/200, 1 - y/200) for city, (x, y) in pos.items()}
        
        # Draw all edges (roads)
        edge_colors = []
        edge_widths = []
        
        if highlight_path:
            # Create set of edges in the path
            path_edges = []
            for i in range(len(highlight_path) - 1):
                path_edges.append((highlight_path[i], highlight_path[i+1]))
            
            # Color edges based on whether they're in the path
            for edge in G.edges():
                if edge in path_edges or (edge[1], edge[0]) in path_edges:
                    edge_colors.append('red')
                    edge_widths.append(3)
                else:
                    edge_colors.append('gray')
                    edge_widths.append(1)
        else:
            edge_colors = ['gray'] * len(G.edges())
            edge_widths = [1] * len(G.edges())
        
        # Draw edges
        nx.draw_networkx_edges(G, scaled_pos, edge_color=edge_colors, 
                               width=edge_widths, alpha=0.7, ax=self.ax)
        
        # Draw nodes
        node_colors = []
        for node in G.nodes():
            if highlight_path and node in highlight_path:
                if node == highlight_path[0]:
                    node_colors.append('lightgreen')  # Start node
                elif node == highlight_path[-1]:
                    node_colors.append('gold')  # Goal node
                else:
                    node_colors.append('lightcoral')  # Path nodes
            else:
                node_colors.append('lightblue')
        
        node_sizes = []
        for node in G.nodes():
            if highlight_path and node in highlight_path:
                node_sizes.append(500)
            else:
                node_sizes.append(300)
        
        nx.draw_networkx_nodes(G, scaled_pos, node_color=node_colors, 
                               node_size=node_sizes, ax=self.ax)
        
        # Draw labels
        nx.draw_networkx_labels(G, scaled_pos, font_size=8, font_weight='bold', ax=self.ax)
        
        # Add edge labels (distances)
        edge_labels = nx.get_edge_attributes(G, 'weight')
        nx.draw_networkx_edge_labels(G, scaled_pos, edge_labels=edge_labels, 
                                     font_size=6, ax=self.ax)
        
        # Customize the plot
        self.ax.set_title("Romania Road Map", fontsize=14, fontweight='bold')
        self.ax.axis('off')
        
        # Add legend
        if highlight_path:
            from matplotlib.patches import Patch
            legend_elements = [
                Patch(facecolor='lightgreen', label='Start City', alpha=0.8),
                Patch(facecolor='gold', label='Goal City', alpha=0.8),
                Patch(facecolor='lightcoral', label='Shortest Path', alpha=0.8),
                Patch(facecolor='lightblue', label='Other Cities', alpha=0.8)
            ]
            self.ax.legend(handles=legend_elements, loc='upper left', fontsize=8)
        
        self.canvas.draw()
    
    def reset_graph(self):
        """Reset graph to default view"""
        self.current_path = None
        self.draw_graph()
        
        # Clear results display
        self.path_display.config(state=tk.NORMAL)
        self.path_display.delete('1.0', tk.END)
        self.metrics_text.config(state=tk.NORMAL)
        self.metrics_text.delete('1.0', tk.END)
        self.path_display.config(state=tk.DISABLED)
        self.metrics_text.config(state=tk.DISABLED)
    
    def bfs(self, start, goal):
        """Breadth-First Search"""
        queue = deque([(start, [start], 0)])
        visited = {start}
        nodes_explored = 0
        
        while queue:
            current, path, cost = queue.popleft()
            nodes_explored += 1
            
            if current == goal:
                return path, cost, nodes_explored
            
            for neighbor, edge_cost in self.romania_map[current].items():
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor], cost + edge_cost))
        
        return None, float('inf'), nodes_explored
    
    def ucs(self, start, goal):
        """Uniform Cost Search"""
        pq = [(0, start, [start])]
        visited = set()
        nodes_explored = 0
        
        while pq:
            cost, current, path = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == goal:
                return path, cost, nodes_explored
            
            if current in visited:
                continue
            
            visited.add(current)
            
            for neighbor, edge_cost in self.romania_map[current].items():
                if neighbor not in visited:
                    new_cost = cost + edge_cost
                    heapq.heappush(pq, (new_cost, neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def a_star(self, start, goal):
        """A* Search"""
        pq = [(self.heuristics[start], 0, start, [start])]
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
            
            for neighbor, edge_cost in self.romania_map[current].items():
                new_g = g_cost + edge_cost
                new_f = new_g + self.heuristics[neighbor]
                heapq.heappush(pq, (new_f, new_g, neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def greedy(self, start, goal):
        """Greedy Best-First Search"""
        pq = [(self.heuristics[start], start, [start], 0)]
        visited = set()
        nodes_explored = 0
        
        while pq:
            _, current, path, cost = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == goal:
                return path, cost, nodes_explored
            
            if current in visited:
                continue
            
            visited.add(current)
            
            for neighbor, edge_cost in self.romania_map[current].items():
                if neighbor not in visited:
                    heapq.heappush(pq, (self.heuristics[neighbor], neighbor, 
                                       path + [neighbor], cost + edge_cost))
        
        return None, float('inf'), nodes_explored
    
    def bidirectional(self, start, goal):
        """Bidirectional Search"""
        if start == goal:
            return [start], 0, 1
        
        forward_queue = deque([(start, [start], 0)])
        backward_queue = deque([(goal, [goal], 0)])
        forward_visited = {start: (0, [start])}
        backward_visited = {goal: (0, [goal])}
        nodes_explored = 0
        
        while forward_queue and backward_queue:
            # Forward search
            current_f, path_f, cost_f = forward_queue.popleft()
            nodes_explored += 1
            
            for neighbor, edge_cost in self.romania_map[current_f].items():
                if neighbor not in forward_visited:
                    forward_visited[neighbor] = (cost_f + edge_cost, path_f + [neighbor])
                    forward_queue.append((neighbor, path_f + [neighbor], cost_f + edge_cost))
                    
                    # Check if found in backward
                    if neighbor in backward_visited:
                        total_path = path_f + [neighbor] + backward_visited[neighbor][1][::-1][1:]
                        total_cost = (cost_f + edge_cost) + backward_visited[neighbor][0]
                        return total_path, total_cost, nodes_explored
            
            # Backward search
            current_b, path_b, cost_b = backward_queue.popleft()
            nodes_explored += 1
            
            for neighbor, edge_cost in self.romania_map[current_b].items():
                if neighbor not in backward_visited:
                    backward_visited[neighbor] = (cost_b + edge_cost, path_b + [neighbor])
                    backward_queue.append((neighbor, path_b + [neighbor], cost_b + edge_cost))
                    
                    # Check if found in forward
                    if neighbor in forward_visited:
                        total_path = forward_visited[neighbor][1] + path_b[::-1]
                        total_cost = forward_visited[neighbor][0] + (cost_b + edge_cost)
                        return total_path, total_cost, nodes_explored
        
        return None, float('inf'), nodes_explored
    
    def find_path(self):
        """Execute the selected search algorithm"""
        start = self.start_city.get()
        goal = self.goal_city.get()
        algorithm = self.algorithm.get()
        
        # Clear previous results
        self.path_display.config(state=tk.NORMAL)
        self.path_display.delete('1.0', tk.END)
        self.metrics_text.config(state=tk.NORMAL)
        self.metrics_text.delete('1.0', tk.END)
        
        # Execute selected algorithm
        if algorithm == 'BFS':
            path, cost, nodes = self.bfs(start, goal)
        elif algorithm == 'UCS':
            path, cost, nodes = self.ucs(start, goal)
        elif algorithm == 'A*':
            path, cost, nodes = self.a_star(start, goal)
        elif algorithm == 'Greedy':
            path, cost, nodes = self.greedy(start, goal)
        elif algorithm == 'Bidirectional':
            path, cost, nodes = self.bidirectional(start, goal)
        else:
            messagebox.showerror("Error", "Unknown algorithm selected!")
            return
        
        # Display results
        if path:
            path_str = " → ".join(path)
            self.path_display.insert('1.0', path_str)
            
            # Calculate if optimal
            is_optimal = algorithm in ['UCS', 'A*', 'Bidirectional']
            
            metrics = f"""
Algorithm: {algorithm}
Start: {start}
Goal: {goal}
Total Distance: {cost} km
Nodes Explored: {nodes}
Path Length: {len(path)} cities
Optimal: {'✓ Yes' if is_optimal else '✗ Not Guaranteed'}
Time Complexity: {self.get_complexity(algorithm)}
            """
            self.metrics_text.insert('1.0', metrics)
            
            # Highlight path on graph
            self.current_path = path
            self.current_cost = cost
            self.draw_graph(highlight_path=path)
            
            # Create visual representation in text
            visual = self.create_visual_path(path, cost)
            
            messagebox.showinfo("Success", 
                               f"Path found using {algorithm}!\n"
                               f"Total distance: {cost} km\n"
                               f"Nodes explored: {nodes}\n"
                               f"Path: {' → '.join(path[:5])}{'...' if len(path) > 5 else ''}")
        else:
            self.path_display.insert('1.0', f"No path found from {start} to {goal}")
            messagebox.showwarning("No Path", f"Could not find a path from {start} to {goal}")
        
        self.path_display.config(state=tk.DISABLED)
        self.metrics_text.config(state=tk.DISABLED)
    
    def get_complexity(self, algorithm):
        """Return time complexity string for algorithm"""
        complexities = {
            'BFS': 'O(V + E)',
            'UCS': 'O((V+E) log V)',
            'A*': 'O(b^d) but with good heuristic',
            'Greedy': 'O(b^m) worst case',
            'Bidirectional': 'O(b^(d/2))'
        }
        return complexities.get(algorithm, 'N/A')
    
    def create_visual_path(self, path, total_cost):
        """Create a visual representation of the path"""
        visual = "Route Details:\n"
        visual += "═" * 50 + "\n\n"
        
        cumulative = 0
        for i, city in enumerate(path):
            if i < len(path) - 1:
                distance = self.romania_map[city].get(path[i+1], 0)
                cumulative += distance
                visual += f"{i+1}. {city} → {path[i+1]}: {distance} km (Total: {cumulative} km)\n"
            else:
                visual += f"{i+1}. {city} (Destination)\n"
        
        visual += "\n" + "═" * 50 + "\n"
        visual += f"✅ Total Journey: {total_cost} km\n"
        visual += f"🏁 Cities visited: {len(path)}\n"
        visual += f"🚗 Average segment: {total_cost/(len(path)-1):.1f} km"
        
        return visual

def main():
    root = tk.Tk()
    app = CityMapNavigation(root)
    root.mainloop()

if __name__ == "__main__":
    main()