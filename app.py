
import networkx as nx
import matplotlib.pyplot as plt
import random

# -------------------------
# 1. Create Road Network
# -------------------------
G = nx.DiGraph()

edges = [
    ('A', 'B', 5),
    ('A', 'C', 10),
    ('B', 'C', 3),
    ('B', 'D', 7),
    ('C', 'D', 2),
    ('C', 'E', 6),
    ('D', 'E', 4),
    ('A', 'E', 12)
]

for u, v, w in edges:
    G.add_edge(u, v, weight=w)

pos = {'A': (0,0), 'B': (1,2), 'C': (3,1), 'D': (4,3), 'E': (6,1)}

# -------------------------
# 2. Vehicle Class
# -------------------------
class Vehicle:
    def __init__(self, name, start, end):
        self.name = name
        self.start = start
        self.end = end
        self.path = nx.dijkstra_path(G, start, end, weight='weight')
        self.current_index = 0  #where the vehicle is on its path
        self.position = 0 #how far it has moved along the current road
        self.speed = random.uniform(0.8, 1.5) #random speed (some cars drive faster)
        self.finished = False #has it reached its destination

    def move(self):
        if self.finished:
            return
        edge = (self.path[self.current_index], self.path[self.current_index+1]) #Get the road (edge)
        edge_len = G[edge[0]][edge[1]]['weight']   #and its length (travel time)
        self.position += self.speed #Move forward along the road
        if self.position >= edge_len:     #If we finished the current road → go to the next road in the path.
            self.current_index += 1
            self.position = 0
            if self.current_index >= len(self.path) - 1:    #If no more roads left → mark vehicle as finished.
                self.finished = True

    #At each time step, recompute the shortest path in case traffic changed. Resets vehicle to new path
    def reroute(self):
        if not self.finished:
            try:
                self.path = nx.dijkstra_path(G, self.path[self.current_index], self.end, weight='weight')
                self.current_index = 0
                self.position = 0
            except nx.NetworkXNoPath:
                self.finished = True

# -------------------------
# 3. Collision Avoidance
# -------------------------
def avoid_collision(vehicles):
    for i, v1 in enumerate(vehicles):    #Compare every pair of vehicles.
        for j, v2 in enumerate(vehicles):
            if i != j and not v1.finished and not v2.finished:
                edge1 = (v1.path[v1.current_index], v1.path[v1.current_index+1])
                edge2 = (v2.path[v2.current_index], v2.path[v2.current_index+1])
                if edge1 == edge2 and abs(v1.position - v2.position) < 1.0:          #If they are on the same road and too close - slow them down
                    v1.speed = min(v1.speed, 0.5)
                    v2.speed = min(v2.speed, 0.5)

# -------------------------
# 4. Traffic Simulation
# -------------------------
def randomize_traffic():    #Randomly change travel times of each road -> simulates traffic congestion
    for u, v in G.edges():
        G[u][v]['weight'] = random.randint(2, 12)

# -------------------------
# 5. Initialize Vehicles (more vehicles)
# -------------------------
vehicles = [
    Vehicle('V1', 'A', 'E'),
    Vehicle('V2', 'B', 'E'),
    Vehicle('V3', 'A', 'D'),
    Vehicle('V4', 'C', 'E'),
    Vehicle('V5', 'B', 'D'),
    Vehicle('V6', 'A', 'C')
]

# -------------------------
# 6. Simulation Loop
# -------------------------
plt.ion()

for t in range(50):  #timesteps    Run 30 time steps. Clear the figure, redraw network.
    plt.clf()
    nx.draw(G, pos, with_labels=True, node_size=700)
    
    randomize_traffic()  #change road weights each timestep
    
    for v in vehicles:
        v.reroute()      #recalc shortest path based on new traffic
        v.move()
    
    avoid_collision(vehicles)   #check for collisions
    
    for v in vehicles:
        if not v.finished:
            edge = (v.path[v.current_index], v.path[v.current_index+1])
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            frac = v.position / G[edge[0]][edge[1]]['weight']
            x = x0 + (x1 - x0) * frac
            y = y0 + (y1 - y0) * frac
            plt.plot(x, y, 'o', label=v.name)    #Plot each vehicle as a dot on the road
    

    #Show vehicle positions at current time step
    plt.legend()
    plt.title(f"Traffic Simulation - Time {t}")
    plt.pause(0.5)

plt.ioff()
plt.show()