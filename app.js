const STORAGE_KEY = "supply-chain-blockchain-demo";

const STATUS_OPTIONS = [
    "raw_material_sourced",
    "manufactured",
    "quality_checked",
    "packaged",
    "shipped",
    "in_transit",
    "customs_cleared",
    "warehouse_stored",
    "out_for_delivery",
    "delivered",
];

const SEEDED_ENTRIES = [
    {
        product_name: "GENESIS",
        origin: "N/A",
        destination: "N/A",
        quantity: 0,
        status: "genesis",
        handler: "System",
        notes: "Origin block of the supply chain blockchain.",
    },
    {
        product_name: "SmartPhone X200",
        origin: "Inner Mongolia, China (Mining Site)",
        destination: "Shenzhen Electronics Park, China",
        quantity: 1000,
        status: "raw_material_sourced",
        handler: "GlobalMinerals Ltd.",
        notes: "Batch #RM-2026-04A. Rare-earth materials extracted and packed.",
    },
    {
        product_name: "SmartPhone X200",
        origin: "Shenzhen Electronics Park, China",
        destination: "Assembly Line B3, Shenzhen Factory",
        quantity: 1000,
        status: "manufactured",
        handler: "TechAssemble Corp.",
        notes: "PCB soldering, screen bonding, and chassis assembly completed.",
    },
    {
        product_name: "SmartPhone X200",
        origin: "Assembly Line B3, Shenzhen Factory",
        destination: "QA Lab - Floor 5, Shenzhen Factory",
        quantity: 1000,
        status: "quality_checked",
        handler: "QualityFirst Inspections",
        notes: "All units passed functional and drop tests. Defect rate: 0.0%.",
    },
    {
        product_name: "SmartPhone X200",
        origin: "QA Lab, Shenzhen Factory",
        destination: "Packaging Centre, Shenzhen",
        quantity: 1000,
        status: "packaged",
        handler: "PackPro Solutions",
        notes: "Retail boxes sealed. Master cartons prepared for sea freight.",
    },
    {
        product_name: "SmartPhone X200",
        origin: "Shenzhen Port, China",
        destination: "Nhava Sheva Port, Mumbai, India",
        quantity: 1000,
        status: "shipped",
        handler: "OceanFreight Carriers",
        notes: "Container OOCL-4421987-B assigned. Estimated transit: 18 days.",
    },
    {
        product_name: "SmartPhone X200",
        origin: "Nhava Sheva Port, Mumbai, India",
        destination: "JNPT Customs Examination Area, Mumbai",
        quantity: 1000,
        status: "customs_cleared",
        handler: "IndiaCustoms Authority",
        notes: "Import declaration filed and duties paid. Clearance complete.",
    },
    {
        product_name: "SmartPhone X200",
        origin: "JNPT Customs Area, Mumbai",
        destination: "Regional Distribution Warehouse, Navi Mumbai",
        quantity: 1000,
        status: "warehouse_stored",
        handler: "FastStore Logistics",
        notes: "RFID tags scanned and stock received into Rack-7, Bay-C.",
    },
    {
        product_name: "SmartPhone X200",
        origin: "Regional Distribution Warehouse, Navi Mumbai",
        destination: "Customer - Mumbai Metropolitan Area",
        quantity: 1000,
        status: "delivered",
        handler: "QuickDrop Couriers",
        notes: "All units dispatched to 12 retail outlets with signed delivery proof.",
    },
];

class Block {
    constructor(index, timestamp, data, previousHash, hash) {
        this.index = index;
        this.timestamp = timestamp;
        this.data = data;
        this.previousHash = previousHash;
        this.hash = hash;
    }
}

class Blockchain {
    constructor(blocks = []) {
        this.chain = blocks;
    }

    static async createFromEntries(entries) {
        const blockchain = new Blockchain();

        for (const data of entries) {
            await blockchain.addBlock(data);
        }

        return blockchain;
    }

