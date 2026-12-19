
const API = "/api/payments";

let payments = [];

async function loadPayments() {
    try {
        const response = await fetch(API);

        if (!response.ok) {
            throw new Error("Could not load transactions");
        }

        payments = await response.json();
        renderPayments();
        updateStats();

    } catch (error) {
        document.getElementById("transactionTable").innerHTML =
            `<tr><td colspan="6">${error.message}</td></tr>`;
    }
}

function updateStats() {
    document.getElementById("totalCount").textContent = payments.length;

    document.getElementById("successCount").textContent =
        payments.filter(p => p.status === "SUCCESS").length;

    document.getElementById("failedCount").textContent =
        payments.filter(p => p.status === "FAILED").length;

    document.getElementById("unknownCount").textContent =
        payments.filter(p => p.status === "UNKNOWN").length;
}

function renderPayments() {
    const table = document.getElementById("transactionTable");
    const filter = document.getElementById("statusFilter").value;

    const filtered = payments.filter(
        p => filter === "ALL" || p.status === filter
    );

    if (filtered.length === 0) {
        table.innerHTML = `<tr><td colspan="6">No transactions found.</td></tr>`;
        return;
    }

    table.innerHTML = filtered.map(p => {
        const canRetry =
            p.status === "FAILED" &&
            p.failure_type === "TEMPORARY" &&
            p.retry_count < 3;

        const canVerify = p.status === "UNKNOWN";

        return `
            <tr>
                <td><strong>${escapeHTML(p.transaction_id)}</strong></td>
                <td>₹${Number(p.amount).toFixed(2)}</td>
                <td><span class="status ${p.status}">${p.status}</span></td>
                <td>${escapeHTML(p.failure_reason || "—")}</td>
                <td>${p.retry_count}</td>
                <td>
                    ${canVerify ? `<button class="action-btn"
                        onclick="runAction('${p.transaction_id}', 'verify')">
                        Verify</button>` : ""}
                    ${canRetry ? `<button class="action-btn"
                        onclick="runAction('${p.transaction_id}', 'retry')">
                        Retry</button>` : ""}
                    ${!canVerify && !canRetry ? "—" : ""}
                </td>
            </tr>
        `;
    }).join("");
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

document.getElementById("paymentForm").addEventListener("submit", async event => {
    event.preventDefault();

    const amount = Number(document.getElementById("amount").value);
    const key = document.getElementById("idempotencyKey").value.trim();
    const message = document.getElementById("message");
    const button = document.getElementById("submitBtn");

    if (!Number.isFinite(amount) || amount <= 0 || !key) {
        message.textContent = "Enter a valid amount and idempotency key.";
        return;
    }

    button.disabled = true;
    message.textContent = "Processing payment...";

    try {
        const response = await fetch(API, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                amount: amount,
                idempotency_key: key
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Payment request failed");
        }

        message.textContent =
            `Payment result: ${result.status} | ${result.transaction_id}`;

        await loadPayments();

    } catch (error) {
        message.textContent = error.message;
    } finally {
        button.disabled = false;
    }
});

async function runAction(transactionId, action) {
    try {
        const response = await fetch(
            `${API}/${encodeURIComponent(transactionId)}/${action}`,
            { method: "POST" }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Action failed");
        }

        await loadPayments();

    } catch (error) {
        alert(error.message);
    }
}

loadPayments();
