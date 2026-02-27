# End-to-End Test Plan: Automated Testers

## Overview
This document provides test specifications for automated testing frameworks (Playwright, Selenium, Cypress, or API test suites) to validate the AI Survey Designer system through programmatic test execution.

---

## Test Architecture

### Automation Stack
- **UI Tests:** Playwright/Cypress for critical path validation
- **API Tests:** REST/HTTP client for backend validation
- **Contract Tests:** JSON schema validation
- **Performance Tests:** Response time monitoring
- **Integration Tests:** Full stack pipeline validation

### Test Levels
```
L1 - API Unit Tests: Individual endpoint validation
L2 - Component Tests: Service integration validation  
L3 - E2E Flow Tests: Complete user journey automation
L4 - Contract Tests: Schema compliance validation
```

---

## L1: API Unit Tests

### AUTO-TC-001: Goal Submission Endpoint
**Endpoint:** `POST /api/surveys/generate`

**Request Schema:**
```json
{
  "goal": "string (min 10 chars)"
}
```

**Test Cases:**

| Test | Request Body | Expected Status | Expected Response |
|------|--------------|-----------------|-------------------|
| Valid goal | `{"goal": "We want event feedback"}` | 200 | Valid survey JSON |
| Empty goal | `{"goal": ""}` | 400 | Error: "Goal is required" |
| Short goal | `{"goal": "Hi"}` | 400 | Error: "Minimum 10 characters" |
| Missing field | `{}` | 400 | Error: "Missing required field" |
| Null goal | `{"goal": null}` | 400 | Error: "Invalid input type" |

**Assertions:**
```javascript
expect(response.status).toBe(200);
expect(response.body).toHaveProperty('questions');
expect(response.body).toHaveProperty('goal_interpretation');
expect(response.body).toHaveProperty('metadata');
expect(Array.isArray(response.body.questions)).toBe(true);
```

---

### AUTO-TC-002: Response Schema Validation
**Purpose:** Verify JSON structure matches specification

**Validation Schema:**
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["goal_interpretation", "questions", "metadata"],
  "properties": {
    "goal_interpretation": {
      "type": "string",
      "minLength": 1
    },
    "questions": {
      "type": "array",
      "minItems": 4,
      "maxItems": 5,
      "items": {
        "type": "object",
        "required": ["type", "question"],
        "properties": {
          "type": {
            "type": "string",
            "enum": ["mcq", "open", "rating"]
          },
          "question": {
            "type": "string",
            "minLength": 5
          },
          "options": {
            "type": "array",
            "minItems": 2,
            "maxItems": 6,
            "items": { "type": "string" }
          }
        }
      }
    },
    "metadata": {
      "type": "object",
      "required": ["domain", "primary_focus"],
      "properties": {
        "domain": { "type": "string" },
        "primary_focus": { "type": "string" }
      }
    }
  }
}
```

**Test Implementation:**
```javascript
test('Generated survey matches schema', async () => {
  const response = await api.post('/api/surveys/generate', {
    goal: 'Improve our customer service'
  });
  
  const validation = validateSchema(response.data, SurveySchema);
  expect(validation.valid).toBe(true);
  expect(validation.errors).toHaveLength(0);
});
```

---

### AUTO-TC-003: Question Type Distribution
**Purpose:** Verify correct question type counts

**Automated Validation:**
```javascript
test('Question type distribution is correct', async () => {
  const response = await generateSurvey('Event feedback goal');
  const questions = response.questions;
  
  const counts = {
    mcq: questions.filter(q => q.type === 'mcq').length,
    open: questions.filter(q => q.type === 'open').length,
    rating: questions.filter(q => q.type === 'rating').length
  };
  
  expect(questions.length).toBeGreaterThanOrEqual(4);
  expect(questions.length).toBeLessThanOrEqual(5);
  expect(counts.mcq).toBe(2);
  expect(counts.open).toBe(2);
  expect(counts.rating).toBe(1);
});
```

---

### AUTO-TC-004: MCQ Options Validation
**Purpose:** Verify MCQ questions have valid options

**Automated Assertions:**
```javascript
questions
  .filter(q => q.type === 'mcq')
  .forEach(mcq => {
    expect(mcq.options).toBeDefined();
    expect(mcq.options.length).toBeGreaterThanOrEqual(2);
    expect(mcq.options.length).toBeLessThanOrEqual(6);
    expect(mcq.options.every(opt => opt.length > 0)).toBe(true);
    // No duplicate options
    expect(new Set(mcq.options).size).toBe(mcq.options.length);
  });
