import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque
import random
import time
from datetime import datetime

class WebCrawlerSimulation:
    def __init__(self, root):
        self.root = root
        self.root.title("Web Crawler Simulation - Search Algorithm Demo")
        self.root.geometry("1300x800")
        self.root.configure(bg='#f0f0f0')
        
        # Web graph structure (simulated websites)
        self.web_graph = self.create_web_graph()
        
        # Page descriptions for display
        self.page_descriptions = {
            "Home": "🏠 Main website homepage with navigation links",
            "Products": "🛍️ Product catalog page with various items",
            "About": "ℹ️ Company information and history",
            "Contact": "📞 Contact form and customer service",
            "Blog": "📝 Latest articles and news",
            "Services": "⚙️ Our service offerings",
            "Portfolio": "🎨 Showcase of our work",
            "Support": "🆘 Help desk and documentation",
            "Pricing": "💰 Pricing plans and packages",
            "Careers": "💼 Job openings and culture",
            "FAQ": "❓ Frequently asked questions",
            "Terms": "📜 Terms and conditions",
            "Privacy": "🔒 Privacy policy",
            "Login": "🔐 User login portal",
            "Dashboard": "📊 User dashboard (Target Page)",
            "Settings": "⚙️ User account settings",
            "API": "🔌 API documentation",
            "Community": "👥 User community forum",
            "Events": "📅 Upcoming events calendar",
            "Newsletter": "📧 Newsletter subscription"
        }
        
        # Starting page and target
        self.start_page = "Home"
        self.target_page = "Dashboard"
        
        # Search parameters
        self.algorithm = tk.StringVar(value="BFS")
        self.max_depth = tk.IntVar(value=3)
        
        # Crawling state
        self.crawling = False
        self.crawl_path = []
        self.visited_pages = set()
        self.search_stats = {}
        
        self.setup_ui()
        
    def create_web_graph(self):
        """Create a simulated web graph with pages and hyperlinks"""
        return {
            "Home": ["Products", "About", "Blog", "Services", "Login"],
            "Products": ["Home", "Pricing", "Support", "Portfolio"],
            "About": ["Home", "Contact", "Careers", "Team"],
            "Contact": ["About", "Support", "FAQ"],
            "Blog": ["Home", "Newsletter", "Community", "Events"],
            "Services": ["Home", "Pricing", "Portfolio", "API"],
            "Portfolio": ["Products", "Services", "Dashboard"],
            "Support": ["Contact", "FAQ", "Terms", "Privacy"],
            "Pricing": ["Products", "Services", "Dashboard"],
            "Careers": ["About", "Jobs", "Benefits"],
            "FAQ": ["Support", "Contact", "Terms"],
            "Terms": ["Support", "Privacy", "Legal"],
            "Privacy": ["Support", "Terms", "Legal"],
            "Login": ["Home", "Dashboard", "Settings"],
            "Dashboard": ["Login", "Settings", "Profile", "Analytics"],
            "Settings": ["Dashboard", "Login", "Privacy"],
            "API": ["Services", "Documentation", "Pricing"],
            "Community": ["Blog", "Events", "Forum"],
            "Events": ["Blog", "Community", "Calendar"],
            "Newsletter": ["Blog", "Subscribe", "Home"],
            "Team": ["About", "Careers", "Contact"],
            "Jobs": ["Careers", "Apply"],
            "Benefits": ["Careers", "HR"],
            "Profile": ["Dashboard", "Settings"],
            "Analytics": ["Dashboard", "Reports"],
            "Documentation": ["API", "Support"],
            "Forum": ["Community", "Login"],
            "Calendar": ["Events", "Schedule"],
            "Subscribe": ["Newsletter", "Home"],
            "Apply": ["Jobs", "Careers"],
            "HR": ["Benefits", "Careers"],
            "Reports": ["Analytics", "Dashboard"],
            "Schedule": ["Calendar", "Events"],
            "Legal": ["Terms", "Privacy"]
        }
    
    def setup_ui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_label = tk.Label(title_frame, 
                               text="🕷️ Web Crawler Simulation - Search Algorithm Demo", 
                               font=('Arial', 18, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=(20, 5))
        
        subtitle_label = tk.Label(title_frame,
                                 text="Simulating how search engines crawl and index web pages",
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
        
        tk.Label(control_frame, text="🕸️ Crawler Controls", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Start Page Selection
        tk.Label(control_frame, text="Start Page:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        self.start_combo = ttk.Combobox(control_frame, values=list(self.web_graph.keys()),
                                        state='readonly', width=25)
        self.start_combo.set("Home")
        self.start_combo.pack(pady=(5, 10), padx=20)
        
        # Target Page Selection
        tk.Label(control_frame, text="Target Page:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        self.target_combo = ttk.Combobox(control_frame, values=list(self.web_graph.keys()),
                                         state='readonly', width=25)
        self.target_combo.set("Dashboard")
        self.target_combo.pack(pady=(5, 15), padx=20)
        
        # Algorithm Selection
        tk.Label(control_frame, text="Search Algorithm:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        algorithms = ['BFS (Breadth-First)', 'DFS (Depth-First)', 'DLS (Depth-Limited)']
        algo_combo = ttk.Combobox(control_frame, textvariable=self.algorithm,
                                  values=algorithms, state='readonly', width=25)
        algo_combo.pack(pady=(5, 10), padx=20)
        
        # Depth Limit (for DLS)
        depth_frame = tk.Frame(control_frame, bg='white')
        depth_frame.pack(fill=tk.X, pady=(5, 15), padx=20)
        tk.Label(depth_frame, text="Max Depth (for DLS):", font=('Arial', 10, 'bold'), 
                bg='white').pack(side=tk.LEFT)
        depth_spin = tk.Spinbox(depth_frame, from_=1, to=10, textvariable=self.max_depth,
                                width=5, font=('Arial', 10))
        depth_spin.pack(side=tk.RIGHT)
        
        # Crawl Button
        self.crawl_btn = tk.Button(control_frame, text="🕷️ START CRAWLING", 
                                   command=self.start_crawling,
                                   font=('Arial', 12, 'bold'), bg='#27ae60', fg='white',
                                   padx=20, pady=10)
        self.crawl_btn.pack(pady=(10, 10), padx=20, fill=tk.X)
        
        # Reset Button
        self.reset_btn = tk.Button(control_frame, text="🔄 RESET", 
                                   command=self.reset_crawler,
                                   font=('Arial', 11, 'bold'), bg='#3498db', fg='white',
                                   padx=20, pady=5)
        self.reset_btn.pack(pady=(0, 20), padx=20, fill=tk.X)
        
        # Algorithm Info Frame
        info_frame = tk.Frame(control_frame, bg='#ecf0f1', relief=tk.GROOVE, bd=1)
        info_frame.pack(pady=(10, 20), padx=20, fill=tk.X)
        
        tk.Label(info_frame, text="📚 Algorithm Info", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1').pack(pady=(10, 5))
        
        self.info_text = tk.Text(info_frame, height=10, width=30, wrap=tk.WORD,
                                 font=('Arial', 9), bg='#ecf0f1', relief=tk.FLAT)
        self.info_text.pack(pady=(5, 10), padx=10)
        self.update_algorithm_info()
        
        # Bind algorithm change
        self.algorithm.trace('w', lambda *args: self.update_algorithm_info())
        
        # Middle Panel - Visualization
        middle_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        middle_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(middle_panel, text="🗺️ Crawl Visualization", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Crawl path display
        path_frame = tk.Frame(middle_panel, bg='white')
        path_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(path_frame, text="Crawl Path:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        self.path_display = tk.Text(path_frame, height=8, width=40, font=('Courier', 9),
                                    wrap=tk.WORD, bg='#f8f9fa')
        self.path_display.pack(fill=tk.X, pady=(5, 10))
        
        # Current page display
        current_frame = tk.Frame(middle_panel, bg='white')
        current_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(current_frame, text="📍 Current Page:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        self.current_page_label = tk.Label(current_frame, text="Not crawling", 
                                           font=('Arial', 10), bg='#ecf0f1',
                                           wraplength=300, justify=tk.LEFT)
        self.current_page_label.pack(fill=tk.X, pady=(5, 5))
        
        # Page details
        self.page_details = tk.Text(current_frame, height=4, width=40, font=('Arial', 9),
                                    wrap=tk.WORD, bg='#f8f9fa')
        self.page_details.pack(fill=tk.X, pady=(5, 5))
        
        # Right Panel - Results
        right_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_panel, text="📊 Crawl Statistics", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        self.stats_text = tk.Text(right_panel, height=15, width=35, font=('Courier', 10),
                                  wrap=tk.WORD, bg='#f8f9fa')
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Progress bar simulation
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(right_panel, variable=self.progress_var,
                                            maximum=100, length=300)
        self.progress_bar.pack(pady=(0, 15), padx=15)
        
    def update_algorithm_info(self):
        """Update algorithm information based on selection"""
        algo = self.algorithm.get()
        info_text = ""
        
        if algo == 'BFS (Breadth-First)':
            info_text = """
🔍 BFS (Breadth-First Search)

• Explores level by level
• Uses queue data structure
• Guarantees shortest path
• Complete search
• Memory: O(b^d)
• Best for: Finding closest page
            """
        elif algo == 'DFS (Depth-First)':
            info_text = """
🔍 DFS (Depth-First Search)

• Explores deep paths first
• Uses stack data structure
• May not find shortest path
• Memory efficient: O(b*d)
• Best for: Deep exploration
            """
        else:  # DLS
            info_text = f"""
🔍 DLS (Depth-Limited Search)

• DFS with depth limit: {self.max_depth.get()}
• Prevents infinite loops
• May miss solutions beyond depth
• Memory efficient
• Best for: Controlled exploration
            """
        
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info_text)
        self.info_text.config(state=tk.DISABLED)
    
    def bfs_crawl(self, start, target):
        """BFS-based web crawling"""
        queue = deque([(start, [start], 0)])
        visited = {start}
        nodes_explored = 0
        path = []
        
        while queue:
            current, path, depth = queue.popleft()
            nodes_explored += 1
            
            # Update display
            self.update_current_page(current, depth)
            self.root.update()
            time.sleep(0.3)  # Simulate crawling delay
            
            if current == target:
                return path, nodes_explored, depth
            
            for neighbor in self.web_graph.get(current, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor], depth + 1))
        
        return None, nodes_explored, 0
    
    def dfs_crawl(self, start, target, max_depth=100):
        """DFS-based web crawling"""
        stack = [(start, [start], 0)]
        visited = set()
        nodes_explored = 0
        
        while stack:
            current, path, depth = stack.pop()
            
            if current in visited:
                continue
            
            visited.add(current)
            nodes_explored += 1
            
            # Update display
            self.update_current_page(current, depth)
            self.root.update()
            time.sleep(0.3)  # Simulate crawling delay
            
            if current == target:
                return path, nodes_explored, depth
            
            if depth < max_depth:
                for neighbor in reversed(self.web_graph.get(current, [])):
                    if neighbor not in visited:
                        stack.append((neighbor, path + [neighbor], depth + 1))
        
        return None, nodes_explored, 0
    
    def dls_crawl(self, start, target, limit):
        """Depth-Limited Search-based web crawling"""
        def dls_recursive(current, path, depth, visited, nodes_explored):
            nodes_explored += 1
            
            # Update display
            self.update_current_page(current, depth)
            self.root.update()
            time.sleep(0.2)  # Simulate crawling delay
            
            if current == target:
                return path, True, nodes_explored
            
            if depth >= limit:
                return None, False, nodes_explored
            
            for neighbor in self.web_graph.get(current, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    result, found, nodes_explored = dls_recursive(
                        neighbor, path + [neighbor], depth + 1, 
                        visited.copy(), nodes_explored
                    )
                    if found:
                        return result, True, nodes_explored
            
            return None, False, nodes_explored
        
        visited = {start}
        result, found, nodes_explored = dls_recursive(start, [start], 0, visited, 0)
        
        if found:
            return result, nodes_explored, len(result) - 1
        return None, nodes_explored, 0
    
    def update_current_page(self, page, depth):
        """Update the current page display"""
        self.current_page_label.config(text=f"🌐 Crawling: {page}")
        
        # Show page details
        description = self.page_descriptions.get(page, "No description available")
        links = self.web_graph.get(page, [])
        links_text = ", ".join(links[:5])
        if len(links) > 5:
            links_text += f" and {len(links) - 5} more..."
        
        details = f"""
📄 Page: {page}
📝 Description: {description}
🔗 Outgoing Links ({len(links)}): {links_text}
📍 Depth Level: {depth}
        """
        
        self.page_details.config(state=tk.NORMAL)
        self.page_details.delete(1.0, tk.END)
        self.page_details.insert(1.0, details)
        self.page_details.config(state=tk.DISABLED)
        
        # Update progress
        self.progress_var.set(min(depth * 10, 100))
        
    def start_crawling(self):
        """Start the web crawling process"""
        if self.crawling:
            messagebox.showwarning("Busy", "Crawler is already running!")
            return
        
        start = self.start_combo.get()
        target = self.target_combo.get()
        algorithm = self.algorithm.get()
        
        # Reset display
        self.reset_crawler()
        self.crawling = True
        self.crawl_btn.config(state=tk.DISABLED, text="🕷️ CRAWLING...")
        
        # Start timing
        start_time = time.time()
        
        # Execute chosen algorithm
        if algorithm == 'BFS (Breadth-First)':
            path, nodes, depth = self.bfs_crawl(start, target)
        elif algorithm == 'DFS (Depth-First)':
            path, nodes, depth = self.dfs_crawl(start, target)
        else:  # DLS
            path, nodes, depth = self.dls_crawl(start, target, self.max_depth.get())
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        self.crawling = False
        self.crawl_btn.config(state=tk.NORMAL, text="🕷️ START CRAWLING")
        
        # Display results
        if path:
            self.crawl_path = path
            self.display_path(path)
            
            # Calculate statistics
            stats = f"""
📊 CRAWL STATISTICS
{'='*40}

Algorithm: {algorithm}
Start Page: {start}
Target Page: {target}

✅ RESULTS:
├─ Target Found: Yes
├─ Path Length: {len(path)} pages
├─ Pages Crawled: {nodes}
├─ Depth Found: {depth}
├─ Time Taken: {execution_time:.2f} seconds
└─ Pages per second: {nodes/execution_time:.1f}

📈 PERFORMANCE:
├─ Search Efficiency: {len(path)/nodes*100:.1f}%
├─ Average Depth: {depth/len(path) if path else 0:.2f}
└─ Branching Factor: {nodes**(1/len(path)) if path else 0:.2f}

🔍 CRAWL PATH:
{' → '.join(path[:10])}{'...' if len(path) > 10 else ''}
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            messagebox.showinfo("Target Found!", 
                               f"✅ Successfully found '{target}'!\n"
                               f"📊 Crawled {nodes} pages in {execution_time:.2f} seconds\n"
                               f"🔗 Path length: {len(path)} links")
        else:
            stats = f"""
📊 CRAWL STATISTICS
{'='*40}

Algorithm: {algorithm}
Start Page: {start}
Target Page: {target}

❌ RESULTS:
├─ Target Found: No
├─ Pages Crawled: {nodes}
├─ Time Taken: {execution_time:.2f} seconds
└─ Max Depth Reached: {self.max_depth.get() if algorithm == 'DLS' else 'N/A'}

⚠️ The target page was not reachable from the start page
within the search constraints.

Possible reasons:
• Page not linked from start
• Depth limit too low (for DLS)
• Page doesn't exist in web graph
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            messagebox.showwarning("Target Not Found", 
                                  f"❌ Could not find '{target}' from '{start}'\n"
                                  f"📊 Crawled {nodes} pages\n"
                                  f"⏱️ Time: {execution_time:.2f} seconds")
        
        self.progress_var.set(100)
        
    def display_path(self, path):
        """Display the crawl path in a formatted way"""
        display_text = ""
        for i, page in enumerate(path):
            arrow = " → " if i < len(path) - 1 else ""
            indent = "  " * i
            display_text += f"{indent}{i+1}. {page}{arrow}\n"
            
            if i < len(path) - 1 and i < 10:  # Show links for first few steps
                links = self.web_graph.get(page, [])
                if path[i+1] in links:
                    display_text += f"{indent}   └─ Found link to {path[i+1]}\n"
        
        self.path_display.config(state=tk.NORMAL)
        self.path_display.delete(1.0, tk.END)
        self.path_display.insert(1.0, display_text)
        self.path_display.config(state=tk.DISABLED)
    
    def reset_crawler(self):
        """Reset the crawler display"""
        self.crawl_path = []
        self.visited_pages = set()
        self.current_page_label.config(text="Not crawling")
        
        self.page_details.config(state=tk.NORMAL)
        self.page_details.delete(1.0, tk.END)
        self.page_details.config(state=tk.DISABLED)
        
        self.path_display.config(state=tk.NORMAL)
        self.path_display.delete(1.0, tk.END)
        self.path_display.config(state=tk.DISABLED)
        
        self.progress_var.set(0)
        
        # Don't clear stats completely, just show reset message
        reset_msg = "🔄 Crawler reset. Click 'START CRAWLING' to begin."
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, reset_msg)
        self.stats_text.config(state=tk.DISABLED)

def main():
    root = tk.Tk()
    app = WebCrawlerSimulation(root)
    root.mainloop()

if __name__ == "__main__":
    main()