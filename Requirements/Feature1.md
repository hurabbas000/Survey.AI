

# 🟣 EPIC 0: Authentication & SSO

## 🎯 Epic Objective

Enable seamless and secure user authentication through multiple identity providers, including traditional email/password, Google OAuth, and Microsoft SSO, ensuring frictionless access to the AI Survey Designer platform.

---

## 🧩 Functional Scope

This epic includes:

1. Google OAuth 2.0 Integration
2. Microsoft Identity Platform Integration
3. JWT Token Management
4. User Account Linking & Management
5. Secure Session Handling

---

# 🔵 STORY 0.1 — Google SSO Authentication

## 📌 User Story

**As a user**,
I want to sign in with my Google account,
So that I can access the platform without creating a new password.

---

## 🧠 Problem

Users abandon registration when forced to create and remember new credentials. SSO reduces friction and improves security by leveraging trusted identity providers.

---

## ⚙️ Functional Requirements

### 1. OAuth Flow

* Initiate Google OAuth 2.0 authorization code flow
* Request scopes: `openid`, `email`, `profile`
* Handle callback with authorization code exchange
* Validate Google ID token signature against Google JWKS

### 2. User Provisioning

* Extract user profile: email, name, picture URL, Google provider ID
* Check for existing user by email or provider_id
* Create new user if not exists, update `last_login_at` if exists
* Set `auth_provider` to "google"

### 3. Session Management

* Issue JWT access token (15 min expiry)
* Issue JWT refresh token (7 day expiry)
* Store tokens securely (httpOnly cookies)

---

## 🎯 Acceptance Criteria

* [ ] "Sign in with Google" button visible on login page
* [ ] Clicking button redirects to Google consent screen
* [ ] Successful authentication creates/updates user record
* [ ] JWT tokens issued and stored securely
* [ ] User redirected to dashboard after successful login
* [ ] Failed/cancelled OAuth returns to login with error message

---

## 💡 Technical Notes

**Google OAuth Endpoints:**
- Authorization: `https://accounts.google.com/o/oauth2/v2/auth`
- Token Exchange: `https://oauth2.googleapis.com/token`
- User Info: `https://openidconnect.googleapis.com/v1/userinfo`

---

# 🔵 STORY 0.2 — Microsoft SSO Authentication

## 📌 User Story

**As an enterprise user**,
I want to sign in with my Microsoft/Office 365 account,
So that I can use my organizational credentials for platform access.

---

## 🧠 Problem

Enterprise users expect to use their existing Microsoft/Azure AD identities. Microsoft SSO enables organizations to maintain centralized access control.

---

## ⚙️ Functional Requirements

### 1. OAuth Flow

* Initiate Microsoft Identity Platform authorization code flow
* Request scopes: `openid`, `email`, `profile`, `User.Read`
* Support both Microsoft Account (personal) and Azure AD (work/school)
* Handle callback with authorization code exchange
* Validate Microsoft ID token signature

### 2. User Provisioning

* Extract user profile: email, name, picture URL, OID (Microsoft object ID)
* Check for existing user by email or provider_id
* Create new user if not exists
* Set `auth_provider` to "microsoft"
* Store `email_verified` status from token claims

### 3. Tenant Handling

* Support multi-tenant applications (any Azure AD tenant)
* Extract tenant ID from token for organizational context
* Handle personal Microsoft accounts separately

---

## 🎯 Acceptance Criteria

* [ ] "Sign in with Microsoft" button visible on login page
* [ ] Clicking button redirects to Microsoft login
* [ ] Supports both personal and work/school accounts
* [ ] User record created/updated with Microsoft provider info
* [ ] JWT tokens issued correctly
* [ ] Tenant information captured for enterprise users

---

## 💡 Technical Notes

**Microsoft Identity Endpoints:**
- Authorization: `https://login.microsoftonline.com/common/oauth2/v2.0/authorize`
- Token Exchange: `https://login.microsoftonline.com/common/oauth2/v2.0/token`
- User Info: `https://graph.microsoft.com/v1.0/me`

---

# 🔵 STORY 0.3 — JWT Token Management & Security

## 📌 User Story

**As a developer**,
I want secure JWT-based session management,
So that user sessions are protected and can be refreshed without re-authentication.

---

## ⚙️ Functional Requirements

### 1. Token Structure

**Access Token:**
```json
{
  "sub": "user_id",
  "email": "user@example.com",
  "role": "admin",
  "provider": "google",
  "iat": 1234567890,
  "exp": 1234567980
}
```

