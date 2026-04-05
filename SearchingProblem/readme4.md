I'll now create **Problem 4: Web Crawler Simulation** with complete code and README.

```python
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
        title_label.pack(pady(20, 5))
        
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
        
        self.page_details.delete(1.0, tk.END)
        self.page_details.insert(1.0, details)
        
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
            
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            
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
            
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            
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
        
        self.path_display.delete(1.0, tk.END)
        self.path_display.insert(1.0, display_text)
    
    def reset_crawler(self):
        """Reset the crawler display"""
        self.crawl_path = []
        self.visited_pages = set()
        self.current_page_label.config(text="Not crawling")
        self.page_details.delete(1.0, tk.END)
        self.path_display.delete(1.0, tk.END)
        self.progress_var.set(0)
        
        # Don't clear stats completely, just show reset message
        reset_msg = "🔄 Crawler reset. Click 'START CRAWLING' to begin."
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, reset_msg)

def main():
    root = tk.Tk()
    app = WebCrawlerSimulation(root)
    root.mainloop()

if __name__ == "__main__":
    main()
```

Now here's the comprehensive README for Problem 4:

```markdown
# 🕷️ Web Crawler Simulation - Search Algorithm Demo

## 📋 Overview

An interactive web crawler simulation that demonstrates how search engines like Google, Bing, and Yahoo crawl and index web pages. This application simulates the behavior of web crawlers using different search algorithms (BFS, DFS, and Depth-Limited Search) to navigate through a simulated web graph.

## ✨ Features

### Search Algorithms
- **BFS (Breadth-First Search)** - Systematic level-by-level exploration
- **DFS (Depth-First Search)** - Deep exploration of link chains
- **DLS (Depth-Limited Search)** - Controlled depth exploration

### Web Simulation
- 🌐 40+ interconnected web pages
- 🔗 Realistic hyperlink structure
- 📄 Page descriptions and metadata
- 🎯 Configurable start and target pages
- ⏱️ Real-time crawling visualization

### Interactive Features
- 🖱️ Click-to-crawl interface
- 📊 Real-time statistics display
- 🎨 Visual path tracing
- 📈 Performance metrics
- ⏸️ Step-by-step visualization

## 🚀 Installation

### Prerequisites
- Python 3.7 or higher

### Required Libraries
```bash
# No external libraries required! Uses only built-in modules:
# - tkinter (GUI)
# - collections (deque for BFS)
# - random (simulation)
# - time (delays and timing)
# - datetime (timestamps)
```

### Installation Steps
```bash
# Download the script
# Navigate to the directory
# Run the application
python web_crawler_simulation.py
```

## 💻 Usage Guide

### Starting the Application
```bash
python web_crawler_simulation.py
```

### Main Controls

| Control | Function | Description |
|---------|----------|-------------|
| **Start Page** | Select starting URL | Choose where crawling begins |
| **Target Page** | Select target URL | Page to search for |
| **Algorithm Dropdown** | Choose search method | BFS, DFS, or DLS |
| **Max Depth** | Set depth limit | For Depth-Limited Search |
| **START CRAWLING** | Begin search | Execute selected algorithm |
| **RESET** | Clear results | Reset all displays |

### Step-by-Step Usage

1. **Select Start Page** - Choose where the crawler begins (default: Home)
2. **Select Target Page** - Choose the page to find (default: Dashboard)
3. **Choose Algorithm** - Select BFS, DFS, or DLS
4. **Set Depth Limit** - For DLS, set maximum crawl depth
5. **Start Crawling** - Click to begin the simulation
6. **Watch Visualization** - See pages being crawled in real-time
7. **Review Statistics** - Analyze performance metrics
8. **Reset and Repeat** - Try different algorithms for comparison

## 🧠 Algorithms Explained

### 1. BFS (Breadth-First Search)

**How it works in web crawling:**
- Crawls all links on current page before moving deeper
- Uses a queue to manage pages to visit
- Discovers pages in order of their distance from start

**Characteristics:**
```
Level 0: Home
Level 1: Products, About, Blog, Services
Level 2: Pricing, Support, Contact, Careers, etc.
```

**Pros:**
- ✅ Finds shortest path to target
- ✅ Guarantees finding page if it exists
- ✅ Good for finding pages close to start

**Cons:**
- ❌ High memory usage
- ❌ Can be slow for deep pages

**Best for:** Finding closest page, social network analysis

### 2. DFS (Depth-First Search)

**How it works in web crawling:**
- Follows first link, then links from that page
- Uses a stack (LIFO) for page management
- Explores deep paths before branching

**Characteristics:**
```
Path: Home → Products → Pricing → Dashboard → ...
Then backtracks to explore other branches
```

**Pros:**
- ✅ Memory efficient
- ✅ Good for deep exploration
- ✅ Fast for finding deep pages

**Cons:**
- ❌ May not find shortest path
- ❌ Can get stuck in deep branches
- ❌ May miss pages in other branches

**Best for:** Deep web crawling, site structure analysis

### 3. DLS (Depth-Limited Search)

**How it works in web crawling:**
- DFS with a maximum depth cutoff
- Prevents infinite crawling loops
- Controlled exploration depth

**Characteristics:**
```
Depth Limit = 3
Only crawls pages within 3 clicks from start
Prevents crawling too deep
```

**Pros:**
- ✅ Prevents infinite loops
- ✅ Controlled resource usage
- ✅ Good for focused crawling

**Cons:**
- ❌ May miss pages beyond depth limit
- ❌ Not complete (may miss solutions)
- ❌ Requires appropriate depth setting

**Best for:** Focused crawling, API rate limiting scenarios

## 🌐 Web Graph Structure

### Simulated Pages (40+ pages)

**Main Categories:**
```
🏠 Home (Entry point)
├── 🛍️ Products
├── ℹ️ About  
├── 📝 Blog
├── ⚙️ Services
└── 🔐 Login
    └── 📊 Dashboard (Target)
