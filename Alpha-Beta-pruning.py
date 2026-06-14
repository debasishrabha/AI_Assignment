import tkinter as tk
from tkinter import ttk, messagebox
import math
import random

class Node:
    
    def __init__(self, name, value=None, is_max_node=True, children=None):
        self.name = name
        self.value = value
        self.is_max_node = is_max_node
        self.children = children or []
        self.alpha = -math.inf
        self.beta = math.inf
        self.pruned = False
        self.visited = False
        self.best_child = None

class AlphaBetaVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Alpha-Beta Pruning Visualization - Dynamic Tree Generator")
        self.root.geometry("1400x800")
        
        # Colors
        self.colors = {
            'bg': '#f0f0f0',
            'max_node': '#90EE90',  
            'min_node': '#FFB6C1',  
            'pruned': '#D3D3D3',    
            'visited': '#FFD700',    
            'optimal': '#FF6347',    
            'text': '#000000',
            'leaf': '#87CEEB'  
        }      
        
        self.current_tree = None
        self.node_positions = {}
        self.animation_steps = []
        self.current_step = 0
        
        
        self.setup_ui()
        
       
        self.create_tree_from_nodes(7)
    
    def setup_ui(self):
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        
        control_frame = ttk.LabelFrame(main_frame, text="Controls", width=300)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        control_frame.pack_propagate(False)
        
       
        ttk.Label(control_frame, text="Tree Configuration:", font=('Arial', 10, 'bold')).pack(pady=5)
        
       
        nodes_frame = ttk.Frame(control_frame)
        nodes_frame.pack(pady=10)
        
        ttk.Label(nodes_frame, text="Number of Nodes:").pack(side=tk.LEFT, padx=5)
        self.nodes_var = tk.StringVar(value="7")
        nodes_entry = ttk.Entry(nodes_frame, textvariable=self.nodes_var, width=10)
        nodes_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(nodes_frame, text="(3-31 nodes)").pack(side=tk.LEFT, padx=5)
        
        
        type_frame = ttk.Frame(control_frame)
        type_frame.pack(pady=10)
        
        ttk.Label(type_frame, text="Tree Type:").pack(side=tk.LEFT, padx=5)
        self.tree_type = tk.StringVar(value="balanced")
        ttk.Radiobutton(type_frame, text="Balanced", variable=self.tree_type, value="balanced").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(type_frame, text="Left-heavy", variable=self.tree_type, value="left_heavy").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(type_frame, text="Right-heavy", variable=self.tree_type, value="right_heavy").pack(side=tk.LEFT, padx=5)
        
        
        range_frame = ttk.Frame(control_frame)
        range_frame.pack(pady=10)
        
        ttk.Label(range_frame, text="Leaf Value Range:").pack(side=tk.LEFT, padx=5)
        self.min_val = tk.StringVar(value="1")
        ttk.Entry(range_frame, textvariable=self.min_val, width=5).pack(side=tk.LEFT, padx=2)
        ttk.Label(range_frame, text="to").pack(side=tk.LEFT, padx=2)
        self.max_val = tk.StringVar(value="100")
        ttk.Entry(range_frame, textvariable=self.max_val, width=5).pack(side=tk.LEFT, padx=2)
        
        
        ttk.Button(control_frame, text="Generate Tree", 
                  command=self.generate_tree_from_input, style="Accent.TButton").pack(pady=10)
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        
        ttk.Label(control_frame, text="Node Information:", font=('Arial', 10, 'bold')).pack(pady=5)
        self.node_info_var = tk.StringVar(value="Click on any node to see details")
        node_info_label = ttk.Label(control_frame, textvariable=self.node_info_var, wraplength=280)
        node_info_label.pack(pady=5, padx=10)
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
       
        ttk.Label(control_frame, text="Animation Controls:", font=('Arial', 10, 'bold')).pack(pady=5)
        
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(pady=5)
        
        ttk.Button(button_frame, text="◀ Previous", command=self.prev_step).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Next ▶", command=self.next_step).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Run All", command=self.run_all).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Reset", command=self.reset_animation).pack(side=tk.LEFT, padx=2)
        
        self.step_label = ttk.Label(control_frame, text="Step: 0/0")
        self.step_label.pack(pady=5)
        
        
        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        ttk.Label(control_frame, text="Algorithm Log:", font=('Arial', 10, 'bold')).pack(pady=5)
        
        self.info_text = tk.Text(control_frame, height=12, width=35, wrap=tk.WORD)
        self.info_text.pack(pady=5, fill=tk.BOTH, expand=True)
        
        
        scrollbar = ttk.Scrollbar(self.info_text)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.info_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.info_text.yview)
        
       
        canvas_frame = ttk.LabelFrame(main_frame, text="Tree Visualization")
        canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.canvas = tk.Canvas(canvas_frame, bg=self.colors['bg'], height=700, width=1000)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        
        self.draw_legend()
    
    def draw_legend(self):
       
        legend_frame = ttk.Frame(self.root)
        legend_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)
        
        ttk.Label(legend_frame, text="Legend:", font=('Arial', 9, 'bold')).pack(side=tk.LEFT, padx=5)
        
        colors = [
            (self.colors['max_node'], "Max Node (AI)"),
            (self.colors['min_node'], "Min Node (Opponent)"),
            (self.colors['leaf'], "Leaf Node (Value)"),
            (self.colors['pruned'], "Pruned Branch"),
            (self.colors['visited'], "Visited Node"),
            (self.colors['optimal'], "Optimal Path")
        ]
        
        for color, label in colors:
            frame = ttk.Frame(legend_frame)
            frame.pack(side=tk.LEFT, padx=10)
            rect = tk.Canvas(frame, width=20, height=20, bg=color, highlightthickness=0)
            rect.pack(side=tk.LEFT)
            ttk.Label(frame, text=label).pack(side=tk.LEFT, padx=5)
    
    def generate_tree_from_nodes(self, num_nodes):
        
        if num_nodes < 3:
            num_nodes = 3
        if num_nodes > 31:
            num_nodes = 31
        
        
        levels = 1
        total_nodes_possible = 1
        while total_nodes_possible < num_nodes:
            levels += 1
            total_nodes_possible = (2 ** levels) - 1
        
       
        root = Node("Root", is_max_node=True)
        
       
        min_val = int(self.min_val.get())
        max_val = int(self.max_val.get())
        
        
        node_counter = [1]  
        
        def add_nodes(parent, current_level, max_level, remaining_nodes, is_left):
            if remaining_nodes[0] <= 0 or current_level >= max_level:
                return
            
            
            tree_type = self.tree_type.get()
            
            if tree_type == "balanced":
                
                num_children = 2 if remaining_nodes[0] >= 2 else 1
            elif tree_type == "left_heavy":
               
                num_children = 2 if is_left else 1
                if remaining_nodes[0] >= 2 and is_left:
                    num_children = 2
                elif remaining_nodes[0] >= 1:
                    num_children = 1
                else:
                    num_children = 0
            else:  
                num_children = 2 if not is_left else 1
                if remaining_nodes[0] >= 2 and not is_left:
                    num_children = 2
                elif remaining_nodes[0] >= 1:
                    num_children = 1
                else:
                    num_children = 0
            
            for i in range(num_children):
                if remaining_nodes[0] <= 0:
                    break
                
                node_counter[0] += 1
                child_name = f"N{node_counter[0]}"
                child = Node(child_name, is_max_node=not parent.is_max_node)
                parent.children.append(child)
                remaining_nodes[0] -= 1
                
                
                if current_level + 1 >= max_level or remaining_nodes[0] == 0:
                    child.value = random.randint(min_val, max_val)
                    child.children = []
                else:
                    add_nodes(child, current_level + 1, max_level, remaining_nodes, i == 0)
        
        remaining = [num_nodes - 1] 
        add_nodes(root, 1, levels, remaining, True)
        
        
        def assign_leaf_values(node):
            if not node.children and node.value is None:
                node.value = random.randint(min_val, max_val)
            for child in node.children:
                assign_leaf_values(child)
        
        assign_leaf_values(root)
        
        return root
    
    def create_tree_from_nodes(self, num_nodes):
        
        self.current_tree = self.generate_tree_from_nodes(num_nodes)
        self.node_positions = {}
        self.compute_positions(self.current_tree, 500, 60, 350)
        self.reset_animation()
        
       
        num_leaves = self.count_leaves(self.current_tree)
        self.node_info_var.set(f"Tree generated with {num_nodes} nodes, {num_leaves} leaves")
    
    def count_leaves(self, node):
       
        if not node.children:
            return 1
        return sum(self.count_leaves(child) for child in node.children)
    
    def generate_tree_from_input(self):
       
        try:
            num_nodes = int(self.nodes_var.get())
            if num_nodes < 3:
                messagebox.showwarning("Warning", "Number of nodes must be at least 3. Using 3.")
                num_nodes = 3
            elif num_nodes > 31:
                messagebox.showwarning("Warning", "Number of nodes limited to 31 for visualization. Using 31.")
                num_nodes = 31
            
            min_val = int(self.min_val.get())
            max_val = int(self.max_val.get())
            
            if min_val >= max_val:
                messagebox.showwarning("Warning", "Min value must be less than max value. Using 1-100.")
                self.min_val.set("1")
                self.max_val.set("100")
            
            self.create_tree_from_nodes(num_nodes)
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers")
    
    def compute_positions(self, node, x, y, x_offset):
        
        self.node_positions[node.name] = (x, y)
        
        if not node.children:
            return
        
        num_children = len(node.children)
        total_width = x_offset * (num_children - 1)
        start_x = x - total_width / 2
        
        for i, child in enumerate(node.children):
            child_x = start_x + i * x_offset
            child_y = y + 70
            self.compute_positions(child, child_x, child_y, x_offset / 1.5)
    
    def alpha_beta(self, node, alpha, beta, depth, steps):
        
        node.alpha = alpha
        node.beta = beta
        node.visited = True
        
        steps.append({
            'type': 'visit',
            'node': node.name,
            'alpha': alpha,
            'beta': beta,
            'depth': depth,
            'is_max': node.is_max_node
        })
        
      
        if not node.children:
            steps.append({
                'type': 'value',
                'node': node.name,
                'value': node.value
            })
            return node.value
        
        if node.is_max_node:  
            value = -math.inf
            for i, child in enumerate(node.children):
                if not child.pruned:
                    child_value = self.alpha_beta(child, alpha, beta, depth + 1, steps)
                    if child_value is not None:
                        value = max(value, child_value)
                        alpha = max(alpha, value)
                    
                    steps.append({
                        'type': 'update',
                        'node': node.name,
                        'value': value,
                        'alpha': alpha,
                        'beta': beta
                    })
                    
                    if beta <= alpha:
                       
                        for j in range(i + 1, len(node.children)):
                            node.children[j].pruned = True
                            steps.append({
                                'type': 'prune',
                                'node': node.children[j].name,
                                'reason': f'α ≥ β ({alpha} ≥ {beta})'
                            })
                        break
            node.value = value if value != -math.inf else 0
          
            valid_children = [c for c in node.children if not c.pruned and c.value is not None]
            if valid_children:
                max_value = max([c.value for c in valid_children])
                for c in valid_children:
                    if c.value == max_value:
                        node.best_child = c
                        break
            return node.value
        else:  
            value = math.inf
            for i, child in enumerate(node.children):
                if not child.pruned:
                    child_value = self.alpha_beta(child, alpha, beta, depth + 1, steps)
                    if child_value is not None:
                        value = min(value, child_value)
                        beta = min(beta, value)
                    
                    steps.append({
                        'type': 'update',
                        'node': node.name,
                        'value': value,
                        'alpha': alpha,
                        'beta': beta
                    })
                    
                    if beta <= alpha:
                        
                        for j in range(i + 1, len(node.children)):
                            node.children[j].pruned = True
                            steps.append({
                                'type': 'prune',
                                'node': node.children[j].name,
                                'reason': f'β ≤ α ({beta} ≤ {alpha})'
                            })
                        break
            node.value = value if value != math.inf else 0
            
            valid_children = [c for c in node.children if not c.pruned and c.value is not None]
            if valid_children:
                min_value = min([c.value for c in valid_children])
                for c in valid_children:
                    if c.value == min_value:
                        node.best_child = c
                        break
            return node.value
    
    def run_alpha_beta(self):
        
        if not self.current_tree:
            return
        
        
        self.reset_tree(self.current_tree)
        
        
        self.animation_steps = []
        result = self.alpha_beta(self.current_tree, -math.inf, math.inf, 0, self.animation_steps)
        
      
        self.current_step = 0
        self.step_label.config(text=f"Step: 0/{len(self.animation_steps)}")
        
       
        self.draw_tree()
    
    def reset_tree(self, node):
       
        if not node.children:
            
            pass
        else:
            node.value = None
        node.alpha = -math.inf
        node.beta = math.inf
        node.pruned = False
        node.visited = False
        node.best_child = None
        for child in node.children:
            self.reset_tree(child)
    
    def reset_animation(self):
       
        if not self.current_tree:
            return
        
        self.reset_tree(self.current_tree)
        self.run_alpha_beta()
    
    def prev_step(self):
       
        if self.current_step > 0:
            self.current_step -= 1
            self.step_label.config(text=f"Step: {self.current_step}/{len(self.animation_steps)}")
            self.draw_tree(step=self.current_step)
    
    def next_step(self):
        
        if self.current_step < len(self.animation_steps):
            self.current_step += 1
            self.step_label.config(text=f"Step: {self.current_step}/{len(self.animation_steps)}")
            self.draw_tree(step=self.current_step)
            
            # Update info text
            if self.current_step > 0:
                step_info = self.animation_steps[self.current_step - 1]
                self.update_info_panel(step_info)
    
    def run_all(self):
        
        def animate():
            if self.current_step < len(self.animation_steps):
                self.next_step()
                self.root.after(400, animate)  # 400ms delay between steps
        
        animate()
    
    def update_info_panel(self, step_info):
       
        self.info_text.insert(tk.END, f"Step {self.current_step}: ")
        
        step_type = step_info.get('type', '')
        
        if step_type == 'visit':
            node_type = "MAX" if step_info.get('is_max', True) else "MIN"
            self.info_text.insert(tk.END, f"Visiting {node_type} Node '{step_info['node']}'\n", 'bold')
            alpha_val = step_info['alpha'] if step_info['alpha'] != -math.inf else '-∞'
            beta_val = step_info['beta'] if step_info['beta'] != math.inf else '∞'
            self.info_text.insert(tk.END, f"  α={alpha_val}, β={beta_val}\n\n")
            
        elif step_type == 'value':
            self.info_text.insert(tk.END, f"Leaf '{step_info['node']}' = {step_info['value']}\n\n")
            
        elif step_type == 'update':
            self.info_text.insert(tk.END, f"Updating '{step_info['node']}': value={step_info['value']}\n")
            alpha_val = step_info['alpha'] if step_info['alpha'] != -math.inf else '-∞'
            beta_val = step_info['beta'] if step_info['beta'] != math.inf else '∞'
            self.info_text.insert(tk.END, f"  New bounds: α={alpha_val}, β={beta_val}\n\n")
            
        elif step_type == 'prune':
            self.info_text.insert(tk.END, f"Pruning branch '{step_info['node']}'\n", 'prune')
            self.info_text.insert(tk.END, f"  Reason: {step_info['reason']}\n\n")
        
      
        self.info_text.tag_config('bold', font=('Arial', 9, 'bold'))
        self.info_text.tag_config('prune', foreground='red')
        
   
        self.info_text.see(tk.END)
    
    def on_canvas_click(self, event):
        
        min_dist = 30
        clicked_node = None
        
        for node_name, (x, y) in self.node_positions.items():
            dist = math.sqrt((event.x - x)**2 + (event.y - y)**2)
            if dist < min_dist:
                min_dist = dist
                clicked_node = node_name
        
        if clicked_node:
            
            node = self.find_node(self.current_tree, clicked_node)
            if node:
                info = f"Node: {node.name}\n"
                info += f"Type: {'MAX' if node.is_max_node else 'MIN'}\n"
                if node.value is not None:
                    info += f"Value: {node.value}\n"
                if node.children:
                    info += f"Children: {len(node.children)}\n"
                if node.pruned:
                    info += "Status: PRUNED\n"
                if node.visited:
                    info += "Status: VISITED\n"
                info += f"α: {node.alpha if node.alpha != -math.inf else '-∞'}\n"
                info += f"β: {node.beta if node.beta != math.inf else '∞'}"
                self.node_info_var.set(info)
    
    def find_node(self, root, name):
        
        if root.name == name:
            return root
        for child in root.children:
            result = self.find_node(child, name)
            if result:
                return result
        return None
    
    def draw_tree(self, step=None):
        
        self.canvas.delete("all")
        
        if not self.current_tree:
            return
        
       
        self.draw_edges(self.current_tree, step)
        
       
        self.draw_node(self.current_tree, step)
        
        
        self.canvas.create_text(500, 25, text="Alpha-Beta Pruning Tree Visualization", 
                                font=('Arial', 16, 'bold'), fill='#333333')
    
    def draw_edges(self, node, step=None):
        
        if node.name not in self.node_positions:
            return
        
        x1, y1 = self.node_positions[node.name]
        
        for child in node.children:
            if child.name in self.node_positions:
                x2, y2 = self.node_positions[child.name]
                
               
                is_pruned = child.pruned
                if step and step > 0:
                    for s in self.animation_steps[:step]:
                        if s.get('type') == 'prune' and s.get('node') == child.name:
                            is_pruned = True
                            break
                
               
                color = '#D3D3D3' if is_pruned else '#999999'
                width = 1 if is_pruned else 2
                dash = (5, 5) if is_pruned else None
                
                self.canvas.create_line(x1, y1 + 20, x2, y2 - 15, 
                                       fill=color, width=width, dash=dash)
                self.draw_edges(child, step)
    
    def draw_node(self, node, step=None):
       
        if node.name not in self.node_positions:
            return
        
        x, y = self.node_positions[node.name]
        
        
        is_pruned = node.pruned
        is_visited = node.visited
        is_optimal = False
        
       
        if step and step == len(self.animation_steps) and len(self.animation_steps) > 0:
           
            current = self.current_tree
            while current and current.best_child:
                if current.name == node.name:
                    is_optimal = True
                    break
                current = current.best_child
        
        if step and step > 0:
            
            visited_in_step = False
            for s in self.animation_steps[:step]:
                if s.get('type') == 'visit' and s.get('node') == node.name:
                    visited_in_step = True
                    break
            is_visited = visited_in_step
        
        if is_pruned:
            color = self.colors['pruned']
        elif is_optimal:
            color = self.colors['optimal']
        elif is_visited:
            color = self.colors['visited']
        elif not node.children:
            color = self.colors['leaf']
        else:
            color = self.colors['max_node'] if node.is_max_node else self.colors['min_node']
        
        
        self.canvas.create_oval(x-22, y-15, x+22, y+15, fill=color, outline='#333333', width=2)
        
      
        label = node.name
        if node.value is not None and not is_pruned:
            if isinstance(node.value, (int, float)) and node.value != -math.inf and node.value != math.inf:
                label += f"\n{node.value}"
        
        font_size = 8 if len(label) > 6 else 9
        self.canvas.create_text(x, y, text=label, font=('Arial', font_size, 'bold'), fill=self.colors['text'])
        
        
        if not is_pruned and (node.alpha != -math.inf or node.beta != math.inf):
            alpha_text = f"α={node.alpha if node.alpha != -math.inf else '-∞'}"
            beta_text = f"β={node.beta if node.beta != math.inf else '∞'}"
            self.canvas.create_text(x, y-22, text=alpha_text, font=('Arial', 7), fill='#666666')
            self.canvas.create_text(x, y+22, text=beta_text, font=('Arial', 7), fill='#666666')
        
       
        for child in node.children:
            self.draw_node(child, step)

def main():
    root = tk.Tk()
    app = AlphaBetaVisualizer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
