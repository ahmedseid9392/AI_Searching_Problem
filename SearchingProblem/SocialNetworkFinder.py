import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque
import heapq
import random
import time

class SocialNetworkFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("Social Network Connection Finder - Search Algorithm Demo")
        self.root.geometry("1400x850")
        self.root.configure(bg='#f0f0f0')
        
        # Social network graph (friendship connections)
        self.social_graph = self.create_social_network()
        
        # User profiles with additional info
        self.user_profiles = {
            "Alice": {"age": 28, "city": "New York", "interests": ["Music", "Travel", "Photography"], "mutual_friends": []},
            "Bob": {"age": 30, "city": "Los Angeles", "interests": ["Sports", "Gaming", "Movies"], "mutual_friends": []},
            "Charlie": {"age": 25, "city": "Chicago", "interests": ["Coding", "AI", "Reading"], "mutual_friends": []},
            "David": {"age": 32, "city": "Miami", "interests": ["Fitness", "Health", "Running"], "mutual_friends": []},
            "Eve": {"age": 27, "city": "Seattle", "interests": ["Art", "Design", "Music"], "mutual_friends": []},
            "Frank": {"age": 29, "city": "Boston", "interests": ["Technology", "Startups", "Networking"], "mutual_friends": []},
            "Grace": {"age": 26, "city": "Denver", "interests": ["Hiking", "Nature", "Photography"], "mutual_friends": []},
            "Henry": {"age": 31, "city": "Austin", "interests": ["Music", "Concerts", "Guitar"], "mutual_friends": []},
            "Ivy": {"age": 24, "city": "Portland", "interests": ["Books", "Writing", "Poetry"], "mutual_friends": []},
            "Jack": {"age": 33, "city": "San Francisco", "interests": ["AI", "Machine Learning", "Python"], "mutual_friends": []},
            "Karen": {"age": 28, "city": "New York", "interests": ["Fashion", "Beauty", "Lifestyle"], "mutual_friends": []},
            "Leo": {"age": 26, "city": "Los Angeles", "interests": ["Acting", "Theater", "Film"], "mutual_friends": []},
            "Mona": {"age": 29, "city": "Chicago", "interests": ["Cooking", "Food", "Restaurants"], "mutual_friends": []},
            "Nick": {"age": 30, "city": "Miami", "interests": ["Beach", "Surfing", "Travel"], "mutual_friends": []},
            "Olivia": {"age": 27, "city": "Seattle", "interests": ["Coffee", "Books", "Writing"], "mutual_friends": []}
        }
        
        # Add mutual friends info
        for user in self.user_profiles:
            self.user_profiles[user]["mutual_friends"] = self.get_mutual_friends(user)
        
        # Search parameters
        self.start_user = tk.StringVar(value="Alice")
        self.target_user = tk.StringVar(value="Eve")
        self.algorithm = tk.StringVar(value="BFS")
        
        # State variables
        self.searching = False
        self.current_path = []
        self.animation_queue = []
        self.animating = False
        
        self.setup_ui()
        
    def create_social_network(self):
        """Create a realistic social network graph"""
        return {
            "Alice": ["Bob", "Charlie", "David", "Eve"],
            "Bob": ["Alice", "Charlie", "Frank", "Grace"],
            "Charlie": ["Alice", "Bob", "David", "Henry"],
            "David": ["Alice", "Charlie", "Ivy", "Jack"],
            "Eve": ["Alice", "Frank", "Grace", "Karen"],
            "Frank": ["Bob", "Eve", "Leo", "Mona"],
            "Grace": ["Bob", "Eve", "Nick", "Olivia"],
            "Henry": ["Charlie", "Ivy", "Leo", "Mona"],
            "Ivy": ["David", "Henry", "Jack", "Nick"],
            "Jack": ["David", "Ivy", "Karen", "Leo"],
            "Karen": ["Eve", "Jack", "Mona", "Nick"],
            "Leo": ["Frank", "Henry", "Jack", "Olivia"],
            "Mona": ["Frank", "Henry", "Karen", "Olivia"],
            "Nick": ["Grace", "Ivy", "Karen", "Olivia"],
            "Olivia": ["Grace", "Leo", "Mona", "Nick"]
        }
    
    def get_mutual_friends(self, user):
        """Get mutual friends for a user"""
        mutual = {}
        friends = set(self.social_graph.get(user, []))
        
        for friend in friends:
            common = friends.intersection(set(self.social_graph.get(friend, [])))
            if common:
                mutual[friend] = list(common)
        
        return mutual
    
    def setup_ui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_label = tk.Label(title_frame, 
                               text="👥 Social Network Connection Finder - 6 Degrees of Separation", 
                               font=('Arial', 18, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=(20, 5))
        
        subtitle_label = tk.Label(title_frame,
                                 text="Find how people are connected through mutual friends using search algorithms",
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
        
        tk.Label(control_frame, text="🔍 Connection Finder", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Start User Selection
        tk.Label(control_frame, text="Start Person:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        start_combo = ttk.Combobox(control_frame, textvariable=self.start_user,
                                   values=list(self.social_graph.keys()),
                                   state='readonly', width=25)
        start_combo.pack(pady=(5, 10), padx=20)
        
        # Target User Selection
        tk.Label(control_frame, text="Target Person:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        target_combo = ttk.Combobox(control_frame, textvariable=self.target_user,
                                    values=list(self.social_graph.keys()),
                                    state='readonly', width=25)
        target_combo.pack(pady=(5, 15), padx=20)
        
        # Algorithm Selection
        tk.Label(control_frame, text="Search Algorithm:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        algorithms = ['BFS (Shortest Path)', 'Bidirectional Search', 'DFS', "IDS (Iterative Deepening)"]
        algo_combo = ttk.Combobox(control_frame, textvariable=self.algorithm,
                                  values=algorithms, state='readonly', width=25)
        algo_combo.pack(pady=(5, 15), padx=20)
        
        # Find Connection Button
        self.find_btn = tk.Button(control_frame, text="🔍 FIND CONNECTION", 
                                  command=self.find_connection,
                                  font=('Arial', 12, 'bold'), bg='#27ae60', fg='white',
                                  padx=20, pady=10)
        self.find_btn.pack(pady=(10, 10), padx=20, fill=tk.X)
        
        # Reset Button
        self.reset_btn = tk.Button(control_frame, text="🔄 RESET", 
                                   command=self.reset_display,
                                   font=('Arial', 11, 'bold'), bg='#3498db', fg='white',
                                   padx=20, pady=5)
        self.reset_btn.pack(pady=(0, 20), padx=20, fill=tk.X)
        
        # Algorithm Info Frame
        info_frame = tk.Frame(control_frame, bg='#ecf0f1', relief=tk.GROOVE, bd=1)
        info_frame.pack(pady=(10, 20), padx=20, fill=tk.X)
        
        tk.Label(info_frame, text="📚 Algorithm Guide", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1').pack(pady=(10, 5))
        
        self.info_text = tk.Text(info_frame, height=12, width=30, wrap=tk.WORD,
                                 font=('Arial', 9), bg='#ecf0f1', relief=tk.FLAT)
        self.info_text.pack(pady=(5, 10), padx=10)
        self.update_algorithm_info()
        
        # Bind algorithm change
        self.algorithm.trace('w', lambda *args: self.update_algorithm_info())
        
        # Middle Panel - Network Visualization
        middle_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        middle_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(middle_panel, text="🌐 Social Network Graph", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Canvas for network visualization
        self.canvas_frame = tk.Frame(middle_panel, bg='white')
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.network_canvas = tk.Canvas(self.canvas_frame, bg='white', 
                                        width=500, height=400, highlightthickness=1,
                                        highlightbackground='gray')
        self.network_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Connection path display
        path_frame = tk.Frame(middle_panel, bg='white')
        path_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(path_frame, text="📎 Connection Path:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        self.path_display = tk.Text(path_frame, height=6, width=45, font=('Courier', 9),
                                    wrap=tk.WORD, bg='#f8f9fa')
        self.path_display.pack(fill=tk.X, pady=(5, 10))
        
        # Right Panel - User Details
        right_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_panel, text="👤 User Profiles", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # User info display
        self.user_info = tk.Text(right_panel, height=10, width=35, font=('Arial', 10),
                                 wrap=tk.WORD, bg='#f8f9fa')
        self.user_info.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # Statistics display
        tk.Label(right_panel, text="📊 Connection Statistics", font=('Arial', 12, 'bold'), 
                bg='white').pack(pady=(5, 5))
        
        self.stats_text = tk.Text(right_panel, height=12, width=35, font=('Courier', 9),
                                  wrap=tk.WORD, bg='#f8f9fa')
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Draw initial network
        self.draw_network()
        
        # Update user info when selection changes
        self.start_user.trace('w', lambda *args: self.update_user_info())
        self.target_user.trace('w', lambda *args: self.update_user_info())
        self.update_user_info()
    
    def update_algorithm_info(self):
        """Update algorithm information display"""
        algo = self.algorithm.get()
        info_text = ""
        
        if algo == 'BFS (Shortest Path)':
            info_text = """
🔍 BFS (Breadth-First Search)

• Explores friends level by level
• Guarantees shortest friendship chain
• Uses queue data structure
• Time: O(V + E)
• Space: O(V)
• Best for: Finding closest connection
            """
        elif algo == 'Bidirectional Search':
            info_text = """
🔍 Bidirectional Search

• Searches from both ends simultaneously
• Much faster than BFS
• Finds shortest path guaranteed
• Time: O(b^(d/2))
• Space: O(b^(d/2))
• Best for: Large social networks
            """
        elif algo == 'DFS':
            info_text = """
🔍 DFS (Depth-First Search)

• Follows friendship chains deeply
• May find long connections
• Memory efficient
• Time: O(V + E)
• Space: O(V)
• Best for: Exploring degrees of separation
            """
        else:  # IDS
            info_text = """
🔍 IDS (Iterative Deepening Search)

• Combines BFS and DFS advantages
• Finds shortest path with less memory
• Repeatedly increases depth limit
• Time: O(b^d)
• Space: O(b*d)
• Best for: Unknown connection depth
            """
        
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info_text)
        self.info_text.config(state=tk.DISABLED)
    
    def draw_network(self, highlight_path=None):
        """Draw the social network graph"""
        self.network_canvas.delete("all")
        
        # Calculate node positions using circular layout
        users = list(self.social_graph.keys())
        n = len(users)
        center_x = 250
        center_y = 200
        radius = 150
        
        positions = {}
        for i, user in enumerate(users):
            angle = 2 * 3.14159 * i / n
            x = center_x + radius * cos(angle)
            y = center_y + radius * sin(angle)
            positions[user] = (x, y)
        
        # Draw edges (friendships)
        drawn_edges = set()
        for user, friends in self.social_graph.items():
            x1, y1 = positions[user]
            for friend in friends:
                if (user, friend) not in drawn_edges and (friend, user) not in drawn_edges:
                    x2, y2 = positions[friend]
                    
                    # Check if this edge is in the highlight path
                    color = "#bdc3c7"  # Default gray
                    width = 1
                    if highlight_path:
                        for i in range(len(highlight_path) - 1):
                            if (user == highlight_path[i] and friend == highlight_path[i+1]) or \
                               (user == highlight_path[i+1] and friend == highlight_path[i]):
                                color = "#e74c3c"  # Red for path
                                width = 3
                                break
                    
                    self.network_canvas.create_line(x1, y1, x2, y2, fill=color, width=width)
                    drawn_edges.add((user, friend))
        
        # Draw nodes (users)
        for user, (x, y) in positions.items():
            # Determine node color
            if highlight_path and user in highlight_path:
                if user == highlight_path[0]:
                    color = "#2ecc71"  # Green for start
                elif user == highlight_path[-1]:
                    color = "#f1c40f"  # Yellow for target
                else:
                    color = "#e74c3c"  # Red for path nodes
            else:
                color = "#3498db"  # Blue for regular nodes
            
            # Draw circle
            self.network_canvas.create_oval(x-25, y-25, x+25, y+25, fill=color, outline="#2c3e50", width=2)
            self.network_canvas.create_text(x, y, text=user, font=('Arial', 9, 'bold'), fill='white')
        
        # Add title
        self.network_canvas.create_text(center_x, 30, text="Social Network Connections", 
                                        font=('Arial', 12, 'bold'), fill='#2c3e50')
    
    def update_user_info(self):
        """Update displayed user information"""
        start = self.start_user.get()
        target = self.target_user.get()
        
        info = f"""
{'='*40}
START PERSON: {start}
{'='*40}

📊 Profile:
├─ Age: {self.user_profiles[start]['age']}
├─ City: {self.user_profiles[start]['city']}
└─ Interests: {', '.join(self.user_profiles[start]['interests'])}

👥 Friends ({len(self.social_graph[start])}):
{', '.join(self.social_graph[start])}

{'='*40}
TARGET PERSON: {target}
{'='*40}

📊 Profile:
├─ Age: {self.user_profiles[target]['age']}
├─ City: {self.user_profiles[target]['city']}
└─ Interests: {', '.join(self.user_profiles[target]['interests'])}

👥 Friends ({len(self.social_graph[target])}):
{', '.join(self.social_graph[target])}
        """
        
        self.user_info.config(state=tk.NORMAL)
        self.user_info.delete(1.0, tk.END)
        self.user_info.insert(1.0, info)
        self.user_info.config(state=tk.DISABLED)
    
    def bfs_shortest_path(self, start, target):
        """BFS to find shortest friendship chain"""
        if start == target:
            return [start], 0, 1
        
        queue = deque([(start, [start])])
        visited = {start}
        nodes_explored = 0
        
        while queue:
            current, path = queue.popleft()
            nodes_explored += 1
            
            for neighbor in self.social_graph[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    new_path = path + [neighbor]
                    
                    if neighbor == target:
                        return new_path, len(new_path) - 1, nodes_explored
                    
                    queue.append((neighbor, new_path))
        
        return None, float('inf'), nodes_explored
    
    def bidirectional_search(self, start, target):
        """Bidirectional search for shortest path"""
        if start == target:
            return [start], 0, 1
        
        # Forward search from start
        forward_queue = deque([start])
        forward_visited = {start: [start]}
        
        # Backward search from target
        backward_queue = deque([target])
        backward_visited = {target: [target]}
        
        nodes_explored = 0
        
        while forward_queue and backward_queue:
            # Forward search
            current_f = forward_queue.popleft()
            nodes_explored += 1
            
            for neighbor in self.social_graph[current_f]:
                if neighbor not in forward_visited:
                    forward_visited[neighbor] = forward_visited[current_f] + [neighbor]
                    forward_queue.append(neighbor)
                    
                    # Check if found in backward
                    if neighbor in backward_visited:
                        path = forward_visited[neighbor] + backward_visited[neighbor][::-1][1:]
                        return path, len(path) - 1, nodes_explored
            
            # Backward search
            current_b = backward_queue.popleft()
            nodes_explored += 1
            
            for neighbor in self.social_graph[current_b]:
                if neighbor not in backward_visited:
                    backward_visited[neighbor] = backward_visited[current_b] + [neighbor]
                    backward_queue.append(neighbor)
                    
                    # Check if found in forward
                    if neighbor in forward_visited:
                        path = forward_visited[neighbor] + backward_visited[neighbor][::-1][1:]
                        return path, len(path) - 1, nodes_explored
        
        return None, float('inf'), nodes_explored
    
    def dfs_find_path(self, start, target, max_depth=10):
        """DFS to find a path (not necessarily shortest)"""
        stack = [(start, [start], 0)]
        visited = set()
        nodes_explored = 0
        
        while stack:
            current, path, depth = stack.pop()
            
            if current in visited:
                continue
            
            visited.add(current)
            nodes_explored += 1
            
            if current == target:
                return path, len(path) - 1, nodes_explored
            
            if depth < max_depth:
                for neighbor in self.social_graph[current]:
                    if neighbor not in visited:
                        stack.append((neighbor, path + [neighbor], depth + 1))
        
        return None, float('inf'), nodes_explored
    
    def ids_find_path(self, start, target, max_depth=10):
        """Iterative Deepening Search"""
        def dls(current, target, path, depth, max_d, visited, nodes_explored):
            nodes_explored += 1
            
            if current == target:
                return path, True, nodes_explored
            
            if depth >= max_d:
                return None, False, nodes_explored
            
            for neighbor in self.social_graph[current]:
                if neighbor not in path:  # Don't revisit in same path
                    result, found, nodes_explored = dls(neighbor, target, path + [neighbor], 
                                                        depth + 1, max_d, visited, nodes_explored)
                    if found:
                        return result, True, nodes_explored
            
            return None, False, nodes_explored
        
        for depth_limit in range(1, max_depth + 1):
            result, found, nodes_explored = dls(start, target, [start], 0, depth_limit, set(), 0)
            if found:
                return result, len(result) - 1, nodes_explored
        
        return None, float('inf'), 0
    
    def find_connection(self):
        """Find connection between start and target users"""
        if self.searching:
            messagebox.showwarning("Busy", "Search already in progress!")
            return
        
        start = self.start_user.get()
        target = self.target_user.get()
        algorithm = self.algorithm.get()
        
        if start == target:
            messagebox.showinfo("Same Person", "Start and target are the same person!")
            return
        
        self.searching = True
        self.find_btn.config(state=tk.DISABLED, text="⏳ SEARCHING...")
        
        # Start timing
        start_time = time.time()
        
        # Execute chosen algorithm
        if algorithm == 'BFS (Shortest Path)':
            path, degrees, nodes = self.bfs_shortest_path(start, target)
        elif algorithm == 'Bidirectional Search':
            path, degrees, nodes = self.bidirectional_search(start, target)
        elif algorithm == 'DFS':
            path, degrees, nodes = self.dfs_find_path(start, target)
        else:  # IDS
            path, degrees, nodes = self.ids_find_path(start, target)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        self.searching = False
        self.find_btn.config(state=tk.NORMAL, text="🔍 FIND CONNECTION")
        
        # Display results
        if path:
            self.current_path = path
            
            # Display path
            path_str = " → ".join(path)
            self.path_display.config(state=tk.NORMAL)
            self.path_display.delete(1.0, tk.END)
            self.path_display.insert(1.0, f"Connection: {path_str}\n\nDegrees of Separation: {degrees}")
            self.path_display.config(state=tk.DISABLED)
            
            # Calculate additional stats
            mutual_connections = []
            for i in range(len(path) - 1):
                mutual = set(self.social_graph[path[i]]).intersection(set(self.social_graph[path[i+1]]))
                if mutual:
                    mutual_connections.append(f"{path[i]} ↔ {path[i+1]}: {', '.join(mutual)}")
            
            # Display statistics
            stats = f"""
{'='*40}
CONNECTION STATISTICS
{'='*40}

Algorithm: {algorithm}
Start: {start}
Target: {target}

✅ CONNECTION FOUND!
├─ Degrees of Separation: {degrees}
├─ Path Length: {len(path)} people
├─ Nodes Explored: {nodes}
├─ Time Taken: {execution_time:.3f} seconds
└─ Search Speed: {nodes/execution_time:.1f} nodes/sec

📈 PATH ANALYSIS:
├─ Average Degree: {degrees/len(path):.2f}
├─ Search Efficiency: {len(path)/nodes*100:.2f}%
└─ Connection Strength: {'Strong' if degrees <= 2 else 'Moderate' if degrees <= 4 else 'Weak'}

👥 MUTUAL FRIENDS:
{chr(10).join(mutual_connections) if mutual_connections else 'No mutual friends in direct connections'}

📊 THEORY VERIFICATION:
{'✓ 6 Degrees of Separation holds!' if degrees <= 6 else '✗ Exceeds 6 degrees'}
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            # Highlight path on graph
            self.draw_network(highlight_path=path)
            
            messagebox.showinfo("Connection Found!", 
                               f"✅ Found connection between {start} and {target}!\n\n"
                               f"📊 Degrees of Separation: {degrees}\n"
                               f"🔍 Path: {' → '.join(path)}\n"
                               f"⏱️ Time: {execution_time:.3f} seconds")
        else:
            self.path_display.config(state=tk.NORMAL)
            self.path_display.delete(1.0, tk.END)
            self.path_display.insert(1.0, f"No connection found between {start} and {target}")
            self.path_display.config(state=tk.DISABLED)
            
            stats = f"""
{'='*40}
CONNECTION STATISTICS
{'='*40}

Algorithm: {algorithm}
Start: {start}
Target: {target}

❌ NO CONNECTION FOUND!
├─ Nodes Explored: {nodes}
├─ Time Taken: {execution_time:.3f} seconds
└─ Search Speed: {nodes/execution_time:.1f} nodes/sec

⚠️ These users are in different connected components
of the social network.

Possible reasons:
• Users are not connected through any path
• Network has disconnected components
• Search depth limit too low (for IDS/DFS)
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            messagebox.showwarning("No Connection", 
                                  f"❌ Could not find connection between {start} and {target}\n"
                                  f"📊 Explored {nodes} users in {execution_time:.2f} seconds")
    
    def reset_display(self):
        """Reset all displays"""
        self.current_path = []
        self.draw_network()
        
        self.path_display.config(state=tk.NORMAL)
        self.path_display.delete(1.0, tk.END)
        self.path_display.config(state=tk.DISABLED)
        
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.config(state=tk.DISABLED)
        
        self.update_user_info()

# Import math for cos and sin
from math import cos, sin

def main():
    root = tk.Tk()
    app = SocialNetworkFinder(root)
    root.mainloop()

if __name__ == "__main__":
    main()