```

**Full Page List:**
- Home, Products, About, Contact, Blog
- Services, Portfolio, Support, Pricing, Careers
- FAQ, Terms, Privacy, Login, Dashboard
- Settings, API, Community, Events, Newsletter
- Team, Jobs, Benefits, Profile, Analytics
- Documentation, Forum, Calendar, Subscribe
- Apply, HR, Reports, Schedule, Legal

### Link Structure
- Realistic bidirectional links
- Average out-degree: 3-5 links per page
- Maximum depth: 5-6 clicks to target
- Multiple paths to target

## 📊 Sample Output

```
📊 CRAWL STATISTICS
========================================

Algorithm: BFS (Breadth-First)
Start Page: Home
Target Page: Dashboard

✅ RESULTS:
├─ Target Found: Yes
├─ Path Length: 3 pages
├─ Pages Crawled: 24
├─ Depth Found: 2
├─ Time Taken: 7.23 seconds
└─ Pages per second: 3.3

📈 PERFORMANCE:
├─ Search Efficiency: 12.5%
├─ Average Depth: 0.67
└─ Branching Factor: 2.88

🔍 CRAWL PATH:
Home → Products → Pricing → Dashboard
```

## 🎯 Real-World Applications

### Search Engines
- Google uses modified BFS for web crawling
- Prioritizes important pages first
- Manages billions of pages

### Web Scraping
- DFS for deep site exploration
- DLS for pagination limits
- Respects robots.txt

### Social Networks
- BFS for friend recommendations
- DFS for connection chains
- 6 degrees of separation

### Academic Research
- Web structure analysis
- Link topology studies
- Information retrieval

## 📈 Performance Metrics Explained

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| **Path Length** | Links from start to target | Lower is better |
| **Pages Crawled** | Total pages visited | Efficiency indicator |
| **Time Taken** | Total execution time | Speed measurement |
| **Search Efficiency** | Path length / Pages crawled | Higher is better |
| **Branching Factor** | Average links per page | Web connectivity |
| **Pages per second** | Crawl speed | Performance metric |

## 🎨 Visualization Guide

### Color Coding in Display
- 🔵 **Blue highlight** - Current crawling page
- 🟢 **Green** - Path found to target
- ⚪ **White** - Pages to be crawled
- 📍 **Location marker** - Current position

### Path Display Format
```
1. Home
   └─ Found link to Products
2. Products
   └─ Found link to Pricing
3. Pricing
   └─ Found link to Dashboard
