import heapq
import math
import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session
from init_db import init_database, DB_PATH

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "bihar_tourgenie_pro_secret_2026")

if not os.path.exists(DB_PATH):
    init_database()

# =========================================================
# 1. ALL INDIAN STATES & MAJOR DISTRICTS
# =========================================================
INDIA_STATES_DISTRICTS = {
    "Bihar": [
        "Patna", "Nalanda", "Rajgir", "Gaya", "Bodh Gaya", "Bhagalpur", "Muzaffarpur",
        "Darbhanga", "Purnia", "Rohtas (Sasaram)", "Kaimur (Bhabua)", "West Champaran (Bettiah)",
        "East Champaran (Motihari)", "Vaishali (Hajipur)", "Sitamarhi", "Begusarai", "Bhojpur (Ara)",
        "Buxar", "Saran (Chhapra)", "Siwan", "Gopalganj", "Samastipur", "Madhubani", "Katihar",
        "Munger", "Nawada", "Aurangabad", "Jehanabad", "Arwal", "Jamui", "Lakhisarai", "Sheikhpura",
        "Banka", "Khagaria", "Saharsa", "Madhepura", "Supaul", "Araria", "Kishanganj", "Sheohar"
    ],
    "Uttar Pradesh": [
        "Varanasi (Banaras)", "Lucknow", "Prayagraj (Allahabad)", "Gorakhpur", "Kanpur", "Agra",
        "Noida", "Ghaziabad", "Ayodhya", "Mirzapur", "Ghazipur", "Ballia", "Jaunpur", "Azamgarh",
        "Deoria", "Jhansi", "Meerut", "Bareilly", "Aligarh", "Mathura", "Moradabad", "Saharanpur"
    ],
    "Jharkhand": [
        "Ranchi", "Dhanbad", "Jamshedpur", "Bokaro", "Deoghar", "Hazaribagh", "Giridih",
        "Koderma", "Daltonganj", "Dumka", "Chaibasa", "Ramgarh"
    ],
    "West Bengal": [
        "Kolkata", "Howrah", "Siliguri", "Asansol", "Durgapur", "Darjeeling", "Malda",
        "Bardhaman", "Kharagpur", "Murshidabad", "Jalpaiguri", "Haldia"
    ],
    "Delhi": ["New Delhi", "Central Delhi", "South Delhi", "East Delhi", "North Delhi", "West Delhi", "Dwarka"],
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik", "Thane", "Aurangabad", "Solapur", "Kolhapur"],
    "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Ajmer", "Bikaner", "Alwar", "Jaisalmer"],
    "Madhya Pradesh": ["Bhopal", "Indore", "Jabalpur", "Gwalior", "Ujjain", "Rewa", "Satna", "Sagar"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Gandhinagar", "Bhavnagar", "Jamnagar"],
    "Karnataka": ["Bengaluru", "Mysuru", "Mangaluru", "Hubballi", "Belagavi", "Kalaburagi"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem", "Vellore"],
    "Telangana": ["Hyderabad", "Warangal", "Nizamabad", "Karimnagar", "Khammam"],
    "Andhra Pradesh": ["Visakhapatnam", "Vijayawada", "Tirupati", "Guntur", "Kurnool", "Nellore"],
    "Odisha": ["Bhubaneswar", "Cuttack", "Puri", "Rourkela", "Sambalpur", "Berhampur", "Balasore"],
    "Chhattisgarh": ["Raipur", "Bilaspur", "Durg", "Bhilai", "Korba", "Ambikapur", "Jagdalpur"],
    "Punjab": ["Amritsar", "Ludhiana", "Chandigarh", "Jalandhar", "Patiala", "Bathinda"],
    "Haryana": ["Gurugram", "Faridabad", "Panipat", "Ambala", "Karnal", "Hisar", "Rohtak"],
    "Uttarakhand": ["Dehradun", "Haridwar", "Rishikesh", "Nainital", "Haldwani", "Roorkee"],
    "Himachal Pradesh": ["Shimla", "Manali", "Dharamshala", "Mandi", "Solan", "Kullu"],
    "Assam": ["Guwahati", "Silchar", "Dibrugarh", "Jorhat", "Tezpur", "Nagaon"],
    "Kerala": ["Kochi", "Thiruvananthapuram", "Kozhikode", "Thrissur", "Kollam"],
    "Goa": ["Panaji", "Margao", "Vasco da Gama", "Mapusa"],
    "Jammu & Kashmir": ["Srinagar", "Jammu", "Anantnag", "Udhampur", "Kathua"],
    "Chandigarh": ["Chandigarh"],
    "Tripura": ["Agartala", "Udaipur"],
    "Meghalaya": ["Shillong", "Tura"],
    "Manipur": ["Imphal", "Churachandpur"],
    "Nagaland": ["Kohima", "Dimapur"],
    "Arunachal Pradesh": ["Itanagar", "Tawang", "Pasighat"],
    "Sikkim": ["Gangtok", "Namchi"],
    "Mizoram": ["Aizawl", "Lunglei"],
    "Puducherry": ["Puducherry", "Karaikal"],
    "Ladakh": ["Leh", "Kargil"],
    "Andaman & Nicobar": ["Port Blair"],
    "Dadra & Nagar Haveli and Daman & Diu": ["Daman", "Silvassa"],
    "Lakshadweep": ["Kavaratti"],
}

# =========================================================
# 2. REAL GEOGRAPHIC COORDINATES (LAT, LON) FOR ACCURATE KM
# =========================================================
CITY_COORDS = {
    # Bihar Cities & Tourist Spots
    "Patna": (25.5941, 85.1376),
    "Nalanda": (25.1357, 85.4439),
    "Rajgir": (25.0289, 85.4202),
    "Pawapuri": (25.0933, 85.5370),
    "Gaya": (24.7914, 85.0002),
    "Bodh Gaya": (24.6961, 84.9870),
    "Bhagalpur": (25.2425, 86.9842),
    "Muzaffarpur": (26.1197, 85.3910),
    "Darbhanga": (26.1542, 85.8918),
    "Purnia": (25.7771, 87.4753),
    "Rohtas (Sasaram)": (24.9490, 84.0314),
    "Sasaram": (24.9490, 84.0314),
    "Kaimur (Bhabua)": (25.0405, 83.6075),
    "Kaimur": (24.9180, 83.5200),
    "West Champaran (Bettiah)": (26.8028, 84.5026),
    "Valmiki Nagar": (27.4368, 83.9130),
    "East Champaran (Motihari)": (26.6470, 84.9189),
    "Vaishali (Hajipur)": (25.6892, 85.2094),
    "Vaishali": (25.9866, 85.1286),
    "Sitamarhi": (26.5887, 85.5013),
    "Begusarai": (25.4182, 86.1272),
    "Bhojpur (Ara)": (25.5560, 84.6603),
    "Ara": (25.5560, 84.6603),
    "Buxar": (25.5647, 83.9777),
    "Saran (Chhapra)": (25.7811, 84.7543),
    "Siwan": (26.2196, 84.3567),
    "Gopalganj": (26.4673, 84.4426),
    "Samastipur": (25.8629, 85.7810),
    "Madhubani": (26.3537, 86.0717),
    "Katihar": (25.5394, 87.5719),
    "Munger": (25.3708, 86.4734),
    "Nawada": (24.8867, 85.5432),
    "Aurangabad": (24.7520, 84.3742),
    "Jehanabad": (25.2124, 84.9888),
    "Arwal": (25.2496, 84.6775),
    "Jamui": (24.9195, 86.2249),
    "Lakhisarai": (25.1726, 86.0913),
    "Sheikhpura": (25.1408, 85.8454),
    "Banka": (24.8884, 86.9228),
    "Khagaria": (25.5042, 86.4728),
    "Saharsa": (25.8835, 86.6006),
    "Madhepura": (25.9224, 86.7924),
    "Supaul": (26.1235, 86.6050),
    "Araria": (26.1476, 87.4561),
    "Kishanganj": (26.0917, 87.9383),
    "Sheohar": (26.5162, 85.2932),

    # Uttar Pradesh
    "Varanasi (Banaras)": (25.3176, 82.9739),
    "Lucknow": (26.8467, 80.9462),
    "Prayagraj (Allahabad)": (25.4358, 81.8463),
    "Gorakhpur": (26.7606, 83.3732),
    "Kanpur": (26.4499, 80.3319),
    "Agra": (27.1767, 78.0081),
    "Noida": (28.5355, 77.3910),
    "Ghaziabad": (28.6692, 77.4538),
    "Ayodhya": (26.7922, 82.1998),
    "Mirzapur": (25.1337, 82.5644),
    "Ghazipur": (25.5878, 83.5783),
    "Ballia": (25.7604, 84.1487),
    "Jaunpur": (25.7464, 82.6837),
    "Azamgarh": (26.0739, 83.1859),
    "Deoria": (26.5024, 83.7791),
    "Jhansi": (25.4484, 78.5685),
    "Meerut": (28.9845, 77.7064),
    "Bareilly": (28.3670, 79.4304),
    "Aligarh": (27.8974, 78.0880),
    "Mathura": (27.4924, 77.6737),
    "Moradabad": (28.8386, 78.7733),
    "Saharanpur": (29.9680, 77.5552),

    # Jharkhand & West Bengal
    "Ranchi": (23.3441, 85.3096),
    "Dhanbad": (23.7957, 86.4304),
    "Jamshedpur": (22.8046, 86.2029),
    "Bokaro": (23.6693, 86.1511),
    "Deoghar": (24.4852, 86.6948),
    "Hazaribagh": (23.9925, 85.3637),
    "Kolkata": (22.5726, 88.3639),
    "Howrah": (22.5958, 88.2636),
    "Siliguri": (26.7271, 88.3953),
    "Asansol": (23.6739, 86.9524),
    "Durgapur": (23.5204, 87.3119),
    "Darjeeling": (27.0410, 88.2663),

    # Major Metros & State Capitals
    "New Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
    "Nagpur": (21.1458, 79.0882),
    "Jaipur": (26.9124, 75.7873),
    "Jodhpur": (26.2389, 73.0243),
    "Udaipur": (24.5854, 73.7125),
    "Bhopal": (23.2599, 77.4126),
    "Indore": (22.7196, 75.8577),
    "Jabalpur": (23.1815, 79.9864),
    "Ahmedabad": (23.0225, 72.5714),
    "Surat": (21.1702, 72.8311),
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Hyderabad": (17.3850, 78.4867),
    "Visakhapatnam": (17.6868, 83.2185),
    "Bhubaneswar": (20.2961, 85.8245),
    "Raipur": (21.2514, 81.6296),
    "Chandigarh": (30.7333, 76.7794),
    "Amritsar": (31.6340, 74.8723),
    "Gurugram": (28.4595, 77.0266),
    "Dehradun": (30.3165, 78.0322),
    "Shimla": (31.1048, 77.1734),
    "Guwahati": (26.1445, 91.7362),
    "Kochi": (9.9312, 76.2673),
    "Panaji": (15.4909, 73.8278),
    "Srinagar": (34.0837, 74.7973),
    "Jammu": (32.7266, 74.8570),
    "Shillong": (25.5788, 91.8933),
    "Gangtok": (27.3389, 88.6065),
}

STATE_FALLBACK_COORDS = {
    "Bihar": (25.5941, 85.1376),
    "Uttar Pradesh": (26.8467, 80.9462),
    "Jharkhand": (23.3441, 85.3096),
    "West Bengal": (22.5726, 88.3639),
    "Delhi": (28.6139, 77.2090),
    "Maharashtra": (19.0760, 72.8777),
    "Rajasthan": (26.9124, 75.7873),
    "Madhya Pradesh": (23.2599, 77.4126),
    "Gujarat": (23.0225, 72.5714),
    "Karnataka": (12.9716, 77.5946),
    "Tamil Nadu": (13.0827, 80.2707),
    "Telangana": (17.3850, 78.4867),
    "Andhra Pradesh": (16.5062, 80.6480),
    "Odisha": (20.2961, 85.8245),
    "Chhattisgarh": (21.2514, 81.6296),
    "Punjab": (30.9010, 75.8573),
    "Haryana": (29.0588, 76.0856),
    "Uttarakhand": (30.3165, 78.0322),
    "Himachal Pradesh": (31.1048, 77.1734),
    "Assam": (26.1445, 91.7362),
    "Kerala": (9.9312, 76.2673),
    "Goa": (15.4909, 73.8278),
    "Jammu & Kashmir": (32.7266, 74.8570),
    "Chandigarh": (30.7333, 76.7794),
    "Tripura": (23.8315, 91.2868),
    "Meghalaya": (25.5788, 91.8933),
    "Manipur": (24.8170, 93.9368),
    "Nagaland": (25.6751, 94.1086),
    "Arunachal Pradesh": (27.0844, 93.6053),
    "Sikkim": (27.3389, 88.6065),
    "Mizoram": (23.7271, 92.7176),
    "Puducherry": (11.9416, 79.8083),
    "Ladakh": (34.1526, 77.5771),
    "Andaman & Nicobar": (11.6234, 92.7265),
    "Dadra & Nagar Haveli and Daman & Diu": (20.3974, 72.8328),
    "Lakshadweep": (10.5667, 72.6417),
}

# Verified Real Highway/Rail Distances inside Bihar (Dijkstra Graph)
BIHAR_GRAPH = {
    "Patna": {
        "Rajgir": 102, "Nalanda": 90, "Pawapuri": 98, "Bodh Gaya": 118,
        "Vaishali": 58, "Sitamarhi": 135, "Sasaram": 154, "Kaimur": 198,
        "Valmiki Nagar": 295, "Buxar": 122, "Ara": 52, "Gaya": 105
    },
    "Rajgir": {"Patna": 102, "Nalanda": 15, "Pawapuri": 24, "Bodh Gaya": 78, "Gaya": 68},
    "Nalanda": {"Patna": 90, "Rajgir": 15, "Pawapuri": 26, "Bodh Gaya": 92},
    "Pawapuri": {"Patna": 98, "Nalanda": 26, "Rajgir": 24, "Bodh Gaya": 95},
    "Bodh Gaya": {"Patna": 118, "Gaya": 13, "Rajgir": 78, "Nalanda": 92, "Sasaram": 112, "Pawapuri": 95},
    "Gaya": {"Patna": 105, "Bodh Gaya": 13, "Rajgir": 68, "Sasaram": 108},
    "Vaishali": {"Patna": 58, "Sitamarhi": 96, "Valmiki Nagar": 242},
    "Sitamarhi": {"Patna": 135, "Vaishali": 96, "Valmiki Nagar": 215},
    "Sasaram": {"Patna": 154, "Kaimur": 62, "Bodh Gaya": 112, "Gaya": 108, "Buxar": 110},
    "Kaimur": {"Sasaram": 62, "Patna": 198, "Buxar": 84},
    "Valmiki Nagar": {"Patna": 295, "Vaishali": 242, "Sitamarhi": 215},
    "Buxar": {"Patna": 122, "Ara": 70, "Sasaram": 110, "Kaimur": 84},
    "Ara": {"Patna": 52, "Buxar": 70},
}

# Verified Corridor Waypoints (Where is My Train style junctions for popular out-of-state routes)
POPULAR_CORRIDORS = {
    ("Varanasi (Banaras)", "Patna"): [
        ("Varanasi Jn (Banaras)", 0, "Origin"),
        ("Pt. Deen Dayal Upadhyaya Jn", 18, "Major Rail Junction"),
        ("Buxar", 134, "Bihar Border Entry"),
        ("Ara Junction", 203, "Bhojpur Transit"),
        ("Patna Junction", 252, "Bihar Capital Hub"),
    ],
    ("Varanasi (Banaras)", "Sasaram"): [
        ("Varanasi Jn (Banaras)", 0, "Origin"),
        ("Pt. Deen Dayal Upadhyaya Jn", 18, "Rail Junction"),
        ("Kaimur (Bhabua Road)", 72, "Bihar Entry"),
        ("Sasaram Junction", 122, "Destination Hub"),
    ],
    ("Varanasi (Banaras)", "Bodh Gaya"): [
        ("Varanasi Jn (Banaras)", 0, "Origin"),
        ("Pt. Deen Dayal Upadhyaya Jn", 18, "Major Rail Junction"),
        ("Sasaram Junction", 122, "Rohtas Stop"),
        ("Gaya Junction", 230, "Railhead for Bodh Gaya"),
        ("Bodh Gaya", 243, "Destination"),
    ],
    ("Lucknow", "Patna"): [
        ("Lucknow Charbagh", 0, "Origin"),
        ("Ayodhya / Sultanpur", 142, "Highway / Rail Corridor"),
        ("Varanasi Jn", 302, "Eastern UP Junction"),
        ("Buxar", 436, "Bihar Entry"),
        ("Patna Junction", 554, "Bihar Capital Hub"),
    ],
    ("Prayagraj (Allahabad)", "Patna"): [
        ("Prayagraj Junction", 0, "Origin"),
        ("Varanasi / DDU Jn", 142, "Major Junction"),
        ("Buxar", 258, "Bihar Entry"),
        ("Patna Junction", 376, "Bihar Capital Hub"),
    ],
    ("Gorakhpur", "Patna"): [
        ("Gorakhpur Junction", 0, "Origin"),
        ("Siwan Junction", 124, "Bihar Entry"),
        ("Chhapra Junction", 185, "Saran Hub"),
        ("Patna Junction", 268, "Bihar Capital Hub"),
    ],
    ("New Delhi", "Patna"): [
        ("New Delhi Railway Station", 0, "Origin"),
        ("Kanpur Central", 440, "UP Trunk Route"),
        ("Prayagraj Junction", 635, "Sangam Junction"),
        ("Pt. Deen Dayal Upadhyaya Jn", 788, "Eastern Gateway"),
        ("Patna Junction", 1002, "Bihar Capital Hub"),
    ],
    ("Kolkata", "Patna"): [
        ("Howrah / Kolkata", 0, "Origin"),
        ("Asansol Junction", 204, "Bengal Border"),
        ("Jasidih / Kiul Jn", 412, "Bihar Rail Corridor"),
        ("Patna Junction", 535, "Bihar Capital Hub"),
    ],
    ("Ranchi", "Patna"): [
        ("Ranchi", 0, "Origin"),
        ("Hazaribagh", 95, "NH-33 / NH-20"),
        ("Koderma", 162, "Jharkhand-Bihar Border"),
        ("Nawada / Gaya", 232, "Magadh Corridor"),
        ("Patna", 328, "Bihar Capital Hub"),
    ],
}

def haversine_road_km(city_a, state_a, city_b):
    coord_a = CITY_COORDS.get(city_a) or STATE_FALLBACK_COORDS.get(state_a, (25.5941, 85.1376))
    coord_b = CITY_COORDS.get(city_b, (25.5941, 85.1376))
    lat1, lon1 = map(math.radians, coord_a)
    lat2, lon2 = map(math.radians, coord_b)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    straight_km = 6371.0 * c
    road_km = int(round(straight_km * 1.24))
    return max(road_km, 12) if city_a != city_b else 0

def dijkstra_bihar(start, end):
    if start == end:
        return [start], 0
    if start not in BIHAR_GRAPH or end not in BIHAR_GRAPH:
        dist = haversine_road_km(start, "Bihar", end)
        return [start, end], dist
    pq = [(0, start, [start])]
    visited = set()
    while pq:
        cost, node, path = heapq.heappop(pq)
        if node == end:
            return path, cost
        if node in visited:
            continue
        visited.add(node)
        for nxt, w in BIHAR_GRAPH.get(node, {}).items():
            if nxt not in visited:
                heapq.heappush(pq, (cost + w, nxt, path + [nxt]))
    return [start, end], haversine_road_km(start, "Bihar", end)

def calc_leg_fare_and_mode(km, budget, is_long_haul=False):
    """Realistic Indian Railways, State Bus, AC Cab & Flight fare estimator by KM & Budget."""
    if km <= 0:
        return 0, "Local Walk / City Centre", "0 min"

    if budget == "low":
        if km >= 120 or is_long_haul:
            fare = max(75, int(round(km * 0.65 / 5) * 5))
            mode = "Express Train (Sleeper / 2S)"
            mins = int(km / 52 * 60)
        elif km >= 35:
            fare = max(45, int(round(km * 1.25 / 5) * 5))
            mode = "BSRTC Bus / Intercity Passenger"
            mins = int(km / 40 * 60)
        else:
            fare = max(25, int(round(km * 1.80 / 5) * 5))
            mode = "Shared Auto / E-Rickshaw"
            mins = int(km / 28 * 60)

    elif budget == "medium":
        if km >= 120 or is_long_haul:
            fare = max(280, int(round(km * 1.95 / 10) * 10))
            mode = "3AC Express Train / AC Volvo Bus"
            mins = int(km / 58 * 60)
        elif km >= 35:
            fare = max(160, int(round(km * 3.20 / 10) * 10))
            mode = "AC Deluxe Bus / Shared AC Cab"
            mins = int(km / 45 * 60)
        else:
            fare = max(120, int(round(km * 6.50 / 10) * 10))
            mode = "Reserved Auto / App Cab"
            mins = int(km / 32 * 60)

    else:  # high
        if km >= 700:
            fare = min(7800, max(4200, int(round((3400 + km * 2.8) / 50) * 50)))
            mode = "Direct Flight (Economy) + Airport Cab"
            mins = int(km / 480 * 60 + 95)
        elif km >= 220:
            fare = max(1200, int(round(km * 3.80 / 50) * 50))
            mode = "1AC / 2AC Express Train or Private AC Sedan"
            mins = int(km / 62 * 60)
        else:
            fare = max(650, int(round(km * 14.5 / 50) * 50))
            mode = "Private AC Innova / Sedan Cab"
            mins = int(km / 48 * 60)

    hrs = mins // 60
    rem = mins % 60
    time_str = f"{hrs}h {rem}m" if hrs > 0 else f"{max(rem, 15)} min"
    return fare, mode, time_str

def build_wimt_timeline(origin_district, origin_state, target_hub, budget):
    """
    Builds a 'Where is My Train' style step-by-step station/city timeline
    with cumulative KM, leg distance, duration, mode, and realistic fare.
    """
    # Normalize origin if user is from a Bihar district matching a graph node
    origin_clean = origin_district
    if origin_district == "Rohtas (Sasaram)":
        origin_clean = "Sasaram"
    elif origin_district == "Kaimur (Bhabua)":
        origin_clean = "Kaimur"
    elif origin_district == "Vaishali (Hajipur)":
        origin_clean = "Vaishali"
    elif origin_district == "Bhojpur (Ara)":
        origin_clean = "Ara"

    stops = []
    # Case A: Exact popular out-of-state corridor exists directly to target_hub
    if (origin_district, target_hub) in POPULAR_CORRIDORS:
        corridor = POPULAR_CORRIDORS[(origin_district, target_hub)]
        total_km = corridor[-1][1]
        total_fare, main_mode, total_time = calc_leg_fare_and_mode(total_km, budget, is_long_haul=True)
        for idx, (station, cum_km, note) in enumerate(corridor):
            leg_km = cum_km - corridor[idx - 1][1] if idx > 0 else 0
            leg_fare = int(round(total_fare * (leg_km / total_km))) if (idx > 0 and total_km > 0) else 0
            stops.append({
                "name": station,
                "cum_km": cum_km,
                "leg_km": leg_km,
                "note": note,
                "mode": main_mode if idx > 0 else "Departure Point",
                "fare": leg_fare,
                "is_start": idx == 0,
                "is_end": idx == len(corridor) - 1,
            })
        return {
            "stops": stops,
            "total_km": total_km,
            "total_fare": total_fare,
            "main_mode": main_mode,
            "total_time": total_time,
        }

    # Case B: Out-of-state corridor to Patna, then Dijkstra inside Bihar to target_hub
    if (origin_district, "Patna") in POPULAR_CORRIDORS and target_hub != "Patna":
        corridor = POPULAR_CORRIDORS[(origin_district, "Patna")]
        patna_km = corridor[-1][1]
        patna_fare, rail_mode, _ = calc_leg_fare_and_mode(patna_km, budget, is_long_haul=True)

        for idx, (station, cum_km, note) in enumerate(corridor):
            leg_km = cum_km - corridor[idx - 1][1] if idx > 0 else 0
            leg_fare = int(round(patna_fare * (leg_km / patna_km))) if (idx > 0 and patna_km > 0) else 0
            stops.append({
                "name": station,
                "cum_km": cum_km,
                "leg_km": leg_km,
                "note": note,
                "mode": rail_mode if idx > 0 else "Departure Point",
                "fare": leg_fare,
                "is_start": idx == 0,
                "is_end": False,
            })

        # Now Bihar internal leg via Dijkstra
        b_path, b_km = dijkstra_bihar("Patna", target_hub)
        cum = patna_km
        extra_fare = 0
        for i in range(1, len(b_path)):
            u, v = b_path[i - 1], b_path[i]
            seg_km = BIHAR_GRAPH.get(u, {}).get(v, haversine_road_km(u, "Bihar", v))
            seg_fare, seg_mode, _ = calc_leg_fare_and_mode(seg_km, budget, is_long_haul=False)
            cum += seg_km
            extra_fare += seg_fare
            stops.append({
                "name": v,
                "cum_km": cum,
                "leg_km": seg_km,
                "note": "Destination" if i == len(b_path) - 1 else "Bihar Transit Stop",
                "mode": seg_mode,
                "fare": seg_fare,
                "is_start": False,
                "is_end": i == len(b_path) - 1,
            })

        grand_km = cum
        grand_fare = patna_fare + extra_fare
        _, _, grand_time = calc_leg_fare_and_mode(grand_km, budget, is_long_haul=True)
        return {
            "stops": stops,
            "total_km": grand_km,
            "total_fare": grand_fare,
            "main_mode": f"{rail_mode} + Local Transit",
            "total_time": grand_time,
        }

    # Case C: User is inside Bihar
    if origin_state == "Bihar":
        if origin_clean == target_hub:
            return {
                "stops": [{
                    "name": f"{target_hub} (Local)",
                    "cum_km": 0,
                    "leg_km": 0,
                    "note": "You are already in this destination",
                    "mode": "Local Auto / Cab",
                    "fare": 0,
                    "is_start": True,
                    "is_end": True,
                }],
                "total_km": 0,
                "total_fare": 0,
                "main_mode": "Local City Transport",
                "total_time": "Local",
            }

        if origin_clean in BIHAR_GRAPH and target_hub in BIHAR_GRAPH:
            path, total_km = dijkstra_bihar(origin_clean, target_hub)
            cum = 0
            total_fare = 0
            for idx, node in enumerate(path):
                if idx == 0:
                    stops.append({
                        "name": f"{origin_district}, Bihar",
                        "cum_km": 0, "leg_km": 0, "note": "Departure Point",
                        "mode": "Start", "fare": 0, "is_start": True, "is_end": False
                    })
                else:
                    seg_km = BIHAR_GRAPH[path[idx - 1]][node]
                    seg_fare, seg_mode, _ = calc_leg_fare_and_mode(seg_km, budget, is_long_haul=False)
                    cum += seg_km
                    total_fare += seg_fare
                    stops.append({
                        "name": node,
                        "cum_km": cum, "leg_km": seg_km,
                        "note": "Destination" if idx == len(path) - 1 else "Transit Stop",
                        "mode": seg_mode, "fare": seg_fare,
                        "is_start": False, "is_end": idx == len(path) - 1
                    })
            _, main_mode, total_time = calc_leg_fare_and_mode(cum, budget, is_long_haul=False)
            return {
                "stops": stops, "total_km": cum, "total_fare": total_fare,
                "main_mode": main_mode, "total_time": total_time
            }
        else:
            # Other Bihar district -> direct highway to Patna -> target or direct if closer
            d_direct = haversine_road_km(origin_district, "Bihar", target_hub)
            fare, mode, t_str = calc_leg_fare_and_mode(d_direct, budget, is_long_haul=(d_direct > 150))
            return {
                "stops": [
                    {"name": f"{origin_district}, Bihar", "cum_km": 0, "leg_km": 0, "note": "Departure Point", "mode": "Start", "fare": 0, "is_start": True, "is_end": False},
                    {"name": target_hub, "cum_km": d_direct, "leg_km": d_direct, "note": "Direct Highway / Rail Route", "mode": mode, "fare": fare, "is_start": False, "is_end": True},
                ],
                "total_km": d_direct, "total_fare": fare, "main_mode": mode, "total_time": t_str
            }

    # Case D: Any other Indian state -> Patna Junction -> Target Hub
    km_to_patna = haversine_road_km(origin_district, origin_state, "Patna")
    fare_to_patna, mode_to_patna, _ = calc_leg_fare_and_mode(km_to_patna, budget, is_long_haul=True)

    stops.append({
        "name": f"{origin_district}, {origin_state}",
        "cum_km": 0, "leg_km": 0, "note": "Departure Point",
        "mode": "Start", "fare": 0, "is_start": True, "is_end": False
    })

    if target_hub == "Patna":
        stops.append({
            "name": "Patna Junction / Airport",
            "cum_km": km_to_patna, "leg_km": km_to_patna, "note": "Bihar Capital Hub",
            "mode": mode_to_patna, "fare": fare_to_patna, "is_start": False, "is_end": True
        })
        _, _, t_str = calc_leg_fare_and_mode(km_to_patna, budget, is_long_haul=True)
        return {
            "stops": stops, "total_km": km_to_patna, "total_fare": fare_to_patna,
            "main_mode": mode_to_patna, "total_time": t_str
        }
    else:
        stops.append({
            "name": "Patna Junction (Bihar Gateway)",
            "cum_km": km_to_patna, "leg_km": km_to_patna, "note": "Main Bihar Rail / Air Hub",
            "mode": mode_to_patna, "fare": fare_to_patna, "is_start": False, "is_end": False
        })
        b_path, _ = dijkstra_bihar("Patna", target_hub)
        cum = km_to_patna
        extra_fare = 0
        for i in range(1, len(b_path)):
            u, v = b_path[i - 1], b_path[i]
            seg_km = BIHAR_GRAPH.get(u, {}).get(v, haversine_road_km(u, "Bihar", v))
            seg_fare, seg_mode, _ = calc_leg_fare_and_mode(seg_km, budget, is_long_haul=False)
            cum += seg_km
            extra_fare += seg_fare
            stops.append({
                "name": v, "cum_km": cum, "leg_km": seg_km,
                "note": "Destination" if i == len(b_path) - 1 else "Bihar Transit",
                "mode": seg_mode, "fare": seg_fare,
                "is_start": False, "is_end": i == len(b_path) - 1
            })
        _, _, t_str = calc_leg_fare_and_mode(cum, budget, is_long_haul=True)
        return {
            "stops": stops, "total_km": cum, "total_fare": fare_to_patna + extra_fare,
            "main_mode": f"{mode_to_patna} + Local Transit", "total_time": t_str
        }

# =========================================================
# 3. BIHAR HERITAGE, STORIES, FOOD & CULTURE (WELCOME PAGE)
# =========================================================
BIHAR_HERITAGE_STORIES = [
    {
        "place": "Pataliputra (Patna)",
        "era": "Maurya & Gupta Empires",
        "story": "Once the grand capital of Chandragupta Maurya, Chanakya, and Emperor Ashoka, Patna has stood continuously for over 2,500 years on the banks of the Ganga. It is also the sacred birthplace of Guru Gobind Singh Ji at Takht Sri Patna Sahib."
    },
    {
        "place": "Bodh Gaya",
        "era": "6th Century BCE • UNESCO Site",
        "story": "Under the sacred Bodhi Tree on the banks of the Falgu River, Prince Siddhartha attained Supreme Enlightenment to become Gautam Buddha. Today, the Mahabodhi Temple draws seekers and travellers from across the globe."
    },
    {
        "place": "Nalanda Mahavihara",
        "era": "5th Century CE • UNESCO Site",
        "story": "The world's first great residential university, where more than 10,000 students and 2,000 teachers from China, Tibet, Korea, and Central Asia studied astronomy, medicine, philosophy, and mathematics."
    },
    {
        "place": "Rajgir (Rajagriha)",
        "era": "Ancient Magadha Capital",
        "story": "Cradled by five scenic hills, Rajgir was the first capital of Magadha, cherished by both Lord Buddha at Griddhakuta Hill and Lord Mahavira. Modern Rajgir also features the thrilling Glass Bridge Skywalk and Nature Safari."
    },
    {
        "place": "Vaishali",
        "era": "World's First Republic",
        "story": "Recognised as the birthplace of democracy under the Lichchhavi Republic in the 6th century BCE, Vaishali is also the birthplace of Lord Mahavira and the site of Buddha's last sermon."
    },
    {
        "place": "Sasaram & Pawapuri",
        "era": "Architectural & Jain Heritage",
        "story": "Sasaram houses the majestic lakeside sandstone mausoleum of Emperor Sher Shah Suri, builder of the Grand Trunk Road. Pawapuri's pristine marble Jal Mandir marks the Nirvana site of Lord Mahavira."
    }
]

BIHAR_FAMOUS_FOOD = [
    {"name": "Litti Chokha", "origin": "All Bihar", "desc": "Whole-wheat dough balls stuffed with spiced roasted gram flour (sattu), baked over embers, dipped in ghee, and served with smoky roasted brinjal-tomato chokha."},
    {"name": "Silao Khaja", "origin": "Silao, Nalanda (GI Tag)", "desc": "A legendary 52-layer crisp, flaky wheat pastry lightly glazed with sugar syrup—famous around Rajgir and Nalanda since ancient times."},
    {"name": "Gaya Tilkut", "origin": "Gaya", "desc": "Hand-pounded sesame seeds blended with jaggery or sugar into delicate, melt-in-the-mouth discs, beloved across India during winter."},
    {"name": "Champaran Ahuna Handi", "origin": "Champaran", "desc": "Slow-cooked in sealed earthen clay pots over low charcoal heat with whole garlic pods and aromatic spices for a deep smoky flavour."},
    {"name": "Thekua", "origin": "Traditional Festival Sweet", "desc": "Crispy deep-fried whole wheat, jaggery, and coconut cookies traditionally prepared as the sacred prasad of Chhath Puja."},
    {"name": "Makhana Kheer & Sattu Paratha", "origin": "Mithila & Magadh", "desc": "Creamy foxnut pudding infused with cardamom alongside wholesome sattu-stuffed flatbreads paired with tangy mango pickle."}
]

BIHAR_FAMOUS_CULTURE = [
    {"title": "Madhubani (Mithila) Painting", "tag": "GI Tagged Folk Art", "desc": "Intricate geometric and nature-inspired hand paintings created with natural pigments by women artists of the Mithila region."},
    {"title": "Chhath Puja", "tag": "Ancient Sun Festival", "desc": "Bihar's most iconic four-day Vedic festival of purity and gratitude, offering arghya to both the Setting and Rising Sun along river ghats."},
    {"title": "Bhagalpuri Tussar Silk", "tag": "Silk City Heritage", "desc": "World-renowned breathable, naturally textured silk woven by master artisans of Bhagalpur for centuries."},
    {"title": "Mithila Makhana & Shahi Litchi", "tag": "GI Tagged Pride", "desc": "Bihar produces over 80% of India's superfood foxnuts (Makhana) and the fragrant, juicy Shahi Litchi of Muzaffarpur."},
    {"title": "Sonepur Mela", "tag": "Asia's Largest Fair", "desc": "Historic month-long cultural fair held every Kartik Purnima at the sacred confluence of the Ganga and Gandak rivers."},
    {"title": "Sujani & Tikuli Handicrafts", "tag": "Traditional Crafts", "desc": "Fine storytelling quilt embroidery (Sujani) and delicate glass-and-enamel handwork (Tikuli) originating in Patna."}
]

# =========================================================
# 4. 10 POPULAR PLACES DATA (SINGLE DESTINATION PLANNER)
# =========================================================
PLACES = {
    "bodh-gaya": {
        "slug": "bodh-gaya", "name": "Bodh Gaya", "hub": "Bodh Gaya", "district": "Gaya District",
        "category": "Spiritual", "accent": "#D97706",
        "tagline": "UNESCO World Heritage site where Lord Buddha attained Enlightenment.",
        "best_time": "Oct – Mar", "ideal_days": "1–2 Days",
        "highlights": ["Mahabodhi Temple & Sacred Bodhi Tree", "80-Foot Great Buddha Statue", "Thai, Japanese & Tibetan Monasteries", "Sujata Stupa & Dungeshwari Caves"],
        "rates": {
            "low":    {"hotel": 650,  "food": 320, "local": 220, "tickets": 60},
            "medium": {"hotel": 1850, "food": 700, "local": 550, "tickets": 120},
            "high":   {"hotel": 4800, "food": 1600, "local": 1800, "tickets": 250},
        }
    },
    "rajgir": {
        "slug": "rajgir", "name": "Rajgir", "hub": "Rajgir", "district": "Nalanda District",
        "category": "Nature & Wildlife", "accent": "#0D9488",
        "tagline": "Glass Bridge Skywalk, Nature Safari, Vishwa Shanti Stupa & scenic hills.",
        "best_time": "Oct – Mar", "ideal_days": "1–2 Days",
        "highlights": ["Rajgir Glass Bridge & Nature Safari", "Vishwa Shanti Stupa & Aerial Ropeway", "Brahmakund Hot Springs", "Venu Van & Ghora Katora Lake"],
        "rates": {
            "low":    {"hotel": 600,  "food": 300, "local": 250, "tickets": 280},
            "medium": {"hotel": 1900, "food": 680, "local": 650, "tickets": 450},
            "high":   {"hotel": 4600, "food": 1550, "local": 1900, "tickets": 750},
        }
    },
    "nalanda": {
        "slug": "nalanda", "name": "Nalanda", "hub": "Nalanda", "district": "Nalanda District",
        "category": "Heritage", "accent": "#B45309",
        "tagline": "Ruins of the world's oldest residential university & archaeological museum.",
        "best_time": "Oct – Mar", "ideal_days": "1 Day",
        "highlights": ["Nalanda Mahavihara UNESCO Ruins", "Nalanda Archaeological Museum", "Xuanzang Memorial Hall", "Kundalpur Jain Temple & Silao Khaja Market"],
        "rates": {
            "low":    {"hotel": 550,  "food": 280, "local": 180, "tickets": 80},
            "medium": {"hotel": 1600, "food": 620, "local": 480, "tickets": 120},
            "high":   {"hotel": 4000, "food": 1400, "local": 1600, "tickets": 200},
        }
    },
    "pawapuri": {
        "slug": "pawapuri", "name": "Pawapuri", "hub": "Pawapuri", "district": "Nalanda District",
        "category": "Spiritual", "accent": "#0284C7",
        "tagline": "Serene white marble Jal Mandir set amidst a lotus lake where Mahavira attained Nirvana.",
        "best_time": "Oct – Mar", "ideal_days": "1 Day",
        "highlights": ["Jal Mandir in Lotus Pond", "Samosharan Temple", "Gaon Mandir", "Peaceful Morning Lake Walk"],
        "rates": {
            "low":    {"hotel": 500,  "food": 260, "local": 150, "tickets": 0},
            "medium": {"hotel": 1500, "food": 580, "local": 450, "tickets": 50},
            "high":   {"hotel": 3800, "food": 1350, "local": 1500, "tickets": 100},
        }
    },
    "patna": {
        "slug": "patna", "name": "Patna", "hub": "Patna", "district": "Patna District",
        "category": "Weekend", "accent": "#1E3A8A",
        "tagline": "Historic capital on the Ganga featuring Bihar Museum, Golghar & Patna Sahib.",
        "best_time": "Oct – Mar", "ideal_days": "1–2 Days",
        "highlights": ["Bihar Museum (World-Class Galleries)", "Takht Sri Patna Sahib Gurudwara", "Golghar & Sabhyata Dwar", "Marine Drive (JP Ganga Path) & Eco Park"],
        "rates": {
            "low":    {"hotel": 750,  "food": 350, "local": 250, "tickets": 120},
            "medium": {"hotel": 2200, "food": 800, "local": 650, "tickets": 200},
            "high":   {"hotel": 5500, "food": 1800, "local": 2000, "tickets": 350},
        }
    },
    "valmiki-nagar": {
        "slug": "valmiki-nagar", "name": "Valmiki Tiger Reserve", "hub": "Valmiki Nagar", "district": "West Champaran",
        "category": "Nature & Wildlife", "accent": "#15803D",
        "tagline": "Bihar's only Tiger Reserve nestled in the lush Himalayan foothills along Gandak River.",
        "best_time": "Nov – Apr", "ideal_days": "2 Days",
        "highlights": ["Open Gypsy Jungle Safari", "Royal Bengal Tiger & Leopard Habitat", "Gandak Barrage & Triveni Sangam", "Valmiki Ashram Forest Trail"],
        "rates": {
            "low":    {"hotel": 700,  "food": 320, "local": 300, "tickets": 750},
            "medium": {"hotel": 2100, "food": 750, "local": 750, "tickets": 1200},
            "high":   {"hotel": 5200, "food": 1650, "local": 2200, "tickets": 2400},
        }
    },
    "sasaram": {
        "slug": "sasaram", "name": "Sasaram", "hub": "Sasaram", "district": "Rohtas District",
        "category": "Heritage", "accent": "#9A3412",
        "tagline": "Home to the grand lakeside tomb of Emperor Sher Shah Suri & Rohtasgarh Fort.",
        "best_time": "Oct – Feb", "ideal_days": "1–2 Days",
        "highlights": ["Tomb of Sher Shah Suri", "Rohtasgarh Hill Fort", "Maa Tara Chandi Temple", "Dhua Kund & Manjhar Kund Falls"],
        "rates": {
            "low":    {"hotel": 550,  "food": 280, "local": 220, "tickets": 50},
            "medium": {"hotel": 1650, "food": 620, "local": 600, "tickets": 100},
            "high":   {"hotel": 4000, "food": 1400, "local": 1800, "tickets": 200},
        }
    },
    "kaimur": {
        "slug": "kaimur", "name": "Kaimur Hills & Waterfalls", "hub": "Kaimur", "district": "Kaimur District",
        "category": "Nature & Wildlife", "accent": "#0F766E",
        "tagline": "Dramatic waterfalls, emerald pools, ancient Mundeshwari Temple & wildlife hills.",
        "best_time": "Aug – Feb", "ideal_days": "1–2 Days",
        "highlights": ["Telhar Kund Waterfall", "Karkatgarh Crocodile Waterfall", "Maa Mundeshwari Temple (Oldest Functional Temple)", "Tutla Bhawani Hanging Bridge"],
        "rates": {
            "low":    {"hotel": 550,  "food": 280, "local": 320, "tickets": 50},
            "medium": {"hotel": 1600, "food": 620, "local": 780, "tickets": 100},
            "high":   {"hotel": 3900, "food": 1400, "local": 2100, "tickets": 200},
        }
    },
    "vaishali": {
        "slug": "vaishali", "name": "Vaishali", "hub": "Vaishali", "district": "Vaishali District",
        "category": "Heritage", "accent": "#7C2D12",
        "tagline": "World's first democratic republic, Ashoka Pillar & Vishwa Shanti Stupa.",
        "best_time": "Oct – Mar", "ideal_days": "1 Day",
        "highlights": ["Ashoka Lion Pillar (Kolhua)", "Relic Stupa of Lord Buddha", "Vishwa Shanti Stupa & Abhishek Pushkarini", "Vaishali Archaeological Museum"],
        "rates": {
            "low":    {"hotel": 550,  "food": 280, "local": 180, "tickets": 60},
            "medium": {"hotel": 1550, "food": 600, "local": 500, "tickets": 100},
            "high":   {"hotel": 3800, "food": 1350, "local": 1600, "tickets": 180},
        }
    },
    "sitamarhi": {
        "slug": "sitamarhi", "name": "Sitamarhi", "hub": "Sitamarhi", "district": "Sitamarhi District",
        "category": "Spiritual", "accent": "#C2410C",
        "tagline": "Sacred birthplace of Goddess Sita at Punaura Dham & Mithila cultural heartland.",
        "best_time": "Oct – Mar", "ideal_days": "1–2 Days",
        "highlights": ["Punaura Dham Janaki Mandir", "Janki Sthan Temple & Urvija Kund", "Haleshwar Sthan", "Mithila Heritage & Crafts"],
        "rates": {
            "low":    {"hotel": 550,  "food": 270, "local": 200, "tickets": 0},
            "medium": {"hotel": 1600, "food": 600, "local": 550, "tickets": 50},
            "high":   {"hotel": 3900, "food": 1400, "local": 1700, "tickets": 100},
        }
    },
}

# =========================================================
# 5. 2-3 DAY TOUR PACKAGES (FULL DAY 1 / DAY 2 / DAY 3 COSTING!)
#    Photos ONLY used here (original realistic photos!)
# =========================================================
TOUR_PACKAGES = {
    "buddhist-heritage-3d": {
        "slug": "buddhist-heritage-3d",
        "title": "Bodh Gaya, Rajgir, Nalanda & Pawapuri",
        "subtitle": "Complete 3-Day Spiritual & Ancient Heritage Journey",
        "duration": "3 Days / 2 Nights",
        "days_count": 3,
        "nights_count": 2,
        "start_hub": "Bodh Gaya",
        "end_hub": "Patna",
        "stops_summary": ["Bodh Gaya", "Rajgir", "Nalanda", "Pawapuri"],
        "image": "pkg_buddhist.jpg",
        "fallback_gradient": "linear-gradient(135deg, #1E293B 0%, #92400E 100%)",
        "days": [
            {
                "day": 1,
                "title": "Bodh Gaya — Enlightenment Trail",
                "places": "Mahabodhi Temple, Sacred Bodhi Tree, 80-ft Great Buddha Statue & International Monasteries",
                "route_from": "Bodh Gaya",
                "route_to": "Bodh Gaya",
                "day_km": 18,
                "stay_city": "Bodh Gaya",
                "has_hotel": True,
                "costs": {
                    "low":    {"travel": 200,  "food": 320, "hotel": 650,  "tickets": 60},
                    "medium": {"travel": 550,  "food": 700, "hotel": 1850, "tickets": 120},
                    "high":   {"travel": 1600, "food": 1600, "hotel": 4800, "tickets": 250},
                }
            },
            {
                "day": 2,
                "title": "Bodh Gaya to Rajgir — Hills, Stupa & Glass Bridge",
                "places": "Scenic drive to Rajgir (78 km), Glass Bridge & Nature Safari, Vishwa Shanti Stupa Ropeway, Venu Van & Brahmakund",
                "route_from": "Bodh Gaya",
                "route_to": "Rajgir",
                "day_km": 94,
                "stay_city": "Rajgir",
                "has_hotel": True,
                "costs": {
                    "low":    {"travel": 320,  "food": 320, "hotel": 650,  "tickets": 320},
                    "medium": {"travel": 850,  "food": 700, "hotel": 1950, "tickets": 480},
                    "high":   {"travel": 2400, "food": 1600, "hotel": 4600, "tickets": 780},
                }
            },
            {
                "day": 3,
                "title": "Rajgir to Nalanda & Pawapuri — Ruins & Jal Mandir",
                "places": "Nalanda Ancient University Ruins & Museum (15 km), Silao Khaja tasting, Pawapuri Marble Jal Mandir (26 km) & onward departure via Patna/Bakhtiyarpur",
                "route_from": "Rajgir",
                "route_to": "Pawapuri",
                "day_km": 48,
                "stay_city": "Check-out & Return",
                "has_hotel": False,
                "costs": {
                    "low":    {"travel": 240,  "food": 300, "hotel": 0, "tickets": 80},
                    "medium": {"travel": 720,  "food": 680, "hotel": 0, "tickets": 140},
                    "high":   {"travel": 2100, "food": 1500, "hotel": 0, "tickets": 240},
                }
            }
        ]
    },

    "patna-rajgir-nalanda-2d": {
        "slug": "patna-rajgir-nalanda-2d",
        "title": "Patna, Rajgir, Nalanda & Pawapuri Weekend",
        "subtitle": "Popular 2-Day History, Glass Bridge & Heritage Tour",
        "duration": "2 Days / 1 Night",
        "days_count": 2,
        "nights_count": 1,
        "start_hub": "Patna",
        "end_hub": "Patna",
        "stops_summary": ["Patna", "Rajgir", "Nalanda", "Pawapuri"],
        "image": "pkg_weekend.jpg",
        "fallback_gradient": "linear-gradient(135deg, #0F172A 0%, #0F766E 100%)",
        "days": [
            {
                "day": 1,
                "title": "Patna to Rajgir — Glass Bridge, Ropeway & Stupa",
                "places": "Morning departure from Patna (102 km direct to Rajgir), Glass Bridge Skywalk, Nature Safari, Vishwa Shanti Stupa & Ghora Katora Lake",
                "route_from": "Patna",
                "route_to": "Rajgir",
                "day_km": 116,
                "stay_city": "Rajgir",
                "has_hotel": True,
                "costs": {
                    "low":    {"travel": 340,  "food": 320, "hotel": 650,  "tickets": 320},
                    "medium": {"travel": 900,  "food": 720, "hotel": 1950, "tickets": 480},
                    "high":   {"travel": 2600, "food": 1600, "hotel": 4600, "tickets": 780},
                }
            },
            {
                "day": 2,
                "title": "Nalanda Ruins, Pawapuri Jal Mandir & Return to Patna",
                "places": "Rajgir to Nalanda University Ruins & Museum (15 km), Pawapuri Jal Mandir (26 km), evening drive back to Patna (98 km) & Marine Drive visit",
                "route_from": "Rajgir",
                "route_to": "Patna",
                "day_km": 139,
                "stay_city": "Check-out & Return",
                "has_hotel": False,
                "costs": {
                    "low":    {"travel": 310,  "food": 320, "hotel": 0, "tickets": 100},
                    "medium": {"travel": 880,  "food": 700, "hotel": 0, "tickets": 160},
                    "high":   {"travel": 2500, "food": 1550, "hotel": 0, "tickets": 260},
                }
            }
        ]
    },

    "valmiki-wildlife-2d": {
        "slug": "valmiki-wildlife-2d",
        "title": "Valmiki Tiger Reserve & Wildlife Escape",
        "subtitle": "2-Day Jungle Safari, Forest Lodge & Riverfront Adventure",
        "duration": "2 Days / 1 Night",
        "days_count": 2,
        "nights_count": 1,
        "start_hub": "Valmiki Nagar",
        "end_hub": "Valmiki Nagar",
        "stops_summary": ["Valmiki Tiger Reserve", "Gandak Barrage", "Valmiki Ashram"],
        "image": "pkg_wildlife.jpg",
        "fallback_gradient": "linear-gradient(135deg, #064E3B 0%, #14532D 100%)",
        "days": [
            {
                "day": 1,
                "title": "Valmiki Nagar — Evening Jungle Safari & Gandak Sunset",
                "places": "Check-in at forest resort, Afternoon Gypsy Safari in Valmiki Tiger Reserve, Nardevi Temple & sunset view at Gandak Barrage",
                "route_from": "Valmiki Nagar",
                "route_to": "Valmiki Nagar",
                "day_km": 32,
                "stay_city": "Valmiki Nagar",
                "has_hotel": True,
                "costs": {
                    "low":    {"travel": 240,  "food": 320, "hotel": 750,  "tickets": 750},
                    "medium": {"travel": 680,  "food": 750, "hotel": 2200, "tickets": 1250},
                    "high":   {"travel": 1900, "food": 1650, "hotel": 5200, "tickets": 2400},
                }
            },
            {
                "day": 2,
                "title": "Morning Safari, Triveni Sangam & Valmiki Ashram",
                "places": "Early morning deep forest wildlife safari, Valmiki Ashram trail & Triveni Sangam riverside excursion before departure",
                "route_from": "Valmiki Nagar",
                "route_to": "Valmiki Nagar",
                "day_km": 38,
                "stay_city": "Check-out & Return",
                "has_hotel": False,
                "costs": {
                    "low":    {"travel": 220,  "food": 300, "hotel": 0, "tickets": 650},
                    "medium": {"travel": 620,  "food": 700, "hotel": 0, "tickets": 1100},
                    "high":   {"travel": 1800, "food": 1500, "hotel": 0, "tickets": 2100},
                }
            }
        ]
    },

    "kaimur-sasaram-2d": {
        "slug": "kaimur-sasaram-2d",
        "title": "Sasaram Forts & Kaimur Waterfalls Getaway",
        "subtitle": "2-Day Mughal Architecture, Scenic Cliffs & Waterfalls",
        "duration": "2 Days / 1 Night",
        "days_count": 2,
        "nights_count": 1,
        "start_hub": "Sasaram",
        "end_hub": "Kaimur",
        "stops_summary": ["Sasaram", "Tutla Bhawani", "Telhar Kund", "Mundeshwari Temple"],
        "image": "pkg_waterfalls.jpg",
        "fallback_gradient": "linear-gradient(135deg, #1E3A5F 0%, #0F766E 100%)",
        "days": [
            {
                "day": 1,
                "title": "Sasaram — Sher Shah Suri Tomb, Tara Chandi & Tutla Bhawani",
                "places": "Grand Tomb of Sher Shah Suri, Maa Tara Chandi Temple, Dhua Kund Waterfall & Tutla Bhawani Suspension Bridge (24 km)",
                "route_from": "Sasaram",
                "route_to": "Sasaram",
                "day_km": 58,
                "stay_city": "Sasaram",
                "has_hotel": True,
                "costs": {
                    "low":    {"travel": 260,  "food": 290, "hotel": 600,  "tickets": 60},
                    "medium": {"travel": 750,  "food": 650, "hotel": 1700, "tickets": 120},
                    "high":   {"travel": 2200, "food": 1450, "hotel": 4100, "tickets": 220},
                }
            },
            {
                "day": 2,
                "title": "Kaimur Hills — Telhar Kund Waterfall & Mundeshwari Temple",
                "places": "Sasaram to Kaimur plateau (62 km), Telhar Kund & Karkatgarh Waterfalls, ancient Maa Mundeshwari Temple & evening return",
                "route_from": "Sasaram",
                "route_to": "Kaimur",
                "day_km": 86,
                "stay_city": "Check-out & Return",
                "has_hotel": False,
                "costs": {
                    "low":    {"travel": 310,  "food": 290, "hotel": 0, "tickets": 50},
                    "medium": {"travel": 880,  "food": 640, "hotel": 0, "tickets": 100},
                    "high":   {"travel": 2400, "food": 1400, "hotel": 0, "tickets": 200},
                }
            }
        ]
    },

    "vaishali-sitamarhi-3d": {
        "slug": "vaishali-sitamarhi-3d",
        "title": "Vaishali, Sitamarhi & Mithila Sacred Tour",
        "subtitle": "3-Day Ramayana Heritage, Ancient Republic & Mithila Culture",
        "duration": "3 Days / 2 Nights",
        "days_count": 3,
        "nights_count": 2,
        "start_hub": "Patna",
        "end_hub": "Sitamarhi",
        "stops_summary": ["Patna", "Vaishali", "Sitamarhi (Punaura Dham)", "Mithila"],
        "image": "pkg_spiritual.jpg",
        "fallback_gradient": "linear-gradient(135deg, #431407 0%, #B45309 100%)",
        "days": [
            {
                "day": 1,
                "title": "Patna to Vaishali — Ancient Republic & Shanti Stupa",
                "places": "Drive from Patna via Mahatma Gandhi Setu to Vaishali (58 km), Ashoka Lion Pillar, Vishwa Shanti Stupa, Relic Stupa & Archaeological Museum",
                "route_from": "Patna",
                "route_to": "Vaishali",
                "day_km": 74,
                "stay_city": "Vaishali / Muzaffarpur",
                "has_hotel": True,
                "costs": {
                    "low":    {"travel": 240,  "food": 300, "hotel": 600,  "tickets": 60},
                    "medium": {"travel": 720,  "food": 660, "hotel": 1750, "tickets": 120},
                    "high":   {"travel": 2100, "food": 1450, "hotel": 4200, "tickets": 200},
                }
            },
            {
                "day": 2,
                "title": "Vaishali to Sitamarhi — Punaura Dham & Janaki Mandir",
                "places": "Journey to Sitamarhi (96 km), darshan at Punaura Dham (birthplace of Goddess Sita), Janaki Sthan Temple, Urvija Kund & evening aarti",
                "route_from": "Vaishali",
                "route_to": "Sitamarhi",
                "day_km": 108,
                "stay_city": "Sitamarhi",
                "has_hotel": True,
                "costs": {
                    "low":    {"travel": 280,  "food": 290, "hotel": 600,  "tickets": 20},
                    "medium": {"travel": 820,  "food": 640, "hotel": 1700, "tickets": 60},
                    "high":   {"travel": 2300, "food": 1400, "hotel": 4000, "tickets": 150},
                }
            },
            {
                "day": 3,
                "title": "Haleshwar Sthan, Mithila Crafts & Return to Patna",
                "places": "Morning visit to Haleshwar Sthan Shiva Temple, local Mithila art & Makhana market, comfortable drive back towards Patna (135 km)",
                "route_from": "Sitamarhi",
                "route_to": "Patna",
                "day_km": 142,
                "stay_city": "Check-out & Return",
                "has_hotel": False,
                "costs": {
                    "low":    {"travel": 290,  "food": 300, "hotel": 0, "tickets": 0},
                    "medium": {"travel": 850,  "food": 650, "hotel": 0, "tickets": 50},
                    "high":   {"travel": 2450, "food": 1450, "hotel": 0, "tickets": 100},
                }
            }
        ]
    },
}

BUDGET_LABELS = {
    "low": {"name": "Low Budget", "desc": "Sleeper Train, State Bus, Budget Lodge & Local Thali"},
    "medium": {"name": "Medium Budget", "desc": "3AC Train, AC Bus / Shared Cab, 3-Star Hotel & Restaurant"},
    "high": {"name": "High Budget", "desc": "1AC Train / Flight, Private AC Cab, 4-Star Resort & Fine Dining"},
}

def get_user():
    if "user_name" not in session:
        return None
    return {
        "name": session.get("user_name"),
        "phone": session.get("user_phone"),
        "state": session.get("user_state"),
        "district": session.get("user_district"),
    }

def image_exists(filename):
    return os.path.exists(os.path.join(app.root_path, "static", "images", filename))

@app.context_processor
def inject_globals():
    return {
        "current_user": get_user(),
        "image_exists": image_exists,
        "budget_labels": BUDGET_LABELS,
    }

# =========================================================
# 6. ROUTES (EXACT FLOW: LOGIN -> WELCOME -> PLACES -> PACKAGES)
# =========================================================

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        state = request.form.get("state", "").strip()
        district = request.form.get("district", "").strip()
        custom_district = request.form.get("custom_district", "").strip()
        if custom_district:
            district = custom_district

        if name and phone and state and district:
            session["user_name"] = name
            session["user_phone"] = phone
            session["user_state"] = state
            session["user_district"] = district
            try:
                conn = sqlite3.connect(DB_PATH)
                conn.execute(
                    "INSERT INTO travellers (name, phone, state, district) VALUES (?, ?, ?, ?)",
                    (name, phone, state, district),
                )
                conn.commit()
                conn.close()
            except Exception:
                pass
            return redirect(url_for("welcome"))

    return render_template(
        "login.html",
        states_districts=INDIA_STATES_DISTRICTS,
        states_list=sorted(INDIA_STATES_DISTRICTS.keys()),
    )

@app.route("/welcome")
def welcome():
    user = get_user()
    if not user:
        return redirect(url_for("login"))
    return render_template(
        "welcome.html",
        stories=BIHAR_HERITAGE_STORIES,
        foods=BIHAR_FAMOUS_FOOD,
        cultures=BIHAR_FAMOUS_CULTURE,
    )

@app.route("/places")
def places():
    user = get_user()
    if not user:
        return redirect(url_for("login"))

    enriched_places = []
    for slug, p in PLACES.items():
        # Compute real approximate KM from user's city to each place
        tl = build_wimt_timeline(user["district"], user["state"], p["hub"], "low")
        daily_min = p["rates"]["low"]["hotel"] + p["rates"]["low"]["food"] + p["rates"]["low"]["local"] + p["rates"]["low"]["tickets"]
        enriched_places.append({
            **p,
            "km_from_user": tl["total_km"],
            "starting_daily": daily_min,
        })

    return render_template("places.html", places=enriched_places)

@app.route("/packages")
def packages():
    user = get_user()
    if not user:
        return redirect(url_for("login"))

    pkg_list = []
    for slug, pkg in TOUR_PACKAGES.items():
        # Compute starting package cost (low budget, inside package)
        low_pkg_cost = sum(
            d["costs"]["low"]["travel"] + d["costs"]["low"]["food"] + d["costs"]["low"]["hotel"] + d["costs"]["low"]["tickets"]
            for d in pkg["days"]
        )
        internal_km = sum(d["day_km"] for d in pkg["days"])
        pkg_list.append({
            **pkg,
            "starting_cost": low_pkg_cost,
            "internal_km": internal_km,
            "has_photo": image_exists(pkg["image"]),
        })

    return render_template("packages.html", packages=pkg_list)

@app.route("/plan/place/<slug>")
def plan_place(slug):
    user = get_user()
    if not user:
        return redirect(url_for("login"))
    place = PLACES.get(slug)
    if not place:
        return redirect(url_for("places"))

    budget = request.args.get("budget", "medium").lower()
    if budget not in ("low", "medium", "high"):
        budget = "medium"

    timeline = build_wimt_timeline(user["district"], user["state"], place["hub"], budget)
    r = place["rates"][budget]
    local_day_total = r["hotel"] + r["food"] + r["local"] + r["tickets"]
    one_way_grand = timeline["total_fare"] + local_day_total
    round_trip_grand = (timeline["total_fare"] * 2) + local_day_total

    # Save history
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO trip_history (traveller_name, origin_district, origin_state, trip_type, destination, budget_tier, total_km, estimated_cost) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (user["name"], user["district"], user["state"], "Single Place", place["name"], budget, timeline["total_km"], one_way_grand),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass

    return render_template(
        "place_detail.html",
        place=place,
        budget=budget,
        timeline=timeline,
        rates=r,
        local_day_total=local_day_total,
        one_way_grand=one_way_grand,
        round_trip_grand=round_trip_grand,
    )

@app.route("/plan/package/<slug>")
def plan_package(slug):
    user = get_user()
    if not user:
        return redirect(url_for("login"))
    pkg = TOUR_PACKAGES.get(slug)
    if not pkg:
        return redirect(url_for("packages"))

    budget = request.args.get("budget", "medium").lower()
    if budget not in ("low", "medium", "high"):
        budget = "medium"

    # 1. Arrival Journey (User City -> Package Start Hub) in Where is My Train format
    arrival_tl = build_wimt_timeline(user["district"], user["state"], pkg["start_hub"], budget)

    # 2. Complete Day 1, Day 2, (Day 3) Breakdown
    day_cards = []
    pkg_travel_total = 0
    pkg_food_total = 0
    pkg_hotel_total = 0
    pkg_tickets_total = 0
    pkg_internal_km = 0

    for d in pkg["days"]:
        c = d["costs"][budget]
        day_sub = c["travel"] + c["food"] + c["hotel"] + c["tickets"]
        pkg_travel_total += c["travel"]
        pkg_food_total += c["food"]
        pkg_hotel_total += c["hotel"]
        pkg_tickets_total += c["tickets"]
        pkg_internal_km += d["day_km"]
        day_cards.append({
            **d,
            "c": c,
            "subtotal": day_sub,
        })

    package_only_total = pkg_travel_total + pkg_food_total + pkg_hotel_total + pkg_tickets_total
    one_way_grand = arrival_tl["total_fare"] + package_only_total
    # Return fare from end_hub back to user's district
    return_tl = build_wimt_timeline(user["district"], user["state"], pkg["end_hub"], budget)
    round_trip_grand = arrival_tl["total_fare"] + package_only_total + return_tl["total_fare"]
    total_trip_km = arrival_tl["total_km"] + pkg_internal_km

    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO trip_history (traveller_name, origin_district, origin_state, trip_type, destination, budget_tier, total_km, estimated_cost) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (user["name"], user["district"], user["state"], "Multi-Day Package", pkg["title"], budget, total_trip_km, one_way_grand),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass

    return render_template(
        "package_detail.html",
        pkg=pkg,
        budget=budget,
        has_photo=image_exists(pkg["image"]),
        arrival_tl=arrival_tl,
        return_tl=return_tl,
        day_cards=day_cards,
        pkg_travel_total=pkg_travel_total,
        pkg_food_total=pkg_food_total,
        pkg_hotel_total=pkg_hotel_total,
        pkg_tickets_total=pkg_tickets_total,
        pkg_internal_km=pkg_internal_km,
        package_only_total=package_only_total,
        one_way_grand=one_way_grand,
        round_trip_grand=round_trip_grand,
        total_trip_km=total_trip_km,
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