```

---

## L2: Component Integration Tests

### AUTO-TC-005: AI Service Integration
**Purpose:** Verify AI service responds and integrates correctly

**Test Flow:**
```javascript
test('AI service integration - success path', async () => {
  // Mock or spy on AI service call
  const aiCall = jest.spyOn(aiService, 'generateQuestions');
  
  const response = await api.post('/api/surveys/generate', {
    goal: 'Product feedback'
  });
  
  expect(aiCall).toHaveBeenCalled();
  expect(response.status).toBe(200);
  expect(response.body.questions).toHaveLength(5);
});

test('AI service integration - error handling', async () => {
  // Mock AI service failure
  jest.spyOn(aiService, 'generateQuestions').mockRejectedValue(
    new Error('AI timeout')
  );
  
  const response = await api.post('/api/surveys/generate', {
    goal: 'Test goal'
  });
  
  expect(response.status).toBe(503);
  expect(response.body.error).toContain('Service temporarily unavailable');
});
```

---

### AUTO-TC-006: Response Time Performance
**Purpose:** Verify API response times meet SLAs

**Test Implementation:**
```javascript
test('Survey generation response time < 30 seconds', async () => {
  const start = Date.now();
  
  await api.post('/api/surveys/generate', {
    goal: 'We want to improve our university events experience'
  });
  
  const duration = Date.now() - start;
  expect(duration).toBeLessThan(30000); // 30 seconds max
});

