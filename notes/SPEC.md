
# CareerAI - Product Specification

## 1. Problem

Students and job seekers often find it difficult to understand whether their resumes meet industry expectations. They may not know which skills are missing, which career roles match their current abilities, or how to improve their resumes. CareerAI aims to provide a simple platform that analyses resume information and gives useful career guidance.

## 2. Users

### User 1: College Students
Students need to understand their strengths, identify missing skills and prepare resumes for internships and job opportunities.

### User 2: Fresh Graduates
Fresh graduates need suitable career recommendations and guidance to improve their employability.

### User 3: Job Seekers
Job seekers need to review their resume quality and identify areas that require improvement.

## 3. User Stories and Acceptance Criteria

### US1 - Resume Upload
As a student, I want to upload my resume so that I can receive an analysis of my qualifications and skills.

- AC1.1: Given that I am on the home page, when I select a PDF resume, then the selected file name should be displayed.
- AC1.2: Given that I have not selected a file, when I click Analyze Resume, then a message should ask me to select a resume.
- AC1.3: Given that I select an unsupported file type, when I try to analyse it, then an appropriate error message should be displayed.

### US2 - Resume Analysis
As a student, I want to view my resume analysis so that I can understand its strengths and weaknesses.

- AC2.1: Given that a resume has been submitted successfully, when analysis is completed, then an overall resume score should be displayed.
- AC2.2: Given that the analysis is available, when I open the dashboard, then I should see the score breakdown.
- AC2.3: Given that the analysis is displayed, when I review the results, then I should be able to identify strengths and areas for improvement.

### US3 - Career Recommendations
As a student, I want to receive suitable career role recommendations so that I can understand possible career paths.

- AC3.1: Given that resume information is available, when I open Career Guidance, then suggested career roles should be displayed.
- AC3.2: Given that a role is recommended, when I view it, then a short explanation of the role should be displayed.
- AC3.3: Recommendations should be based on the skills and qualifications actually identified from the resume.

### US4 - Skill Gap Analysis
As a student, I want to identify missing or weaker skills so that I can improve my career readiness.

- AC4.1: Given that resume analysis is available, when I open Skill Gap Analysis, then skills requiring improvement should be listed.
- AC4.2: Given that a skill gap is identified, when I view it, then I should understand what skill needs improvement.

### US5 - Learning Roadmap
As a student, I want a learning roadmap so that I can improve my skills step by step.

- AC5.1: Given that skill gaps are identified, when I open the learning roadmap, then suggested learning steps should be displayed.
- AC5.2: Given that a roadmap is displayed, when I review it, then the learning activities should be organised in a clear sequence.

### US6 - Resume Improvement
As a job seeker, I want resume improvement suggestions so that I can make my resume clearer and more effective.

- AC6.1: Given that resume analysis is available, when I open improvement suggestions, then useful recommendations should be displayed.
- AC6.2: Suggestions should encourage users to include only accurate skills, projects and qualifications.

## 4. Out of Scope

The following features are not included in the initial version:

- Direct job placement or employment guarantees.
- Automatic job applications.
- Social networking features.
- Paid subscriptions and payment processing.
- Video interviews.
- Verification of academic certificates.
- Real-time job vacancy tracking.

## 5. Success Measures

1. Users should be able to locate the resume upload option within one minute.
2. Users should be able to understand their resume score and improvement areas easily.
3. Users should be able to find career recommendations and learning suggestions without assistance.
4. The application should display clear messages for invalid or unsupported uploads.

## 6. Important Notes

- Resume scores should be explained clearly.
- Career recommendations must not invent qualifications or skills.
- Users should be informed that career suggestions do not guarantee employment.
- Uploaded resume information must be handled responsibly and securely.