    async addBlock(data) {
        const index = this.chain.length;
        const previousHash = index === 0 ? "0" : this.chain[this.chain.length - 1].hash;
        const timestamp = new Date().toISOString();
        const hash = await calculateHash({ index, timestamp, data, previousHash });

        const block = new Block(index, timestamp, data, previousHash, hash);
        this.chain.push(block);
        return block;
    }

    tamperBlock(index, newData) {
        if (index < 0 || index >= this.chain.length) {
            return false;
        }

        this.chain[index].data = newData;
        return true;
    }

    async validateChain() {
        for (let index = 0; index < this.chain.length; index += 1) {
            const current = this.chain[index];
            const expectedPreviousHash = index === 0 ? "0" : this.chain[index - 1].hash;
            const recalculatedHash = await calculateHash({
                index: current.index,
                timestamp: current.timestamp,
                data: current.data,
                previousHash: current.previousHash,
            });

            if (current.hash !== recalculatedHash) {
                return { isValid: false, firstBadBlock: index };
            }

            if (current.previousHash !== expectedPreviousHash) {
                return { isValid: false, firstBadBlock: index };
            }
        }

        return { isValid: true, firstBadBlock: null };
    }

    toJSON() {
        return this.chain;
    }
}

const state = {
    blockchain: null,
    selectedBlockIndex: 0,
    activity: [],
};

const elements = {
    chainContainer: document.getElementById("chainContainer"),
    detailPanel: document.getElementById("detailPanel"),
    activityLog: document.getElementById("activityLog"),
    blockCount: document.getElementById("blockCount"),
    latestStatus: document.getElementById("latestStatus"),
    firstBadBlock: document.getElementById("firstBadBlock"),
    validationBadge: document.getElementById("validationBadge"),
    validationSummary: document.getElementById("validationSummary"),
    validateBtn: document.getElementById("validateBtn"),
    seedTamperBtn: document.getElementById("seedTamperBtn"),
    resetDemoBtn: document.getElementById("resetDemoBtn"),
    entryForm: document.getElementById("entryForm"),
    tamperForm: document.getElementById("tamperForm"),
    tamperIndex: document.getElementById("tamperIndex"),
};

async function calculateHash(payload) {
    const json = JSON.stringify(payload);
    const buffer = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(json));
    return Array.from(new Uint8Array(buffer))
        .map((byte) => byte.toString(16).padStart(2, "0"))
        .join("");
}

function shortHash(hash) {
    return `${hash.slice(0, 16)}...${hash.slice(-8)}`;
}

function formatStatus(status) {
    return status.replaceAll("_", " ").toUpperCase();
}

function formatTimestamp(timestamp) {
    return new Date(timestamp).toLocaleString();
}

function pushActivity(title, body) {
    state.activity.unshift({
        title,
        body,
        timestamp: new Date().toISOString(),
    });
    state.activity = state.activity.slice(0, 12);
}

function persistState() {
    localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
            chain: state.blockchain.toJSON(),
            activity: state.activity,
            selectedBlockIndex: state.selectedBlockIndex,
        }),
    );
}

async function loadState() {
    const stored = localStorage.getItem(STORAGE_KEY);

    if (!stored) {
        state.blockchain = await Blockchain.createFromEntries(SEEDED_ENTRIES);
        state.selectedBlockIndex = state.blockchain.chain.length - 1;
        pushActivity("Demo loaded", "Seeded the blockchain with the 8-stage supply chain journey.");
        persistState();
        return;
    }

    const parsed = JSON.parse(stored);
    state.blockchain = new Blockchain(parsed.chain || []);
    state.activity = parsed.activity || [];
    state.selectedBlockIndex = parsed.selectedBlockIndex ?? state.blockchain.chain.length - 1;
}

async function resetDemo() {
    state.blockchain = await Blockchain.createFromEntries(SEEDED_ENTRIES);
    state.selectedBlockIndex = state.blockchain.chain.length - 1;
    state.activity = [];
    pushActivity("Demo reset", "Restored the blockchain to the original seeded timeline.");
    persistState();
    await render();
}