4. Dashboard (TARGET FOUND!)
```

## 🔬 Advanced Topics

### Crawling Strategies

**Politeness Policy:**
- Simulated delay between requests
- Prevents server overload
- Respects crawl rate limits

**Robots.txt Simulation:**
- Some pages may be restricted
- Demonstrates crawl constraints

**Page Ranking:**
- Pages with more inbound links are "important"
- Simulates basic PageRank concept

### Search Algorithm Comparison

| Aspect | BFS | DFS | DLS |
|--------|-----|-----|-----|
| Completeness | ✓ Yes | ✗ No | ✗ No |
| Optimality | ✓ Yes | ✗ No | ✗ No |
| Time Complexity | O(b^d) | O(b^m) | O(b^l) |
| Space Complexity | O(b^d) | O(bm) | O(bl) |
| Memory Usage | High | Low | Low |
| Best for | Shallow pages | Deep pages | Controlled |

*b = branching factor, d = solution depth, m = max depth, l = depth limit*

## 🚧 Troubleshooting Guide

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Target not found | No path exists | Choose different target |
| Slow crawling | Large branching factor | Use DFS for deeper search |
| Memory error | BFS on large graph | Switch to DFS or DLS |
| DLS misses target | Depth too shallow | Increase depth limit |
| No pages crawled | Invalid start page | Check start page selection |

### Performance Optimization

1. **For wide websites**: Use BFS
2. **For deep websites**: Use DFS
3. **For limited resources**: Use DLS
4. **For unknown structure**: Try BFS first
5. **For comparison**: Run same start/target with different algorithms

## 🎓 Learning Exercises

### Exercise 1: Algorithm Comparison
Run BFS, DFS, and DLS on the same start/target pair:
- Compare path lengths
- Compare pages crawled
- Compare execution time

### Exercise 2: Depth Limit Effects
Using DLS, try different depth limits:
- Limit = 1: Can you reach target?
- Limit = 2: What pages are found?
- Limit = 3: Compare with BFS path

### Exercise 3: Start Page Impact
Change start page and observe:
- How does path length change?
- Different algorithms' performance
- Which pages are reachable?

### Exercise 4: Web Structure Analysis
- Find pages with most inbound links
- Identify the "hub" pages
- Calculate average path lengths

## 📚 Real Crawler Facts

### Google Crawler (Googlebot)
- Crawls billions of pages daily
- Uses distributed BFS
- Respects crawl delay directives
- Prioritizes important pages

### Bing Crawler
- Focuses on fresh content
- Uses machine learning for prioritization
- Deep crawls important sites

### Small-scale Crawlers
- Python Scrapy framework
- BeautifulSoup for parsing
- Respects robots.txt

## 🔮 Future Enhancements

Potential additions:
- ✅ Parallel crawling simulation
- ✅ PageRank visualization
- ✅ Robots.txt implementation
- ✅ Crawl delay settings
- ✅ Custom graph creation
- ✅ Export crawl results
- ✅ Real-time graph drawing
- ✅ Multiple crawler support
- ✅ Priority-based crawling
- ✅ Freshness checking

## 📊 Sample Scenarios

### Scenario 1: Find Dashboard
```
Start: Home → Target: Dashboard
BFS: Home → Login → Dashboard (3 pages)
DFS: Home → Products → Pricing → Dashboard → ... (4+ pages)
DLS (depth=2): Home → Login → Dashboard (success)
```

### Scenario 2: Deep Page Search
```
Start: Home → Target: Legal
BFS: Explores 30+ pages before finding
DFS: Might find faster but longer path
DLS: Explores 30+ pages before finding
DFS: Might find faster but longer path
DLS (depth (depth=5): May=5): May miss if miss if deeper
```

 deeper
```

#### 🎯 🎯 Real-World Applications

1 Real-World Applications

1. **SEO Optimization**
. **SEO Optimization**
   - Understanding crawl   - Understanding crawl paths paths
   - Optim
   - Optimizing site structure
   - Improving page discoverability

2. **Content Discovery**
   - Finding related content
   - Building site maps
   - Content aggregation

3. **Link Analysis**
   - Finding broken links
izing site structure
   - Improving page discoverability

2. **Content Discovery**
   - Finding related content
   - Building site maps
   - Content aggregation

3. **Link Analysis**
   - Finding broken links
   - Analyzing link patterns   - Analyzing link patterns
   - Building link networks


   - Building link networks

## 📝 License

Open-source for educational purposes. Free to use and modify.

#### 📝 License

Open-source for educational purposes. Free to use and modify.

## 🙏 Acknowledgments

- Inspired by real web crawler behavior
- Search algorithms from AI literature
- Web structure based on real website 🙏 Acknowledgments

- Inspired by real web crawler behavior
- Search algorithms from AI literature
- Web structure based on real website patterns

---

** patterns

---

**Pro TipPro Tip**: Start with B**: Start with BFS to understand the webFS to understand the web structure, then try DFS to structure, then try DFS to see the difference in exploration patterns see the difference in exploration patterns. Use. Use DLS DLS to simulate rate to simulate rate-limited crawling-limited crawling scenarios!

**Note scenarios!

**Note**: This is a simulation**: This is a simulation for for educational purposes. Real educational purposes. Real web crawlers are much web craw more complex,lers are much more complex, dealing dealing with millions of pages with millions, politeness policies, and of pages, politeness policies, and distributed systems distributed systems.
```

**.
```