test('Survey generation 95th percentile < 15 seconds', async () => {
  const times = [];
  
  for (let i = 0; i < 20; i++) {
    const start = Date.now();
    await api.post('/api/surveys/generate', { goal: `Test goal ${i}` });
    times.push(Date.now() - start);
  }
  
  times.sort((a, b) => a - b);
  const p95 = times[Math.floor(times.length * 0.95)];
  expect(p95).toBeLessThan(15000);
});
```

---

## L3: End-to-End Flow Tests

### AUTO-TC-007: Complete Survey Creation Flow
**Purpose:** Automate full user journey via UI

**Playwright/Cypress Implementation:**
```javascript
test('Complete survey creation flow', async ({ page }) => {
  // Navigate and input goal
  await page.goto('/create-survey');
  await page.fill('[data-testid="goal-input"]', 
    'We want feedback on our annual company retreat');
  
  // Submit
  await page.click('[data-testid="generate-button"]');
  
  // Wait for loading state
  await page.waitForSelector('[data-testid="generating-indicator"]');
  await page.waitForSelector('[data-testid="survey-preview"]', 
    { timeout: 30000 });
  
  // Validate generated content
  const questions = await page.$$('[data-testid="question-item"]');
  expect(questions.length).toBeGreaterThanOrEqual(4);
  expect(questions.length).toBeLessThanOrEqual(5);
  
  // Verify question types rendered
  const mcqCount = await page.$$eval('[data-question-type="mcq"]', 
    items => items.length);
  const openCount = await page.$$eval('[data-question-type="open"]', 
    items => items.length);
  const ratingCount = await page.$$eval('[data-question-type="rating"]', 
    items => items.length);
  
  expect(mcqCount).toBe(2);
  expect(openCount).toBe(2);
  expect(ratingCount).toBe(1);
});
```

---

### AUTO-TC-008: Survey Deployment and Response Collection
**Purpose:** Test full lifecycle including response capture

**Test Steps:**
```javascript
test('Survey deployment and response collection', async ({ page, api }) => {
  // 1. Create survey via API
  const createResponse = await api.post('/api/surveys/generate', {
    goal: 'Employee satisfaction check'
  });
  const surveyId = createResponse.body.survey_id;
  
  // 2. Deploy survey
  await api.post(`/api/surveys/${surveyId}/deploy`);
  
  // 3. Simulate respondent
  await page.goto(`/survey/${surveyId}`);
  
  // Answer MCQ
  await page.click('[data-option-index="1"]');
  
  // Answer open-ended (trigger follow-up)
  await page.fill('[data-question-type="open"] textarea', 'It was okay');
  await page.click('[data-action="submit-answer"]');
  
  // Verify follow-up appeared
  await page.waitForSelector('[data-testid="follow-up-question"]');
  await page.fill('[data-testid="follow-up-question"] textarea', 
    'The timing could be better');
  
  // Continue and submit
  await page.click('[data-action="submit-survey"]');
  
  // 4. Verify responses stored
  const responses = await api.get(`/api/surveys/${surveyId}/responses`);
  expect(responses.body.length).toBe(1);
  expect(responses.body[0].answers).toHaveLength(5); // Original + follow-up
});
```

---

## L4: Contract & Regression Tests

### AUTO-TC-009: Schema Contract Test
**Purpose:** Verify backward compatibility of API contracts

**Pact/Contract Test:**
```javascript
// Consumer contract
const surveyContract = {
  consumer: 'survey-frontend',
  provider: 'survey-generator-api',
  
  interactions: [{
    state: 'AI service is available',
    request: {
      method: 'POST',
      path: '/api/surveys/generate',
      body: { goal: 'Test goal' }
    },
    response: {
      status: 200,
      body: {
        goal_interpretation: string(),
        questions: eachLike({
          type: term({ matcher: 'mcq|open|rating', generate: 'mcq' }),
          question: string(),
          options: optional(eachLike(string()))
        }),
        metadata: {
          domain: string(),
          primary_focus: string()
        }
      }
    }
  }]
};
```

---

### AUTO-TC-010: Regression Test Suite
**Purpose:** Prevent regression on known good inputs

**Golden Master Tests:**
```javascript
const goldenGoals = [
  'We want feedback on our university events',
  'Improve customer satisfaction for our SaaS',
  'Understand why users churn',
  'Get opinions on new pricing'
];

for (const goal of goldenGoals) {
  test(`Regression test: "${goal.substring(0, 30)}..."`, async () => {
    const response = await api.post('/api/surveys/generate', { goal });
    
    // Snapshot the structure (not exact content since AI varies)
    expect(response.body.questions.length).toMatchSnapshot('question-count');
    expect(
      response.body.questions.map(q => q.type).sort()
    ).toMatchSnapshot('question-types');
    expect(response.body.metadata.domain).toMatchSnapshot('domain-detection');
  });
}
```

---

## L5: Follow-Up Logic Tests

### AUTO-TC-011: Follow-Up Trigger Detection
**Purpose:** Verify system detects vague responses

**Test Implementation:**
```javascript
const vagueResponses = [
  { text: 'It was fine', expectedTrigger: true },
  { text: 'Good', expectedTrigger: true },
  { text: 'Okay', expectedTrigger: true },
  { text: 'Bad', expectedTrigger: true },
  { text: 'The venue was excellent and staff were helpful', expectedTrigger: false },
  { text: 'I loved the keynote speaker and networking session', expectedTrigger: false }
];

