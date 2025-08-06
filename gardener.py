import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import string
import pytz # New import for timezone handling

DB_FILE = "plants.db"

# ==============================================================================
# CANONICAL LIST OF PLANTS AND PEOPLE
# ==============================================================================
PLANTS = [
    {"id": 1, "name": "Yucca #1", "location": "Bathroom Upstairs"},
    {"id": 2, "name": "Fiddle-leaf fig", "location": "Kitchen Upstairs"},
    {"id": 3, "name": "Monkey Leaf #1", "location": "Attic"},
    {"id": 4, "name": "Money Tree #1", "location": "Attic"},
    {"id": 5, "name": "African Milk Tree", "location": "Attic"},
    {"id": 6, "name": "Dwarf umbrella tree", "location": "Attic"},
    {"id": 7, "name": "Dracaena Marginata #1", "location": "Attic"},
    {"id": 8, "name": "Yucca #2", "location": "Bedroom"},
    {"id": 9, "name": "Chinese Money Plant", "location": "Bedroom"},
    {"id": 10, "name": "Flaming Katy #1", "location": "Bedroom"},
    {"id": 11, "name": "Weeping Fig", "location": "Bedroom"},
    {"id": 12, "name": "Golden Pothos ", "location": "Bathroom"},
    {"id": 13, "name": "Schlumbergera ", "location": "Toilet"},
    {"id": 14, "name": "Sansevieria Crocodile Rock", "location": "Toilet"},
    {"id": 15, "name": "Fishbone Prayer Plant", "location": "Toilet"},
    {"id": 16, "name": "Flaming Katy #2", "location": "Toilet"},
    {"id": 17, "name": "Song Of Jamaica", "location": "Kitchen"},
    {"id": 18, "name": "African Spear", "location": "Kitchen"},
    {"id": 19, "name": "Peace Lily", "location": "Kitchen"},
    {"id": 20, "name": "Yucca #3", "location": "In Front of the House"},
    {"id": 21, "name": "Giant Swiss Cheese Plant", "location": "Living Room"},
    {"id": 22, "name": "Bunny Ears Cactus", "location": "Living Room"},
    {"id": 23, "name": "Kentia Palm", "location": "Living Room"},
    {"id": 24, "name": "Money Tree #2", "location": "Living Room"},
    {"id": 25, "name": "Emerald Palm", "location": "Living Room"},
    {"id": 26, "name": "Giant White Bird Of Paradise", "location": "Living Room"},
    {"id": 27, "name": "Golden Cane Palm", "location": "Living Room"},
    {"id": 28, "name": "Cornstalk Dracaena", "location": "Living Room"},
    {"id": 29, "name": "Prayer Plant", "location": "Living Room"},
    {"id": 30, "name": "Dracaena Marginata #2", "location": "Living Room"},
    {"id": 31, "name": "Naked Lady", "location": "Living Room"},
    {"id": 32, "name": "Monkey #2", "location": "Living Room"},
    {"id": 33, "name": "Rubber Tree", "location": "Living Room"},
    {"id": 34, "name": "Swiss Cheese Plant", "location": "Living Room"},
    {"id": 35, "name": "Tropic Snow Dumbcane", "location": "Living Room"},
    {"id": 36, "name": "Sago Palm", "location": "Porch"},
    {"id": 37, "name": "Aloe Vera", "location": "Porch"},
    {"id": 38, "name": "Yucca #4", "location": "Porch"},
]

WATERED_BY_OPTIONS = ["Husband", "Wife"]

