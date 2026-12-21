const analyzeBtn = document.getElementById("analyzeBtn");
const resumeText = document.getElementById("resumeText");
const result = document.getElementById("result");

analyzeBtn.addEventListener("click", async () => {
    const text = resumeText.value.trim();

    if (!text) {
        result.textContent = "Please paste your resume before analyzing.";
        return;
    }

    result.textContent = "Analyzing your resume...";

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                resume_text: text
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Something went wrong.");
        }

        result.textContent = data.status === "success"
            ? `${data.message} Word count: ${data.word_count}`
            : data.message;

    } catch (error) {
        result.textContent = "Error: " + error.message;
    }
});