**Refresh Token:**
```json
{
  "sub": "user_id",
  "type": "refresh",
  "jti": "unique_token_id",
  "exp": 1235172690
}
```

### 2. Token Lifecycle

* Access tokens expire after 15 minutes
* Refresh tokens expire after 7 days
* Refresh tokens rotated on use (new token issued, old invalidated)
* Refresh token family tracking to detect token reuse

### 3. Logout

* Invalidate refresh tokens on explicit logout
* Clear httpOnly cookies
* Blacklist rotated tokens

---

## 🎯 Acceptance Criteria

* [ ] Access token validates API requests for 15 minutes
* [ ] Refresh token successfully exchanges for new access token
* [ ] Token rotation works (new refresh token issued)
* [ ] Logout invalidates all refresh tokens for user
* [ ] Expired tokens rejected with 401 Unauthorized

---

# 🔵 STORY 0.4 — Account Linking & Management

## 📌 User Story

**As a user**,
I want my account to be recognized across different sign-in methods,
So that I don't create duplicate accounts with the same email.

---

## ⚙️ Functional Requirements

### 1. Email-based Unification

* Same email from Google/Microsoft links to single account
* First provider to claim email becomes primary
* Subsequent SSO logins with same email match existing account
* `provider_id` stored for each linked provider

### 2. Account Security

* Require email verification before account linking
* Prevent account takeover through unverified email matches
* Audit log of sign-in methods used

### 3. User Profile

* Display linked providers in user settings
* Allow manual account linking from settings
* Show last sign-in method used

---

## 🎯 Acceptance Criteria

* [ ] Same email from different providers links to one account
* [ ] User sees linked providers in profile
* [ ] Email verification required before linking
* [ ] Audit log records sign-in events

---

# 🏁 Epic 0 Completion Definition

Epic 0 is complete when:

* Google OAuth login functional
* Microsoft OAuth login functional
* JWT tokens issued and validated correctly
* Account linking by email works
* Session refresh operational
* Logout invalidates sessions
* All authentication flows tested

---

---

# 🟣 EPIC 1: AI Survey Designer

## 🎯 Epic Objective

Design an intelligent AI system that converts a user’s vague decision goal into a structured, adaptive, and decision-oriented survey.

This epic ensures that the system does not simply collect data but **strategically determines what should be measured** and how.

---

## 🧠 Epic Vision

Traditional surveys require users to manually design questions.

Our AI Survey Designer:

* Understands intent
* Identifies decision variables
* Structures measurable signals
* Designs goal-aligned questions
* Enables adaptive follow-up logic

This transforms survey creation from manual design into **AI-assisted strategic planning**.

---

## 🧩 Functional Scope

This epic includes:

1. Goal Interpretation Engine
2. Structured Question Generation
3. Question Type Optimization
4. Dynamic Follow-Up Logic
5. Structured Output Formatting

---

# 🔵 STORY 1.1 — Goal Input Capture & Interpretation

## 📌 User Story

**As a decision-maker**,
I want to enter a high-level goal,
So that the system understands what I am trying to decide.

---

## 🧠 Problem

Users rarely provide structured objectives.
They input vague statements like:

* “We want feedback on our event.”
* “We want to improve our product.”
* “We want to understand why users churn.”

The system must interpret intent before designing questions.

---

## ⚙️ Functional Requirements

### 1. Input Handling

* Accept free-text goal input
* Minimum 10 characters
* Basic validation (not empty)

### 2. AI Goal Interpretation

AI must:

* Extract core objective
* Identify decision domain (event, product, service, etc.)
* Determine measurable factors (satisfaction, preference, pain points, pricing, etc.)

### 3. Internal Structuring

The AI should internally convert:

Input:

> “We want to improve our university events.”

Into something like:

```json
{
  "domain": "event management",
  "objectives": [
    "measure satisfaction",
    "identify logistical issues",
    "understand content preferences",
    "evaluate pricing concerns"
  ]
}
```

(This may not be shown to user but improves reasoning.)

---

## 🎯 Acceptance Criteria

* Goal input box functional
* Backend receives goal
* AI interprets goal and prepares structured context
* No irrelevant or generic output

---

## 💡 Intelligence Demonstration

This proves:

* AI understands intent
* AI defines what should be measured
* AI acts as strategist before designer

---

# 🔵 STORY 1.2 — Structured Question Generation

## 📌 User Story

**As a user**,
I want the AI to generate structured, relevant questions based on my goal,
So that I can collect meaningful decision data.

---

## 🧠 Problem

