const token = sessionStorage.getItem("access_token");
const message = document.querySelector("#statistics-message");
const refreshButton = document.querySelector("#refresh-statistics");
const content = document.querySelector("#statistics-content");

const operationNames = {
    Add: "Addition",
    Sub: "Subtraction",
    Multiply: "Multiplication",
    Divide: "Division",
};

function formatNumber(value) {
    return value === null ? "—" : value.toFixed(2);
}

function renderBreakdown(breakdown, total) {
    const container = document.querySelector("#operation-breakdown");
    container.replaceChildren();

    for (const [operation, label] of Object.entries(operationNames)) {
        const count = breakdown[operation] || 0;
        const percentage = total > 0 ? (count / total) * 100 : 0;

        const row = document.createElement("div");
        row.className = "chart-row";

        const heading = document.createElement("div");
        heading.className = "chart-label";

        const name = document.createElement("span");
        name.textContent = label;

        const value = document.createElement("span");
        value.textContent = `${count} (${percentage.toFixed(0)}%)`;

        heading.append(name, value);

        const track = document.createElement("div");
        track.className = "chart-track";

        const bar = document.createElement("div");
        bar.className = "chart-bar";
        bar.style.width = `${percentage}%`;

        track.append(bar);
        row.append(heading, track);
        container.append(row);
    }
}

async function loadStatistics() {
    refreshButton.disabled = true;
    message.textContent = "Loading statistics...";

    try {
        const response = await fetch("/calculations/statistics", {
            headers: {
                Authorization: `Bearer ${token}`,
            },
            cache: "no-store",
        });

        if (response.status === 401) {
            sessionStorage.removeItem("access_token");
            window.location.replace("/login");
            return;
        }

        if (!response.ok) {
            throw new Error("Unable to load statistics. Please try again.");
        }

        const data = await response.json();

        document.querySelector("#total-calculations").textContent =
            data.total_calculations;

        document.querySelector("#average-a").textContent =
            formatNumber(data.average_a);

        document.querySelector("#average-b").textContent =
            formatNumber(data.average_b);

        document.querySelector("#average-result").textContent =
            formatNumber(data.average_result);

        document.querySelector("#most-used-operation").textContent =
            operationNames[data.most_used_operation] || "—";

        renderBreakdown(
            data.operation_breakdown,
            data.total_calculations
        );

        content.hidden = false;

        message.textContent = data.total_calculations === 0
            ? "No saved calculations yet. Add a calculation to get started."
            : "Statistics are up to date.";

    } catch (error) {
        content.hidden = true;
        message.textContent = error.message;
    } finally {
        refreshButton.disabled = false;
    }
}

refreshButton.addEventListener("click", loadStatistics);

if (!token) {
    window.location.replace("/login");
} else {
    loadStatistics();
}