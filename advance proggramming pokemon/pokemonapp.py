import requests
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import io
import random

# ===== POKEMON CLASS =====
class Pokemon:
    def __init__(self, name, height, weight, types, abilities, stats, image_url):
        self.name = name
        self.height = height
        self.weight = weight
        self.types = types
        self.abilities = abilities
        self.stats = stats
        self.image_url = image_url

# ===== MAIN APP =====
class PokemonApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pokemon Explorer Pro")
        self.root.geometry("850x850")
        self.root.configure(bg="#1E1F26")

        self.current_pokemon = None
        self.favorites = []

        # ===== HEADER =====
        header_frame = tk.Frame(root, bg="#1E1F26")
        header_frame.pack(fill="x", pady=(15, 5))

        tk.Label(header_frame, text="POKÉMON EXPLORER",
                 font=("Segoe UI Black", 26, "bold"),
                 bg="#1E1F26", fg="#FFCB05").pack()

        tk.Label(header_frame, text="Search, Filter, and Discover",
                 font=("Segoe UI", 11, "italic"),
                 bg="#1E1F26", fg="#A0A3B1").pack()

        # ===== CONTROLS FRAME (Top) =====
        controls = tk.Frame(root, bg="#2A2C36", bd=0, highlightbackground="#3A3C46", highlightthickness=1)
        controls.pack(fill="x", padx=20, pady=10)
        
        # Search Entry
        tk.Label(controls, text="Name or ID:", font=("Segoe UI", 12, "bold"), bg="#2A2C36", fg="white").grid(row=0, column=0, padx=(20, 5), pady=15)
        self.entry = tk.Entry(controls, font=("Segoe UI", 12), width=15, relief="flat", highlightthickness=5, highlightcolor="#3B4CCA", highlightbackground="#1E1F26")
        self.entry.grid(row=0, column=1, padx=5)
        self.entry.bind("<Return>", lambda e: self.search_pokemon_from_entry())

        # Buttons
        tk.Button(controls, text="🔍 Search", font=("Segoe UI", 10, "bold"), bg="#3B4CCA", fg="white", relief="flat", cursor="hand2", command=self.search_pokemon_from_entry).grid(row=0, column=2, padx=5)
        tk.Button(controls, text="🎲 Random", font=("Segoe UI", 10, "bold"), bg="#6C757D", fg="white", relief="flat", cursor="hand2", command=self.random_pokemon).grid(row=0, column=3, padx=5)

        # Dropdown
        tk.Label(controls, text="Filter by Type:", font=("Segoe UI", 12, "bold"), bg="#2A2C36", fg="white").grid(row=0, column=4, padx=(20, 5))
        self.type_var = tk.StringVar(value="Select Type...")
        all_types = ["Normal", "Fire", "Water", "Grass", "Electric", "Ice", "Fighting", "Poison", "Ground", "Flying", "Psychic", "Bug", "Rock", "Ghost", "Dragon", "Dark", "Steel", "Fairy"]
        
        self.dropdown = ttk.Combobox(controls, textvariable=self.type_var, values=all_types, state="readonly", font=("Segoe UI", 11), width=12)
        self.dropdown.grid(row=0, column=5, padx=5)
        self.dropdown.bind("<<ComboboxSelected>>", self.fetch_by_type)

        # ===== MAIN CONTENT SPLIT (Bottom) =====
        content_frame = tk.Frame(root, bg="#1E1F26")
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # --- LEFT PANEL: List View ---
        left_panel = tk.Frame(content_frame, bg="#2A2C36", width=250)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)

        self.list_title = tk.Label(left_panel, text="Results List", font=("Segoe UI", 12, "bold"), bg="#2A2C36", fg="#FFCB05")
        self.list_title.pack(pady=10)

        # Scrollbar and Listbox
        list_scroll = tk.Scrollbar(left_panel)
        list_scroll.pack(side="right", fill="y")

        self.listbox = tk.Listbox(left_panel, font=("Segoe UI", 12), bg="#1E1F26", fg="white", bd=0, highlightthickness=0, yscrollcommand=list_scroll.set, selectbackground="#3B4CCA")
        self.listbox.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=(0, 10))
        list_scroll.config(command=self.listbox.yview)
        
        self.listbox.bind("<<ListboxSelect>>", self.on_listbox_select)

        # Favorites Buttons
        fav_frame = tk.Frame(left_panel, bg="#2A2C36")
        fav_frame.pack(fill="x", pady=10)
        tk.Button(fav_frame, text="⭐ Add Fav", font=("Segoe UI", 10, "bold"), bg="#28A745", fg="white", relief="flat", command=self.add_favorite).pack(side="left", expand=True, fill="x", padx=5)
        tk.Button(fav_frame, text="📂 View Favs", font=("Segoe UI", 10, "bold"), bg="#17A2B8", fg="white", relief="flat", command=self.show_favorites).pack(side="left", expand=True, fill="x", padx=5)

        # --- RIGHT PANEL: Details View ---
        right_panel = tk.Frame(content_frame, bg="#2A2C36")
        right_panel.pack(side="right", fill="both", expand=True)

        self.image_label = tk.Label(right_panel, bg="#2A2C36")
        self.image_label.pack(pady=(20, 10))

        self.text_box = tk.Text(right_panel, font=("Consolas", 12), bg="#1E1F26", fg="#EAEAF0", wrap="word", bd=0, highlightthickness=1, highlightbackground="#3A3C46", padx=20, pady=15, height=5)
        self.text_box.pack(fill="x", padx=20, pady=(0, 10))
        self.text_box.insert(tk.END, "Search for a Pokémon or select a type to begin...")

        self.stats_frame = tk.Frame(right_panel, bg="#1E1F26", bd=0, highlightthickness=1, highlightbackground="#3A3C46")
        self.stats_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    # ===== API CALLS & LOGIC =====
    def fetch_pokemon(self, query):
        try:
            res = requests.get(f"https://pokeapi.co/api/v2/pokemon/{query}")
            res.raise_for_status()
            data = res.json()
            return Pokemon(
                data["name"].title(),
                data["height"],
                data["weight"],
                [t["type"]["name"].title() for t in data["types"]],
                [a["ability"]["name"].title() for a in data["abilities"]],
                {s["stat"]["name"]: s["base_stat"] for s in data["stats"]},
                data["sprites"]["other"]["official-artwork"]["front_default"] or data["sprites"]["front_default"]
            )
        except Exception:
            return None

    def fetch_by_type(self, event=None):
        selected = self.type_var.get().lower()
        if not selected or selected == "select type...": return
        self.list_title.config(text=f"{selected.title()} Type")
        self.listbox.delete(0, tk.END)
        self.listbox.insert(tk.END, "Loading...")
        self.root.update()
        try:
            res = requests.get(f"https://pokeapi.co/api/v2/type/{selected}")
            res.raise_for_status()
            data = res.json()
            pokemon_list = [p["pokemon"]["name"].title() for p in data["pokemon"]]
            self.listbox.delete(0, tk.END)
            for name in pokemon_list:
                self.listbox.insert(tk.END, name)
        except Exception:
            self.listbox.delete(0, tk.END)
            self.listbox.insert(tk.END, "Error fetching data")

    def on_listbox_select(self, event):
        selection = self.listbox.curselection()
        if selection:
            name = self.listbox.get(selection[0]).lower()
            if name != "loading..." and name != "error fetching data":
                self.load_and_display(name)

    def search_pokemon_from_entry(self):
        query = self.entry.get().strip().lower()
        if query: self.load_and_display(query)

    def random_pokemon(self):
        self.load_and_display(random.randint(1, 1025))

    def load_and_display(self, query):
        self.text_box.delete("1.0", tk.END)
        self.text_box.insert(tk.END, "Loading data...")
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
        self.root.update()

        p = self.fetch_pokemon(query)
        self.text_box.delete("1.0", tk.END)

        if not p:
            self.text_box.insert(tk.END, "Pokémon not found. Check spelling or ID.")
            self.image_label.config(image="")
            return

        self.current_pokemon = p
        info = f"NAME: {p.name}\nTYPE: {', '.join(p.types)}\nSIZE: Height {p.height/10}m | Weight {p.weight/10}kg\nABILITIES: {', '.join(p.abilities)}\n"
        self.text_box.insert(tk.END, info)

        tk.Label(self.stats_frame, text="BASE STATS", font=("Segoe UI", 12, "bold"), bg="#1E1F26", fg="#FFCB05").pack(pady=(10, 0))
        stat_canvas = tk.Canvas(self.stats_frame, bg="#1E1F26", highlightthickness=0, height=180)
        stat_canvas.pack(fill="x", padx=20, pady=10)

        # Mapping to shorter names to prevent overlap
        short_names = {
            "hp": "HP", "attack": "ATTACK", "defense": "DEFENSE",
            "special-attack": "SP. ATK", "special-defense": "SP. DEF", "speed": "SPEED"
        }

        y_offset = 15
        for stat, value in p.stats.items():
            display_name = short_names.get(stat, stat.replace('-', ' ').upper())
            
            # --- FIXED COORDINATES ---
            # Label at x=10
            stat_canvas.create_text(10, y_offset, anchor="w", text=f"{display_name}", fill="#A0A3B1", font=("Consolas", 10, "bold"))
            # Value at x=125 (gives room for SP. DEF)
            stat_canvas.create_text(125, y_offset, anchor="e", text=f"{value}", fill="white", font=("Consolas", 10, "bold"))

            # Bar starts at x=135
            bar_start = 135
            max_width = 320
            bar_width = min((value / 255) * max_width, max_width)
            
            if value < 50: bar_color = "#FF4C4C"
            elif value < 80: bar_color = "#FFA02A"
            elif value < 110: bar_color = "#F7D02C"
            else: bar_color = "#78C850"

            # Background
            stat_canvas.create_rectangle(bar_start, y_offset - 6, bar_start + max_width, y_offset + 6, fill="#2A2C36", outline="")
            # Progress
            stat_canvas.create_rectangle(bar_start, y_offset - 6, bar_start + bar_width, y_offset + 6, fill=bar_color, outline="")

            y_offset += 25

        if p.image_url:
            try:
                img_data = requests.get(p.image_url).content
                img = Image.open(io.BytesIO(img_data))
                img = img.resize((200, 200), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.image_label.config(image=photo)
                self.image_label.image = photo 
            except Exception:
                self.image_label.config(image="")

    def add_favorite(self):
        if self.current_pokemon and self.current_pokemon.name not in self.favorites:
            self.favorites.append(self.current_pokemon.name)
            self.list_title.config(text="Added to Favs!")

    def show_favorites(self):
        self.list_title.config(text="My Favorites")
        self.listbox.delete(0, tk.END)
        if self.favorites:
            for fav in self.favorites: self.listbox.insert(tk.END, fav)
        else:
            self.listbox.insert(tk.END, "(No favorites yet)")

if __name__ == "__main__":
    root = tk.Tk()
    app = PokemonApp(root)
    root.mainloop()