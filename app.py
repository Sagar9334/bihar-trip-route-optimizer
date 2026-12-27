import heapq
import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session
from init_db import init_database, DB_PATH

app = Flask(__name__)
app.secret_key = "bihar_tourgenie_secret_key_2026"

# Ensure database exists on startup (great for Render.com deployment)
if not os.path.exists(DB_PATH):
    init_database()

# ---------------------------------------------------------
# Indian States & Districts Data (All 28 States + 8 UTs)
# ---------------------------------------------------------
INDIA_STATES_DISTRICTS = {
    "Bihar": [
        "Araria", "Arwal", "Aurangabad", "Banka", "Begusarai", "Bhagalpur", "Bhojpur",
        "Buxar", "Darbhanga", "East Champaran", "Gaya", "Gopalganj", "Jamui", "Jehanabad",
        "Kaimur", "Katihar", "Khagaria", "Kishanganj", "Lakhisarai", "Madhepura", "Madhubani",
        "Munger", "Muzaffarpur", "Nalanda", "Nawada", "Patna", "Purnia", "Rohtas", "Saharsa",
        "Samastipur", "Saran", "Sheikhpura", "Sheohar", "Sitamarhi", "Siwan", "Supaul",
        "Vaishali", "West Champaran"
    ],
    "Andhra Pradesh": ["Anantapur", "Chittoor", "Guntur", "Kadapa", "Kakinada", "Kurnool", "Nellore", "Tirupati", "Vijayawada", "Visakhapatnam"],
    "Arunachal Pradesh": ["Itanagar", "Pasighat", "Tawang", "Ziro", "Bomdila"],
    "Assam": ["Dibrugarh", "Guwahati", "Jorhat", "Kamrup", "Nagaon", "Silchar", "Tezpur", "Tinsukia"],
    "Chhattisgarh": ["Ambikapur", "Bilaspur", "Durg", "Jagdalpur", "Korba", "Raigarh", "Raipur"],
    "Goa": ["North Goa", "South Goa"],
    "Gujarat": ["Ahmedabad", "Bhavnagar", "Gandhinagar", "Jamnagar", "Junagadh", "Kutch", "Rajkot", "Surat", "Vadodara"],
    "Haryana": ["Ambala", "Faridabad", "Gurugram", "Hisar", "Karnal", "Kurukshetra", "Panipat", "Rohtak", "Sonipat"],
    "Himachal Pradesh": ["Bilaspur", "Chamba", "Dharamshala", "Hamirpur", "Kangra", "Kullu", "Mandi", "Shimla", "Solan"],
    "Jharkhand": ["Bokaro", "Deoghar", "Dhanbad", "Dumka", "Giridih", "Hazaribagh", "Jamshedpur", "Palamu", "Ranchi"],
    "Karnataka": ["Ballari", "Belagavi", "Bengaluru Urban", "Dakshina Kannada", "Hubballi-Dharwad", "Kalaburagi", "Mysuru", "Shivamogga", "Udupi"],
    "Kerala": ["Alappuzha", "Ernakulam", "Idukki", "Kannur", "Kollam", "Kottayam", "Kozhikode", "Thrissur", "Thiruvananthapuram", "Wayanad"],
    "Madhya Pradesh": ["Bhopal", "Gwalior", "Indore", "Jabalpur", "Rewa", "Sagar", "Satna", "Ujjain"],
    "Maharashtra": ["Ahmednagar", "Amravati", "Chhatrapati Sambhajinagar", "Kolhapur", "Mumbai", "Nagpur", "Nashik", "Pune", "Solapur", "Thane"],
    "Manipur": ["Bishnupur", "Churachandpur", "Imphal East", "Imphal West", "Thoubal"],
    "Meghalaya": ["East Khasi Hills", "Jaintia Hills", "Shillong", "Tura", "West Garo Hills"],
    "Mizoram": ["Aizawl", "Champhai", "Kolasib", "Lunglei"],
    "Nagaland": ["Dimapur", "Kohima", "Mokokchung", "Mon", "Tuensang"],
    "Odisha": ["Balasore", "Bhubaneswar", "Cuttack", "Ganjam", "Puri", "Rourkela", "Sambalpur"],
    "Punjab": ["Amritsar", "Bathinda", "Jalandhar", "Ludhiana", "Mohali", "Pathankot", "Patiala"],
    "Rajasthan": ["Ajmer", "Alwar", "Bikaner", "Jaipur", "Jaisalmer", "Jodhpur", "Kota", "Udaipur"],
    "Sikkim": ["Gangtok", "Gyalshing", "Mangan", "Namchi"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Erode", "Kanyakumari", "Madurai", "Salem", "Thanjavur", "Tiruchirappalli", "Vellore"],
    "Telangana": ["Adilabad", "Hyderabad", "Karimnagar", "Khammam", "Nizamabad", "Rangareddy", "Warangal"],
    "Tripura": ["Agartala", "Dharmanagar", "Gomati", "Udaipur"],
    "Uttar Pradesh": ["Agra", "Aligarh", "Ayodhya", "Bareilly", "Ghaziabad", "Gorakhpur", "Jhansi", "Kanpur", "Lucknow", "Mathura", "Meerut", "Noida", "Prayagraj", "Varanasi"],
    "Uttarakhand": ["Almora", "Chamoli", "Dehradun", "Haridwar", "Nainital", "Pauri Garhwal", "Rishikesh", "Udham Singh Nagar"],
    "West Bengal": ["Asansol", "Darjeeling", "Durgapur", "Howrah", "Jalpaiguri", "Kolkata", "Malda", "Siliguri"],
    "Andaman & Nicobar Islands": ["Nicobar", "North and Middle Andaman", "South Andaman"],
    "Chandigarh": ["Chandigarh"],
    "Dadra & Nagar Haveli and Daman & Diu": ["Dadra & Nagar Haveli", "Daman", "Diu"],
    "Delhi": ["Central Delhi", "East Delhi", "New Delhi", "North Delhi", "South Delhi", "West Delhi"],
    "Jammu & Kashmir": ["Anantnag", "Baramulla", "Jammu", "Kathua", "Srinagar", "Udhampur"],
    "Ladakh": ["Kargil", "Leh"],
    "Lakshadweep": ["Kavaratti"],
    "Puducherry": ["Karaikal", "Mahe", "Puducherry", "Yanam"],
}

# ---------------------------------------------------------
# State-Level Base Fares to Patna Gateway (Low, Medium, High)
# ---------------------------------------------------------
STATE_BASE_FARES = {
    # Neighboring states
    "Jharkhand":     {"low": (260, "Express Train (Sleeper / 2S)"), "medium": (720, "AC Chair Car / 3AC Train"), "high": (3400, "Private AC Cab / Flight")},
    "Uttar Pradesh": {"low": (320, "Express Train (Sleeper)"), "medium": (950, "3AC Express Train"), "high": (4200, "Direct Flight / 2AC Express")},
    "West Bengal":   {"low": (350, "Express Train (Sleeper)"), "medium": (1050, "3AC / Vande Bharat Express"), "high": (4600, "Direct Flight to Patna")},
    "Odisha":        {"low": (480, "Superfast Train (Sleeper)"), "medium": (1350, "3AC Superfast Express"), "high": (5200, "Direct Flight to Patna")},
    "Chhattisgarh":  {"low": (460, "Express Train (Sleeper)"), "medium": (1300, "3AC Express Train"), "high": (5400, "Flight to Patna")},
    # North & Central India
    "Delhi":         {"low": (520, "Superfast Train (Sleeper)"), "medium": (1550, "3AC Rajdhani / Tejas Express"), "high": (5500, "Direct Flight to Patna")},
    "Haryana":       {"low": (540, "Superfast Train (Sleeper)"), "medium": (1600, "3AC Express Train"), "high": (5600, "Direct Flight (via Delhi)")},
    "Punjab":        {"low": (600, "Superfast Train (Sleeper)"), "medium": (1750, "3AC Express Train"), "high": (6000, "Direct Flight to Patna")},
    "Chandigarh":    {"low": (580, "Express Train (Sleeper)"), "medium": (1700, "3AC Express Train"), "high": (5800, "Direct Flight to Patna")},
    "Uttarakhand":   {"low": (520, "Express Train (Sleeper)"), "medium": (1500, "3AC Express Train"), "high": (5600, "Flight to Patna")},
    "Himachal Pradesh": {"low": (650, "Bus + Express Train (Sleeper)"), "medium": (1850, "AC Bus + 3AC Train"), "high": (6400, "Flight to Patna")},
    "Jammu & Kashmir": {"low": (720, "Superfast Train (Sleeper)"), "medium": (2050, "3AC Express Train"), "high": (6800, "Flight to Patna")},
    "Ladakh":        {"low": (1100, "Transit + Express Train"), "medium": (2800, "Connecting Flight / 3AC"), "high": (8500, "Flight to Patna")},
    "Madhya Pradesh": {"low": (480, "Superfast Train (Sleeper)"), "medium": (1400, "3AC Express Train"), "high": (5400, "Flight to Patna")},
    "Rajasthan":     {"low": (580, "Superfast Train (Sleeper)"), "medium": (1700, "3AC Express Train"), "high": (5900, "Direct Flight to Patna")},
    # West India
    "Maharashtra":   {"low": (680, "Superfast Express Train (Sleeper)"), "medium": (1950, "3AC Superfast Express"), "high": (6200, "Direct Flight to Patna")},
    "Gujarat":       {"low": (660, "Superfast Express Train (Sleeper)"), "medium": (1900, "3AC Superfast Express"), "high": (6100, "Direct Flight to Patna")},
    "Goa":           {"low": (780, "Superfast Express Train (Sleeper)"), "medium": (2200, "3AC Superfast Express"), "high": (6800, "Direct / 1-Stop Flight to Patna")},
    "Dadra & Nagar Haveli and Daman & Diu": {"low": (680, "Express Train (Sleeper)"), "medium": (1950, "3AC Express Train"), "high": (6300, "Flight to Patna")},
    # South India
    "Telangana":     {"low": (680, "Superfast Express Train (Sleeper)"), "medium": (1950, "3AC Superfast Express"), "high": (6200, "Direct Flight to Patna")},
    "Andhra Pradesh": {"low": (700, "Superfast Express Train (Sleeper)"), "medium": (2000, "3AC Superfast Express"), "high": (6500, "Flight to Patna")},
    "Karnataka":     {"low": (780, "Superfast Express Train (Sleeper)"), "medium": (2250, "3AC Superfast Express"), "high": (6600, "Direct Flight to Patna")},
    "Tamil Nadu":    {"low": (790, "Superfast Express Train (Sleeper)"), "medium": (2300, "3AC Superfast Express"), "high": (6800, "Direct Flight to Patna")},
    "Kerala":        {"low": (850, "Superfast Express Train (Sleeper)"), "medium": (2450, "3AC Superfast Express"), "high": (7200, "Flight to Patna")},
    "Puducherry":    {"low": (800, "Express Train (Sleeper)"), "medium": (2300, "3AC Express Train"), "high": (6900, "Flight (via Chennai)")},
    # Northeast & Islands
    "Assam":         {"low": (500, "Express Train (Sleeper)"), "medium": (1450, "3AC Rajdhani / Express"), "high": (5200, "Direct Flight to Patna")},
    "Sikkim":        {"low": (480, "Shared Cab + Express Train"), "medium": (1350, "AC Cab + 3AC Train"), "high": (5400, "Flight (via Bagdogra)")},
    "Meghalaya":     {"low": (560, "Bus + Express Train"), "medium": (1600, "AC Bus + 3AC Train"), "high": (5600, "Flight (via Guwahati)")},
    "Tripura":       {"low": (680, "Express Train (Sleeper)"), "medium": (1950, "3AC Express Train"), "high": (6200, "Flight to Patna")},
    "Manipur":       {"low": (760, "Bus + Express Train"), "medium": (2100, "Connecting Transit / 3AC"), "high": (6500, "Flight to Patna")},
    "Mizoram":       {"low": (780, "Bus + Express Train"), "medium": (2150, "Connecting Transit / 3AC"), "high": (6700, "Flight to Patna")},
    "Nagaland":      {"low": (640, "Express Train (Sleeper)"), "medium": (1850, "3AC Express Train"), "high": (6100, "Flight to Patna")},
    "Arunachal Pradesh": {"low": (660, "Express Train (Sleeper)"), "medium": (1900, "3AC Express Train"), "high": (6300, "Flight to Patna")},
    "Andaman & Nicobar Islands": {"low": (3200, "Ship + Express Train"), "medium": (6500, "Economy Flight"), "high": (11500, "Premium Flight to Patna")},
    "Lakshadweep":   {"low": (3000, "Ship + Express Train"), "medium": (6200, "Flight via Kochi"), "high": (11000, "Premium Flight to Patna")},
}

# Bihar district distances to Patna (in approximate fare scale)
BIHAR_NEAR_PATNA = {"Patna", "Vaishali", "Saran", "Bhojpur", "Jehanabad", "Nalanda", "Arwal"}
BIHAR_MID_PATNA = {"Muzaffarpur", "Gaya", "Samastipur", "Begusarai", "Nawada", "Sheikhpura", "Lakhisarai", "Buxar", "Aurangabad", "Rohtas", "Darbhanga", "Siwan", "Gopalganj", "Sitamarhi", "Sheohar"}
# Rest of Bihar (Farther districts like Purnia, Katihar, Kishanganj, Bhagalpur, West Champaran, Kaimur, etc.)

def get_origin_to_patna_leg(district, state, budget_level):
    if state == "Bihar":
        if district == "Patna":
            return None
        if district in BIHAR_NEAR_PATNA:
            fares = {
                "low": (80, "Local Train / State Bus"),
                "medium": (240, "AC Deluxe Bus / Intercity"),
                "high": (1100, "Private AC Cab")
            }
        elif district in BIHAR_MID_PATNA:
            fares = {
                "low": (120, "Local Express Train / Bus"),
                "medium": (320, "AC Intercity Train / AC Bus"),
                "high": (1600, "Private AC Sedan Cab")
            }
        else:
            fares = {
                "low": (200, "Express Train (Sleeper / 2S)"),
                "medium": (550, "3AC Train / AC Volvo Bus"),
                "high": (2800, "Private AC SUV Cab")
            }
        fare, mode = fares[budget_level]
        return {"to": "Patna", "fare": fare, "mode": mode}
    else:
        state_info = STATE_BASE_FARES.get(state, {
            "low": (650, "Express Train (Sleeper)"),
            "medium": (1900, "3AC Express Train"),
            "high": (6000, "Direct Flight to Patna")
        })
        fare, mode = state_info[budget_level]
        return {"to": "Patna", "fare": fare, "mode": mode}

# ---------------------------------------------------------
# Intra-Bihar Weighted Graph (Tier-Specific Fares & Direct Routes!)
# Every edge has separate realistic fares for low, medium, and high budgets.
# Direct edge Patna -> Rajgir prevents unnecessary Nalanda stop!
# ---------------------------------------------------------
BIHAR_GRAPH = {
    "Patna": {
        "Bodh Gaya": {
            "low":    (150, "Express Train (Sleeper / 2S)"),
            "medium": (450, "AC Chair Car / AC Deluxe Bus"),
            "high":   (2600, "Private AC Sedan / SUV Cab"),
        },
        "Rajgir": {
            "low":    (120, "Direct Train / Non-AC Bus"),
            "medium": (350, "AC Intercity / AC Deluxe Bus"),
            "high":   (2200, "Private AC Sedan / SUV Cab"),
        },
        "Nalanda": {
            "low":    (110, "Local Train / State Bus"),
            "medium": (320, "AC Deluxe Bus / Intercity"),
            "high":   (1950, "Private AC Sedan Cab"),
        },
        "Pawapuri": {
            "low":    (115, "Direct Bus / Local Train"),
            "medium": (330, "AC Deluxe Bus"),
            "high":   (2000, "Private AC Sedan Cab"),
        },
        "Valmiki Nagar": {
            "low":    (260, "Express Train (Sleeper) + Local Auto"),
            "medium": (780, "3AC Train + Shared Cab"),
            "high":   (4800, "Private AC SUV (Direct)"),
        },
        "Sasaram": {
            "low":    (160, "Intercity Train / Non-AC Bus"),
            "medium": (480, "AC Express Train / AC Bus"),
            "high":   (3100, "Private AC Sedan Cab"),
        },
        "Kaimur": {
            "low":    (200, "Train to Bhabua Road + Bus"),
            "medium": (600, "AC Express + Local Cab"),
            "high":   (3700, "Private AC SUV Cab"),
        },
        "Vaishali": {
            "low":    (80, "State Bus / Shared Auto"),
            "medium": (260, "AC Bus / Shared Cab"),
            "high":   (1500, "Private AC Cab"),
        },
        "Sitamarhi": {
            "low":    (150, "Express Train / Non-AC Bus"),
            "medium": (440, "3AC Train / AC Deluxe Bus"),
            "high":   (2800, "Private AC Sedan Cab"),
        },
    },
    "Nalanda": {
        "Rajgir": {
            "low":    (40, "Direct Auto / Local Bus"),
            "medium": (180, "Shared AC Taxi / Reserved Auto"),
            "high":   (650, "Private AC Cab"),
        },
        "Pawapuri": {
            "low":    (50, "Direct Auto / Bus"),
            "medium": (200, "Shared AC Taxi"),
            "high":   (750, "Private AC Cab"),
        },
        "Bodh Gaya": {
            "low":    (130, "State Bus / Local Train"),
            "medium": (380, "AC Deluxe Bus"),
            "high":   (2100, "Private AC Cab"),
        },
    },
    "Rajgir": {
        "Nalanda": {
            "low":    (40, "Direct Auto / Local Bus"),
            "medium": (180, "Shared AC Taxi"),
            "high":   (650, "Private AC Cab"),
        },
        "Pawapuri": {
            "low":    (55, "Direct Auto / Bus"),
            "medium": (220, "Shared AC Taxi"),
            "high":   (800, "Private AC Cab"),
        },
        "Bodh Gaya": {
            "low":    (110, "Direct State Bus"),
            "medium": (340, "AC Deluxe Bus"),
            "high":   (1900, "Private AC Cab"),
        },
    },
    "Gaya": {
        "Bodh Gaya": {
            "low":    (40, "Direct Auto / E-Rickshaw"),
            "medium": (180, "AC App Cab"),
            "high":   (550, "Private AC Sedan"),
        },
        "Rajgir": {
            "low":    (100, "Direct Train / Bus"),
            "medium": (320, "AC Bus / Intercity"),
            "high":   (1850, "Private AC Cab"),
        },
    },
    "Sasaram": {
        "Kaimur": {
            "low":    (70, "Direct Bus / Shared Jeep"),
            "medium": (250, "Shared AC Cab"),
            "high":   (1100, "Private AC SUV"),
        },
    },
    "Rohtas": {
        "Sasaram": {
            "low":    (40, "Local Auto / Bus"),
            "medium": (160, "AC Cab"),
            "high":   (550, "Private AC Car"),
        },
    },
    "West Champaran": {
        "Valmiki Nagar": {
            "low":    (90, "Local Bus / Shared Auto"),
            "medium": (300, "AC Shared Cab"),
            "high":   (1400, "Private AC SUV"),
        },
    },
}

# Make Bihar local edges bidirectional so Dijkstra works seamlessly in both directions
def build_bidirectional_graph():
    g = {}
    for u, neighbors in BIHAR_GRAPH.items():
        g.setdefault(u, {})
        for v, data in neighbors.items():
            g[u][v] = data
            g.setdefault(v, {})
            if u not in g[v]:
                g[v][u] = data
    return g

FULL_BIHAR_GRAPH = build_bidirectional_graph()

def calculate_dijkstra_route(origin_district, origin_state, destination, budget_level):
    """Runs Dijkstra's shortest path algorithm using budget-specific edge weights."""
    budget_level = budget_level.lower()
    if budget_level not in ("low", "medium", "high"):
        budget_level = "low"

    # Case 1: User is already in the exact destination city (e.g., Patna -> Patna)
    if origin_state == "Bihar" and origin_district.lower() == destination.lower():
        local_modes = {
            "low":    (100, "Local Auto / City Bus (Sightseeing)"),
            "medium": (400, "AC App Cab / City Taxi"),
            "high":   (1800, "Private Full-Day AC Car"),
        }
        fare, mode = local_modes[budget_level]
        return {
            "steps": [{"place": destination, "mode": mode, "fare": fare}],
            "total_fare": fare
        }

    # Build a temporary graph that connects the user's starting point into the Bihar graph
    start_node = f"{origin_district}, {origin_state}"
    graph = {node: dict(edges) for node, edges in FULL_BIHAR_GRAPH.items()}
    graph.setdefault(start_node, {})

    # Direct connection if user's Bihar district is already a node in our graph (e.g. Nalanda -> Rajgir, Gaya -> Bodh Gaya)
    if origin_state == "Bihar" and origin_district in FULL_BIHAR_GRAPH:
        for neighbor, edge_data in FULL_BIHAR_GRAPH[origin_district].items():
            graph[start_node][neighbor] = edge_data

    # Connect via Patna Gateway if not already starting from Patna
    patna_leg = get_origin_to_patna_leg(origin_district, origin_state, budget_level)
    if patna_leg:
        graph[start_node]["Patna"] = {
            budget_level: (patna_leg["fare"], patna_leg["mode"])
        }
    else:
        # Starting directly from Patna
        start_node = "Patna"

    # Standard Dijkstra's algorithm using min-heap (heapq)
    pq = [(0, start_node, [])]
    visited = {}

    while pq:
        cost, current, path = heapq.heappop(pq)
        if current in visited and visited[current] <= cost:
            continue
        visited[current] = cost

        if current == destination:
            return {"steps": path, "total_fare": cost}

        for neighbor, tier_map in graph.get(current, {}).items():
            if budget_level in tier_map:
                edge_fare, edge_mode = tier_map[budget_level]
            else:
                edge_fare, edge_mode = list(tier_map.values())[0]
            new_cost = cost + edge_fare
            if neighbor not in visited or new_cost < visited[neighbor]:
                new_path = path + [{"place": neighbor, "mode": edge_mode, "fare": edge_fare}]
                heapq.heappush(pq, (new_cost, neighbor, new_path))

    # Fallback direct route via Patna if anything unexpected happens
    fallback_fare = patna_leg["fare"] if patna_leg else 150
    fallback_mode = patna_leg["mode"] if patna_leg else "Direct Bus / Train"
    return {
        "steps": [{"place": destination, "mode": fallback_mode, "fare": fallback_fare}],
        "total_fare": fallback_fare
    }

# ---------------------------------------------------------
# Day-by-Day Structured Itineraries for 2–3 Day Circuits
# ---------------------------------------------------------
CIRCUIT_ITINERARIES = {
    "buddhist-heritage": [
        {
            "day": "Day 1",
            "title": "Bodh Gaya – Land of Enlightenment",
            "places": "Mahabodhi Temple, Sacred Bodhi Tree, 80ft Great Buddha Statue & International Monasteries",
            "stay": "Overnight Stay in Bodh Gaya",
            "tip": "Attend the peaceful evening prayer bells at Mahabodhi Temple."
        },
        {
            "day": "Day 2",
            "title": "Nalanda & Pawapuri – Ancient Wisdom",
            "places": "Ancient Nalanda University Ruins, Archaeological Museum, Hiuen Tsang Hall & Pawapuri Jal Mandir",
            "stay": "Overnight Stay in Rajgir",
            "tip": "Visit Nalanda in the morning for pleasant sunlight and great photos."
        },
        {
            "day": "Day 3",
            "title": "Rajgir – Hills, Glass Bridge & Ropeway",
            "places": "Rajgir Glass Bridge, Nature & Zoo Safari, Vishwa Shanti Stupa Ropeway & Brahmakund Hot Springs",
            "stay": "Evening Return Journey",
            "tip": "Book Glass Bridge & Zoo Safari tickets online a day before."
        }
    ],
    "eco-wildlife": [
        {
            "day": "Day 1",
            "title": "Valmiki Tiger Reserve – Jungle Safari",
            "places": "Open Jeep Tiger Safari, Forest Watchtower, Valmiki Ashram & Dense Sal Forest Trail",
            "stay": "Overnight Stay at Forest Eco-Resort, Valmiki Nagar",
            "tip": "Early morning safari gives the best chance to spot tigers and deer."
        },
        {
            "day": "Day 2",
            "title": "Triveni Sangam & River Nature Walk",
            "places": "Gandak Barrage Viewpoint, Triveni Sangam Boating, Bird Watching & Eco-Park",
            "stay": "Evening Return Journey",
            "tip": "Carry binoculars and comfortable walking shoes for the nature trail."
        }
    ],
    "forts-waterfalls": [
        {
            "day": "Day 1",
            "title": "Sasaram – Royal Heritage & Forts",
            "places": "Sher Shah Suri Tomb (Lake Monument), Hasan Shah Suri Tomb & Rohtasgarh Fort Views",
            "stay": "Overnight Stay in Sasaram",
            "tip": "Sunset views around the lake at Sher Shah Suri Tomb look amazing."
        },
        {
            "day": "Day 2",
            "title": "Kaimur Hills – Waterfalls & Hanging Bridge",
            "places": "Telhar Kund Waterfall, Tutla Bhawani Valley Waterfall, Hanging Bridge & Kaimur Hills",
            "stay": "Evening Return Journey",
            "tip": "Best experienced with fresh flowing waterfalls between August and February."
        }
    ],
    "ramayana-spiritual": [
        {
            "day": "Day 1",
            "title": "Sitamarhi – Sacred Birthplace of Mata Sita",
            "places": "Janaki Mandir, Punaura Dham, Haleshwar Sthan & Evening Temple Aarti",
            "stay": "Overnight Stay in Sitamarhi / Muzaffarpur",
            "tip": "Try famous local sweets like Balushahi near Janaki Mandir."
        },
        {
            "day": "Day 2",
            "title": "Vaishali & Takht Sri Patna Sahib",
            "places": "Ashoka Pillar, Buddha Relic Stupa, World Peace Pagoda (Vaishali) & Patna Sahib Gurudwara",
            "stay": "Evening Return Journey",
            "tip": "Enjoy langar prasad at Takht Sri Patna Sahib before wrapping up."
        }
    ],
    "patna-rajgir-weekend": [
        {
            "day": "Day 1",
            "title": "Patna – Heritage, Museums & Ganga Evening",
            "places": "Bihar Museum, Historic Golghar, Sabhyata Dwar & JP Ganga Path (Marine Drive) Sunset",
            "stay": "Overnight Stay in Patna",
            "tip": "Don't miss hot Litti Chokha near Marine Drive in the evening."
        },
        {
            "day": "Day 2",
            "title": "Direct Trip to Rajgir – Adventure & Hills",
            "places": "Direct morning travel to Rajgir: Glass Bridge, Zoo Safari, Ropeway & Vishwa Shanti Stupa",
            "stay": "Evening Return Journey",
            "tip": "Start by 7:00 AM from Patna to cover all Rajgir attractions comfortably."
        }
    ]
}

BUDGET_LABELS = {
    "low": {
        "title": "Low Budget",
        "subtitle": "Pocket-Friendly",
        "color": "emerald",
        "stay_desc": "Clean Budget Hotels / Dharamshala",
        "food_desc": "Local Thalis & Street Food",
        "transport_desc": "Sleeper Trains, Non-AC Buses & Shared Autos",
    },
    "medium": {
        "title": "Medium Budget",
        "subtitle": "Comfort",
        "color": "blue",
        "stay_desc": "3-Star Comfort AC Hotels",
        "food_desc": "Family Restaurants & Cafes",
        "transport_desc": "3AC Trains, AC Deluxe Buses & Shared AC Cabs",
    },
    "high": {
        "title": "High Budget",
        "subtitle": "Luxury",
        "color": "amber",
        "stay_desc": "4/5-Star Luxury Hotels & Resorts",
        "food_desc": "Fine Dining & Resort Buffets",
        "transport_desc": "Direct Flights & Private AC Sedan / SUV Cabs",
    },
}

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ---------------------------------------------------------
# Routes
# ---------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/setup", methods=["GET", "POST"])
def user_details():
    if request.method == "POST":
        name = request.form.get("name", "Traveler").strip() or "Traveler"
        state = request.form.get("state", "Bihar").strip() or "Bihar"
        district = request.form.get("district", "Patna").strip() or "Patna"
        session["user_name"] = name
        session["origin_state"] = state
        session["origin_district"] = district
        return redirect(url_for("trips"))

    return render_template(
        "user_details.html",
        states_districts=INDIA_STATES_DISTRICTS,
        saved_name=session.get("user_name", ""),
        saved_state=session.get("origin_state", ""),
        saved_district=session.get("origin_district", "")
    )

@app.route("/trips")
def trips():
    user_name = session.get("user_name", "Traveler")
    origin_district = session.get("origin_district", "Patna")
    origin_state = session.get("origin_state", "Bihar")

    conn = get_db_connection()
    destinations = conn.execute("SELECT * FROM destinations").fetchall()
    conn.close()

    return render_template(
        "trips.html",
        user_name=user_name,
        origin_district=origin_district,
        origin_state=origin_state,
        destinations=destinations
    )

@app.route("/budget/<dest_name>")
def budget_select(dest_name):
    origin_district = session.get("origin_district", "Patna")
    origin_state = session.get("origin_state", "Bihar")

    conn = get_db_connection()
    dest = conn.execute("SELECT * FROM destinations WHERE name = ?", (dest_name,)).fetchone()
    conn.close()

    if not dest:
        return redirect(url_for("trips"))

    return render_template(
        "budget_select.html",
        dest=dest,
        origin_district=origin_district,
        origin_state=origin_state
    )

@app.route("/calculate")
def calculate():
    origin_district = request.args.get("district") or session.get("origin_district", "Patna")
    origin_state = request.args.get("state") or session.get("origin_state", "Bihar")
    dest_name = request.args.get("dest", "Bodh Gaya")
    budget_level = request.args.get("budget", "low").lower()
    if budget_level not in ("low", "medium", "high"):
        budget_level = "low"

    conn = get_db_connection()
    dest = conn.execute("SELECT * FROM destinations WHERE name = ?", (dest_name,)).fetchone()
    conn.close()

    if not dest:
        return redirect(url_for("trips"))

    route_result = calculate_dijkstra_route(origin_district, origin_state, dest["name"], budget_level)
    travel_fare = route_result["total_fare"]
    food_cost = dest[f"food_{budget_level}"]
    hotel_cost = dest[f"hotel_{budget_level}"]
    total_cost = travel_fare + food_cost + hotel_cost

    return render_template(
        "result.html",
        dest=dest,
        origin_district=origin_district,
        origin_state=origin_state,
        budget_level=budget_level,
        budget_meta=BUDGET_LABELS[budget_level],
        steps=route_result["steps"],
        travel_fare=travel_fare,
        food_cost=food_cost,
        hotel_cost=hotel_cost,
        total_cost=total_cost,
        user_name=session.get("user_name", "Traveler")
    )

@app.route("/circuits")
def circuits():
    origin_district = session.get("origin_district", "Patna")
    origin_state = session.get("origin_state", "Bihar")
    user_name = session.get("user_name", "Traveler")

    conn = get_db_connection()
    all_circuits = conn.execute("SELECT * FROM circuits").fetchall()
    conn.close()

    circuit_cards = []
    for c in all_circuits:
        stops_list = [s.strip() for s in c["stops"].split(",")]
        circuit_cards.append({
            "slug": c["slug"],
            "name": c["name"],
            "duration": c["duration"],
            "days": c["days"],
            "nights": c["nights"],
            "badge": c["badge"],
            "summary": c["summary"],
            "stops": stops_list,
            "photo_jpg": c["photo_jpg"],
            "photo_svg": c["photo_svg"],
            "itinerary": CIRCUIT_ITINERARIES.get(c["slug"], [])
        })

    return render_template(
        "circuits.html",
        circuits=circuit_cards,
        origin_district=origin_district,
        origin_state=origin_state,
        user_name=user_name
    )

@app.route("/circuit-budget/<slug>")
def circuit_budget(slug):
    origin_district = session.get("origin_district", "Patna")
    origin_state = session.get("origin_state", "Bihar")

    conn = get_db_connection()
    circuit = conn.execute("SELECT * FROM circuits WHERE slug = ?", (slug,)).fetchone()
    conn.close()

    if not circuit:
        return redirect(url_for("circuits"))

    stops_list = [s.strip() for s in circuit["stops"].split(",")]
    return render_template(
        "circuit_budget.html",
        circuit=circuit,
        stops=stops_list,
        origin_district=origin_district,
        origin_state=origin_state
    )

@app.route("/circuit-result/<slug>")
def circuit_result(slug):
    origin_district = session.get("origin_district", "Patna")
    origin_state = session.get("origin_state", "Bihar")
    budget_level = request.args.get("budget", "low").lower()
    if budget_level not in ("low", "medium", "high"):
        budget_level = "low"

    conn = get_db_connection()
    circuit = conn.execute("SELECT * FROM circuits WHERE slug = ?", (slug,)).fetchone()
    conn.close()

    if not circuit:
        return redirect(url_for("circuits"))

    stops_list = [s.strip() for s in circuit["stops"].split(",")]
    first_stop = stops_list[0]

    # Route from user's home city to the first stop of the circuit
    entry_route = calculate_dijkstra_route(origin_district, origin_state, first_stop, budget_level)
    entry_fare = entry_route["total_fare"]
    local_circuit_fare = circuit[f"local_fare_{budget_level}"]

    # Multi-day food & multi-night hotel calculation
    daily_food = {"low": 300, "medium": 750, "high": 1650}[budget_level]
    nightly_hotel = {"low": 550, "medium": 1500, "high": 4200}[budget_level]

    total_food = daily_food * circuit["days"]
    total_hotel = nightly_hotel * circuit["nights"]
    total_travel = entry_fare + local_circuit_fare
    grand_total = total_travel + total_food + total_hotel

    return render_template(
        "circuit_result.html",
        circuit=circuit,
        stops=stops_list,
        itinerary=CIRCUIT_ITINERARIES.get(slug, []),
        origin_district=origin_district,
        origin_state=origin_state,
        budget_level=budget_level,
        budget_meta=BUDGET_LABELS[budget_level],
        entry_steps=entry_route["steps"],
        entry_fare=entry_fare,
        local_circuit_fare=local_circuit_fare,
        total_travel=total_travel,
        total_food=total_food,
        total_hotel=total_hotel,
        grand_total=grand_total,
        user_name=session.get("user_name", "Traveler")
    )

if __name__ == "__main__":
    app.run(debug=True)
