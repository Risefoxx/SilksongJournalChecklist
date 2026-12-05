const CSHARP_HEADER = new Uint8Array([
    0, 1, 0, 0, 0, 255, 255, 255, 255, 1, 0,
    0, 0, 0, 0, 0, 0, 6, 1, 0, 0, 0
]);

function removeHeader(data) {
    const body = data.slice(CSHARP_HEADER.length, -1);

    let lengthCount = 0;

    for (let i = 0; i < 5; i++) {
        lengthCount++;

        if ((body[i] & 0x80) === 0) {
            break;
        }
    }

    return body.slice(lengthCount);
}

const AES_KEY = "UKu52ePUBwetZ9wNX88o54dnfKRu0T1l";

function decodeSilksongSave(data) {
    const b64Bytes = removeHeader(data);

    const base64 = Array.from(b64Bytes)
        .map(byte => String.fromCharCode(byte))
        .join("");

    const encrypted = CryptoJS.enc.Base64.parse(base64);

    const decrypted = CryptoJS.AES.decrypt(
        { ciphertext: encrypted },
        CryptoJS.enc.Utf8.parse(AES_KEY),
        {
            mode: CryptoJS.mode.ECB,
            padding: CryptoJS.pad.Pkcs7
        }
    );

    const json = decrypted.toString(CryptoJS.enc.Utf8);

    return JSON.parse(json);
}

async function loadJournalMap() {
    const response = await fetch("utils/journal.json");
    const data = await response.json();

    const journalMap = {};

    for (const category of data.categories) {
        for (const item of category.items) {
            const flag = item.flag;

            if (flag) {
                journalMap[flag] = {
                    label: item.label,
                    required: item.required ?? null,
                    link: item.link ?? null,
                    map: item.map ?? null
                };
            }
        }
    }

    return journalMap;
}

function processJournal(save, journalMap) {
    const journal = save.playerData.EnemyJournalKillData;
    const unmapped = [];

    for (const entry of journal.list) {
        const match = journalMap[entry.Name];

        if (match === undefined) {
            unmapped.push(entry.Name);
            continue;
        }

        entry.Name = match.label;
        entry.Record.Required = match.required;
        entry.Link = match.link;
        entry.Map = match.map;
    }

    return unmapped;
}

function groupEnemies(journal, enemyAreas) {
    const grouped = {};

    for (const enemy of journal.list) {
        const record = enemy.Record;

        if (record.Kills >= record.Required) {
            continue;
        }

        const name = enemy.Name;

        if (!(name in enemyAreas)) {
            continue;
        }

        for (const area of enemyAreas[name].areas) {
            if (!(area in grouped)) {
                grouped[area] = [];
            }

            grouped[area].push(enemy);
        }
    }

    return grouped;
}

async function loadEnemyAreas() {
    const response = await fetch("utils/enemy_areas.json");
    return await response.json();
}

const fileInput = document.getElementById("save-file");
const processButton = document.getElementById("process-button");
console.log("Button:", processButton);

processButton.addEventListener("click", async () => {
    const file = fileInput.files[0];

    if (!file) {
        alert("Please select a save file.");
        return;
    }

    try {
        const data = new Uint8Array(await file.arrayBuffer());

        const save = decodeSilksongSave(data);

        const journalMap = await loadJournalMap();
        const unmapped = processJournal(save, journalMap);

        const enemyAreas = await loadEnemyAreas();

        const journal = save.playerData.EnemyJournalKillData;
        const grouped = groupEnemies(journal, enemyAreas);

        let totalKills = 0;
        let totalRequired = 0;

        for (const enemy of journal.list) {
            totalKills += Math.min(enemy.Record.Kills, enemy.Record.Required);
            totalRequired += enemy.Record.Required;
        }

        const percentage = (totalKills / totalRequired) * 100;

        const progress = document.getElementById("progress");
        progress.textContent = `Journal completion: ${percentage.toFixed(1)}%`;

        console.log("Unmapped enemies:", unmapped);
        console.log("Grouped enemies:", grouped);

        const results = document.getElementById("results");
        results.innerHTML = "";

        for (const area in grouped) {
            const areaHeading = document.createElement("h2");
            areaHeading.textContent = area;
            results.appendChild(areaHeading);

            for (const enemy of grouped[area]) {
                const paragraph = document.createElement("p");

                if (enemy.Link) {
                    const link = document.createElement("a");
                    link.href = enemy.Link;
                    link.textContent = enemy.Name;
                    link.target = "_blank";
                    paragraph.appendChild(link);
                } else {
                    paragraph.textContent = enemy.Name;
                }

                const progress = document.createTextNode(
                    ` (${enemy.Record.Kills}/${enemy.Record.Required})`
                );

                paragraph.appendChild(progress);
                results.appendChild(paragraph);
            }
        }

        alert("Journal processed successfully!");

    } catch (error) {
        console.error(error);
        alert("Failed to process save file. Check the console for details.");
    }
});