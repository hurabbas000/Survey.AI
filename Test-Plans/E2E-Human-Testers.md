# End-to-End Test Plan: Human Testers

## Overview
This document provides manual test scenarios for human QA testers to validate the AI Survey Designer system through real user workflows.

---

## Test Environment Setup

### Prerequisites
- Access to the AI Survey Designer web application
- Test user account with survey creation permissions
- Browser: Chrome/Firefox/Safari (latest 2 versions)
- Network: Stable internet connection
- **SSO Test Accounts:**
  - Google account: test.sso.google@example.com (verified)
  - Microsoft account: test.sso.microsoft@example.com (verified)
  - Microsoft Azure AD work account: test.sso.enterprise@company.com

### Test Data
| Goal Input | Expected Domain | Complexity |
|------------|-----------------|------------|
| "We want feedback on our university events" | event management | Medium |
| "Improve customer satisfaction for our SaaS product" | product/service | High |
| "Understand why users churn" | retention/analytics | High |
| "Get opinions on new pricing" | pricing/strategy | Low |

---

## Test Suite 1: Goal Input Capture & Interpretation

### TC-001: Basic Goal Input Validation
**Objective:** Verify goal input accepts and processes user intent

**Steps:**
1. Navigate to survey creation page
2. Locate "Enter your goal" text input
3. Type: "We want to improve our university events"
4. Click "Generate Survey" button

**Expected Results:**
- [ ] Input accepts text without errors
- [ ] Minimum 10 character validation works
- [ ] Empty input shows validation error
- [ ] Button becomes active after valid input

**Pass Criteria:** Input accepted, processing begins

---

### TC-002: Goal Interpretation Accuracy
**Objective:** Verify AI correctly interprets vague goals into structured objectives

**Steps:**
1. Enter goal: "We want feedback on our event"
2. Submit and wait for processing (max 30 seconds)
3. Review generated survey preview

**Expected Results:**
- [ ] Questions relate to "event" domain
- [ ] At least one question addresses "feedback/satisfaction"
- [ ] No generic off-topic questions generated
- [ ] AI interpretation shown in metadata/debug view

**Pass Criteria:** Generated questions align with goal intent

---

### TC-003: Multi-Domain Goal Handling
**Objective:** Test AI handles various decision domains

**Steps:**
1. Test with product goal: "Improve our mobile app experience"
2. Test with service goal: "Enhance customer support quality"
3. Test with event goal: "Make our annual conference better"

**Expected Results:**
- [ ] Product domain generates feature/usability questions
- [ ] Service domain generates support/process questions  
- [ ] Event domain generates logistics/content questions

**Pass Criteria:** Domain-appropriate question generation

---

## Test Suite 2: Structured Question Generation

### TC-004: Question Quantity Validation
**Objective:** Verify correct number of questions generated

**Steps:**
1. Submit any valid goal
2. Count generated questions in preview

**Expected Results:**
- [ ] Exactly 4-5 questions generated (MVP scope)
- [ ] No question overload (>5) or underload (<4)

**Pass Criteria:** 4-5 questions present

---

### TC-005: Question Type Distribution
**Objective:** Verify correct mix of question types

**Steps:**
1. Generate survey from any goal
2. Classify each question type:
   - Multiple choice (MCQ)
   - Open-ended (text)
   - Rating scale (1-5 or 1-10)

**Expected Results:**
- [ ] Exactly 2 MCQ questions
- [ ] Exactly 2 open-ended questions  
- [ ] Exactly 1 rating scale question
- [ ] All types present, no duplicates of same question

**Pass Criteria:** 2 MCQ + 2 Open + 1 Rating = 5 questions

---

### TC-006: Question Quality & Relevance
**Objective:** Verify questions are decision-grade, not generic

**Steps:**
1. Generate survey for: "Understand why users stop using our fitness app"
2. Review each question for specificity

