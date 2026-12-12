import tkinter as tk
from tkinter import messagebox
import random
import threading

try:
    import winsound

    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False


class TamagotchiGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Tamagotchi")
        self.root.geometry("380x560")
        self.root.resizable(False, False)
        self.root.configure(bg="#2c3e50")

        # Default Stats & Age
        self.name = "Pixel"
        self.age = 0
        self.stage = "Egg"
        self.hunger = 20
        self.happiness = 80
        self.energy = 80
        self.cleanliness = 90

        # Treat Cabinet
        self.treat_cabinet = {
            "Berry": {"hunger": 10, "happy": 15, "count": 3},
            "Cake": {"hunger": 15, "happy": 30, "count": 2},
            "Golden Apple": {"hunger": 30, "happy": 50, "count": 1}
        }

        # States
        self.is_sleeping = False
        self.is_alive = True
        self.poop_count = 0
        self.anim_frame = 0
        self.loops_started = False

        # Start on the built-in naming screen
        self.show_name_screen(is_startup=True)

    def show_name_screen(self, is_startup=False):
        self.name_frame = tk.Frame(self.root, bg="#2c3e50")
        self.name_frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        title = "Name Your Tamagotchi" if is_startup else "Rename Your Pet"
        tk.Label(
            self.name_frame, text=title,
            font=("Courier", 16, "bold"), bg="#2c3e50", fg="#f1c40f"
        ).pack(pady=(140, 15))

        self.name_entry = tk.Entry(
            self.name_frame, font=("Courier", 14, "bold"),
            justify="center", width=18, bg="#ecf0f1", fg="#2c3e50", bd=0
        )
        self.name_entry.insert(0, self.name)
        self.name_entry.pack(pady=10, ipady=6)
        self.name_entry.focus_set()
        self.name_entry.select_range(0, tk.END)

        def confirm_name(event=None):
            entered = self.name_entry.get().strip()
            if entered:
                self.name = entered
            self.play_sound("click")
            self.name_frame.destroy()
            if is_startup:
                self.setup_ui()
                self.update_stats_display()
                if not self.loops_started:
                    self.loops_started = True
                    self.game_loop()
                    self.animate_pet()
            else:
                self.title_label.config(text=f"~ {self.name} ({self.stage}) ~")

        self.name_entry.bind("<Return>", confirm_name)

        btn_text = "Start Game" if is_startup else "Save Name"
        tk.Button(
            self.name_frame, text=btn_text, command=confirm_name,
            font=("Courier", 12, "bold"), width=14, pady=8,
            bg="#27ae60", fg="white", bd=0
        ).pack(pady=15)

    def play_sound(self, sound_type):
        def _beep():
            if HAS_WINSOUND:
                if sound_type == "feed":
                    winsound.Beep(523, 90)
                    winsound.Beep(659, 120)
                elif sound_type == "play":
                    winsound.Beep(587, 80)
                    winsound.Beep(784, 80)
                    winsound.Beep(988, 120)
                elif sound_type == "clean":
                    winsound.Beep(880, 70)
                    winsound.Beep(1046, 110)
                elif sound_type == "sleep":
                    winsound.Beep(440, 120)
                    winsound.Beep(330, 180)
                elif sound_type == "evolve":
                    for freq in (523, 659, 784, 1046):
                        winsound.Beep(freq, 110)
                elif sound_type == "gameover":
                    for freq in (440, 392, 349, 294):
                        winsound.Beep(freq, 180)
                else:
                    winsound.Beep(600, 80)
            else:
                self.root.bell()

        threading.Thread(target=_beep, daemon=True).start()

    def setup_ui(self):
        self.title_label = tk.Label(
            self.root, text=f"~ {self.name} ({self.stage}) ~",
            font=("Courier", 16, "bold"), bg="#2c3e50", fg="#ecf0f1"
        )
        self.title_label.pack(pady=(15, 5))

        # LCD Screen Canvas (280x200)
        self.canvas = tk.Canvas(
            self.root, width=280, height=200,
            bg="#9bbc0f", highlightthickness=4, highlightbackground="#34495e"
        )
        self.canvas.pack(pady=10)

        # Stats Frame
        stats_frame = tk.Frame(self.root, bg="#2c3e50")
        stats_frame.pack(pady=8, padx=20, fill="x")

        self.hunger_label = tk.Label(stats_frame, font=("Courier", 11, "bold"), bg="#2c3e50", fg="#ecf0f1")
        self.hunger_label.grid(row=0, column=0, sticky="w", padx=10, pady=2)

        self.happy_label = tk.Label(stats_frame, font=("Courier", 11, "bold"), bg="#2c3e50", fg="#ecf0f1")
        self.happy_label.grid(row=0, column=1, sticky="w", padx=10, pady=2)

        self.energy_label = tk.Label(stats_frame, font=("Courier", 11, "bold"), bg="#2c3e50", fg="#ecf0f1")
        self.energy_label.grid(row=1, column=0, sticky="w", padx=10, pady=2)

        self.clean_label = tk.Label(stats_frame, font=("Courier", 11, "bold"), bg="#2c3e50", fg="#ecf0f1")
        self.clean_label.grid(row=1, column=1, sticky="w", padx=10, pady=2)

        self.age_label = tk.Label(stats_frame, font=("Courier", 11, "bold"), bg="#2c3e50", fg="#f1c40f")
        self.age_label.grid(row=2, column=0, columnspan=2, sticky="w", padx=10, pady=(4, 0))

        # Action Buttons
        btn_frame = tk.Frame(self.root, bg="#2c3e50")
        btn_frame.pack(pady=12)

        btn_style = {"font": ("Courier", 11, "bold"), "width": 10, "pady": 6, "bg": "#e67e22", "fg": "white", "bd": 0}

        self.feed_btn = tk.Button(btn_frame, text="Feed", command=self.feed, **btn_style)
        self.feed_btn.grid(row=0, column=0, padx=8, pady=5)

        self.treat_btn = tk.Button(btn_frame, text="Treats", command=self.open_treat_cabinet, **btn_style)
        self.treat_btn.grid(row=0, column=1, padx=8, pady=5)

        self.play_btn = tk.Button(btn_frame, text="Play", command=self.play, **btn_style)
        self.play_btn.grid(row=1, column=0, padx=8, pady=5)

        self.clean_btn = tk.Button(btn_frame, text="Clean", command=self.clean, **btn_style)
        self.clean_btn.grid(row=1, column=1, padx=8, pady=5)

        self.sleep_btn = tk.Button(btn_frame, text="Sleep", command=self.toggle_sleep, **btn_style)
        self.sleep_btn.grid(row=2, column=0, padx=8, pady=5)

        self.rename_btn = tk.Button(btn_frame, text="Rename", command=lambda: self.show_name_screen(is_startup=False),
                                    **btn_style)
        self.rename_btn.grid(row=2, column=1, padx=8, pady=5)

    def check_evolution(self):
        old_stage = self.stage
        if self.age < 15:
            self.stage = "Egg"
        elif self.age < 45:
            self.stage = "Baby"
        elif self.age < 100:
            self.stage = "Child"
        else:
            self.stage = "Adult"

        if old_stage != self.stage:
            self.title_label.config(text=f"~ {self.name} ({self.stage}) ~")
            self.treat_cabinet["Berry"]["count"] += 1
            self.play_sound("evolve")
            messagebox.showinfo("Evolution!", f"Whoa! {self.name} evolved into a {self.stage}!")

    def draw_pet(self):
        self.canvas.delete("all")
        pixel_color = "#0f380f"
        bg_color = "#7a940b" if self.is_sleeping else "#9bbc0f"

        if not self.is_alive:
            self.canvas.create_rectangle(110, 70, 170, 150, fill=pixel_color)
            self.canvas.create_arc(110, 50, 170, 90, start=0, extent=180, fill=pixel_color)
            self.canvas.create_text(140, 110, text="R.I.P", fill=bg_color, font=("Courier", 14, "bold"))
            return

        # STAGE 1: EGG
        if self.stage == "Egg":
            x_wobble = -3 if self.anim_frame == 1 else 3
            self.canvas.create_oval(110 + x_wobble, 75, 170 + x_wobble, 155, fill=pixel_color, outline="")
            self.canvas.create_oval(125 + x_wobble, 95, 138 + x_wobble, 108, fill=bg_color, outline="")
            self.canvas.create_oval(145 + x_wobble, 120, 158 + x_wobble, 133, fill=bg_color, outline="")
            return

        y_offset = -4 if self.anim_frame == 1 and not self.is_sleeping else 0

        # STAGE 2: BABY
        if self.stage == "Baby":
            self.canvas.create_oval(110, 100 + y_offset, 170, 155 + y_offset, fill=pixel_color, outline="")
            eye_y = 122
            mouth_y = 132

        # STAGE 3: CHILD
        elif self.stage == "Child":
            self.canvas.create_oval(95, 80 + y_offset, 185, 155 + y_offset, fill=pixel_color, outline="")
            self.canvas.create_polygon(105, 90 + y_offset, 115, 60 + y_offset, 130, 85 + y_offset, fill=pixel_color)
            self.canvas.create_polygon(175, 90 + y_offset, 165, 60 + y_offset, 150, 85 + y_offset, fill=pixel_color)
            eye_y = 105
            mouth_y = 118

        # STAGE 4: ADULT
        else:
            self.canvas.create_oval(95, 70 + y_offset, 185, 155 + y_offset, fill=pixel_color, outline="")
            self.canvas.create_polygon(108, 78 + y_offset, 103, 45 + y_offset, 125, 73 + y_offset, fill=pixel_color)
            self.canvas.create_polygon(140, 72 + y_offset, 140, 40 + y_offset, 155, 72 + y_offset, fill=pixel_color)
            self.canvas.create_polygon(172, 78 + y_offset, 177, 45 + y_offset, 155, 73 + y_offset, fill=pixel_color)
            arm_y = 115 - y_offset
            self.canvas.create_oval(78, arm_y, 100, arm_y + 16, fill=pixel_color, outline="")
            self.canvas.create_oval(180, arm_y, 202, arm_y + 16, fill=pixel_color, outline="")
            eye_y = 98
            mouth_y = 114
        # Face Expression
        if self.is_sleeping:
            self.canvas.create_line(120, eye_y + 5, 132, eye_y + 5, fill=bg_color, width=3)
            self.canvas.create_line(148, eye_y + 5, 160, eye_y + 5, fill=bg_color, width=3)
            z_text = "Zzz..." if self.anim_frame == 0 else "zZZ..."
            self.canvas.create_text(215, 50, text=z_text, fill=pixel_color, font=("Courier", 14, "bold"))
        else:
            self.canvas.create_oval(122, eye_y + y_offset, 131, eye_y + 10 + y_offset, fill=bg_color, outline="")
            self.canvas.create_oval(149, eye_y + y_offset, 158, eye_y + 10 + y_offset, fill=bg_color, outline="")

            if self.happiness >= 50 and self.hunger < 70:
                self.canvas.create_arc(130, mouth_y + y_offset, 150, mouth_y + 14 + y_offset, start=180, extent=180,
                                       style="arc", outline=bg_color, width=3)
            else:
                self.canvas.create_arc(130, mouth_y + 6 + y_offset, 150, mouth_y + 20 + y_offset, start=0, extent=180,
                                       style="arc", outline=bg_color, width=3)

        # Draw Poops
        for i in range(min(self.poop_count, 6)):
            px = 20 + (i * 40)
            self.canvas.create_polygon(px, 185, px + 10, 165, px + 20, 185, fill=pixel_color)
            self.canvas.create_line(px + 5, 160, px + 5, 153, fill=pixel_color, width=2)
            self.canvas.create_line(px + 15, 160, px + 15, 153, fill=pixel_color, width=2)

    def feed(self):
        if not self.is_alive or self.is_sleeping or self.stage == "Egg":
            return
        if self.hunger > 0:
            self.play_sound("feed")
            self.hunger = max(0, self.hunger - 25)
            self.energy = min(100, self.energy + 5)
            if random.random() < 0.35:
                self.poop_count += 1
                self.cleanliness = max(0, self.cleanliness - 25)
            self.update_stats_display()
            self.draw_pet()

    def open_treat_cabinet(self):
        if not self.is_alive or self.is_sleeping or self.stage == "Egg":
            return

        cabinet_win = tk.Toplevel(self.root)
        cabinet_win.title("Treat Cabinet")
        cabinet_win.geometry("260x220")
        cabinet_win.configure(bg="#34495e")

        tk.Label(cabinet_win, text="Select a Treat:", font=("Courier", 12, "bold"), bg="#34495e", fg="#ecf0f1").pack(
            pady=10)

        for treat_name, info in self.treat_cabinet.items():
            btn_text = f"{treat_name} (x{info['count']})"
            state = "normal" if info["count"] > 0 else "disabled"

            btn = tk.Button(
                cabinet_win, text=btn_text, state=state,
                font=("Courier", 10, "bold"), width=22, pady=4,
                bg="#27ae60" if info["count"] > 0 else "#7f8c8d", fg="white",
                command=lambda t=treat_name, w=cabinet_win: self.give_treat(t, w)
            )
            btn.pack(pady=5)

    def give_treat(self, treat_name, window):
        treat = self.treat_cabinet[treat_name]
        if treat["count"] > 0:
            self.play_sound("feed")
            treat["count"] -= 1
            self.hunger = max(0, self.hunger - treat["hunger"])
            self.happiness = min(100, self.happiness + treat["happy"])
            self.update_stats_display()
            self.draw_pet()
        window.destroy()

    def play(self):
        if not self.is_alive or self.is_sleeping or self.stage == "Egg":
            return
        if self.energy < 15:
            messagebox.showinfo("Too Tired", f"{self.name} is too tired to play!")
            return
        self.play_sound("play")
        self.happiness = min(100, self.happiness + 20)
        self.energy = max(0, self.energy - 15)
        self.hunger = min(100, self.hunger + 10)
        self.update_stats_display()
        self.draw_pet()

    def clean(self):
        if not self.is_alive:
            return
        self.play_sound("clean")
        self.poop_count = 0
        self.cleanliness = 100
        self.happiness = min(100, self.happiness + 10)
        self.update_stats_display()
        self.draw_pet()

    def toggle_sleep(self):
        if not self.is_alive or self.stage == "Egg":
            return
        self.play_sound("sleep")
        self.is_sleeping = not self.is_sleeping
        if self.is_sleeping:
            self.sleep_btn.config(text="Wake Up", bg="#3498db")
            self.canvas.config(bg="#7a940b")
        else:
            self.sleep_btn.config(text="Sleep", bg="#e67e22")
            self.canvas.config(bg="#9bbc0f")
        self.draw_pet()

    def update_stats_display(self):
        self.hunger_label.config(text=f"Hunger: {self.hunger}%")
        self.happy_label.config(text=f"Happy : {self.happiness}%")
        self.energy_label.config(text=f"Energy: {self.energy}%")
        self.clean_label.config(text=f"Clean : {self.cleanliness}%")
        self.age_label.config(text=f"Age: {self.age} | Stage: {self.stage}")

    def animate_pet(self):
        if self.is_alive:
            self.anim_frame = 1 - self.anim_frame
            self.draw_pet()
            self.root.after(600, self.animate_pet)

    def game_loop(self):
        if not self.is_alive:
            return

        self.age += 1
        self.check_evolution()

        if self.stage != "Egg":
            if self.is_sleeping:
                self.energy = min(100, self.energy + 6)
                self.hunger = min(100, self.hunger + 1)
                if self.energy == 100:
                    self.toggle_sleep()
            else:
                self.hunger = min(100, self.hunger + 2)
                self.energy = max(0, self.energy - 2)
                happy_drop = 5 if (self.poop_count > 0 or self.hunger > 70) else 2
                self.happiness = max(0, self.happiness - happy_drop)

        self.update_stats_display()

        if self.hunger >= 100 or self.happiness <= 0:
            self.is_alive = False
            self.draw_pet()
            self.play_sound("gameover")
            messagebox.showwarning("Game Over", f"Oh no! {self.name} didn't survive...")
            return

        self.root.after(10000, self.game_loop)


if __name__ == "__main__":
    root = tk.Tk()
    game = TamagotchiGame(root)
    root.mainloop()
