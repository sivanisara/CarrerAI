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

const careerGuidanceNotice = document.getElementById("careerGuidanceNotice");
const careerRolesList = document.getElementById("careerRolesList");
const skillGapsList = document.getElementById("skillGapsList");
const learningRoadmapList = document.getElementById("learningRoadmapList");
const resumeTipsList = document.getElementById("resumeTipsList");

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

const SAMPLE_CAREER_GUIDANCE = {
    roles: [
        {
            title: "Data Analyst",
            description: "Works with datasets, queries, and reports to answer practical questions.",
            matchedSkills: ["Python", "SQL", "Data Analysis"]
        },
        {
            title: "Business Analyst",
            description: "Connects business needs with data-backed findings and clear recommendations.",
            matchedSkills: ["SQL", "Communication", "Problem Solving"]
        },
        {
            title: "Junior Python Developer",
            description: "Builds and maintains beginner-friendly scripts, APIs, and web features.",
            matchedSkills: ["Python", "HTML", "Problem Solving"]
        }
    ],
    skillGaps: [
        {
            skill: "Advanced SQL",
            detail: "Practice joins, grouping, subqueries, and window functions to handle larger datasets."
        },
        {
            skill: "Power BI",
            detail: "Learn to turn structured data into clear charts and simple dashboards."
        },
        {
            skill: "Communication",
            detail: "Practice writing concise project summaries and explaining technical results clearly."
        },
        {
            skill: "Real-world Projects",
            detail: "Build complete end-to-end projects with documented steps and measurable outcomes."
        }
    ],
    roadmap: [
        {
            step: "Week 1",
            activity: "Review core Python, SQL fundamentals, and problem-solving basics."
        },
        {
            step: "Week 2",
            activity: "Practice intermediate and advanced SQL queries on sample datasets."
        },
        {
            step: "Week 3",
            activity: "Build one practical project with clean documentation and a simple dashboard or report."
        },
        {
            step: "Week 4",
            activity: "Update your resume with verified outcomes and practice explaining your project work."
        }
    ],
    resumeTips: [
        "Use clear section headings and consistent formatting throughout the resume.",
        "Highlight relevant academic and personal projects with your specific contributions.",
        "List only skills and tools that you can accurately demonstrate.",
        "Add completed certifications and verifiable achievements where relevant."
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

async function api(path, options = {}) {
    const response = await fetch(path, options);
    let data = null;

    try {
        data = await response.json();
    } catch {
        data = null;
    }

    if (!response.ok) {
        const errorMessage = data && data.detail
            ? data.detail
            : `Request failed with status ${response.status}.`;
        throw new Error(errorMessage);
    }

    return data;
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

function updateCareerGuidanceNotice(fileName) {
    if (!careerGuidanceNotice) {
        return;
    }

    const baseMessage =
        "These recommendations are example figures based on sample resume skills, not actual AI analysis. Career suggestions are for guidance only and do not guarantee employment.";

    careerGuidanceNotice.textContent = fileName
        ? `SAMPLE PREVIEW DATA for "${fileName}". ${baseMessage}`
        : `SAMPLE PREVIEW DATA. ${baseMessage}`;
}

function renderCareerRoles(roles) {
    careerRolesList.replaceChildren();

    for (const role of roles) {
        const listItem = document.createElement("li");
        listItem.className = "role-item";

        const title = document.createElement("h4");
        title.className = "role-title";
        title.textContent = role.title;

        const description = document.createElement("p");
        description.className = "role-description";
        description.textContent = role.description;

        const matchedSkills = document.createElement("p");
        matchedSkills.className = "role-skills";
        matchedSkills.textContent = `Matched sample skills: ${role.matchedSkills.join(", ")}`;

        listItem.appendChild(title);
        listItem.appendChild(description);
        listItem.appendChild(matchedSkills);
        careerRolesList.appendChild(listItem);
    }
}

function renderSkillGaps(skillGaps) {
    skillGapsList.replaceChildren();

    for (const gap of skillGaps) {
        const row = document.createElement("div");
        row.className = "feature-item";

        const term = document.createElement("dt");
        term.textContent = gap.skill;

        const detail = document.createElement("dd");
        detail.textContent = gap.detail;

        row.appendChild(term);
        row.appendChild(detail);
        skillGapsList.appendChild(row);
    }
}

function renderLearningRoadmap(roadmap) {
    learningRoadmapList.replaceChildren();

    for (const item of roadmap) {
        const listItem = document.createElement("li");
        listItem.className = "roadmap-item";

        const stepLabel = document.createElement("span");
        stepLabel.className = "roadmap-step-label";
        stepLabel.textContent = `${item.step}: `;

        const activityText = document.createTextNode(item.activity);

        listItem.appendChild(stepLabel);
        listItem.appendChild(activityText);
        learningRoadmapList.appendChild(listItem);
    }
}

function renderCareerGuidance(guidance, fileName) {
    if (!careerGuidanceNotice || !careerRolesList || !skillGapsList || !learningRoadmapList || !resumeTipsList) {
        return;
    }

    updateCareerGuidanceNotice(fileName);
    renderCareerRoles(guidance.roles);
    renderSkillGaps(guidance.skillGaps);
    renderLearningRoadmap(guidance.roadmap);
    renderListItems(resumeTipsList, guidance.resumeTips);
}

renderCareerGuidance(SAMPLE_CAREER_GUIDANCE);

if (resumeUploadForm && resumeFileInput) {
    resumeFileInput.addEventListener("change", () => {
        const file = resumeFileInput.files[0];

        clearValidationError();
        clearMessage(uploadStatus);
        hideAnalysisDashboard();
        updateCareerGuidanceNotice();

        if (!file) {
            clearMessage(selectedFileName);
            return;
        }

        showMessage(selectedFileName, `Selected file: ${file.name}`);

        if (!isPdfFile(file)) {
            showValidationError("Unsupported file type. Please select a PDF (.pdf) file.");
        }
    });

    resumeUploadForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const file = resumeFileInput.files[0];
        const submitButton = resumeUploadForm.querySelector('button[type="submit"]');

        clearValidationError();
        clearMessage(uploadStatus);
        hideAnalysisDashboard();
        updateCareerGuidanceNotice();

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

        const formData = new FormData();
        formData.append("resume", file);

        if (submitButton) {
            submitButton.disabled = true;
        }
        showMessage(uploadStatus, "Uploading resume...");

        try {
            const result = await api("/api/resume/upload", {
                method: "POST",
                body: formData
            });

            showMessage(
                uploadStatus,
                `Uploaded "${result.filename}" (Resume ID: ${result.resume_id}). Showing SAMPLE PREVIEW DATA below — actual AI analysis is not connected yet.`
            );
            renderAnalysis(SAMPLE_ANALYSIS, result.filename);
            updateCareerGuidanceNotice(result.filename);
        } catch (error) {
            clearMessage(uploadStatus);
            showValidationError(error.message || "Could not upload resume. Please try again.");
            resumeFileInput.focus();
        } finally {
            if (submitButton) {
                submitButton.disabled = false;
            }
        }
    });
}
