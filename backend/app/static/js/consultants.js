
const searchForm = document.getElementById("consultantSearchForm");
const specializationInput = document.getElementById("specialization");
const cityInput = document.getElementById("city");

const loading = document.getElementById("consultantLoading");
const errorBox = document.getElementById("consultantError");
const results = document.getElementById("consultantResults");
const emptyState = document.getElementById("consultantEmpty");
const count = document.getElementById("consultantCount");

const escapeHTML = (value) =>
    String(value ?? "").replace(/[&<>"']/g, (char) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);

async function loadConsultants() {
    loading.classList.remove("d-none");
    errorBox.classList.add("d-none");
    emptyState.classList.add("d-none");
    results.replaceChildren();
    count.textContent = "";

    const params = new URLSearchParams();

    if (specializationInput.value.trim()) {
        params.set("specialization", specializationInput.value.trim());
    }

    if (cityInput.value.trim()) {
        params.set("city", cityInput.value.trim());
    }

    const query = params.toString();
    const url = query ? `/consultants/?${query}` : "/consultants/";

    try {
        const response = await fetch(url);

        if (!response.ok) {
            throw new Error("Failed to fetch consultants");
        }

        const consultants = await response.json();

        count.textContent = `${consultants.length} found`;

        if (consultants.length === 0) {
            emptyState.classList.remove("d-none");
            return;
        }

        results.innerHTML = consultants.map((consultant) => `
            <div class="col-md-6 col-lg-4">
                <div class="card h-100 border-0 shadow-sm">
                    <div class="card-body p-4 d-flex flex-column">

                        <div class="d-flex align-items-center gap-3 mb-3">
                            <div class="rounded-circle bg-primary-subtle text-primary
                                        d-flex align-items-center justify-content-center"
                                 style="width: 52px; height: 52px; flex-shrink: 0;">
                                <i class="bi bi-person-badge fs-3"></i>
                            </div>

                            <div>
                                <h5 class="fw-bold mb-1">
                                    ${escapeHTML(consultant.name)}
                                </h5>
                                <span class="badge text-bg-success">
                                    Available
                                </span>
                            </div>
                        </div>

                        <p class="text-primary fw-semibold mb-2">
                            ${escapeHTML(consultant.specialization)}
                        </p>

                        <p class="text-muted small mb-2">
                            <i class="bi bi-briefcase me-2"></i>
                            ${Number(consultant.experience_years) || 0}
                            years of experience
                        </p>

                        <p class="text-muted small mb-2">
                            <i class="bi bi-mortarboard me-2"></i>
                            ${escapeHTML(consultant.qualification || "Qualification not provided")}
                        </p>

                        <p class="text-muted small mb-3">
                            <i class="bi bi-geo-alt me-2"></i>
                            ${escapeHTML(consultant.city || "Location not provided")}
                        </p>

                        <p class="small flex-grow-1">
                            ${escapeHTML(
                                consultant.bio
                                    ? consultant.bio.length > 130
                                        ? consultant.bio.slice(0, 130) + "..."
                                        : consultant.bio
                                    : "No profile description provided yet."
                            )}
                        </p>

                        <button
                            type="button"
                            class="btn btn-outline-primary w-100 mt-2"
                            data-consultant-id="${Number(consultant.id)}"
                        >
                            View Details
                            <i class="bi bi-arrow-right ms-1"></i>
                        </button>
                    </div>
                </div>
            </div>
        `).join("");

    } catch (error) {
        console.error("Consultant loading error:", error);
        errorBox.classList.remove("d-none");
    } finally {
        loading.classList.add("d-none");
    }
}

searchForm.addEventListener("submit", (event) => {
    event.preventDefault();
    loadConsultants();
});

document.getElementById("clearFiltersBtn").addEventListener("click", () => {
    specializationInput.value = "";
    cityInput.value = "";
    loadConsultants();
});

document.getElementById("retryConsultantsBtn").addEventListener(
    "click",
    loadConsultants
);

results.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-consultant-id]");

    if (!button) return;

    const consultantId = button.dataset.consultantId;
    const body = document.getElementById("consultantDetailsBody");
    const modalElement = document.getElementById("consultantDetailsModal");

    body.textContent = "Loading details...";

    const modal = bootstrap.Modal.getOrCreateInstance(modalElement);
    modal.show();

    try {
        const response = await fetch(`/consultants/${consultantId}`);

        if (!response.ok) {
            throw new Error("Unable to load consultant details");
        }

        const consultant = await response.json();

        body.innerHTML = `
            <h5 class="fw-bold">${escapeHTML(consultant.name)}</h5>
            <p class="text-primary fw-semibold">
                ${escapeHTML(consultant.specialization)}
            </p>
            <hr>
            <p><strong>Experience:</strong>
                ${Number(consultant.experience_years) || 0} years</p>
            <p><strong>Qualification:</strong>
                ${escapeHTML(consultant.qualification || "Not provided")}</p>
            <p><strong>City:</strong>
                ${escapeHTML(consultant.city || "Not provided")}</p>
            <p><strong>About:</strong>
                ${escapeHTML(consultant.bio || "No description provided.")}</p>
        `;

    } catch (error) {
        console.error("Consultant details error:", error);
        body.textContent = "Unable to load these details. Please close this window and try again.";
    }
});

loadConsultants();