async function render() {
    const validation = await state.blockchain.validateChain();
    renderSummary(validation);
    renderChain(validation);
    renderDetail(validation);
    renderActivity();
    renderTamperOptions();
    persistState();
}

function renderSummary(validation) {
    const latestBlock = state.blockchain.chain[state.blockchain.chain.length - 1];

    elements.blockCount.textContent = String(state.blockchain.chain.length);
    elements.latestStatus.textContent = latestBlock ? formatStatus(latestBlock.data.status) : "-";
    elements.firstBadBlock.textContent = validation.firstBadBlock === null ? "None" : `#${validation.firstBadBlock}`;
    elements.validationBadge.textContent = validation.isValid ? "VALID" : "INVALID";
    elements.validationBadge.className = `validation-badge ${validation.isValid ? "status-valid" : "status-invalid"}`;
    elements.validationSummary.textContent = validation.isValid
        ? "The chain is intact and all block hashes are consistent."
        : `Tampering detected from block #${validation.firstBadBlock}. Historical records can no longer be trusted from that point onward.`;
}

function renderChain(validation) {
    if (!state.blockchain.chain.length) {
        elements.chainContainer.innerHTML = '<div class="empty-state">No blocks available yet.</div>';
        return;
    }

    elements.chainContainer.innerHTML = state.blockchain.chain
        .map((block, index) => {
            const isInvalid = validation.firstBadBlock !== null && index >= validation.firstBadBlock;
            return `
                <article class="chain-item" style="animation-delay: ${index * 0.03}s">
                    <div class="chain-index">#${block.index}</div>
                    <div class="chain-meta">
                        <h4>${block.data.product_name}</h4>
                        <p>${formatStatus(block.data.status)} • ${block.data.origin} to ${block.data.destination}</p>
                        <div class="chain-tags">
                            <span class="tag">${isInvalid ? "Compromised" : "Verified"}</span>
                            <span class="tag">${block.data.quantity} units</span>
                            <span class="tag hash">${shortHash(block.hash)}</span>
                        </div>
                    </div>
                    <div class="chain-actions">
                        <button class="mini-button" data-view-block="${block.index}">View</button>
                    </div>
                </article>
            `;
        })
        .join("");

    elements.chainContainer.querySelectorAll("[data-view-block]").forEach((button) => {
        button.addEventListener("click", () => {
            state.selectedBlockIndex = Number(button.dataset.viewBlock);
            renderDetail(validation);
            persistState();
        });
    });
}

function renderDetail(validation) {
    const block = state.blockchain.chain[state.selectedBlockIndex];

    if (!block) {
        elements.detailPanel.innerHTML = '<div class="empty-state">Select a block to inspect its full details.</div>';
        return;
    }

    const isInvalid = validation.firstBadBlock !== null && block.index >= validation.firstBadBlock;

    elements.detailPanel.innerHTML = `
        <article class="detail-card">
            <h4>Block #${block.index} ${isInvalid ? '<span class="tag">Compromised</span>' : '<span class="tag">Valid</span>'}</h4>
            <p>Timestamp: ${formatTimestamp(block.timestamp)}</p>
            <div class="detail-data">
                <div><span>Product</span>${block.data.product_name}</div>
                <div><span>Status</span>${formatStatus(block.data.status)}</div>
                <div><span>Origin</span>${block.data.origin}</div>
                <div><span>Destination</span>${block.data.destination}</div>
                <div><span>Quantity</span>${block.data.quantity} units</div>
                <div><span>Handler</span>${block.data.handler}</div>
                <div class="full-width"><span>Notes</span>${block.data.notes || "No notes provided."}</div>
                <div class="full-width"><span>Previous Hash</span><span class="hash">${block.previousHash}</span></div>
                <div class="full-width"><span>Block Hash</span><span class="hash">${block.hash}</span></div>
            </div>
        </article>
    `;
}