**Expected Results:**
- [ ] Questions avoid generic phrasing like "Did you like it?"
- [ ] Questions target actionable signals (pain points, barriers, preferences)
- [ ] Questions align with "churn/retention" decision objective
- [ ] No off-topic questions about unrelated features

**Pass Criteria:** Questions are specific and actionable

---

### TC-007: Question Non-Repetition
**Objective:** Verify no duplicate or overlapping questions

**Steps:**
1. Generate 3 surveys with same goal
2. Compare questions across generations

**Expected Results:**
- [ ] No identical questions within a single survey
- [ ] No semantically identical questions (rephrased same question)
- [ ] Each question covers distinct aspect

**Pass Criteria:** All questions are distinct in scope

---

## Test Suite 3: Question Type Optimization

### TC-008: Format-Objective Matching
**Objective:** Verify question format matches measurement objective

**Steps:**
1. Generate survey with satisfaction-focused goal: "Measure employee satisfaction"
2. Identify which questions use rating scales

**Expected Results:**
- [ ] Satisfaction objectives → Rating scale questions present
- [ ] Preference objectives → MCQ questions present
- [ ] Pain point objectives → Open-ended questions present

**Pass Criteria:** Format matches objective type

---

### TC-009: Redundant Format Avoidance
**Objective:** Verify no unnecessary question type duplication

**Steps:**
1. Review generated survey formats
2. Check for format overuse

**Expected Results:**
- [ ] No 3+ MCQ questions for single objective
- [ ] No 3+ open-ended questions in one survey
- [ ] Format variety is maintained

**Pass Criteria:** Balanced format distribution

---

## Test Suite 4: Dynamic Follow-Up Logic

### TC-010: Vague Response Detection
**Objective:** Verify system detects low-value responses

**Steps:**
1. Start survey preview/simulation mode
2. Answer first open-ended question with: "It was fine"
3. Observe system response

**Expected Results:**
- [ ] System identifies response as vague (< 8-10 words)
- [ ] System detects vague sentiment word: "fine"

**Pass Criteria:** Vague response flagged for follow-up

---

### TC-011: Follow-Up Question Generation
**Objective:** Verify AI generates relevant clarifying questions

**Steps:**
1. Trigger vague response (use: "okay", "good", "bad", "fine")
2. Wait for follow-up question

**Expected Results:**
- [ ] Follow-up question appears immediately
- [ ] Question asks for clarification/specificity
- [ ] Question relates to original topic
- [ ] Example: "What specific aspect could have made it better?"

**Pass Criteria:** Relevant follow-up generated

---

### TC-012: Follow-Up Flow Integration
**Objective:** Verify follow-up doesn't break survey flow

**Steps:**
1. Complete survey with 1+ follow-up triggered
2. Continue to end of survey

**Expected Results:**
- [ ] Follow-up question asked immediately after vague response
- [ ] Follow-up answer recorded
- [ ] Survey continues to next original question
- [ ] All responses stored correctly

**Pass Criteria:** Smooth flow with follow-up integration

---

### TC-013: Non-Vague Response Handling
**Objective:** Verify detailed responses skip follow-up

**Steps:**
1. Answer with detailed response (>15 words): "The venue was too crowded and the schedule felt rushed, especially the afternoon sessions"

**Expected Results:**
- [ ] No follow-up triggered
- [ ] Survey proceeds to next question

**Pass Criteria:** Detailed responses bypass follow-up logic

---

## Test Suite 5: Structured Output & Integration

### TC-014: JSON Output Validation
**Objective:** Verify AI returns valid structured JSON

**Steps:**
1. Generate survey (use browser dev tools or API view)
2. Inspect response payload

**Expected Results:**
- [ ] Response is valid JSON (no syntax errors)
- [ ] Contains `goal_interpretation` field
- [ ] Contains `questions` array with question objects
- [ ] Contains `metadata` object with domain/focus info
- [ ] No unstructured raw text outside JSON

