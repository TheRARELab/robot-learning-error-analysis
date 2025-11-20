const NEUTRAL_LABELS = new Set(["Time", "Success", "Failure"]);

const FAILURE_DETAILS = {
    "Safety Conflict":
        "Unintended physical contact between the human and robot outside the designed workflow.",
    "Safety Avoidance":
        "Human visibly alters their trajectory to avoid potential contact with the robot.",
    "Passive Wait":
        "Human remains idle while useful work is available because they defer to the robot.",
    "Redundant Retrieval":
        "Both agents retrieve the same item, wasting effort through duplication.",
    "Task Model Uncertainty":
        "Human hesitates due to uncertainty about the next task step or target.",
    "Capability Miscalibration":
        "Human waits for a robot capability that does not exist or will not execute.",
    "Missed Grab":
        "Human or robot attempts to grasp an item but fails to secure it.",
    Slippage:
        "Bottle unintentionally slips from grasp during motion, requiring recovery."
};

const kindColors = {
    Safety: "#f97316",
    Timing: "#22c55e",
    Effort: "#eab308",
    Execution: "#a855f7"
};

const searchInput = document.getElementById("searchFail");
const grid = document.getElementById("failureGrid");
const emptyState = document.getElementById("emptyState");
const totalCount = document.getElementById("totalCount");
const videoCount = document.getElementById("videoCount");

async function loadCSV() {
    const response = await fetch("data/combined_rater_with_embed.csv?_=" + Date.now());
    const text = await response.text();
    return text
        .trim()
        .split("\n")
        .map(line => line.split(","));
}

function formatLabel(label) {
    return label
        .split("_")
        .map(piece => piece.charAt(0).toUpperCase() + piece.slice(1))
        .join(" ");
}

function deriveKind(label) {
    if (/safety/i.test(label)) return "Safety";
    if (/tim|wait|uncertainty|capability/i.test(label)) return "Timing";
    if (/effort|redundant/i.test(label)) return "Effort";
    return "Execution";
}

function renderFailures(rows) {
    const header = rows[0];
    // CSV format: filename,video_id,embed_url,label,rater,start,end
    const failures = new Map();

    for (let i = 1; i < rows.length; i++) {
        const [filename, video_id, embed_url, rawLabel, rater, start, end] = rows[i];
        if (!rawLabel || NEUTRAL_LABELS.has(rawLabel.trim())) continue;
        const label = rawLabel.trim();

        if (!failures.has(label)) {
            failures.set(label, {
                label,
                videos: new Set(),
                occurrences: 0
            });
        }

        const entry = failures.get(label);
        entry.videos.add(filename);
        // Count occurrences where start and end are provided
        if (start && end && start !== "NA" && end !== "NA") {
            entry.occurrences += 1;
        }
    }

    const failureList = Array.from(failures.values()).sort((a, b) =>
        a.label.localeCompare(b.label)
    );

    totalCount.textContent = `${failureList.length} failures`;
    const totalVideos = failureList.reduce(
        (sum, item) => sum + item.videos.size,
        0
    );
    videoCount.textContent = `${totalVideos} videos impacted`;

    function applyFilter(term) {
        const lower = term.trim().toLowerCase();
        let any = false;
        grid.innerHTML = "";

        failureList.forEach(item => {
            if (lower && !item.label.toLowerCase().includes(lower)) {
                return;
            }

            any = true;
            const pretty = formatLabel(item.label);
            const kind = deriveKind(item.label);
            const definition =
                FAILURE_DETAILS[pretty] ||
                FAILURE_DETAILS[item.label] ||
                "No description recorded yet.";

            const card = document.createElement("article");
            card.className = "failure-card";
            card.innerHTML = `
        <div class="meta-row">
          <span style="color:${kindColors[kind] || "#38bdf8"}">${kind}</span>
          <span>${item.videos.size} videos</span>
        </div>
        <h3>${pretty}</h3>
        <p>${definition}</p>
        <div class="tooltip">
          ${definition}
        </div>
      `;
            card.addEventListener("click", () => {
                window.location.href = "codebook/codebook.html#" + encodeURIComponent(item.label);
            });
            grid.appendChild(card);
        });

        emptyState.hidden = any;
    }

    applyFilter("");
    searchInput.addEventListener("input", e => applyFilter(e.target.value));
}

loadCSV().then(renderFailures).catch(err => {
    grid.innerHTML = `<div class="empty-state">Failed to load CSV: ${err.message}</div>`;
    emptyState.hidden = true;
});