# --- Core Functions ---
def log_watering(plant_name, watered_by, location="", watering_type="Normal", notes="", custom_timestamp=None):
    """Logs a new watering event. Can accept a custom timestamp for simulation."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    timestamp_for_db = ""
    if custom_timestamp:
        timestamp_for_db = custom_timestamp.isoformat()
    else:
        utc_now = datetime.now(pytz.utc)
        local_tz = pytz.timezone("Europe/Berlin")
        local_now = utc_now.astimezone(local_tz)
        truncated_now = local_now.replace(minute=0, second=0, microsecond=0)
        timestamp_for_db = truncated_now.isoformat()

    cursor.execute("""INSERT INTO watering_log (Timestamp, Plant_Name, Plant_Location, Watered_By, Watering_Type, Notes) VALUES (?, ?, ?, ?, ?, ?)""", (timestamp_for_db, plant_name, location, watered_by, watering_type, notes))
    conn.commit()
    conn.close()
    
    if not custom_timestamp:
        print(f"  + Logged: {plant_name} ({watering_type}) watered by {watered_by}.")

def get_watering_status():
    """Reads the log and converts all timestamps to timezone-aware UTC."""
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM watering_log", conn)
    conn.close()
    if df.empty: return df
    
    df['Timestamp'] = pd.to_datetime(df['Timestamp'], format='mixed', utc=True)
    return df

def decide_turn(df):
    if df.empty: return "No data yet. Go water a plant!"
    now_aware = datetime.now(pytz.utc)
    recent_activity = df[df['Timestamp'] > (now_aware - timedelta(days=30))]
    if recent_activity.empty: return "No one has watered recently. Flip a coin!"
    counts = recent_activity['Watered_By'].value_counts()
    print("\n--- Watering Load (Last 30 Days) ---")
    print(counts)
    if len(counts) < 2:
        all_waterers = set(WATERED_BY_OPTIONS)
        last_waterer = set(counts.index)
        next_person_set = all_waterers - last_waterer
        if next_person_set: return f"\n>>> It is {next_person_set.pop()}'s turn to water the next plant."
        else: return "\n>>> It is anyone's turn to water the next plant."
    next_person = counts.idxmin()
    return f"\n>>> It is {next_person}'s turn to water the next plant."

def plot_summary_history(df):
    """Creates a daily summary bar chart with clean date labels."""
    if df.empty:
        print("No summary data to plot.")
        return
        
    df_copy = df.set_index('Timestamp')
    plot_data = df_copy.groupby([pd.Grouper(freq='D'), 'Watered_By']).size().unstack(fill_value=0)
    
    plot_data.index = plot_data.index.strftime('%Y-%m-%d')
    
    plot_data.plot(kind='bar', stacked=True, figsize=(12, 7))
    plt.title('Daily Watering Summary')
    plt.ylabel('Number of Plants Watered')
    plt.xlabel('Date')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig('watering_summary.png')
    print("Saved summary plot to watering_summary.png")
    plt.close()

def plot_detailed_timeline(df):
    """Creates a detailed event timeline with visual group separators and labels."""
    if df.empty:
        print("No detailed data to plot.")
        return
        
    df_sorted = df.sort_values(by=['Plant_Location', 'Plant_Name'])
    
    df_sorted['Action'] = df_sorted['Watered_By'] + ' (' + df_sorted['Watering_Type'] + ')'

    # Increase the figure height (e.g., from 12 to 18) to give each plant more
    # vertical space, making the plot less condensed.
    plt.figure(figsize=(16, 18))
    
    ax = sns.stripplot(
        data=df_sorted,
        x='Timestamp',
        y='Plant_Name',
        hue='Action',
        jitter=0.15,
        s=8,
        alpha=0.9
    )

    min_time = df_sorted['Timestamp'].min() - timedelta(days=1)
    max_time = df_sorted['Timestamp'].max() + timedelta(days=1)
    ax.set_xlim(min_time, max_time)

    y_labels = [label.get_text() for label in ax.get_yticklabels()]
    plant_to_location = pd.Series(df_sorted.Plant_Location.values, index=df_sorted.Plant_Name).to_dict()
    
    last_location = None
    location_indices = {}
    for i, label in enumerate(y_labels):
        current_location = plant_to_location.get(label)
        if current_location not in location_indices:
            location_indices[current_location] = []
        location_indices[current_location].append(i)
        
        if last_location is not None and current_location != last_location:
            ax.axhline(i - 0.5, color='black', linestyle='--', linewidth=1, alpha=0.7)
        last_location = current_location

    # --- FIX #1: Move Location Labels to the Right ---
    for location, indices in location_indices.items():
        if indices:
            mid_index = (indices[0] + indices[-1]) / 2
            # Place text to the right of the plot area, aligned left
            ax.text(1.01, mid_index, location, transform=ax.get_yaxis_transform(),
                    ha='left', va='center', fontsize=10, fontweight='bold')

    plt.title('Detailed Plant Watering Timeline', fontsize=16)
    plt.xlabel('Date and Time', fontsize=12)
    plt.ylabel('Plant', fontsize=12)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d %H:%M', tz=pytz.timezone("Europe/Berlin")))
    plt.xticks(rotation=25, ha='right')
    plt.grid(True, which='major', linestyle='--', linewidth='0.5', color='grey')
    
    # --- FIX #2: Move Legend outside the plot area (below) ---
    # Place legend outside the plot, at the bottom center.
    # `bbox_to_anchor` places it relative to the axes. (0.5, -0.2) is centered, below the plot.
    # `ncol` makes the legend horizontal.
    num_actions = len(df_sorted['Action'].unique())
    plt.legend(title='Action', loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=min(num_actions, 5))
    
    # Adjust layout to make space for location labels (right) and legend (bottom)
    plt.tight_layout(rect=(0, 0.15, 0.85, 1)) # rect=[left, bottom, right, top]
    plt.savefig('watering_timeline.png')
    print("Saved detailed timeline to watering_timeline.png")
    plt.close()

def interactive_log_entry():
    """Guides the user through logging, with conditional fertilizer question."""
    print("\n--- Log a New Watering Event ---")
    
    locations = sorted(list(set(p['location'] for p in PLANTS)))
    location_map = {string.ascii_uppercase[i]: loc for i, loc in enumerate(locations)}

    print("GROUPS (by letter):")
    for letter, loc in location_map.items():
        count = sum(1 for p in PLANTS if p['location'] == loc)
        print(f"  {letter}: {loc} ({count} plants)")

    print("\nINDIVIDUAL PLANTS (by number):")
    for plant in PLANTS:
        print(f"  {plant['id']}: {plant['name']} ({plant['location']})")

    plants_to_log = []
    while not plants_to_log:
        choice_str = input("\nEnter plant numbers, group letters, 'ALL', or a combination (e.g., A, D, 32): ").strip()
        
        selected_plant_ids = set()
        input_is_valid = True

        if choice_str.upper() == 'ALL':
            selected_plant_ids = {p['id'] for p in PLANTS}
        else:
            for command in [c.strip().upper() for c in choice_str.split(',')]:
                if not command: continue
                if command.isdigit():
                    plant_id = int(command)
                    if any(p['id'] == plant_id for p in PLANTS): selected_plant_ids.add(plant_id)
                    else: print(f"❌ Invalid plant number found: {plant_id}"); input_is_valid = False; break
                elif command in location_map:
                    location = location_map[command]
                    for plant in PLANTS:
                        if plant['location'] == location: selected_plant_ids.add(plant['id'])
                else:
                    print(f"❌ Invalid input found: '{command}' is not a valid number or group letter."); input_is_valid = False; break
        
        if not input_is_valid: continue
        if not selected_plant_ids: print("❌ No plants were selected. Please try again."); continue

        plant_id_map = {p['id']: p for p in PLANTS}
        final_plants_to_log = [plant_id_map[pid] for pid in sorted(list(selected_plant_ids))]
        
        print("\nYou have selected the following plants to log:")
        if len(final_plants_to_log) > 10: print(f"  A total of {len(final_plants_to_log)} plants.")
        else:
            for p in final_plants_to_log: print(f"  - {p['name']} ({p['location']})")
        
        confirm = input(f"\nLog {len(final_plants_to_log)} events? (y/n): ").lower()
        if confirm == 'y':
            plants_to_log = final_plants_to_log
        else:
            print("Cancelled. Please make another selection.")

    print("\nWho watered the plant(s)?")
    for i, person in enumerate(WATERED_BY_OPTIONS, 1): print(f"  {i}: {person}")
    
    person_choice = None
    while person_choice is None:
        try:
            person_id = int(input("Enter the number of the person: "))
            if 1 <= person_id <= len(WATERED_BY_OPTIONS):
                person_choice = WATERED_BY_OPTIONS[person_id - 1]
            else: print("❌ Invalid number. Please try again.")
        except ValueError: print("❌ Please enter a number.")

    watering_type = "Normal"
    if person_choice == "Husband":
        fertilizer_q = input("Did you use fertilizer? (y/n): ").lower()
        if fertilizer_q == 'y':
            watering_type = "Fertilized"

    notes = input(f"Enter any notes for this batch (Watering Type: {watering_type}): ")

    print(f"\n✅ Logging {len(plants_to_log)} event(s)...")
    for plant in plants_to_log:
        log_watering(
            plant_name=plant['name'],
            watered_by=person_choice,
            location=plant['location'],
            watering_type=watering_type,
            notes=notes
        )
        
# ==============================================================================
# NEW: DEMO DATA GENERATION
# ==============================================================================
# def generate_demo_data():
#     """Wipes the current database and generates a new one with simulated historical data."""
#     print("\n--- Demo Data Generator ---")
#     if os.path.exists(DB_FILE):
#         confirm = input(f"⚠️ This will permanently delete '{DB_FILE}' and all its data. Continue? (y/n): ").lower()
#         if confirm != 'y':
#             print("Cancelled.")
#             return
#         os.remove(DB_FILE)

#     # Recreate the database from the schema
#     with open('schema.sql', 'r') as f:
#         sql_script = f.read()
#     conn = sqlite3.connect(DB_FILE)
#     conn.executescript(sql_script)
#     conn.close()
    
#     print("Generating simulated data for the last 90 days...")
#     local_tz = pytz.timezone("Europe/Berlin")
#     today = datetime.now(local_tz)
    
#     for i in range(90, 0, -1):
#         current_date = today - timedelta(days=i)
        
#         if random.random() < 0.7:
#             is_weekend = current_date.weekday() >= 5
#             person = random.choice(["Husband", "Husband", "Wife"]) if is_weekend else random.choice(["Wife", "Wife", "Husband"])
            
#             plants_to_water_this_session = []
#             if random.random() < 0.8:
#                 locations = sorted(list(set(p['location'] for p in PLANTS)))
#                 chosen_location = random.choice(locations)
#                 plants_to_water_this_session = [p for p in PLANTS if p['location'] == chosen_location]
#             else:
#                 num_plants = random.randint(1, 3)
#                 plants_to_water_this_session = random.sample(PLANTS, num_plants)
            
#             watering_type = "Normal"
#             if person == "Husband" and random.random() < 0.3:
#                 watering_type = "Fertilized"
            
#             simulated_hour = random.randint(8, 20)
#             simulated_timestamp = current_date.replace(hour=simulated_hour, minute=0, second=0, microsecond=0)

#             for plant in plants_to_water_this_session:
#                 log_watering(
#                     plant_name=plant['name'],
#                     watered_by=person,
#                     location=plant['location'],
#                     watering_type=watering_type,
#                     notes="Simulated entry",
#                     custom_timestamp=simulated_timestamp
#                 )
#     print("✅ Demo database generated successfully!")

def run_analysis_and_plots():
    print("\n--- Running Analysis & Generating Plots ---")
    full_log = get_watering_status()
    if full_log.empty:
        print("Database is empty. Nothing to analyze.")
        return
    print(decide_turn(full_log))
    plot_detailed_timeline(full_log)
    plot_summary_history(full_log)

if __name__ == "__main__":
    print("--- 🪴 Plant Watering Responsibility Matrix 🪴 ---")
    print("What would you like to do?")
    print("  1: Log a new watering event")
    print("  2: Run analysis only")
    
    main_choice = None
    while main_choice is None:
        try:
            choice_input = int(input("Enter your choice (1 or 2): "))
            if choice_input in [1, 2]:
                main_choice = choice_input
            else:
                print("❌ Invalid choice. Please enter 1 or 2.")
        except ValueError:
            print("❌ Please enter a number.")
            
    if main_choice == 1:
        interactive_log_entry()
        run_analysis_and_plots()
    elif main_choice == 2:
        run_analysis_and_plots()
        
    print("\nAll done!")