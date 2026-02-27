// MongoDB initialization script
db = db.getSiblingDB('survey_platform');

// Create collections with validation
db.createCollection('users', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['email', 'name', 'role'],
      properties: {
        email: {
          bsonType: 'string',
          pattern: '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        },
        name: { bsonType: 'string' },
        role: { enum: ['admin', 'respondent'] },
        auth_provider: { enum: ['local', 'google', 'microsoft'] },
        email_verified: { bsonType: 'bool' }
      }
    }
  }
});

db.createCollection('surveys', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['title', 'goal', 'created_by', 'status'],
      properties: {
        title: { bsonType: 'string' },
        goal: { bsonType: 'string' },
        created_by: { bsonType: 'objectId' },
        status: { enum: ['draft', 'active', 'completed'] }
      }
    }
  }
});

db.createCollection('responses');
db.createCollection('ai_insights');
db.createCollection('reports');

// Create indexes for better performance
db.users.createIndex({ email: 1 }, { unique: true });
db.users.createIndex({ provider_id: 1 }, { sparse: true });
db.surveys.createIndex({ created_by: 1 });
db.surveys.createIndex({ status: 1 });
db.responses.createIndex({ survey_id: 1 });
db.responses.createIndex({ respondent_id: 1 });
db.ai_insights.createIndex({ survey_id: 1 });
db.reports.createIndex({ survey_id: 1 });

print('Database initialized successfully');
