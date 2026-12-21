const resumeUploadForm = document.getElementById("resumeUploadForm");
const resumeFileInput = document.getElementById("resumeFile");
const selectedFileName = document.getElementById("selectedFileName");
const resumeFileError = document.getElementById("resumeFileError");
const uploadStatus = document.getElementById("uploadStatus");

const analysisDashboard = document.getElementById("analysis-dashboard");
const dashboardHeading = document.getElementById("dashboard-heading");
const dashboardNotice = document.getElementById("dashboardNotice");
const overallScore = document.getElementById("overallScore");
const skillCount = document.getElementById("skillCount");
const scoreBreakdownList = document.getElementById("scoreBreakdownList");
const strengthsList = document.getElementById("strengthsList");
const improvementsList = document.getElementById("improvementsList");
const identifiedSkillsList = document.getElementById("identifiedSkillsList");

const SAMPLE_ANALYSIS = {
    overallScore: 78,
    maxScore: 100,
    breakdown: [
        { category: "Technical Skills", score: 80 },
        { category: "Projects", score: 85 },
        { category: "Education", score: 90 },
        { category: "Experience", score: 60 },
        { category: "Resume Structure", score: 75 }
    ],
    strengths: [
        "Good academic background",
        "Project experience",
        "Basic programming knowledge",
        "Problem-solving ability"
    ],
    improvements: [
        "Improve practical experience",
        "Add relevant certifications",
        "Strengthen technical skills",
        "Include measurable project outcomes"
    ],
    skills: [
        "Python",
        "SQL",
        "HTML",
        "Communication",
        "Problem Solving",
        "Data Analysis"
    ]
};

function showMessage(element, message) {
    element.textContent = message;
    element.hidden = false;
}

function clearMessage(element) {
    element.textContent = "";
    element.hidden = true;
}

function isPdfFile(file) {
    const hasPdfExtension = file.name.toLowerCase().endsWith(".pdf");
    const hasValidMimeType = !file.type || file.type === "application/pdf";
    return hasPdfExtension && hasValidMimeType;
}

function showValidationError(message) {
    showMessage(resumeFileError, message);
    resumeFileInput.setAttribute("aria-invalid", "true");
}

function clearValidationError() {
    clearMessage(resumeFileError);
    resumeFileInput.removeAttribute("aria-invalid");
}

function hideAnalysisDashboard() {
    if (analysisDashboard) {
        analysisDashboard.hidden = true;
    }
}

function renderListItems(listElement, items, itemClassName) {
    listElement.replaceChildren();

    for (const item of items) {
        const listItem = document.createElement("li");
        if (itemClassName) {
            listItem.className = itemClassName;
        }
        listItem.textContent = item;
        listElement.appendChild(listItem);
    }
}

function renderScoreBreakdown(breakdown) {
    scoreBreakdownList.replaceChildren();

    for (const entry of breakdown) {
        const listItem = document.createElement("li");
        listItem.className = "breakdown-item";

        const row = document.createElement("div");
        row.className = "breakdown-row";

        const label = document.createElement("span");
        label.className = "breakdown-label";
        label.textContent = entry.category;

        const value = document.createElement("span");
        value.className = "breakdown-value";
        value.textContent = `${entry.score}%`;

        const progress = document.createElement("progress");
        progress.className = "breakdown-bar";
        progress.max = 100;
        progress.value = entry.score;
        progress.setAttribute("aria-label", `${entry.category} sample score`);
        progress.textContent = `${entry.score}%`;

        row.appendChild(label);
        row.appendChild(value);
        listItem.appendChild(row);
        listItem.appendChild(progress);
        scoreBreakdownList.appendChild(listItem);
    }
}

function renderAnalysis(analysis, fileName) {
    if (!analysisDashboard) {
        return;
    }

    dashboardNotice.textContent =
        `SAMPLE PREVIEW DATA for "${fileName}". These results are example figures, not actual AI analysis. Real PDF processing and AI scoring will be connected in later tasks.`;
    overallScore.textContent = `${analysis.overallScore}/${analysis.maxScore}`;
    skillCount.textContent = String(analysis.skills.length);

    renderScoreBreakdown(analysis.breakdown);
    renderListItems(strengthsList, analysis.strengths);
    renderListItems(improvementsList, analysis.improvements);
    renderListItems(identifiedSkillsList, analysis.skills, "skill-item");

    analysisDashboard.hidden = false;
    if (dashboardHeading) {
        dashboardHeading.focus();
    }
}

if (resumeUploadForm && resumeFileInput) {
    resumeFileInput.addEventListener("change", () => {
        const file = resumeFileInput.files[0];

        clearValidationError();
        clearMessage(uploadStatus);
        hideAnalysisDashboard();

        if (!file) {
            clearMessage(selectedFileName);
            return;
        }

        showMessage(selectedFileName, `Selected file: ${file.name}`);

        if (!isPdfFile(file)) {
            showValidationError("Unsupported file type. Please select a PDF (.pdf) file.");
        }
    });

    resumeUploadForm.addEventListener("submit", (event) => {
        event.preventDefault();

        const file = resumeFileInput.files[0];

        clearValidationError();
        clearMessage(uploadStatus);
        hideAnalysisDashboard();

        if (!file) {
            showValidationError("Please select a PDF resume before clicking Analyze Resume.");
            resumeFileInput.focus();
            return;
        }

        if (!isPdfFile(file)) {
            showValidationError("Unsupported file type. Please select a PDF (.pdf) file.");
            resumeFileInput.focus();
            return;
        }

        showMessage(
            uploadStatus,
            `Showing SAMPLE PREVIEW DATA below for "${file.name}". Server upload and actual AI analysis are not connected yet.`
        );
        renderAnalysis(SAMPLE_ANALYSIS, file.name);
    });
}
