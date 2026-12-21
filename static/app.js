const resumeUploadForm = document.getElementById("resumeUploadForm");
const resumeFileInput = document.getElementById("resumeFile");
const selectedFileName = document.getElementById("selectedFileName");
const resumeFileError = document.getElementById("resumeFileError");
const uploadStatus = document.getElementById("uploadStatus");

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

if (resumeUploadForm && resumeFileInput) {
    resumeFileInput.addEventListener("change", () => {
        const file = resumeFileInput.files[0];

        clearValidationError();
        clearMessage(uploadStatus);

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
            `${file.name} is ready for analysis. Server upload and analysis will be connected in a later task.`
        );
    });
}
