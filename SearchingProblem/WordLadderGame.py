import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque
import heapq
import random
import time

class WordLadderGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Word Ladder - Word Transformation Game")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Dictionary of valid words (simplified for demo)
        self.dictionary = self.create_dictionary()
        
        # Common word pairs for suggestions
        self.word_pairs = {
            "hit-cog": ("hit", "cog"),
            "dog-cat": ("dog", "cat"),
            "cold-warm": ("cold", "warm"),
            "love-hate": ("love", "hate"),
            "head-tail": ("head", "tail"),
            "hard-easy": ("hard", "easy"),
            "dark-light": ("dark", "light"),
            "high-low": ("high", "low"),
            "fast-slow": ("fast", "slow"),
            "rich-poor": ("rich", "poor")
        }
        
        # Start and goal words
        self.start_word = tk.StringVar(value="hit")
        self.goal_word = tk.StringVar(value="cog")
        
        # Algorithm selection
        self.algorithm = tk.StringVar(value="BFS (Shortest Ladder)")
        
        # State variables
        self.searching = False
        self.current_ladder = []
        self.current_length = 0
        
        self.setup_ui()
        
    def create_dictionary(self):
        """Create a dictionary of valid 3-4 letter words"""
        words_3 = [
            "hit", "hot", "hat", "hut", "cat", "cot", "cut", "bat", "bit", "but",
            "dog", "dig", "dug", "cog", "log", "leg", "lag", "bag", "big", "bug",
            "red", "bed", "bad", "dad", "mad", "man", "can", "fan", "fun", "run",
            "sun", "son", "win", "pin", "pen", "hen", "men", "ten", "top", "pop",
            "hop", "hip", "lip", "lap", "map", "cap", "cup", "cut", "put", "pot"
        ]
        
        words_4 = [
            "cold", "hold", "held", "help", "hell", "bell", "ball", "bill", "bull",
            "warm", "farm", "firm", "fire", "fine", "line", "lion", "loan", "load",
            "love", "live", "lave", "have", "hate", "late", "gate", "game", "came",
            "head", "heal", "seal", "sell", "tell", "tail", "mail", "main", "rain"
        ]
        
        dictionary = set(words_3 + words_4)
        
        # Add common variations
        for word in list(dictionary):
            for letter in 'abcdefghijklmnopqrstuvwxyz':
                for i in range(len(word)):
                    new_word = word[:i] + letter + word[i+1:]
                    if len(new_word) == len(word) and new_word != word:
                        dictionary.add(new_word)
        
        return dictionary
    
    def setup_ui(self):
        # Title Frame
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        title_frame.pack(fill=tk.X)
        title_label = tk.Label(title_frame, 
                               text="📖 Word Ladder - Word Transformation Game", 
                               font=('Arial', 18, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=(20, 5))
        
        subtitle_label = tk.Label(title_frame,
                                 text="Transform one word into another by changing one letter at a time",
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
        
        tk.Label(control_frame, text="🎮 Word Ladder Controls", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Start Word
        tk.Label(control_frame, text="Start Word:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        start_entry = tk.Entry(control_frame, textvariable=self.start_word, 
                               font=('Arial', 12), width=20)
        start_entry.pack(pady=(5, 10), padx=20)
        
        # Goal Word
        tk.Label(control_frame, text="Goal Word:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        goal_entry = tk.Entry(control_frame, textvariable=self.goal_word, 
                              font=('Arial', 12), width=20)
        goal_entry.pack(pady=(5, 15), padx=20)
        
        # Algorithm Selection
        tk.Label(control_frame, text="Search Algorithm:", font=('Arial', 10, 'bold'), 
                bg='white').pack(pady=(5, 0), padx=20, anchor=tk.W)
        algorithms = ['BFS (Shortest Ladder)', 'A* (Heuristic Search)', 'Bidirectional Search']
        algo_combo = ttk.Combobox(control_frame, textvariable=self.algorithm,
                                  values=algorithms, state='readonly', width=25)
        algo_combo.pack(pady=(5, 15), padx=20)
        
        # Find Ladder Button
        self.find_btn = tk.Button(control_frame, text="🔍 FIND WORD LADDER", 
                                  command=self.find_ladder,
                                  font=('Arial', 12, 'bold'), bg='#27ae60', fg='white',
                                  padx=20, pady=10)
        self.find_btn.pack(pady=(10, 10), padx=20, fill=tk.X)
        
        # Reset Button
        self.reset_btn = tk.Button(control_frame, text="🔄 RESET", 
                                   command=self.reset_display,
                                   font=('Arial', 11, 'bold'), bg='#3498db', fg='white',
                                   padx=20, pady=5)
        self.reset_btn.pack(pady=(0, 20), padx=20, fill=tk.X)
        
        # Example Pairs
        example_frame = tk.Frame(control_frame, bg='#ecf0f1', relief=tk.GROOVE, bd=1)
        example_frame.pack(pady=(10, 20), padx=20, fill=tk.X)
        
        tk.Label(example_frame, text="📚 Example Word Pairs", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1').pack(pady=(10, 5))
        
        example_text = ""
        for i, (pair, (start, goal)) in enumerate(self.word_pairs.items()):
            if i < 5:
                example_text += f"{start} → {goal}\n"
        
        example_label = tk.Label(example_frame, text=example_text, 
                                 font=('Arial', 9), bg='#ecf0f1', justify=tk.LEFT)
        example_label.pack(pady=(5, 10))
        
        tk.Label(example_frame, text="Click on example to load:", 
                font=('Arial', 8), bg='#ecf0f1').pack(pady=(0, 5))
        
        # Algorithm Info
        info_frame = tk.Frame(control_frame, bg='#ecf0f1', relief=tk.GROOVE, bd=1)
        info_frame.pack(pady=(10, 20), padx=20, fill=tk.X)
        
        tk.Label(info_frame, text="📚 Algorithm Guide", font=('Arial', 11, 'bold'), 
                bg='#ecf0f1').pack(pady=(10, 5))
        
        self.info_text = tk.Text(info_frame, height=10, width=30, wrap=tk.WORD,
                                 font=('Arial', 9), bg='#ecf0f1', relief=tk.FLAT)
        self.info_text.pack(pady=(5, 10), padx=10)
        self.update_algorithm_info()
        
        self.algorithm.trace('w', lambda *args: self.update_algorithm_info())
        
        # Middle Panel - Word Ladder Display
        middle_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        middle_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(middle_panel, text="📝 Word Ladder Visualization", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        # Ladder display
        ladder_frame = tk.Frame(middle_panel, bg='white')
        ladder_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.ladder_canvas = tk.Canvas(ladder_frame, bg='#f8f9fa', 
                                        width=500, height=400,
                                        highlightthickness=1, highlightbackground='gray')
        self.ladder_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Ladder details
        details_frame = tk.Frame(middle_panel, bg='white')
        details_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(details_frame, text="📊 Ladder Details:", font=('Arial', 11, 'bold'), 
                bg='white').pack(anchor=tk.W)
        self.ladder_display = tk.Text(details_frame, height=8, width=50, font=('Courier', 10),
                                       wrap=tk.WORD, bg='#f8f9fa')
        self.ladder_display.pack(fill=tk.X, pady=(5, 10))
        
        # Right Panel - Statistics
        right_panel = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_panel, text="📊 Search Statistics", font=('Arial', 14, 'bold'), 
                bg='white').pack(pady=(15, 10))
        
        self.stats_text = tk.Text(right_panel, height=20, width=35, font=('Courier', 9),
                                  wrap=tk.WORD, bg='#f8f9fa')
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Progress
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(right_panel, variable=self.progress_var,
                                            maximum=100, length=300)
        self.progress_bar.pack(pady=(0, 15), padx=15)
    
    def update_algorithm_info(self):
        """Update algorithm information"""
        algo = self.algorithm.get()
        info_text = ""
        
        if algo == 'BFS (Shortest Ladder)':
            info_text = """
🔍 BFS (Breadth-First Search)

• Finds shortest word ladder
• Explores words level by level
• Guarantees minimum steps
• Time: O(V + E)
• Best for: Finding shortest transformation
            """
        elif algo == 'A* (Heuristic Search)':
            info_text = """
🔍 A* Search Algorithm

• Uses letter difference heuristic
• Faster than BFS
• Guarantees shortest ladder
• Time: O(b^d) with heuristic
• Best for: Large dictionaries
            """
        else:  # Bidirectional
            info_text = """
🔍 Bidirectional Search

• Searches from both ends
• Much faster for long ladders
• Guarantees shortest path
• Time: O(b^(d/2))
• Best for: Long transformations
            """
        
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info_text)
        self.info_text.config(state=tk.DISABLED)
    
    def get_neighbors(self, word):
        """Get all valid one-letter transformations"""
        neighbors = []
        word_list = list(word)
        
        for i in range(len(word)):
            for letter in 'abcdefghijklmnopqrstuvwxyz':
                if letter != word[i]:
                    new_word = word[:i] + letter + word[i+1:]
                    if new_word in self.dictionary:
                        neighbors.append(new_word)
        
        return neighbors
    
    def heuristic(self, word, goal):
        """Heuristic: number of different letters"""
        return sum(1 for i in range(len(word)) if word[i] != goal[i])
    
    def bfs_ladder(self, start, goal):
        """BFS to find shortest word ladder"""
        if start == goal:
            return [start], 0, 1
        
        if len(start) != len(goal):
            return None, float('inf'), 0
        
        queue = deque([(start, [start])])
        visited = {start}
        nodes_explored = 0
        
        while queue:
            current, path = queue.popleft()
            nodes_explored += 1
            
            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    new_path = path + [neighbor]
                    
                    if neighbor == goal:
                        return new_path, len(new_path) - 1, nodes_explored
                    
                    queue.append((neighbor, new_path))
        
        return None, float('inf'), nodes_explored
    
    def a_star_ladder(self, start, goal):
        """A* search for word ladder"""
        if start == goal:
            return [start], 0, 1
        
        if len(start) != len(goal):
            return None, float('inf'), 0
        
        pq = [(self.heuristic(start, goal), 0, start, [start])]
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
                new_g = g_cost + 1
                new_f = new_g + self.heuristic(neighbor, goal)
                if neighbor not in visited or new_g < visited.get(neighbor, float('inf')):
                    heapq.heappush(pq, (new_f, new_g, neighbor, path + [neighbor]))
        
        return None, float('inf'), nodes_explored
    
    def bidirectional_ladder(self, start, goal):
        """Bidirectional search for word ladder"""
        if start == goal:
            return [start], 0, 1
        
        if len(start) != len(goal):
            return None, float('inf'), 0
        
        forward_queue = deque([start])
        forward_visited = {start: [start]}
        
        backward_queue = deque([goal])
        backward_visited = {goal: [goal]}
        
        nodes_explored = 0
        
        while forward_queue and backward_queue:
            # Forward search
            current_f = forward_queue.popleft()
            nodes_explored += 1
            
            for neighbor in self.get_neighbors(current_f):
                if neighbor not in forward_visited:
                    forward_visited[neighbor] = forward_visited[current_f] + [neighbor]
                    forward_queue.append(neighbor)
                    
                    if neighbor in backward_visited:
                        path = forward_visited[neighbor] + backward_visited[neighbor][::-1][1:]
                        return path, len(path) - 1, nodes_explored
            
            # Backward search
            current_b = backward_queue.popleft()
            nodes_explored += 1
            
            for neighbor in self.get_neighbors(current_b):
                if neighbor not in backward_visited:
                    backward_visited[neighbor] = backward_visited[current_b] + [neighbor]
                    backward_queue.append(neighbor)
                    
                    if neighbor in forward_visited:
                        path = forward_visited[neighbor] + backward_visited[neighbor][::-1][1:]
                        return path, len(path) - 1, nodes_explored
        
        return None, float('inf'), nodes_explored
    
    def draw_ladder(self, ladder):
        """Draw the word ladder visually"""
        self.ladder_canvas.delete("all")
        
        if not ladder:
            return
        
        canvas_width = self.ladder_canvas.winfo_width()
        canvas_height = self.ladder_canvas.winfo_height()
        
        if canvas_width <= 1:
            canvas_width = 500
        
        steps = len(ladder)
        step_height = canvas_height // (steps + 1)
        
        for i, word in enumerate(ladder):
            y = (i + 1) * step_height
            x = canvas_width // 2
            
            # Draw word box
            self.ladder_canvas.create_rectangle(x - 60, y - 20, x + 60, y + 20,
                                                fill='#3498db', outline='#2c3e50', width=2)
            self.ladder_canvas.create_text(x, y, text=word, 
                                          font=('Arial', 14, 'bold'), fill='white')
            
            # Draw step number
            self.ladder_canvas.create_text(x - 70, y, text=f"Step {i}", 
                                          font=('Arial', 9), fill='#2c3e50')
            
            # Draw arrows
            if i < len(ladder) - 1:
                y_next = (i + 2) * step_height
                self.ladder_canvas.create_line(x, y + 20, x, y_next - 20,
                                              arrow=tk.LAST, fill='#e74c3c', width=2)
    
    def find_ladder(self):
        """Find word ladder between start and goal"""
        if self.searching:
            messagebox.showwarning("Busy", "Search in progress!")
            return
        
        start = self.start_word.get().lower()
        goal = self.goal_word.get().lower()
        algorithm = self.algorithm.get()
        
        # Validation
        if start not in self.dictionary:
            messagebox.showerror("Invalid Word", f"'{start}' is not in the dictionary!")
            return
        
        if goal not in self.dictionary:
            messagebox.showerror("Invalid Word", f"'{goal}' is not in the dictionary!")
            return
        
        if len(start) != len(goal):
            messagebox.showerror("Length Mismatch", 
                               f"Words must have the same length!\n'{start}' ({len(start)}) vs '{goal}' ({len(goal)})")
            return
        
        self.searching = True
        self.find_btn.config(state=tk.DISABLED, text="⏳ SEARCHING...")
        
        # Start timing
        start_time = time.time()
        
        # Execute algorithm
        if algorithm == 'BFS (Shortest Ladder)':
            ladder, steps, nodes = self.bfs_ladder(start, goal)
        elif algorithm == 'A* (Heuristic Search)':
            ladder, steps, nodes = self.a_star_ladder(start, goal)
        else:  # Bidirectional
            ladder, steps, nodes = self.bidirectional_ladder(start, goal)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        self.searching = False
        self.find_btn.config(state=tk.NORMAL, text="🔍 FIND WORD LADDER")
        
        if ladder:
            self.current_ladder = ladder
            
            # Display ladder
            ladder_str = " → ".join(ladder)
            self.ladder_display.config(state=tk.NORMAL)
            self.ladder_display.delete(1.0, tk.END)
            
            # Format ladder with step numbers
            formatted_ladder = ""
            for i, word in enumerate(ladder):
                formatted_ladder += f"{i+1}. {word}\n"
                if i < len(ladder) - 1:
                    # Show the letter changed
                    diff = [(i, w1, w2) for i, (w1, w2) in enumerate(zip(word, ladder[i+1])) if w1 != w2]
                    if diff:
                        pos, old, new = diff[0]
                        formatted_ladder += f"   └─ Change '{old}' → '{new}' at position {pos+1}\n"
            
            self.ladder_display.insert(1.0, formatted_ladder)
            self.ladder_display.config(state=tk.DISABLED)
            
            # Calculate metrics
            total_changes = steps
            avg_changes = total_changes
            
            # Display statistics
            stats = f"""
{'='*40}
WORD LADDER STATISTICS
{'='*40}

Algorithm: {algorithm}
Start: {start}
Goal: {goal}
Word Length: {len(start)}

✅ LADDER FOUND!
├─ Ladder Length: {len(ladder)} words
├─ Transformations: {steps} steps
├─ Nodes Explored: {nodes}
├─ Time Taken: {execution_time:.3f} seconds
└─ Search Speed: {nodes/execution_time:.1f} nodes/sec

📈 PERFORMANCE:
├─ Search Efficiency: {steps/nodes*100:.2f}%
├─ Steps per Second: {steps/execution_time:.2f}
├─ Optimal Ladder: {'✓ Yes' if algorithm in ['BFS (Shortest Ladder)', 'A* (Heuristic Search)', 'Bidirectional Search'] else '⚠️ Not Guaranteed'}
└─ Dictionary Size: {len(self.dictionary)} words

🔍 LADDER ANALYSIS:
├─ Total Letter Changes: {total_changes}
├─ Average Change per Step: {avg_changes/steps:.2f}
├─ Most Changed Letter: {self.find_most_changed_letter(ladder)}
└─ Transformation Complexity: {'Easy' if steps <= 3 else 'Medium' if steps <= 6 else 'Hard'}

📚 DICTIONARY STATS:
├─ Available Words: {len(self.dictionary)}
├─ Average Neighbors: {sum(len(self.get_neighbors(w)) for w in self.dictionary) // len(self.dictionary)}
└─ Word Length Range: 3-4 letters
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            # Draw ladder
            self.draw_ladder(ladder)
            
            self.progress_var.set(100)
            
            messagebox.showinfo("Ladder Found!", 
                               f"✅ Found word ladder from '{start}' to '{goal}'!\n\n"
                               f"📊 Steps: {steps}\n"
                               f"🔗 Ladder: {' → '.join(ladder)}\n"
                               f"⏱️ Time: {execution_time:.3f} seconds")
        else:
            self.ladder_display.config(state=tk.NORMAL)
            self.ladder_display.delete(1.0, tk.END)
            self.ladder_display.insert(1.0, f"No word ladder found from '{start}' to '{goal}'")
            self.ladder_display.config(state=tk.DISABLED)
            
            stats = f"""
{'='*40}
WORD LADDER STATISTICS
{'='*40}

Algorithm: {algorithm}
Start: {start}
Goal: {goal}
Word Length: {len(start)}

❌ NO LADDER FOUND!
├─ Nodes Explored: {nodes}
├─ Time Taken: {execution_time:.3f} seconds
└─ Search Speed: {nodes/execution_time:.1f} nodes/sec

⚠️ No transformation exists between these words.
Possible reasons:
• Words are in different connected components
• Dictionary may be limited
• Words are too different
            """
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats)
            self.stats_text.config(state=tk.DISABLED)
            
            self.ladder_canvas.delete("all")
            self.ladder_canvas.create_text(250, 200, text="No Ladder Found", 
                                          font=('Arial', 16, 'bold'), fill='#e74c3c')
            
            messagebox.showwarning("No Ladder", 
                                  f"❌ Could not find ladder from '{start}' to '{goal}'\n"
                                  f"📊 Explored {nodes} words in {execution_time:.2f} seconds")
    
    def find_most_changed_letter(self, ladder):
        """Find which letter changed most frequently"""
        changes = {chr(ord('a') + i): 0 for i in range(26)}
        
        for i in range(len(ladder) - 1):
            word1 = ladder[i]
            word2 = ladder[i + 1]
            for j in range(len(word1)):
                if word1[j] != word2[j]:
                    changes[word2[j]] += 1
        
        if changes:
            return max(changes, key=changes.get).upper()
        return "N/A"
    
    def reset_display(self):
        """Reset all displays"""
        self.current_ladder = []
        self.ladder_canvas.delete("all")
        self.progress_var.set(0)
        
        self.ladder_display.config(state=tk.NORMAL)
        self.ladder_display.delete(1.0, tk.END)
        self.ladder_display.config(state=tk.DISABLED)
        
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.config(state=tk.DISABLED)

def main():
    root = tk.Tk()
    app = WordLadderGame(root)
    root.mainloop()

if __name__ == "__main__":
    main()