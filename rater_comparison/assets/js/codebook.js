// ---------- Configuration: update this object with your actual clips ----------

const FAILURES = [
    {
        id: "safety-conflict",
        name: "Safety Conflict",
        family: "Safety / Physical interaction",
        kindTags: ["safety"],
        definition:
            "Unintended physical contact between the participant and the robot that is not part of an intended handover or workspace layout.",
        notes: [
            "Includes bumps, blocking motions, and collisions that force the human to change their action.",
            "Exclude deliberate, safe handovers or touches that are part of the designed interaction."
        ],
        onset: "First frame where human and robot body make unintended contact.",
        offset:
            "First frame after contact stops and no body part is touching the robot.",
        examples: [
            {
                label: "Collision at shelf",
                src: "videos/0211.mp4"
            }
        ]
    },
    {
        id: "safety-avoidance",
        name: "Safety Avoidance",
        family: "Safety / Near-contact",
        kindTags: ["safety"],
        definition:
            "The participant visibly alters their motion to avoid potential contact with the robot, even though no contact occurs.",
        notes: [
            "Typical cues: pulling a hand back, yielding space, or pausing until the robot has moved away.",
            "Exclude idle waiting driven by task uncertainty or expectation that the robot will act."
        ],
        onset:
            "First frame where the avoidance motion begins because the robot is near.",
        offset: "Treated as a point event at onset (no explicit offset).",
        examples: [
            {
                label: "Human backs away from robot arm",
                src: "videos/safety_avoidance_example_01.mp4"
            }
        ]
    },
    {
        id: "passive-wait",
        name: "Passive Wait",
        family: "Temporal coordination",
        kindTags: ["timing"],
        definition:
            "The participant is idle while the task could progress, deviating from the optimal pattern where both collaborators work in parallel.",
        notes: [
            "Includes waiting for the robot to finish a retrieval when an independent human action is available.",
            "Exclude justified waits where no meaningful human action is possible."
        ],
        onset:
            "First frame where the human becomes still and stops task-relevant motion while work is available.",
        offset:
            "First frame where the human resumes task-relevant action (e.g., reaching, moving an item).",
        examples: [
            {
                label: "Human waits for robot to finish placing bottle",
                src: "videos/passive_wait_example_01.mp4"
            },
            {
                label: "Delayed start on second bottle",
                src: "videos/passive_wait_example_02.mp4"
            }
        ]
    },
    {
        id: "redundant-retrieval",
        name: "Redundant Retrieval",
        family: "Task efficiency",
        kindTags: ["effort"],
        definition:
            "Duplicate retrieval of the same item by both agents, resulting in wasted effort.",
        notes: [
            "Typical pattern: both reach for the same bottle or box; the second retrieval is unnecessary.",
            "Exclude cases where the second retrieval corrects an earlier error."
        ],
        onset:
            "First frame where the second agent initiates the duplicate retrieval (reach or grasp toward an item already retrieved).",
        offset: "Treated as a point event at initiation of the duplicate action.",
        examples: [
            {
                label: "Both agents grab the same bottle",
                src: "videos/redundant_retrieval_example_01.mp4"
            }
        ]
    },
    {
        id: "task-model-uncertainty",
        name: "Task Model Uncertainty",
        family: "High-level coordination",
        kindTags: ["timing", "effort"],
        definition:
            "The participant appears unsure about what to do next because they do not fully understand or recall the task sequence.",
        notes: [
            "Includes hesitating with a box in the wrong location or looking between possible targets without acting.",
            "Exclude waiting driven primarily by expectation that the robot will act (see Capability Miscalibration)."
        ],
        onset:
            "First clear cue of uncertainty, such as the box remaining in a non-ready location or the hand hovering without committing.",
        offset:
            "Frame where the participant resolves the uncertainty by taking a concrete task action or clearly abandoning the attempt.",
        examples: [
            {
                label: "Uncertain where to place the box",
                src: "videos/task_model_uncertainty_example_01.mp4"
            }
        ]
    },
    {
        id: "capability-miscalibration",
        name: "Capability Miscalibration",
        family: "High-level coordination",
        kindTags: ["timing"],
        definition:
            "The participant overestimates or misunderstands the robot’s capabilities and waits for it to perform an action it cannot or will not perform.",
        notes: [
            "Example: human waits for the robot to verify or move the box to the ready area, then eventually moves it themselves.",
            "Driven by incorrect beliefs about what the robot is responsible for."
        ],
        onset:
            "First idle frame where the only apparent reason to wait is the expectation that the robot will perform the action.",
        offset:
            "First frame where the participant abandons that expectation and proceeds themselves (e.g., moves the box).",
        examples: [
            {
                label: "Human expects robot to move box",
                src: "videos/capability_miscalibration_example_01.mp4"
            }
        ]
    },
    {
        id: "missed-grab",
        name: "Missed Grab",
        family: "Low-level control",
        kindTags: ["lowlevel"],
        definition:
            "The human or robot attempts to grasp a bottle but fails; the hand or gripper closes without securing the item.",
        notes: [
            "Requires a clear grasp attempt followed by failure to take control of the object.",
            "Often followed by a corrective re-grasp."
        ],
        onset: "Frame where the hand or gripper closes without the bottle.",
        offset:
            "Frame where the agent begins the corrective action or repeats the grasp.",
        examples: [
            {
                label: "Robot closes gripper on empty space",
                src: "videos/missed_grab_example_01.mp4"
            }
        ]
    },
    {
        id: "slippage",
        name: "Slippage",
        family: "Low-level control",
        kindTags: ["lowlevel"],
        definition:
            "The bottle unintentionally slips out of the human’s or robot’s grasp during transport or manipulation.",
        notes: [
            "Includes full drops and partial slips that require recovery.",
            "Exclude deliberate placement or release of the bottle."
        ],
        onset:
            "First frame where the bottle starts to slip relative to the hand or gripper.",
        offset:
            "Frame where the bottle comes to rest or is successfully re-captured.",
        examples: [
            {
                label: "Bottle dropped during handover",
                src: "videos/slippage_example_01.mp4"
            }
        ]
    }
];

