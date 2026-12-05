import json
from python.decrypt import decode_silksong_save

OUTPUT_DIR = "./output/"

def load_journal_map(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    journal_map = {}
    for category in data["categories"]:
        for item in category["items"]:
            flag = item.get("flag")
            if flag:
                journal_map[flag] = {
                    "label": item["label"],
                    "required": item.get("required"),
                    "link": item.get("link"),
                    "map": item.get("map"),
                }
    return journal_map

def process_journal(save: dict, journal_map: dict) -> list:
    journal = save["playerData"]["EnemyJournalKillData"]

    unmapped = []

    for entry in journal["list"]:
        match = journal_map.get(entry["Name"])

        if match is None:
            unmapped.append(entry["Name"])
            continue

        entry["Name"] = match["label"]
        entry["Record"]["Required"] = match["required"]
        entry["Link"] = match["link"]
        entry["Map"] = match["map"]

    return unmapped

def group_enemies(journal, enemy_areas):
    grouped = {}

    for enemy in journal["list"]:
        record = enemy["Record"]

        # skip completed entries
        if record["Kills"] >= record["Required"]:
            continue

        name = enemy["Name"]

        if name not in enemy_areas:
            continue

        for area in enemy_areas[name]["areas"]:
            if area not in grouped:
                grouped[area] = []

            grouped[area].append(enemy)

    return grouped

def create_journal_file():
    # decode save
    save = decode_silksong_save("user1.dat")

    # process journal
    journal_map = load_journal_map("./utils/journal.json")
    unmapped = process_journal(save, journal_map)

    if unmapped:
        print("No match for:", unmapped)

    # load enemy area data
    with open("./utils/enemy_areas.json", encoding="utf-8") as f:
        enemy_areas = json.load(f)

    # group incomplete enemies
    journal = save["playerData"]["EnemyJournalKillData"]
    grouped = group_enemies(journal, enemy_areas)

    # Save final file
    with open(f"{OUTPUT_DIR}grouped_enemies.json", "w", encoding="utf-8") as f:
        json.dump(grouped, f, indent=4, ensure_ascii=False)

if __name__ == "__main__":
    create_journal_file()