**Pass Criteria:** Valid JSON structure per schema

---

### TC-015: JSON Schema Consistency
**Objective:** Verify consistent field naming across calls

**Steps:**
1. Generate 5 surveys with different goals
2. Compare JSON structure of each response

**Expected Results:**
- [ ] All responses have identical top-level keys
- [ ] Question objects have consistent fields (`type`, `question`, `options` for MCQ)
- [ ] Metadata structure identical across calls

**Pass Criteria:** Schema consistency maintained

---

### TC-016: End-to-End Workflow Completion
**Objective:** Verify complete user journey from goal to survey

**Steps:**
1. Navigate to homepage
2. Enter goal: "We want to understand customer preferences for our new coffee blends"
3. Generate survey
4. Review generated questions
5. Save/Deploy survey
6. Complete survey as test respondent (trigger at least one follow-up)
7. View collected responses

**Expected Results:**
- [ ] Goal accepted and interpreted correctly (coffee/product domain)
- [ ] 4-5 questions generated (2 MCQ, 2 open, 1 rating)
- [ ] Questions relevant to coffee blend preferences
- [ ] Follow-up triggered on vague response
- [ ] JSON output valid throughout
- [ ] Responses collected and viewable

**Pass Criteria:** Complete workflow successful

---

## Test Suite 6: SSO Authentication (Epic 0)

### TC-SSO-001: Google SSO Login - New User
**Objective:** Verify Google OAuth creates new user account

**Steps:**
1. Navigate to login page
2. Click "Sign in with Google" button
3. Enter Google test account credentials in popup
4. Grant consent for requested scopes
5. Observe redirect back to application

**Expected Results:**
- [ ] Google sign-in button visible on login page
- [ ] Clicking opens Google OAuth consent screen
- [ ] User can authenticate with Google credentials
- [ ] Successful redirect back to application dashboard
- [ ] New user record created with `auth_provider: "google"`
- [ ] JWT tokens stored in httpOnly cookies
- [ ] User profile shows name, email, picture from Google

**Pass Criteria:** New user created and authenticated via Google

---

### TC-SSO-002: Google SSO Login - Existing User
**Objective:** Verify existing user can sign in via Google

**Precondition:** User with matching email already registered (password or other SSO)

**Steps:**
1. Navigate to login page
2. Click "Sign in with Google" with same email
3. Complete Google authentication

**Expected Results:**
- [ ] Existing user matched by email address
- [ ] No duplicate user record created
- [ ] `provider_id` field updated with Google ID
- [ ] User signed into existing account with all data preserved
- [ ] Last login method recorded as "google"

**Pass Criteria:** Existing user linked and authenticated

---

### TC-SSO-003: Microsoft SSO Login - Personal Account
**Objective:** Verify Microsoft personal account authentication

**Steps:**
1. Navigate to login page
2. Click "Sign in with Microsoft" button
3. Enter Microsoft personal account (Outlook/Hotmail)
4. Grant consent
5. Complete authentication flow

**Expected Results:**
- [ ] Microsoft sign-in button visible
- [ ] Microsoft login page loads (login.live.com)
- [ ] Personal Microsoft account accepted
- [ ] User redirected to dashboard after success
- [ ] `auth_provider: "microsoft"` recorded
- [ ] Email verified status captured from token

**Pass Criteria:** Microsoft personal account login successful

---

### TC-SSO-004: Microsoft SSO Login - Work/School Account (Azure AD)
**Objective:** Verify Azure AD enterprise authentication

**Steps:**
1. Navigate to login page
2. Click "Sign in with Microsoft"
3. Enter Azure AD work account email
4. Complete organizational authentication (may include MFA)
5. Grant consent

**Expected Results:**
- [ ] Azure AD tenant authentication flow triggered
- [ ] Organizational sign-in page displayed
- [ ] Multi-factor authentication supported if configured
- [ ] Tenant ID captured in user record
- [ ] Enterprise user role detected if provided in token
- [ ] Successful redirect to dashboard