// ---------- UI logic ----------

let categoryList, searchInput, detailName, familyLabel, tagRow;
let detailDefinition, detailNotes, detailOnset, detailOffset;
let videoGrid, noVideoMessage;
let activeId = null;

function initElements() {
    categoryList = document.getElementById("categoryList");
    searchInput = document.getElementById("searchInput");
    detailName = document.getElementById("detailName");
    familyLabel = document.getElementById("familyLabel");
    tagRow = document.getElementById("tagRow");
    detailDefinition = document.getElementById("detailDefinition");
    detailNotes = document.getElementById("detailNotes");
    detailOnset = document.getElementById("detailOnset");
    detailOffset = document.getElementById("detailOffset");
    videoGrid = document.getElementById("videoGrid");
    noVideoMessage = document.getElementById("noVideoMessage");
}

function kindToLabel(kind) {
    switch (kind) {
        case "safety":
            return { text: "Safety", cls: "kind-safety" };
        case "timing":
            return { text: "Timing / Coordination", cls: "kind-timing" };
        case "effort":
            return { text: "Task Effort", cls: "kind-effort" };
        case "lowlevel":
            return { text: "Execution", cls: "kind-lowlevel" };
        default:
            return { text: "Other", cls: "" };
    }
}

function renderSidebar(filter = "") {
    categoryList.innerHTML = "";
    const lower = filter.trim().toLowerCase();

    FAILURES.forEach((f, idx) => {
        const haystack = `${f.name} ${f.family}`.toLowerCase();
        if (lower && !haystack.includes(lower)) return;

        const li = document.createElement("li");
        li.className = "category-item";
        li.dataset.id = f.id;

        if (activeId === null && idx === 0) {
            activeId = f.id;
        }
        if (f.id === activeId) {
            li.classList.add("active");
        }

        const name = document.createElement("div");
        name.className = "cat-name";
        name.textContent = f.name;

        const fam = document.createElement("div");
        fam.className = "cat-family";
        fam.textContent = f.family;

        const meta = document.createElement("div");
        meta.className = "cat-meta";
        meta.innerHTML =
            `<span>${f.kindTags.map(k => kindToLabel(k).text).join(" · ")}</span>`;

        li.appendChild(name);
        li.appendChild(fam);
        li.appendChild(meta);
        li.addEventListener("click", () => {
            activeId = f.id;
            updateActiveCategory();
            updateSidebarActive();
        });
        categoryList.appendChild(li);
    });
}

