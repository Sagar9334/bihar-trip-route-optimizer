import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trip_database.db")

def init_database():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS destinations")
    cur.execute("DROP TABLE IF EXISTS circuits")

    cur.execute("""
        CREATE TABLE destinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            tagline TEXT NOT NULL,
            category TEXT NOT NULL,
            best_time TEXT NOT NULL,
            photo_jpg TEXT NOT NULL,
            photo_svg TEXT NOT NULL,
            food_low INTEGER NOT NULL,
            food_medium INTEGER NOT NULL,
            food_high INTEGER NOT NULL,
            hotel_low INTEGER NOT NULL,
            hotel_medium INTEGER NOT NULL,
            hotel_high INTEGER NOT NULL
        )
    """)

    destinations = [
        ("Bodh Gaya", "Mahabodhi Temple, Bodhi Tree & Great Buddha Statue", "Heritage & Peace", "Oct - Mar", "bodh_gaya.jpg", "bodh_gaya.svg", 300, 700, 1600, 500, 1500, 4200),
        ("Rajgir", "Glass Bridge, Zoo Safari, Ropeway & Vishwa Shanti Stupa", "Hills & Adventure", "Oct - Mar", "rajgir.jpg", "rajgir.svg", 300, 700, 1500, 500, 1400, 4000),
        ("Nalanda", "Ancient Nalanda University Ruins & Hiuen Tsang Hall", "Ancient Heritage", "Oct - Mar", "nalanda.jpg", "nalanda.svg", 250, 600, 1400, 450, 1200, 3500),
        ("Pawapuri", "Sacred White Marble Jal Mandir in a Lotus Pond", "Spiritual", "Oct - Mar", "pawapuri.jpg", "pawapuri.svg", 250, 550, 1300, 450, 1200, 3200),
        ("Valmiki Nagar", "Valmiki Tiger Reserve, Jungle Safari & Gandak River", "Wildlife & Nature", "Nov - Apr", "valmiki_nagar.jpg", "valmiki_nagar.svg", 350, 750, 1600, 600, 1600, 4500),
        ("Sasaram", "Sher Shah Suri Tomb, Rohtasgarh Fort & Heritage", "Royal History", "Oct - Feb", "sasaram.jpg", "sasaram.svg", 250, 600, 1400, 450, 1300, 3500),
        ("Kaimur", "Telhar Kund Waterfall, Tutla Bhawani & Scenic Hills", "Waterfalls & Hills", "Aug - Feb", "kaimur.jpg", "kaimur.svg", 300, 650, 1450, 500, 1400, 3600),
        ("Vaishali", "Ashoka Pillar, Relic Stupa & World Peace Pagoda", "History & Culture", "Oct - Mar", "vaishali.jpg", "vaishali.svg", 250, 600, 1350, 450, 1200, 3300),
        ("Sitamarhi", "Janaki Mandir, Punaura Dham & Sacred Ramayana Sites", "Spiritual", "Oct - Mar", "sitamarhi.jpg", "sitamarhi.svg", 250, 600, 1350, 450, 1250, 3400),
        ("Patna", "Bihar Museum, Golghar, Marine Drive & Patna Sahib", "City & Culture", "Oct - Mar", "patna.jpg", "patna.svg", 350, 800, 1800, 600, 1800, 4800),
    ]

    cur.executemany("""
        INSERT INTO destinations
        (name, tagline, category, best_time, photo_jpg, photo_svg,
         food_low, food_medium, food_high, hotel_low, hotel_medium, hotel_high)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, destinations)

    cur.execute("""
        CREATE TABLE circuits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            duration TEXT NOT NULL,
            days INTEGER NOT NULL,
            nights INTEGER NOT NULL,
            badge TEXT NOT NULL,
            summary TEXT NOT NULL,
            stops TEXT NOT NULL,
            photo_jpg TEXT NOT NULL,
            photo_svg TEXT NOT NULL,
            local_fare_low INTEGER NOT NULL,
            local_fare_medium INTEGER NOT NULL,
            local_fare_high INTEGER NOT NULL
        )
    """)

    circuits = [
        (
            "buddhist-heritage",
            "Buddhist & Heritage Circuit",
            "3 Days / 2 Nights",
            3, 2,
            "Most Popular",
            "Visit world-famous temples, ancient Nalanda University, and the Rajgir Glass Bridge in one smooth 3-day trip.",
            "Bodh Gaya,Nalanda,Rajgir,Pawapuri",
            "buddhist_heritage.jpg",
            "buddhist_heritage.svg",
            380, 1150, 4800
        ),
        (
            "eco-wildlife",
            "Eco-Adventure & Wildlife Circuit",
            "2 Days / 1 Night",
            2, 1,
            "Tiger Safari",
            "Spot Bengal tigers, enjoy thrilling jungle safaris at Valmiki Tiger Reserve, and relax by the Gandak river.",
            "Valmiki Nagar",
            "eco_wildlife.jpg",
            "eco_wildlife.svg",
            650, 1650, 5200
        ),
        (
            "forts-waterfalls",
            "Royal Forts & Waterfalls Circuit",
            "2 Days / 1 Night",
            2, 1,
            "Nature & Forts",
            "Explore the grand Sher Shah Suri Tomb in Sasaram and enjoy fresh waterfalls and valley views in Kaimur Hills.",
            "Sasaram,Kaimur",
            "forts_waterfalls.jpg",
            "forts_waterfalls.svg",
            340, 980, 4100
        ),
        (
            "ramayana-spiritual",
            "Ramayana & Spiritual Circuit",
            "2 Days / 1 Night",
            2, 1,
            "Family Special",
            "A peaceful family journey covering Sitamarhi Janaki Mandir, historic Vaishali, and Takht Sri Patna Sahib.",
            "Sitamarhi,Vaishali,Patna",
            "ramayana_spiritual.jpg",
            "ramayana_spiritual.svg",
            320, 950, 3900
        ),
        (
            "patna-rajgir-weekend",
            "Patna & Rajgir Weekend Trip",
            "2 Days / 1 Night",
            2, 1,
            "Weekend Getaway",
            "Enjoy Patna's museums and Ganga evening breeze on Day 1, followed by Rajgir's Glass Bridge and hills on Day 2.",
            "Patna,Rajgir",
            "patna_rajgir.jpg",
            "patna_rajgir.svg",
            240, 750, 3200
        ),
    ]

    cur.executemany("""
        INSERT INTO circuits
        (slug, name, duration, days, nights, badge, summary, stops,
         photo_jpg, photo_svg, local_fare_low, local_fare_medium, local_fare_high)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, circuits)

    conn.commit()
    conn.close()
    print("Database initialized successfully at:", DB_PATH)

if __name__ == "__main__":
    init_database()