Manual survey creation:

* Often biased
* Poorly structured
* Not aligned with final decision
* Too broad or too shallow

AI must generate questions that produce decision-grade signals.

---

## ⚙️ Functional Requirements

### 1. Question Quantity

* Generate 4–5 questions (MVP)
* Avoid overload

### 2. Question Diversity

Must include:

* 2 multiple choice
* 2 open-ended
* 1 rating scale

### 3. Strategic Alignment

Questions must:

* Directly support decision objective
* Not be generic (“Did you enjoy it?”)
* Target actionable signals

### 4. Output Format (Structured JSON)

```json
{
  "questions": [
    {
      "type": "mcq",
      "question": "What aspect of the event did you value most?",
      "options": ["Speakers", "Networking", "Workshops", "Venue"]
    },
    {
      "type": "open",
      "question": "What could be improved for future events?"
    }
  ]
}
```

---

## 🎯 Acceptance Criteria

* Output is valid JSON
* Questions align with user goal
* Questions are not repetitive
* Types are balanced

---

## 💡 Intelligence Demonstration

This proves:

* AI is not generating random text
* AI is structuring measurable signals
* AI is designing with intent

---

# 🔵 STORY 1.3 — Question Type Optimization Logic

## 📌 User Story

**As a system**,
I want to intelligently select question formats,
So that responses are measurable and analyzable.

---

## 🧠 Problem

All-open-ended surveys create messy data.
All-MCQ surveys miss nuance.

AI must balance structure and depth.

---

## ⚙️ Functional Requirements

AI must:

* Use MCQs for preference ranking
* Use rating scale for satisfaction scoring
* Use open-ended questions for qualitative depth
* Avoid redundant formats

Example logic:

| Objective Type | Question Format |
| -------------- | --------------- |
| Satisfaction   | Rating scale    |
| Preference     | MCQ             |
| Pain points    | Open-ended      |
| Prioritization | MCQ             |

---

## 🎯 Acceptance Criteria

* Each question type serves purpose
* No unnecessary duplication
* Logical flow between questions

---

## 💡 Intelligence Demonstration

This shows:

* AI understands measurement strategy
* AI optimizes signal extraction
* AI designs with analysis in mind

---

# 🔵 STORY 1.4 — Dynamic Follow-Up Logic (Adaptive Probing)

## 📌 User Story

**As a respondent**,
I want AI to probe deeper when my answer is unclear,
So that insights are richer.

---

## 🧠 Problem

Static forms cannot clarify vague responses.

Example:

User: “It was fine.”

That provides zero decision value.

---

## ⚙️ Functional Requirements

### 1. Trigger Conditions

Follow-up triggered if:

* Answer < 8–10 words
* Answer contains vague sentiment words:

  * fine
  * okay
  * good
  * bad

### 2. AI Follow-Up Generation

Prompt:

```text
User response: "It was fine."

Generate a clarifying follow-up question to extract more specific feedback.
```

Output:

> “What specific aspect could have made it better?”

### 3. Flow Control

* Follow-up asked immediately
* Response stored
* Continue to next question

---

## 🎯 Acceptance Criteria

* At least 1 adaptive follow-up possible
* Follow-up relevant to previous answer
* Does not break survey flow

---

## 💡 Intelligence Demonstration

This proves:

* AI is conversational
* AI is probing
* AI increases insight depth
* System is not static

This is a major differentiator from Google Forms.

---

# 🔵 STORY 1.5 — Structured Output Packaging

## 📌 User Story

**As a developer**,
I want AI output structured in JSON,
So that downstream analysis is consistent and reliable.

---

## 🧠 Problem

Raw text responses:

* Hard to parse
* Hard to analyze
* Risk of formatting errors

Structured output ensures system stability.

---

## ⚙️ Functional Requirements

All survey generation responses must include:

```json
{
  "goal_interpretation": "...",
  "questions": [...],
  "metadata": {
    "domain": "...",
    "primary_focus": "..."
  }
}
```

---

## 🎯 Acceptance Criteria

* No unstructured AI text
* JSON always parseable
* Fields consistent across calls

---

## 💡 Intelligence Demonstration

This proves:

* AI is integrated into system
* AI outputs are controlled
* AI reasoning is structured

Judges love this.

---

# 🏁 Epic 1 Completion Definition

Epic 1 is complete when:

* User enters goal
* AI interprets it intelligently
* AI generates structured survey
* At least one adaptive follow-up works
* Output is JSON structured
* Flow transitions smoothly to collection stage