for (const { text, expectedTrigger } of vagueResponses) {
  test(`Follow-up trigger for "${text}" - ${expectedTrigger}`, async () => {
    const result = await api.post('/api/surveys/analyze-response', {
      response_text: text,
      question_type: 'open'
    });
    
    expect(result.body.trigger_follow_up).toBe(expectedTrigger);
    
    if (expectedTrigger) {
      expect(result.body.follow_up_question).toBeDefined();
      expect(result.body.follow_up_question.length).toBeGreaterThan(10);
    }
  });
}
```

---

### AUTO-TC-012: Follow-Up Response Storage
**Purpose:** Verify follow-up answers are properly stored

**Test:**
```javascript
test('Follow-up response is stored with original', async () => {
  const survey = await createAndDeploySurvey();
  
  // Submit answer that triggers follow-up
  const answer1 = await api.post(`/api/surveys/${survey.id}/answers`, {
    question_id: 'q1',
    response: 'It was fine',
    respondent_id: 'user-123'
  });
  
  // Follow-up should be generated
  expect(answer1.body.follow_up).toBeDefined();
  
  // Submit follow-up answer
  const answer2 = await api.post(`/api/surveys/${survey.id}/answers`, {
    question_id: answer1.body.follow_up.id,
    response: 'The timing was inconvenient',
    respondent_id: 'user-123',
    parent_answer_id: answer1.body.answer_id
  });
  
  // Verify both stored
  const stored = await api.get(`/api/surveys/${survey.id}/responses/user-123`);
  expect(stored.body).toHaveLength(2);
  expect(stored.body[0]).toHaveProperty('follow_up_answer');
});
```

---

## L6: SSO Authentication Tests

### AUTO-SSO-001: Google OAuth Callback Handling
**Purpose:** Verify backend correctly processes Google OAuth callback

**Test Implementation:**
```javascript
test('Google OAuth callback creates user and issues tokens', async () => {
  // Mock Google's token exchange response
  nock('https://oauth2.googleapis.com')
    .post('/token', body => body.code === 'valid_google_code')
    .reply(200, {
      access_token: 'google_access_token',
      id_token: generateMockGoogleIDToken({
        sub: 'google_user_123',
        email: 'test@example.com',
        name: 'Test User',
        picture: 'https://example.com/pic.jpg',
        email_verified: true
      }),
      refresh_token: 'google_refresh_token'
    });

  const response = await api.get('/auth/google/callback?code=valid_google_code&state=xyz');
  
  expect(response.status).toBe(200);
  expect(response.body.token).toBeDefined();
  expect(response.body.user.email).toBe('test@example.com');
  expect(response.body.user.auth_provider).toBe('google');
  expect(response.body.user.provider_id).toBe('google_user_123');
  
  // Verify cookies set
  expect(response.headers['set-cookie']).toContain(expect.stringContaining('access_token'));
  expect(response.headers['set-cookie']).toContain(expect.stringContaining('refresh_token'));
});
```

---

### AUTO-SSO-002: Microsoft OAuth Flow
**Purpose:** Verify Microsoft Identity Platform integration

**Test Implementation:**
```javascript
test('Microsoft OAuth callback handles personal and work accounts', async () => {
  nock('https://login.microsoftonline.com')
    .post('/common/oauth2/v2.0/token')
    .reply(200, {
      access_token: 'ms_access_token',
      id_token: generateMockMicrosoftIDToken({
        oid: 'ms_user_456',
        email: 'test@company.com',
        name: 'Enterprise User',
        tid: 'tenant_789' // Azure AD tenant
      })
    });

  nock('https://graph.microsoft.com')
    .get('/v1.0/me')
    .reply(200, {
      id: 'ms_user_456',
      displayName: 'Enterprise User',
      mail: 'test@company.com',
      photo: { '@odata.mediaContentType': 'image/jpeg' }
    });

  const response = await api.get('/auth/microsoft/callback?code=valid_ms_code');
  
  expect(response.status).toBe(200);
  expect(response.body.user.auth_provider).toBe('microsoft');
  expect(response.body.user.tenant_id).toBe('tenant_789');
});
```

---

### AUTO-SSO-003: Account Linking by Email
**Purpose:** Verify same email across providers links to single account

**Test Implementation:**
```javascript
test('Account linking prevents duplicate users for same email', async () => {
  // Create initial user via password
  const passwordUser = await createUser({
    email: 'link@example.com',
    auth_provider: 'local'
  });
  
  // Mock Google returning same email
  nock('https://oauth2.googleapis.com')
    .post('/token')
    .reply(200, {
      id_token: generateMockGoogleIDToken({
        sub: 'google_789',
        email: 'link@example.com',
        email_verified: true
      })
    });

  const ssoResponse = await api.get('/auth/google/callback?code=code');
  
  // Should return existing user, not create new
  expect(ssoResponse.body.user._id).toBe(passwordUser._id);
  expect(ssoResponse.body.user.auth_providers).toContain('google');
  
  // Database should show single user
  const users = await db.users.find({ email: 'link@example.com' });
  expect(users).toHaveLength(1);
});
```

---

### AUTO-SSO-004: JWT Token Lifecycle
**Purpose:** Verify token issuance, refresh, and validation

**Test Implementation:**
```javascript
describe('JWT Token Management', () => {
  test('Tokens issued on successful SSO have correct structure', async () => {
    const { token, user } = await performGoogleSSO();
    
    const decoded = jwt.decode(token.access_token);
    expect(decoded.sub).toBe(user._id);
    expect(decoded.email).toBe(user.email);
    expect(decoded.provider).toBe('google');
    expect(decoded.exp - decoded.iat).toBe(900); // 15 minutes
  });

  test('Refresh token rotation works', async () => {
    const { token } = await performGoogleSSO();
    const oldRefreshToken = token.refresh_token;
    
    // Wait for access token to expire (or mock time)
    jest.advanceTimersByTime(16 * 60 * 1000); // 16 minutes
    
    const refreshResponse = await api.post('/auth/refresh', {
      refresh_token: oldRefreshToken
    });
    
    expect(refreshResponse.status).toBe(200);
    expect(refreshResponse.body.token.access_token).toBeDefined();
    expect(refreshResponse.body.token.refresh_token).not.toBe(oldRefreshToken);
    
    // Old refresh token should be invalid
    const reuseAttempt = await api.post('/auth/refresh', {
      refresh_token: oldRefreshToken
    });
    expect(reuseAttempt.status).toBe(401);
  });

  test('Expired access token returns 401', async () => {
    const expiredToken = jwt.sign(
      { sub: 'user123', email: 'test@example.com' },
      process.env.JWT_SECRET,
      { expiresIn: '-1h' } // Already expired
    );
    
    const response = await api.get('/surveys/', {
      headers: { Authorization: `Bearer ${expiredToken}` }
    });
    
    expect(response.status).toBe(401);
    expect(response.body.error).toContain('Token expired');
  });
});
```

---

### AUTO-SSO-005: Logout and Session Invalidation
**Purpose:** Verify logout invalidates tokens

**Test Implementation:**
```javascript
test('Logout invalidates refresh tokens', async () => {
  const { token } = await performGoogleSSO();
  
  // Perform logout
  const logoutResponse = await api.post('/auth/logout', {}, {
    headers: { Authorization: `Bearer ${token.access_token}` }
  });
  
  expect(logoutResponse.status).toBe(200);
  
  // Cookies cleared
  expect(logoutResponse.headers['set-cookie']).toContain(
    expect.stringContaining('access_token=;')
  );
  
  // Refresh token should be rejected
  const refreshAttempt = await api.post('/auth/refresh', {
    refresh_token: token.refresh_token
  });
  expect(refreshAttempt.status).toBe(401);
  
  // API calls with old access token should fail after short grace period
  await delay(5000);
  const protectedCall = await api.get('/surveys/', {
    headers: { Authorization: `Bearer ${token.access_token}` }
  });
  expect(protectedCall.status).toBe(401);
});
```

---

### AUTO-SSO-006: OAuth Error Handling
**Purpose:** Verify graceful handling of OAuth failures

**Test Implementation:**
```javascript
describe('OAuth Error Scenarios', () => {
  test('User denies consent - handled gracefully', async () => {
    const response = await api.get('/auth/google/callback?error=access_denied');
    
    expect(response.status).toBe(400);
    expect(response.body.error).toContain('Access denied');
    // No user created
    const users = await db.users.countDocuments();
    expect(users).toBe(0);
  });

  test('Invalid state parameter - CSRF protection', async () => {
    const response = await api.get('/auth/google/callback?code=valid_code&state=wrong_state');
    
    expect(response.status).toBe(403);
    expect(response.body.error).toContain('Invalid state');
  });

  test('Expired authorization code', async () => {
    nock('https://oauth2.googleapis.com')
      .post('/token')
      .reply(400, { error: 'invalid_grant', error_description: 'Code expired' });

    const response = await api.get('/auth/google/callback?code=expired_code');
    
    expect(response.status).toBe(400);
    expect(response.body.error).toContain('expired');
  });

  test('Invalid ID token signature', async () => {
    nock('https://oauth2.googleapis.com')
      .post('/token')
      .reply(200, {
        id_token: 'invalid.signature.token'
      });

    const response = await api.get('/auth/google/callback?code=code');
    
    expect(response.status).toBe(401);
    expect(response.body.error).toContain('Invalid token');
  });
});
```

---

### AUTO-SSO-007: Cookie Security Attributes
**Purpose:** Verify secure cookie configuration

**Test Implementation:**
```javascript
test('Authentication cookies have security attributes', async () => {
  const response = await performGoogleSSO();
  const cookies = response.headers['set-cookie'];
  
  // Check access token cookie
  const accessTokenCookie = cookies.find(c => c.includes('access_token'));
  expect(accessTokenCookie).toContain('HttpOnly');
  expect(accessTokenCookie).toContain('Secure');
  expect(accessTokenCookie).toMatch(/SameSite=(Strict|Lax)/);
  expect(accessTokenCookie).toContain('Path=/');
  
  // Check refresh token cookie
  const refreshTokenCookie = cookies.find(c => c.includes('refresh_token'));
  expect(refreshTokenCookie).toContain('HttpOnly');
  expect(refreshTokenCookie).toContain('Secure');
});
```

---

### AUTO-SSO-008: E2E SSO UI Flow (Playwright)
**Purpose:** Verify complete SSO flow through UI

**Test Implementation:**
```javascript
test('Complete Google SSO flow via UI', async ({ page, context }) => {
  // Mock Google OAuth popup
  await context.route('https://accounts.google.com/**', route => {
    // Simulate successful Google auth
    const callbackUrl = new URL('/auth/google/callback', process.env.BASE_URL);
    callbackUrl.searchParams.set('code', 'mock_google_code');
    callbackUrl.searchParams.set('state', 'mock_state');
    
    route.fulfill({
      status: 302,
      headers: { location: callbackUrl.toString() }
    });
  });

  // Navigate to login
  await page.goto('/login');
  
  // Click Google sign-in
  await page.click('[data-testid="google-signin"]');
  
  // Should redirect to dashboard
  await page.waitForURL('/dashboard', { timeout: 10000 });
  
  // Verify logged in state
  await expect(page.locator('[data-testid="user-profile"]')).toContainText('Test User');
  
  // Verify cookies set
  const cookies = await context.cookies();
  expect(cookies.find(c => c.name === 'access_token')).toBeDefined();
  expect(cookies.find(c => c.name === 'refresh_token')).toBeDefined();
});
```

---

## Test Data & Fixtures

### Goal Input Fixtures
```javascript
// fixtures/goals.js
export const validGoals = [
  { input: 'We want feedback on our event', expectedDomain: 'event' },
  { input: 'Improve customer satisfaction', expectedDomain: 'service' },
  { input: 'Understand product issues', expectedDomain: 'product' },
  { input: 'Get opinions on pricing', expectedDomain: 'pricing' }
];