**Pass Criteria:** Azure AD enterprise login successful

---

### TC-SSO-005: Account Linking - Same Email, Different Providers
**Objective:** Verify users with same email across providers link to one account

**Steps:**
1. Sign up with email/password: `test@example.com`
2. Logout
3. Sign in with Google using `test@example.com`
4. Check user profile in settings

**Expected Results:**
- [ ] Second login does not create duplicate account
- [ ] User can see both "email/password" and "google" linked
- [ ] Profile data merged (picture from Google, role from original)
- [ ] All surveys/data accessible from both sign-in methods

**Pass Criteria:** Single unified account across providers

---

### TC-SSO-006: OAuth Cancellation/Error Handling
**Objective:** Verify graceful handling of cancelled or failed OAuth

**Steps:**
1. Click "Sign in with Google"
2. Close popup or click "Cancel" on consent screen
3. Return to application
4. Repeat with invalid/expired state parameter

**Expected Results:**
- [ ] User returned to login page (not stuck on blank page)
- [ ] Error message displayed: "Authentication cancelled" or similar
- [ ] No user record created for incomplete flow
- [ ] Application remains stable, no crashes
- [ ] Retry option available

**Pass Criteria:** Graceful error handling without side effects

---

### TC-SSO-007: JWT Token Refresh
**Objective:** Verify token refresh mechanism works seamlessly

**Steps:**
1. Login via Google SSO
2. Wait 15+ minutes (access token expiry) or simulate expired token
3. Perform an action requiring authentication (create survey)
4. Observe token refresh

**Expected Results:**
- [ ] Access token expires after 15 minutes
- [ ] Refresh token automatically exchanges for new access token
- [ ] New refresh token issued (rotation)
- [ ] User action succeeds without re-authentication
- [ ] No visible interruption to user experience

**Pass Criteria:** Token refresh operates transparently

---

### TC-SSO-008: Logout and Session Invalidation
**Objective:** Verify logout invalidates all sessions

**Steps:**
1. Login via Google SSO
2. Create a survey (prove authenticated)
3. Click Logout
4. Attempt to access protected resource

**Expected Results:**
- [ ] Logout clears httpOnly cookies
- [ ] Refresh tokens invalidated on server
- [ ] Subsequent API calls return 401 Unauthorized
- [ ] User redirected to login page
- [ ] Old refresh token rejected if used

**Pass Criteria:** Complete session termination on logout

---

### TC-SSO-009: Cross-Browser SSO Persistence
**Objective:** Verify account linking works across browsers

**Steps:**
1. Login via Google in Chrome
2. Create survey
3. Open Firefox, login via Microsoft with same email
4. Verify access to same surveys

**Expected Results:**
- [ ] Same account accessed from different browsers
- [ ] Surveys created in Chrome visible in Firefox
- [ ] Provider linking shows both Google and Microsoft

**Pass Criteria:** Cross-browser account unification works

---

## Defect Reporting Template

```
**ID:** BUG-XXX
**Test Case:** TC-XXX
**Severity:** Critical/High/Medium/Low
**Title:** [Brief description]

**Steps to Reproduce:**
1. [Step]
2. [Step]

**Expected:** [Expected result]
**Actual:** [Actual result]

**Evidence:** Screenshot/Recording attached
**Environment:** Browser, OS, Build version
```

---

## Sign-off Checklist

- [ ] All TC-001 to TC-016 executed
- [ ] All TC-SSO-001 to TC-SSO-009 executed
- [ ] Critical defects resolved
- [ ] End-to-end workflow passes
- [ ] Cross-browser testing completed
- [ ] SSO authentication flows tested (Google + Microsoft)
- [ ] Token refresh and logout tested
- [ ] Tester sign-off: _________________ Date: _______
