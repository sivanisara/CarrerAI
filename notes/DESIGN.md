
# CareerAI - System Design

## 1. Introduction

CareerAI is a resume analysis and career guidance application designed to help students and job seekers understand their qualifications, identify skill gaps and explore suitable career opportunities.

The application follows a simple three-layer architecture consisting of a frontend, backend and database. An AI service is connected through the backend to support resume analysis and career recommendations.

## 2. System Components

### 2.1 Frontend

The frontend is the user interface of CareerAI.

Responsibilities:
- Display the home page and navigation menu.
- Allow users to select and upload PDF resumes.
- Display resume analysis results.
- Show resume scores, strengths and weaknesses.
- Display career recommendations.
- Show skill gaps and learning roadmaps.
- Provide resume improvement suggestions.

### 2.2 Backend

The backend handles application logic and communication between the frontend, database and AI service.

Responsibilities:
- Receive resume upload requests.
- Validate uploaded files.
- Extract relevant resume information.
- Process resume information for analysis.
- Request career recommendations from the AI service.
- Return results to the frontend.
- Handle errors and protect sensitive information.

### 2.3 Database

The database stores application information.

Responsibilities:
- Store user account information.
- Store resume analysis history.
- Store extracted skills and analysis results.
- Store career recommendations and learning roadmaps.

### 2.4 AI Service

The AI service helps analyse resume information and generate useful career guidance.

Responsibilities:
- Identify skills and qualifications from resume content.
- Help identify strengths and areas for improvement.
- Suggest suitable career roles.
- Identify possible skill gaps.
- Generate learning recommendations.

## 3. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | User interface |
| Backend | Python FastAPI | Application logic and API handling |
| Database | SQLite | Store user and analysis information |
| AI Service | Groq API | AI-based analysis and guidance |
| Hosting | Render | Application deployment |
| Version Control | Git and GitHub | Source code management |

## 4. System Architecture Diagram

```text
+-----------------------------+
|          USER               |
| Upload Resume / View Results|
+--------------+--------------+
               |
               v
+-----------------------------+
|          FRONTEND           |
|       HTML / CSS / JS       |
|                             |
| Resume Upload               |
| Analysis Dashboard          |
| Career Guidance             |
+--------------+--------------+
               |
               | HTTP Requests
               v
+-----------------------------+
|           BACKEND           |
|          FastAPI            |
|                             |
| File Validation             |
| Resume Processing           |
| Analysis and API Handling   |
+-------+---------------+-----+
        |               |
        v               v
+---------------+  +----------------+
|   DATABASE    |  |   AI SERVICE   |
|    SQLite     |  |    Groq API    |
|               |  |                |
| User Details  |  | Resume Analysis|
| Resume Results|  | Career Guidance|
| History       |  | Skill Suggestions|
+---------------+  +----------------+
```

## 5. API Contract

The following table describes the main communication endpoints.

| Method | Path | Request Body | Success Response |
|---|---|---|---|
| POST | /api/resume/upload | PDF resume file | Upload confirmation and resume ID |
| POST | /api/resume/analyze | Resume ID | Resume score, strengths and weaknesses |
| GET | /api/resume/history | User ID | Previous analysis records |
| GET | /api/career/recommendations | Resume ID | Suggested career roles |
| GET | /api/career/skill-gaps | Resume ID | Skills requiring improvement |
| GET | /api/career/roadmap | Resume ID | Suggested learning roadmap |

## 6. Data Flow

1. The user opens CareerAI through a web browser.
2. The user selects a resume in PDF format.
3. The frontend sends the resume to the backend.
4. The backend validates the uploaded file.
5. Relevant resume information is extracted and processed.
6. The backend sends appropriate information to the AI service.
7. The AI service returns analysis and career guidance.
8. The backend stores relevant results in the database.
9. The frontend displays the resume score, strengths, weaknesses and career recommendations.

## 7. Security and Reliability

- Uploaded files should be validated before processing.
- API keys must remain on the backend and must not be exposed in the browser.
- User information should be protected from unauthorised access.
- Error messages should be displayed when uploads or analysis fail.
- Resume information should not be shared without user permission.

## 8. Conclusion

The proposed design provides a clear structure for developing CareerAI. Separating the frontend, backend, database and AI service makes the application easier to maintain, test and improve in future development stages.
