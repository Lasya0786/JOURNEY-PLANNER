import tkinter as tk
from tkinter import messagebox
import sqlite3
import heapq

# ---------------- DATABASE ----------------
conn = sqlite3.connect("journey_planner.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS routes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city1 TEXT,
    city2 TEXT,
    distance INTEGER
)
""")
conn.commit()


# ---------------- DSA LOGIC ----------------
class JourneyPlanner:
    def __init__(self):
        self.graph = {}
        self.load_data()

    def load_data(self):
        cursor.execute("SELECT city1, city2, distance FROM routes")
        rows = cursor.fetchall()
        for c1, c2, dist in rows:
            self.add_route(c1, c2, dist)

    def add_route(self, city1, city2, distance):
        if city1 not in self.graph:
            self.graph[city1] = []
        if city2 not in self.graph:
            self.graph[city2] = []

        self.graph[city1].append((city2, distance))
        self.graph[city2].append((city1, distance))

    def shortest_path(self, start, end):
        pq = [(0, start)]
        distances = {city: float('inf') for city in self.graph}
        prev = {city: None for city in self.graph}
        distances[start] = 0

        while pq:
            curr_dist, curr_city = heapq.heappop(pq)

            if curr_city == end:
                break

            for neighbor, weight in self.graph[curr_city]:
                dist = curr_dist + weight
                if dist < distances[neighbor]:
                    distances[neighbor] = dist
                    prev[neighbor] = curr_city
                    heapq.heappush(pq, (dist, neighbor))

        path = []
        city = end
        while city:
            path.insert(0, city)
            city = prev[city]

        return path, distances[end]


planner = JourneyPlanner()

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Journey Planner")
root.geometry("420x500")

tk.Label(root, text="Journey Planner", font=("Arial", 18, "bold")).pack(pady=10)

# -------- ADD ROUTE --------
frame1 = tk.LabelFrame(root, text="Add Route", padx=10, pady=10)
frame1.pack(padx=10, pady=10, fill="x")

city1_entry = tk.Entry(frame1)
city2_entry = tk.Entry(frame1)
distance_entry = tk.Entry(frame1)

tk.Label(frame1, text="City 1").grid(row=0, column=0)
city1_entry.grid(row=0, column=1)

tk.Label(frame1, text="City 2").grid(row=1, column=0)
city2_entry.grid(row=1, column=1)

tk.Label(frame1, text="Distance").grid(row=2, column=0)
distance_entry.grid(row=2, column=1)

def add_route_gui():
    c1 = city1_entry.get()
    c2 = city2_entry.get()
    dist = distance_entry.get()

    if not c1 or not c2 or not dist:
        messagebox.showerror("Error", "All fields required")
        return

    cursor.execute("INSERT INTO routes (city1, city2, distance) VALUES (?, ?, ?)",
                   (c1, c2, int(dist)))
    conn.commit()

    planner.add_route(c1, c2, int(dist))
    messagebox.showinfo("Success", "Route added successfully")

tk.Button(frame1, text="Add Route", command=add_route_gui).grid(row=3, columnspan=2, pady=5)

# -------- FIND PATH --------
frame2 = tk.LabelFrame(root, text="Find Shortest Path", padx=10, pady=10)
frame2.pack(padx=10, pady=10, fill="x")

start_entry = tk.Entry(frame2)
end_entry = tk.Entry(frame2)

tk.Label(frame2, text="Start City").grid(row=0, column=0)
start_entry.grid(row=0, column=1)

tk.Label(frame2, text="Destination City").grid(row=1, column=0)
end_entry.grid(row=1, column=1)

result_label = tk.Label(frame2, text="", fg="blue", wraplength=350)
result_label.grid(row=3, columnspan=2, pady=10)

def find_path_gui():
    start = start_entry.get()
    end = end_entry.get()

    if start not in planner.graph or end not in planner.graph:
        messagebox.showerror("Error", "City not found")
        return

    path, dist = planner.shortest_path(start, end)
    result_label.config(text=f"Path: {' → '.join(path)}\nDistance: {dist} km")

tk.Button(frame2, text="Find Path", command=find_path_gui).grid(row=2, columnspan=2, pady=5)

root.mainloop()