export const invalidGoals = [
  { input: '', error: 'EMPTY' },
  { input: 'Hi', error: 'TOO_SHORT' },
  { input: null, error: 'INVALID_TYPE' }
];

export const edgeCaseGoals = [
  { input: 'A'.repeat(1000), description: 'Maximum length' },
  { input: 'Improve app', description: 'Minimum valid' },
  { input: 'We want "feedback" & it\'s urgent!', description: 'Special characters' }
];
```

---

### SSO Authentication Fixtures
```javascript
// fixtures/sso.js
export const mockGoogleIDToken = (claims = {}) => ({
  sub: claims.sub || 'google_user_123',
  email: claims.email || 'test@example.com',
  name: claims.name || 'Test User',
  picture: claims.picture || 'https://example.com/pic.jpg',
  email_verified: claims.email_verified !== false,
  iss: 'https://accounts.google.com',
  aud: process.env.GOOGLE_CLIENT_ID,
  iat: Math.floor(Date.now() / 1000),
  exp: Math.floor(Date.now() / 1000) + 3600
});

export const mockMicrosoftIDToken = (claims = {}) => ({
  oid: claims.oid || 'ms_user_456',
  email: claims.email || 'test@company.com',
  name: claims.name || 'Enterprise User',
  tid: claims.tid || 'tenant_789',
  preferred_username: claims.email || 'test@company.com',
  iss: `https://login.microsoftonline.com/${claims.tid || 'tenant_789'}/v2.0`,
  aud: process.env.MICROSOFT_CLIENT_ID,
  iat: Math.floor(Date.now() / 1000),
  exp: Math.floor(Date.now() / 1000) + 3600
});

