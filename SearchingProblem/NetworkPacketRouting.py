import tkinter as tk
from tkinter import ttk, messagebox
import heapq
from collections import deque
import time
import random

class NetworkPacketRouting:
    def __init__(self, root):
        self.root = root
        self.root.title("Network Packet Routing - Network Optimization")
        self.root.geometry("1400x850")
        self.root.configure(bg='#f0f0f0')
        
        # Network topology with latency costs (in milliseconds)
        self.network_graph = self.create_network_topology()
        
        # Router information
        self.router_info = {
            'A': {'name': 'Router A - Core', 'bandwidth': '1 Gbps', 'traffic': 'Low', 'location': 'Data Center 1'},
            'B': {'name': 'Router B - Backbone', 'bandwidth': '10 Gbps', 'traffic': 'High', 'location': 'Data Center 2'},
            'C': {'name': 'Router C - Distribution', 'bandwidth': '1 Gbps', 'traffic': 'Medium', 'location': 'City A'},
            'D': {'name': 'Router D - Edge', 'bandwidth': '100 Mbps', 'traffic': 'Low', 'location': 'City B'},
            'E': {'name': 'Router E - Core', 'bandwidth': '10 Gbps', 'traffic': 'High', 'location': 'Data Center 3'},
            'F': {'name': 'Router F - Distribution', 'bandwidth': '1 Gbps', 'traffic': 'Medium', 'location': 'City C'},
            'G': {'name': 'Router G - Gateway', 'bandwidth': '10 Gbps', 'traffic': 'High', 'location': 'Gateway'},
            'H': {'name': 'Router H - Edge', 'bandwidth': '100 Mbps', 'traffic': 'Low', 'location': 'City D'},
            'I': {'name': 'Router I - Distribution', 'bandwidth': '1 Gbps', 'traffic': 'Medium', 'location': 'City E'},
            'J': {'name': 'Router J - Backbone', 'bandwidth': '10 Gbps', 'traffic': 'High', 'location': 'Data Center 4'},
            'K': {'name': 'Router K - Edge', 'bandwidth': '100 Mbps', 'traffic': 'Low', 'location': 'City F'},
            'L': {'name': 'Router L - Distribution', 'bandwidth': '1 Gbps', 'traffic': 'Medium', 'location': 'City G'},
            'M': {'name': 'Router M - Core', 'bandwidth': '10 Gbps', 'traffic': 'High', 'location': 'Data Center 5'},
            'N': {'name': 'Router N - Edge', 'bandwidth': '100 Mbps', 'traffic': 'Low', 'location': 'City H'},
            'O': {'name': 'Router O - Gateway', 'bandwidth': '10 Gbps', 'traffic': 'High', 'location': 'Internet Gateway'}
        }
        
        # Additional metrics for each connection
        self.connection_metrics = self.create_connection_metrics()
        
        # Search parameters
        self.start_router = tk.StringVar(value="A")
        self.target_router = tk.StringVar(value="G")
        self.algorithm = tk.StringVar(value="Dijkstra (UCS)")
        
        # State variables
        self.searching = False
        self.current_path = []
        self.current_cost = 0
        
        # Router positions for visualization (circular layout)
        self.router_positions = self.calculate_positions()
        
        self.setup_ui()
        
    def create_network_topology(self):
        """Create network topology with latency costs (in ms)"""
        return {
            'A': {'B': 5, 'C': 10, 'D': 15},
            'B': {'A': 5, 'E': 8, 'F': 12},
            'C': {'A': 10, 'F': 7, 'G': 20},
            'D': {'A': 15, 'G': 18, 'H': 25},
            'E': {'B': 8, 'I': 6, 'J': 14},
            'F': {'B': 12, 'C': 7, 'K': 9, 'L': 11},
            'G': {'C': 20, 'D': 18, 'M': 13, 'N': 16},
            'H': {'D': 25, 'N': 22, 'O': 30},
            'I': {'E': 6, 'J': 5, 'K': 8},
            'J': {'E': 14, 'I': 5, 'M': 10},
            'K': {'F': 9, 'I': 8, 'L': 4},
            'L': {'F': 11, 'K': 4, 'M': 7},
            'M': {'G': 13, 'J': 10, 'L': 7, 'O': 12},
            'N': {'G': 16, 'H': 22, 'O': 9},
            'O': {'H': 30, 'M': 12, 'N': 9}
        }
    
    def create_connection_metrics(self):
        """Create additional metrics for each connection"""
        metrics = {}
        for router, connections in self.network_graph.items():
            for neighbor, latency in connections.items():
                metrics[f"{router}-{neighbor}"] = {
                    'latency': latency,
                    'bandwidth': random.choice(['100 Mbps', '1 Gbps', '10 Gbps']),
                    'packet_loss': random.uniform(0.1, 2.0),
                    'jitter': random.uniform(1, 10),
                    'load': random.choice(['Low', 'Medium', 'High'])
                }
        return metrics
    
    def calculate_positions(self):
        """Calculate router positions for visualization"""
        routers = list(self.network_graph.keys())
        n = len(routers)
        center_x = 350
        center_y = 250
        radius = 200
        
        positions = {}
        for i, router in enumerate(routers):
            angle = 2 * 3.14159 * i / n
            x = center_x + radius * cos(angle)
            y = center_y + radius * sin(angle)
            positions[router] = (x, y)
        
        return positions
    
    def setup_ui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_label = tk.Label(title_frame, 
                               text="🌐 Network Packet Routing - Optimal Path Finder", 
                               font=('Arial', 18, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=(20, 5))
        
        subtitle_label = tk.Label(title_frame,
                                 text="Find lowest-latency routes using Dijkstra, A*, and Greedy algorithms",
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
        
        tk.Label(control_frame, text="🎛️ Routing Controls", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Source Router Selection
        tk.Label(control_frame, text="Source Router:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        start_combo = ttk.Combobox(control_frame, textvariable=self.start_router,
                                   values=list(self.network_graph.keys()),
                                   state='readonly', width=20)
        start_combo.pack(pady=(5, 10), padx=20)
        
        # Destination Router Selection
        tk.Label(control_frame, text="Destination Router:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        target_combo = ttk.Combobox(control_frame, textvariable=self.target_router,
                                    values=list(self.network_graph.keys()),
                                    state='readonly', width=20)
        target_combo.pack(pady=(5, 15), padx=20)
        
        # Algorithm Selection
        tk.Label(control_frame, text="Routing Algorithm:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        algorithms = ['Dijkstra (UCS)', 'A* (with heuristic)', 'Greedy Best-First']
        algo_combo = ttk.Combobox(control_frame, textvariable=self.algorithm,
                                  values=algorithms, state='readonly', width=20)
        algo_combo.pack(pady=(5, 15), padx=20)
        
        # Find Route Button
        self.route_btn = tk.Button(control_frame, text="🚀 FIND OPTIMAL ROUTE", 
                                   command=self.find_route,
                                   font=('Arial', 12, 'bold'), bg='#27ae60', fg='white',
                                   padx=20, pady=10)
        self.route_btn.pack(pady=(10, 10), padx=20, fill=tk.X)
        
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
        
        tk.Label(middle_panel, text="🌐 Network Topology", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Canvas for network visualization
        self.canvas_frame = tk.Frame(middle_panel, bg='white')
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.network_canvas = tk.Canvas(self.canvas_frame, bg='#f8f9fa', 
                                        width=700, height=500, highlightthickness=1,
                                        highlightbackground='gray')
        self.network_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Route details display
        route_frame = tk.Frame(middle_panel, bg='white')
        route_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(route_frame, text="📡 Route Details:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        self.route_display = tk.Text(route_frame, height=6, width=50, font=('Courier', 9),
                                     wrap=tk.WORD, bg='#f8f9fa')
        self.route_display.pack(fill=tk.X, pady=(5, 10))
        
        # Right Panel - Statistics and Metrics
        right_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_panel, text="📊 Routing Statistics", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        self.stats_text = tk.Text(right_panel, height=15, width=35, font=('Courier', 9),
                                  wrap=tk.WORD, bg='#f8f9fa')
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Router info display
        tk.Label(right_panel, text="🖥️ Router Information", font=('Arial', 12, 'bold'), 
                bg='white').pack(pady=(5, 5))
        
        self.router_info_text = tk.Text(right_panel, height=8, width=35, font=('Arial', 9),
                                        wrap=tk.WORD, bg='#f8f9fa')
        self.router_info_text.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # Draw initial network
        self.draw_network()
        
        # Update router info
        self.start_router.trace('w', lambda *args: self.update_router_info())
        self.target_router.trace('w', lambda *args: self.update_router_info())
        self.update_router_info()
        
        # Bind click events for router info
        self.network_canvas.bind("<Button-1>", self.on_canvas_click)
    
    def update_algorithm_info(self):
        """Update algorithm information display"""
        algo = self.algorithm.get()
        info_text = ""
        
        if algo == 'Dijkstra (UCS)':
            info_text = """
🔍 Dijkstra's Algorithm (UCS)

• Finds shortest path by total cost
• Guarantees optimal route
• Uses priority queue
• Time: O((V+E) log V)
• Space: O(V)
• Best for: Network routing
            """
        elif algo == 'A* (with heuristic)':
            info_text = """
🔍 A* Search Algorithm

• Uses heuristic + path cost
• Faster than Dijkstra
• Guarantees optimal route
• Time: O(b^d) with good heuristic
• Space: O(b^d)
• Best for: Large networks
            """
        else:  # Greedy
            info_text = """
🔍 Greedy Best-First Search

• Uses only heuristic
• Fast but not optimal
• May find suboptimal routes
• Time: O(b^m)
• Space: O(b^m)
• Best for: Quick estimates
            """
        
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info_text)
        self.info_text.config(state=tk.DISABLED)
    
    def heuristic(self, router):
        """Simple heuristic: alphabetical distance to target"""
        target = self.target_router.get()
        # Use alphabetical difference as heuristic (just for demo)
        # In real networks, this would be geographic distance
        return abs(ord(router) - ord(target)) * 2
    
    def dijkstra(self, start, target):
        """Dijkstra's algorithm for shortest path"""
        pq = [(0, start, [start])]
        visited = {}
        nodes_explored = 0
        
        while pq:
            cost, current, path = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == target:
                return path, cost, nodes_explored
            
            if current in visited and visited[current] <= cost:
                continue
            
            visited[current] = cost
            
            for neighbor, link_cost in self.network_graph[current].items():
                new_cost = cost + link_cost
                if neighbor not in visited or new_cost < visited[neighbor]:
                    heapq.heappush(pq, (new_cost, neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def a_star(self, start, target):
        """A* search algorithm"""
        pq = [(self.heuristic(start), 0, start, [start])]
        visited = {}
        nodes_explored = 0
        
        while pq:
            f_cost, g_cost, current, path = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == target:
                return path, g_cost, nodes_explored
            
            if current in visited and visited[current] <= g_cost:
                continue
            
            visited[current] = g_cost
            
            for neighbor, link_cost in self.network_graph[current].items():
                new_g = g_cost + link_cost
                new_f = new_g + self.heuristic(neighbor)
                if neighbor not in visited or new_g < visited[neighbor]:
                    heapq.heappush(pq, (new_f, new_g, neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def greedy(self, start, target):
        """Greedy best-first search"""
        pq = [(self.heuristic(start), start, [start], 0)]
        visited = set()
        nodes_explored = 0
        
        while pq:
            _, current, path, cost = heapq.heappop(pq)
            nodes_explored += 1
            
            if current == target:
                return path, cost, nodes_explored
            
            if current in visited:
                continue
            
            visited.add(current)
            
            for neighbor, link_cost in self.network_graph[current].items():
                if neighbor not in visited:
                    heapq.heappush(pq, (self.heuristic(neighbor), neighbor, 
                                       path + [neighbor], cost + link_cost))
        
        return None, float('inf'), nodes_explored
    
    def draw_network(self, highlight_path=None):
        """Draw the network topology"""
        self.network_canvas.delete("all")
        
        # Draw edges (connections)
        drawn_edges = set()
        for router, connections in self.network_graph.items():
            x1, y1 = self.router_positions[router]
            for neighbor, latency in connections.items():
                if (router, neighbor) not in drawn_edges and (neighbor, router) not in drawn_edges:
                    x2, y2 = self.router_positions[neighbor]
                    
                    # Check if this edge is in the highlight path
                    color = "#bdc3c7"  # Default gray
                    width = 2
                    if highlight_path:
                        for i in range(len(highlight_path) - 1):
                            if (router == highlight_path[i] and neighbor == highlight_path[i+1]) or \
                               (router == highlight_path[i+1] and neighbor == highlight_path[i]):
                                color = "#e74c3c"  # Red for path
                                width = 4
                                break
                    
                    self.network_canvas.create_line(x1, y1, x2, y2, fill=color, width=width)
                    
                    # Add latency label
                    mid_x = (x1 + x2) / 2
                    mid_y = (y1 + y2) / 2
                    self.network_canvas.create_text(mid_x, mid_y, text=f"{latency}ms", 
                                                    font=('Arial', 8), fill='#7f8c8d')
                    drawn_edges.add((router, neighbor))
        
        # Draw nodes (routers)
        for router, (x, y) in self.router_positions.items():
            # Determine node color
            if highlight_path and router in highlight_path:
                if router == highlight_path[0]:
                    color = "#2ecc71"  # Green for source
                elif router == highlight_path[-1]:
                    color = "#f1c40f"  # Yellow for destination
                else:
                    color = "#e74c3c"  # Red for path nodes
            else:
                color = "#3498db"  # Blue for regular nodes
            
            # Draw circle
            self.network_canvas.create_oval(x-25, y-25, x+25, y+25, fill=color, 
                                           outline="#2c3e50", width=2)
            self.network_canvas.create_text(x, y, text=router, font=('Arial', 12, 'bold'), 
                                           fill='white')
            
            # Add router type label
            router_type = self.router_info[router]['name'].split()[1]
            self.network_canvas.create_text(x, y+30, text=router_type, 
                                           font=('Arial', 8), fill='#2c3e50')
        
        # Add title
        self.network_canvas.create_text(350, 30, text="Network Topology with Latency (ms)", 
                                        font=('Arial', 12, 'bold'), fill='#2c3e50')
    
    def on_canvas_click(self, event):
        """Handle click on router nodes"""
        # Find clicked router
        for router, (x, y) in self.router_positions.items():
            if abs(event.x - x) <= 25 and abs(event.y - y) <= 25:
                # Show router info in a messagebox
                info = self.router_info[router]
                messagebox.showinfo(f"Router {router} Information", 
                                   f"Name: {info['name']}\n"
                                   f"Bandwidth: {info['bandwidth']}\n"
                                   f"Traffic Load: {info['traffic']}\n"
                                   f"Location: {info['location']}\n\n"
                                   f"Connected to: {', '.join(self.network_graph[router].keys())}")
                break
    
    def update_router_info(self):
        """Update displayed router information"""
        source = self.start_router.get()
        target = self.target_router.get()
        
        source_info = self.router_info[source]
        target_info = self.router_info[target]
        
        info = f"""
{'='*40}
SOURCE ROUTER: {source}
{'='*40}

{source_info['name']}
├─ Bandwidth: {source_info['bandwidth']}
├─ Traffic: {source_info['traffic']}
├─ Location: {source_info['location']}
└─ Connections: {len(self.network_graph[source])}

{'='*40}
DESTINATION ROUTER: {target}
{'='*40}

{target_info['name']}
├─ Bandwidth: {target_info['bandwidth']}
├─ Traffic: {target_info['traffic']}
├─ Location: {target_info['location']}
└─ Connections: {len(self.network_graph[target])}
        """
        
        self.router_info_text.config(state=tk.NORMAL)
        self.router_info_text.delete(1.0, tk.END)
        self.router_info_text.insert(1.0, info)
        self.router_info_text.config(state=tk.DISABLED)
    
    def find_route(self):
        """Find optimal route between routers"""
        if self.searching:
            messagebox.showwarning("Busy", "Route calculation in progress!")
            return
        
        source = self.start_router.get()
        target = self.target_router.get()
        algorithm = self.algorithm.get()
        
        if source == target:
            messagebox.showinfo("Same Router", "Source and destination are the same router!")
            return
        
        self.searching = True
        self.route_btn.config(state=tk.DISABLED, text="⏳ CALCULATING...")
        
        # Start timing
        start_time = time.time()
        
        # Execute chosen algorithm
        if algorithm == 'Dijkstra (UCS)':
            path, total_latency, nodes = self.dijkstra(source, target)
        elif algorithm == 'A* (with heuristic)':
            path, total_latency, nodes = self.a_star(source, target)
        else:  # Greedy
            path, total_latency, nodes = self.greedy(source, target)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        self.searching = False
        self.route_btn.config(state=tk.NORMAL, text="🚀 FIND OPTIMAL ROUTE")
        
        # Display results
        if path:
            self.current_path = path
            self.current_cost = total_latency
            
            # Format route display
            route_str = " → ".join(path)
            hop_count = len(path) - 1
            
            # Calculate additional metrics
            total_hops = hop_count
            avg_latency = total_latency / total_hops if total_hops > 0 else 0
            
            route_details = f"""
Route Path: {route_str}

Hop-by-Hop Analysis:
"""
            for i in range(len(path) - 1):
                latency = self.network_graph[path[i]][path[i+1]]
                metrics = self.connection_metrics.get(f"{path[i]}-{path[i+1]}", {})
                route_details += f"\nHop {i+1}: {path[i]} → {path[i+1]}\n"
                route_details += f"  ├─ Latency: {latency} ms\n"
                route_details += f"  ├─ Bandwidth: {metrics.get('bandwidth', 'N/A')}\n"
                route_details += f"  ├─ Packet Loss: {metrics.get('packet_loss', 'N/A'):.1f}%\n"
                route_details += f"  └─ Current Load: {metrics.get('load', 'N/A')}"
            
            self.route_display.config(state=tk.NORMAL)
            self.route_display.delete(1.0, tk.END)
            self.route_display.insert(1.0, route_details)
            self.route_display.config(state=tk.DISABLED)
            
            # Display statistics
            stats = f"""
{'='*40}
ROUTING STATISTICS
{'='*40}

Algorithm: {algorithm}
Source: {source}
Destination: {target}

✅ ROUTE FOUND!
├─ Total Latency: {total_latency} ms
├─ Number of Hops: {total_hops}
├─ Average Hop Latency: {avg_latency:.1f} ms
├─ Nodes Explored: {nodes}
├─ Time Taken: {execution_time:.3f} seconds
└─ Search Speed: {nodes/execution_time:.1f} nodes/sec

📈 ROUTE QUALITY:
├─ Route Efficiency: {total_hops/nodes*100:.1f}%
├─ Latency per Hop: {avg_latency:.1f} ms
├─ Total Distance: {total_latency} ms
└─ Route Score: {100 - (total_latency/5):.1f}/100

🔍 NETWORK METRICS:
├─ Total Routers: {len(self.network_graph)}
├─ Total Connections: {sum(len(v) for v in self.network_graph.values()) // 2}
├─ Network Diameter: {self.calculate_diameter()} hops
└─ Route Optimal: {'✓ Yes' if algorithm in ['Dijkstra (UCS)', 'A* (with heuristic)'] else '⚠️ Not Guaranteed'}
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            # Highlight path on graph
            self.draw_network(highlight_path=path)
            
            messagebox.showinfo("Route Found!", 
                               f"✅ Optimal route found from {source} to {target}!\n\n"
                               f"📡 Total Latency: {total_latency} ms\n"
                               f"🔗 Number of Hops: {total_hops}\n"
                               f"🌐 Path: {' → '.join(path)}\n"
                               f"⏱️ Time: {execution_time:.3f} seconds")
        else:
            self.route_display.config(state=tk.NORMAL)
            self.route_display.delete(1.0, tk.END)
            self.route_display.insert(1.0, f"No route found from {source} to {target}")
            self.route_display.config(state=tk.DISABLED)
            
            stats = f"""
{'='*40}
ROUTING STATISTICS
{'='*40}

Algorithm: {algorithm}
Source: {source}
Destination: {target}

❌ NO ROUTE FOUND!
├─ Nodes Explored: {nodes}
├─ Time Taken: {execution_time:.3f} seconds
└─ Search Speed: {nodes/execution_time:.1f} nodes/sec

⚠️ No path exists between these routers in the network.
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            messagebox.showwarning("No Route", 
                                  f"❌ Could not find route from {source} to {target}\n"
                                  f"📊 Explored {nodes} nodes in {execution_time:.2f} seconds")
    
    def calculate_diameter(self):
        """Calculate network diameter (longest shortest path)"""
        max_distance = 0
        routers = list(self.network_graph.keys())
        
        for source in routers:
            distances = {router: float('inf') for router in routers}
            distances[source] = 0
            pq = [(0, source)]
            
            while pq:
                dist, current = heapq.heappop(pq)
                if dist > distances[current]:
                    continue
                
                for neighbor in self.network_graph[current]:
                    new_dist = dist + 1  # Hop count
                    if new_dist < distances[neighbor]:
                        distances[neighbor] = new_dist
                        heapq.heappush(pq, (new_dist, neighbor))
            
            max_distance = max(max_distance, max(d for d in distances.values() if d != float('inf')))
        
        return max_distance
    
    def reset_display(self):
        """Reset all displays"""
        self.current_path = []
        self.draw_network()
        
        self.route_display.config(state=tk.NORMAL)
        self.route_display.delete(1.0, tk.END)
        self.route_display.config(state=tk.DISABLED)
        
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.config(state=tk.DISABLED)

# Import math for cos and sin
from math import cos, sin

def main():
    root = tk.Tk()
    app = NetworkPacketRouting(root)
    root.mainloop()

if __name__ == "__main__":
    main()