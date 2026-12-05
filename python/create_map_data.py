import requests
import re
from urllib.parse import urljoin, unquote, quote
from pprint import pprint
import json

URL = "https://hollowknight.wiki/mw/api.php"

HEADERS = {
    "User-Agent": "SilksongJournal/1.0"
}

BLOCKLIST = {
    "The Citadel"
}

def get_areas():
    params = {
        "action": "query",
        "titles": "Areas (Silksong)",
        "prop": "revisions",
        "rvprop": "content",
        "format": "json"
    }

    response = requests.get(URL, params=params)
    response.raise_for_status()
    data = response.json()

    pages = data["query"]["pages"]
    page = next(iter(pages.values()))
    content = page["revisions"][0]["*"]

    # isolate alphabetical list
    section = content.split("<h2>Alphabetical List</h2>")[1]
    section = section.split("</div>")[0]

    # extract wiki links
    matches = re.findall(r"\[\[(.*?)\]\]", section)

    areas = []

    for match in matches:
        parts = match.split("|")

        page_title = parts[0]
        area_name = parts[-1]

        if area_name in BLOCKLIST:
            continue

        areas.append({
            "name": area_name,
            "url": "https://hollowknight.wiki/w/" + quote(
                page_title.replace(" ", "_")
            )
        })

    return areas

def get_enemies(area_url):
    page_title = unquote(area_url.rsplit("/", 1)[-1]).replace("_", " ")

    params = {
        "action": "parse",
        "page": page_title,
        "prop": "text",
        "format": "json"
    }

    response = requests.get(URL, params=params)
    response.raise_for_status()

    data = response.json()
    html = data["parse"]["text"]["*"]

    # find the enemies section
    enemy_section = re.search(
        r"<center>Enemies</center>(.*?)</td>",
        html,
        re.DOTALL
    )

    if enemy_section is None:
        return []

    # extract enemy links
    matches = re.findall(
        r'<a href="([^"]+)"[^>]*><span class="ajaxttlink">(.*?)</span></a>',
        enemy_section.group(1)
    )

    enemies = []

    for url, name in matches:
        enemies.append({
            "name": name,
            "url": "https://hollowknight.wiki" + url
        })

    return enemies

def create_enemy_data(areas):
    enemy_data = {}

    for area in areas:
        enemies = get_enemies(area["url"])

        for enemy in enemies:
            name = enemy["name"]

            if name not in enemy_data:
                enemy_data[name] = {
                    "areas": []
                }

            enemy_data[name]["areas"].append(area["name"])

    return enemy_data

areas = get_areas()
for area in areas:
    print(area["name"], area["url"])

enemies = get_enemies(areas[0]["url"])
for enemy in enemies:
    print(enemy["name"], enemy["url"])

# create json
enemy_data = create_enemy_data(areas)
with open("enemy_areas.json", "w", encoding="utf-8") as f:
    json.dump(enemy_data, f, indent=4, ensure_ascii=False)