function renderActivity() {
    if (!state.activity.length) {
        elements.activityLog.innerHTML = '<div class="empty-state">Session activity will appear here.</div>';
        return;
    }

    elements.activityLog.innerHTML = state.activity
        .map(
            (item) => `
                <article class="log-item">
                    <time>${formatTimestamp(item.timestamp)}</time>
                    <h4>${item.title}</h4>
                    <p>${item.body}</p>
                </article>
            `,
        )
        .join("");
}

function renderTamperOptions() {
    elements.tamperIndex.innerHTML = state.blockchain.chain
        .map((block) => `<option value="${block.index}">Block #${block.index} - ${formatStatus(block.data.status)}</option>`)
        .join("");
}

async function handleAddEntry(event) {
    event.preventDefault();

    const form = event.currentTarget;
    const formData = new FormData(form);
    const status = String(formData.get("status"));

    if (!STATUS_OPTIONS.includes(status)) {
        pushActivity("Entry rejected", "Status must be chosen from the supported supply chain stages.");
        await render();
        return;
    }

    const data = {
        product_name: String(formData.get("product_name")).trim(),
        origin: String(formData.get("origin")).trim(),
        destination: String(formData.get("destination")).trim(),
        quantity: Number(formData.get("quantity")),
        status,
        handler: String(formData.get("handler")).trim(),
        notes: String(formData.get("notes")).trim(),
    };

    const block = await state.blockchain.addBlock(data);
    state.selectedBlockIndex = block.index;
    pushActivity("Block added", `Appended block #${block.index} with status ${data.status}.`);
    form.reset();
    form.elements.namedItem("status").value = "delivered";
    form.elements.namedItem("quantity").value = 250;
    await render();
}

async function handleTamper(event) {
    event.preventDefault();

    const form = event.currentTarget;
    const formData = new FormData(form);
    const index = Number(formData.get("index"));
    const target = state.blockchain.chain[index];

    if (!target) {
        pushActivity("Tamper failed", "The selected block could not be found.");
        await render();
        return;
    }

    const tamperedData = { ...target.data };
    const quantityValue = String(formData.get("quantity")).trim();
    const notesValue = String(formData.get("notes")).trim();

    if (quantityValue) {
        tamperedData.quantity = Number(quantityValue);
    }

    if (notesValue) {
        tamperedData.notes = notesValue;
    }

    tamperedData.status = `${target.data.status}_tampered`;
    state.blockchain.tamperBlock(index, tamperedData);
    state.selectedBlockIndex = index;
    pushActivity("Tamper applied", `Block #${index} was modified without recalculating its hash.`);
    form.reset();
    await render();
}

async function runQuickTamperDemo() {
    const targetIndex = Math.min(2, state.blockchain.chain.length - 1);
    const target = state.blockchain.chain[targetIndex];

    if (!target) {
        return;
    }

    const tamperedData = {
        ...target.data,
        quantity: target.data.quantity + 250,
        notes: "Inventory value altered after QA approval to simulate a fraudulent edit.",
        status: `${target.data.status}_tampered`,
    };

    state.blockchain.tamperBlock(targetIndex, tamperedData);
    state.selectedBlockIndex = targetIndex;
    pushActivity("Quick tamper demo", `Block #${targetIndex} was corrupted to demonstrate immutable-ledger verification.`);
    await render();
}

async function validateOnly() {
    const validation = await state.blockchain.validateChain();
    pushActivity(
        "Validation run",
        validation.isValid
            ? `All ${state.blockchain.chain.length} blocks passed integrity checks.`
            : `Validation failed at block #${validation.firstBadBlock}.`,
    );
    await render();
}

async function init() {
    await loadState();

    elements.entryForm.addEventListener("submit", handleAddEntry);
    elements.tamperForm.addEventListener("submit", handleTamper);
    elements.validateBtn.addEventListener("click", validateOnly);
    elements.seedTamperBtn.addEventListener("click", runQuickTamperDemo);
    elements.resetDemoBtn.addEventListener("click", resetDemo);

    await render();
}

init();