function updateSidebarActive() {
    [...categoryList.children].forEach(li => {
        li.classList.toggle("active", li.dataset.id === activeId);
    });
}

function updateActiveCategory() {
    const f = FAILURES.find(x => x.id === activeId);
    if (!f) return;

    detailName.textContent = f.name;
    familyLabel.textContent = f.family || "";

    // tags
    tagRow.innerHTML = "";
    f.kindTags.forEach(kind => {
        const info = kindToLabel(kind);
        const t = document.createElement("div");
        t.className = `tag ${info.cls ? "kind-" + kind : ""}`;
        t.textContent = info.text;
        tagRow.appendChild(t);
    });

    // definition and notes
    detailDefinition.textContent = f.definition;
    detailNotes.innerHTML = "";
    (f.notes || []).forEach(n => {
        const li = document.createElement("li");
        li.textContent = n;
        detailNotes.appendChild(li);
    });

    detailOnset.textContent = f.onset || "—";
    detailOffset.textContent = f.offset || "—";

    renderVideos(f.examples || []);
}

function renderVideos(examples) {
    videoGrid.innerHTML = "";
    const count = examples.length;

    if (!count) {
        videoGrid.style.display = "none";
        noVideoMessage.style.display = "block";
        return;
    }

    videoGrid.style.display = "grid";
    noVideoMessage.style.display = "none";

    examples.forEach((ex, idx) => {
        const wrapper = document.createElement("div");
        wrapper.className = "video-item";

        const video = document.createElement("video");
        video.src = ex.src;
        video.controls = true;
        video.loop = true;
        video.muted = true;
        video.autoplay = true;
        video.playsInline = true;
        video.preload = "metadata";
        video.setAttribute("muted", "");
        video.setAttribute("autoplay", "");

        video.addEventListener("canplay", () => {
            const playPromise = video.play();
            if (playPromise) {
                playPromise.catch(() => { });
            }
        });

        const label = document.createElement("div");
        label.className = "video-label";
        label.textContent = ex.label || `Example ${idx + 1}`;

        wrapper.appendChild(video);
        wrapper.appendChild(label);
        videoGrid.appendChild(wrapper);
    });

    // Ensure autoplay kick-starts even if canplay has already fired.
    requestAnimationFrame(() => {
        videoGrid.querySelectorAll("video").forEach(video => {
            const playPromise = video.play();
            if (playPromise) {
                playPromise.catch(() => { });
            }
        });
    });
}

function setupEventListeners() {
    searchInput.addEventListener("input", e => {
        renderSidebar(e.target.value);
        updateActiveCategory();
    });

    document.addEventListener("keydown", e => {
        if (!["ArrowLeft", "ArrowRight"].includes(e.key)) return;
        const filteredIds = [...categoryList.children].map(li => li.dataset.id);
        const idx = filteredIds.indexOf(activeId);
        if (idx === -1) return;
        const nextIdx =
            e.key === "ArrowRight"
                ? Math.min(filteredIds.length - 1, idx + 1)
                : Math.max(0, idx - 1);
        activeId = filteredIds[nextIdx];
        updateActiveCategory();
        updateSidebarActive();
    });
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        initElements();
        setupEventListeners();
        renderSidebar();
        updateActiveCategory();
    });
} else {
    initElements();
    setupEventListeners();
    renderSidebar();
    updateActiveCategory();
}