export const ssoTestUsers = [
  {
    description: 'New Google user',
    provider: 'google',
    email: 'newgoogle@example.com',
    provider_id: 'google_new_123'
  },
  {
    description: 'Existing user linking Microsoft',
    provider: 'microsoft',
    email: 'existing@example.com',
    provider_id: 'ms_existing_456',
    preexisting: { email: 'existing@example.com', auth_provider: 'google' }
  },
  {
    description: 'Azure AD enterprise user',
    provider: 'microsoft',
    email: 'enterprise@company.com',
    provider_id: 'ms_enterprise_789',
    tenant_id: 'tenant_abc123',
    is_enterprise: true
  }
];

export const oauthErrorScenarios = [
  { error: 'access_denied', description: 'User denied consent', expected_status: 400 },
  { error: 'invalid_request', description: 'Invalid request', expected_status: 400 },
  { error: 'server_error', description: 'Provider server error', expected_status: 502 }
];
```

---

## CI/CD Integration

### GitHub Actions Workflow
```yaml
name: E2E Tests

on: [push, pull_request]

jobs:
  e2e-tests:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install Dependencies
        run: npm ci
      
      - name: Run L1 API Tests
        run: npm run test:api
      
      - name: Run L2 Integration Tests
        run: npm run test:integration
      
      - name: Run L3 E2E Tests
        run: npm run test:e2e
        env:
          TEST_BASE_URL: ${{ secrets.TEST_URL }}
          GOOGLE_CLIENT_ID: ${{ secrets.TEST_GOOGLE_CLIENT_ID }}
          MICROSOFT_CLIENT_ID: ${{ secrets.TEST_MICROSOFT_CLIENT_ID }}
      
      - name: Run SSO Authentication Tests
        run: npm run test:sso
        env:
          TEST_BASE_URL: ${{ secrets.TEST_URL }}
      
      - name: Upload Test Results
        uses: actions/upload-artifact@v3
        with:
          name: test-results
          path: test-results/
```

---

## Test Execution Report

**Coverage Requirements:**
- API endpoints: 100%
- Question generation paths: 95%
- Error handling paths: 90%
- Edge cases: 80%
- **SSO Authentication flows: 100%**
- **JWT token lifecycle: 100%**
- **OAuth error handling: 100%**

**Quality Gates:**
- All tests must pass before merge
- New features require accompanying tests
- Regression tests must not break
- Performance tests must meet SLA
- **SSO security tests must pass (no vulnerabilities)**
- **Token handling must meet security standards**
