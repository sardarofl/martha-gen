## PART 2: N8N WORKFLOW ARCHITECTURE

### 2.1 Complete n8n Workflow JSON Structure

#### Workflow A: Content Generation Pipeline

```json
{
  "name": "AI Model - Content Generation Pipeline",
  "nodes": [
    {
      "parameters": {
        "rule": {
          "interval": [
            {
              "field": "hours",
              "hoursInterval": 6
            }
          ]
        }
      },
      "id": "trigger-cron",
      "name": "Schedule Trigger",
      "type": "n8n-nodes-base.scheduleTrigger",
      "typeVersion": 1,
      "position": [250, 300]
    },
    {
      "parameters": {
        "jsCode": "// Load character profiles from database\nconst profiles = [\n  {\n    id: 'sophia_chen',\n    name: 'Sophia Chen',\n    age: 24,\n    niches: ['fitness', 'lifestyle', 'travel'],\n    posting_frequency: 3,\n    active: true\n  },\n  {\n    id: 'emma_wilson',\n    name: 'Emma Wilson',\n    age: 22,\n    niches: ['fashion', 'beauty', 'luxury'],\n    posting_frequency: 2,\n    active: true\n  }\n];\n\n// Filter active characters\nconst active = profiles.filter(p => p.active);\n\nreturn active.map(p => ({\n  json: p\n}));"
      },
      "id": "load-profiles",
      "name": "Load Character Profiles",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [450, 300]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "http://content-api:8000/api/v1/generate/image",
        "sendBody": true,
        "contentType": "json",
        "body": {
          "character_id": "={{ $json.id }}",
          "content_type": "lifestyle",
          "variations": 3,
          "models": ["flux-schnell"]
        },
        "options": {
          "timeout": 120000
        }
      },
      "id": "generate-images",
      "name": "Generate Images",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [650, 300]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "http://content-api:8000/api/v1/generate/caption",
        "sendBody": true,
        "contentType": "json",
        "body": {
          "character_id": "={{ $('Load Character Profiles').item.json.id }}",
          "image_context": "={{ $json.context }}",
          "tone": "playful",
          "platform": "instagram"
        }
      },
      "id": "generate-captions",
      "name": "Generate Captions",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [850, 300]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "http://content-api:8000/api/v1/generate/hashtags",
        "sendBody": true,
        "contentType": "json",
        "body": {
          "niche": "={{ $('Load Character Profiles').item.json.niches[0] }}",
          "content_type": "lifestyle",
          "target_reach": "balanced",
          "count": 15
        }
      },
      "id": "generate-hashtags",
      "name": "Generate Hashtags",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [850, 500]
    },
    {
      "parameters": {
        "jsCode": "// Merge caption and hashtags\nconst caption = $input.all()[0].json;\nconst hashtags = $input.all()[1].json;\n\nreturn [{\n  json: {\n    character_id: $('Load Character Profiles').item.json.id,\n    images: $json.images,\n    caption: caption.caption,\n    hashtags: hashtags.hashtags,\n    emojis: caption.emojis,\n    cta: caption.cta,\n    full_content: caption.caption + '\\n\\n' + hashtags.hashtags.join(' ')\n  }\n}];"
      },
      "id": "merge-content",
      "name": "Merge Content",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [1050, 400]
    },
    {
      "parameters": {
        "operation": "insert",
        "table": {
          "value": "generated_content",
          "mode": "list",
          "cachedResultName": "generated_content"
        },
        "columns": {
          "mappingMode": "defineBelow",
          "value": {
            "character_id": "={{ $json.character_id }}",
            "images": "={{ JSON.stringify($json.images) }}",
            "caption": "={{ $json.caption }}",
            "hashtags": "={{ JSON.stringify($json.hashtags) }}",
            "full_content": "={{ $json.full_content }}",
            "status": "pending_review",
            "created_at": "={{ $now }}"
          }
        }
      },
      "id": "save-to-db",
      "name": "Save to Database",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 2.4,
      "position": [1250, 400],
      "credentials": {
        "postgres": {
          "id": "postgres-cred",
          "name": "Postgres Account"
        }
      }
    },
    {
      "parameters": {
        "jsCode": "// Schedule posts for optimal times\nconst optimalTimes = [\n  { hour: 8, minute: 0, label: 'morning' },\n  { hour: 12, minute: 0, label: 'lunch' },\n  { hour: 18, minute: 0, label: 'evening' },\n  { hour: 21, minute: 0, label: 'night' }\n];\n\nconst now = new Date();\nconst tomorrow = new Date(now);\ntomorrow.setDate(tomorrow.getDate() + 1);\n\n// Schedule for next available slot\nconst scheduledTime = new Date(tomorrow);\nscheduledTime.setHours(optimalTimes[0].hour, optimalTimes[0].minute, 0, 0);\n\nreturn [{\n  json: {\n    content_id: $json.id,\n    character_id: $json.character_id,\n    scheduled_for: scheduledTime.toISOString(),\n    platform: 'instagram',\n    content_type: 'post'\n  }\n}];"
      },
      "id": "schedule-posts",
      "name": "Schedule Posts",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [1450, 400]
    },
    {
      "parameters": {
        "operation": "insert",
        "table": {
          "value": "posting_queue",
          "mode": "list",
          "cachedResultName": "posting_queue"
        },
        "columns": {
          "mappingMode": "defineBelow",
          "value": {
            "content_id": "={{ $json.content_id }}",
            "character_id": "={{ $json.character_id }}",
            "scheduled_for": "={{ $json.scheduled_for }}",
            "platform": "={{ $json.platform }}",
            "content_type": "={{ $json.content_type }}",
            "status": "scheduled"
          }
        }
      },
      "id": "queue-posts",
      "name": "Add to Queue",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 2.4,
      "position": [1650, 400],
      "credentials": {
        "postgres": {
          "id": "postgres-cred",
          "name": "Postgres Account"
        }
      }
    },
    {
      "parameters": {
        "conditions": {
          "options": {
            "caseSensitive": true,
            "leftValue": "",
            "typeValidation": "strict"
          },
          "conditions": [
            {
              "id": "condition-1",
              "leftValue": "={{ $json.status }}",
              "rightValue": "success",
              "operator": {
                "type": "string",
                "operation": "equals"
              }
            }
          ],
          "combinator": "and"
        }
      },
      "id": "check-success",
      "name": "Check Success",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2,
      "position": [750, 100]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "={{ $env.DISCORD_WEBHOOK_URL }}",
        "sendBody": true,
        "contentType": "json",
        "body": {
          "content": "🚨 Content Generation Failed",
          "embeds": [
            {
              "title": "Error Details",
              "description": "={{ $json.error }}",
              "color": 16711680,
              "fields": [
                {
                  "name": "Character",
                  "value": "={{ $('Load Character Profiles').item.json.name }}",
                  "inline": true
                },
                {
                  "name": "Time",
                  "value": "={{ $now }}",
                  "inline": true
                }
              ]
            }
          ]
        }
      },
      "id": "notify-error",
      "name": "Notify Error",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [950, 100]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "={{ $env.DISCORD_WEBHOOK_URL }}",
        "sendBody": true,
        "contentType": "json",
        "body": {
          "content": "✅ Content Generated & Scheduled",
          "embeds": [
            {
              "title": "New Content Ready",
              "description": "={{ $json.caption.substring(0, 100) }}...",
              "color": 65280,
              "fields": [
                {
                  "name": "Character",
                  "value": "={{ $('Load Character Profiles').item.json.name }}",
                  "inline": true
                },
                {
                  "name": "Scheduled For",
                  "value": "={{ $json.scheduled_for }}",
                  "inline": true
                }
              ],
              "image": {
                "url": "={{ $json.images[0] }}"
              }
            }
          ]
        }
      },
      "id": "notify-success",
      "name": "Notify Success",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [1850, 400]
    }
  ],
  "connections": {
    "Schedule Trigger": {
      "main": [
        [
          {
            "node": "Load Character Profiles",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Load Character Profiles": {
      "main": [
        [
          {
            "node": "Generate Images",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Generate Images": {
      "main": [
        [
          {
            "node": "Check Success",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Check Success": {
      "main": [
        [
          {
            "node": "Generate Captions",
            "type": "main",
            "index": 0
          },
          {
            "node": "Generate Hashtags",
            "type": "main",
            "index": 0
          }
        ],
        [
          {
            "node": "Notify Error",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Generate Captions": {
      "main": [
        [
          {
            "node": "Merge Content",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Generate Hashtags": {
      "main": [
        [
          {
            "node": "Merge Content",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Merge Content": {
      "main": [
        [
          {
            "node": "Save to Database",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Save to Database": {
      "main": [
        [
          {
            "node": "Schedule Posts",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Schedule Posts": {
      "main": [
        [
          {
            "node": "Add to Queue",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Add to Queue": {
      "main": [
        [
          {
            "node": "Notify Success",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  },
  "settings": {
    "executionOrder": "v1",
    "errorWorkflow": "error-handler-workflow"
  }
}
```

#### Workflow B: Publishing Scheduler

```json
{
  "name": "AI Model - Publishing Scheduler",
  "nodes": [
    {
      "parameters": {
        "rule": {
          "interval": [
            {
              "field": "minutes",
              "minutesInterval": 5
            }
          ]
        }
      },
      "id": "publishing-trigger",
      "name": "Every 5 Minutes",
      "type": "n8n-nodes-base.scheduleTrigger",
      "typeVersion": 1,
      "position": [250, 300]
    },
    {
      "parameters": {
        "operation": "executeQuery",
        "query": "SELECT * FROM posting_queue WHERE status = 'scheduled' AND scheduled_for <= NOW() ORDER BY scheduled_for ASC LIMIT 5"
      },
      "id": "get-due-posts",
      "name": "Get Due Posts",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 2.4,
      "position": [450, 300],
      "credentials": {
        "postgres": {
          "id": "postgres-cred",
          "name": "Postgres Account"
        }
      }
    },
    {
      "parameters": {
        "conditions": {
          "options": {
            "caseSensitive": true,
            "leftValue": "",
            "typeValidation": "strict"
          },
          "conditions": [
            {
              "id": "has-items",
              "leftValue": "={{ $json.length }}",
              "rightValue": 0,
              "operator": {
                "type": "number",
                "operation": "gt"
              }
            }
          ],
          "combinator": "and"
        }
      },
      "id": "has-posts",
      "name": "Has Posts?",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2,
      "position": [650, 300]
    },
    {
      "parameters": {
        "operation": "executeQuery",
        "query": "SELECT * FROM generated_content WHERE id = {{ $json.content_id }}"
      },
      "id": "get-content",
      "name": "Get Content Details",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 2.4,
      "position": [850, 300],
      "credentials": {
        "postgres": {
          "id": "postgres-cred",
          "name": "Postgres Account"
        }
      }
    },
    {
      "parameters": {
        "operation": "executeQuery",
        "query": "SELECT * FROM character_accounts WHERE character_id = '{{ $json.character_id }}' AND platform = '{{ $json.platform }}'"
      },
      "id": "get-credentials",
      "name": "Get Account Credentials",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 2.4,
      "position": [850, 500],
      "credentials": {
        "postgres": {
          "id": "postgres-cred",
          "name": "Postgres Account"
        }
      }
    },
    {
      "parameters": {
        "method": "POST",
        "url": "http://instagram-api:8000/api/v1/publish",
        "sendBody": true,
        "contentType": "json",
        "body": {
          "content_type": "={{ $json.content_type }}",
          "images": "={{ JSON.parse($('Get Content Details').item.json.images) }}",
          "caption": "={{ $('Get Content Details').item.json.caption }}",
          "hashtags": "={{ JSON.parse($('Get Content Details').item.json.hashtags) }}",
          "credentials": {
            "access_token": "={{ $('Get Account Credentials').item.json.access_token }}",
            "account_id": "={{ $('Get Account Credentials').item.json.account_id }}"
          }
        }
      },
      "id": "publish-to-instagram",
      "name": "Publish to Instagram",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [1050, 400]
    },
    {
      "parameters": {
        "conditions": {
          "options": {
            "caseSensitive": true,
            "leftValue": "",
            "typeValidation": "strict"
          },
          "conditions": [
            {
              "id": "publish-success",
              "leftValue": "={{ $json.status }}",
              "rightValue": "success",
              "operator": {
                "type": "string",
                "operation": "equals"
              }
            }
          ],
          "combinator": "and"
        }
      },
      "id": "publish-check",
      "name": "Publish Success?",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2,
      "position": [1250, 400]
    },
    {
      "parameters": {
        "operation": "update",
        "table": {
          "value": "posting_queue",
          "mode": "list",
          "cachedResultName": "posting_queue"
        },
        "columns": {
          "mappingMode": "defineBelow",
          "value": {
            "status": "published",
            "published_at": "={{ $now }}",
            "platform_post_id": "={{ $json.post_id }}"
          }
        },
        "options": {},
        "where": {
          "values": [
            {
              "column": "id",
              "value": "={{ $json.queue_id }}"
            }
          ]
        }
      },
      "id": "mark-published",
      "name": "Mark as Published",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 2.4,
      "position": [1450, 300],
      "credentials": {
        "postgres": {
          "id": "postgres-cred",
          "name": "Postgres Account"
        }
      }
    },
    {
      "parameters": {
        "operation": "update",
        "table": {
          "value": "posting_queue",
          "mode": "list",
          "cachedResultName": "posting_queue"
        },
        "columns": {
          "mappingMode": "defineBelow",
          "value": {
            "status": "failed",
            "error": "={{ $json.error }}",
            "retry_count": "={{ $json.retry_count + 1 }}"
          }
        },
        "options": {},
        "where": {
          "values": [
            {
              "column": "id",
              "value": "={{ $json.queue_id }}"
            }
          ]
        }
      },
      "id": "mark-failed",
      "name": "Mark as Failed",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 2.4,
      "position": [1450, 500],
      "credentials": {
        "postgres": {
          "id": "postgres-cred",
          "name": "Postgres Account"
        }
      }
    },
    {
      "parameters": {
        "jsCode": "// Retry logic with exponential backoff\nconst item = $input.first().json;\n\nif (item.retry_count >= 3) {\n  return [{\n    json: {\n      ...item,\n      action: 'max_retries_reached'\n    }\n  }];\n}\n\n// Calculate next retry time\nconst delayMinutes = Math.pow(2, item.retry_count);\nconst nextRetry = new Date();\nnextRetry.setMinutes(nextRetry.getMinutes() + delayMinutes);\n\nreturn [{\n  json: {\n    ...item,\n    action: 'reschedule',\n    scheduled_for: nextRetry.toISOString()\n  }\n}];"
      },
      "id": "retry-logic",
      "name": "Retry Logic",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [1650, 500]
    },
    {
      "parameters": {
        "operation": "update",
        "table": {
          "value": "posting_queue",
          "mode": "list",
          "cachedResultName": "posting_queue"
        },
        "columns": {
          "mappingMode": "defineBelow",
          "value": {
            "status": "scheduled",
            "scheduled_for": "={{ $json.scheduled_for }}"
          }
        },
        "where": {
          "values": [
            {
              "column": "id",
              "value": "={{ $json.queue_id }}"
            }
          ]
        }
      },
      "id": "reschedule",
      "name": "Reschedule Post",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 2.4,
      "position": [1850, 500],
      "credentials": {
        "postgres": {
          "id": "postgres-cred",
          "name": "Postgres Account"
        }
      }
    },
    {
      "parameters": {
        "method": "POST",
        "url": "={{ $env.DISCORD_WEBHOOK_URL }}",
        "sendBody": true,
        "contentType": "json",
        "body": {
          "content": "📱 Post Published Successfully",
          "embeds": [
            {
              "title": "New Post Live",
              "url": "={{ $json.post_url }}",
              "color": 3447003,
              "fields": [
                {
                  "name": "Character",
                  "value": "={{ $json.character_name }}",
                  "inline": true
                },
                {
                  "name": "Platform",
                  "value": "={{ $json.platform }}",
                  "inline": true
                },
                {
                  "name": "Post ID",
                  "value": "={{ $json.post_id }}",
                  "inline": true
                }
              ]
            }
          ]
        }
      },
      "id": "notify-published",
      "name": "Notify Published",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [1650, 300]
    }
  ],
  "connections": {
    "Every 5 Minutes": {
      "main": [
        [
          {
            "node": "Get Due Posts",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Get Due Posts": {
      "main": [
        [
          {
            "node": "Has Posts?",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Has Posts?": {
      "main": [
        [
          {
            "node": "Get Content Details",
            "type": "main",
            "index": 0
          },
          {
            "node": "Get Account Credentials",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Get Content Details": {
      "main": [
        [
          {
            "node": "Publish to Instagram",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Get Account Credentials": {
      "main": [
        [
          {
            "node": "Publish to Instagram",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Publish to Instagram": {
      "main": [
        [
          {
            "node": "Publish Success?",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Publish Success?": {
      "main": [
        [
          {
            "node": "Mark as Published",
            "type": "main",
            "index": 0
          }
        ],
        [
          {
            "node": "Mark as Failed",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Mark as Published": {
      "main": [
        [
          {
            "node": "Notify Published",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Mark as Failed": {
      "main": [
        [
          {
            "node": "Retry Logic",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Retry Logic": {
      "main": [
        [
          {
            "node": "Reschedule Post",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  },
  "settings": {
    "executionOrder": "v1"
  }
}
```

### 2.2 Node-by-Node Breakdown

#### Schedule Trigger Configuration

```javascript
// Optimal posting times by day (JSON for n8n Cron node)
{
  "trigger": {
    "type": "cron",
    "rules": [
      {
        "field": "cronExpression",
        "expression": "0 8,12,18,21 * * *"
        // Every day at 8am, 12pm, 6pm, 9pm
      }
    ]
  }
}

// Or for different days
{
  "monday": "0 8,12,18,21 * * 1",
  "wednesday": "0 9,13,19,22 * * 3",
  "friday": "0 8,12,18,21 * * 5",
  "weekend": "0 10,14,20,23 * * 0,6"
}
```

#### HTTP Request Node Settings

```javascript
// Image Generation Request Node
{
  "method": "POST",
  "url": "http://content-api:8000/api/v1/generate/image",
  "authentication": "genericCredentialType",
  "genericAuthType": "httpHeaderAuth",
  "sendBody": true,
  "contentType": "json",
  "body": {
    "character_id": "={{ $json.id }}",
    "content_type": "lifestyle",
    "variations": 3
  },
  "options": {
    "timeout": 120000,
    "retryCount": 3,
    "retryOnFail": true
  }
}
```

#### Error Handling Node

```javascript
// Error Handler Workflow
{
  "name": "Error Handler",
  "nodes": [
    {
      "parameters": {},
      "name": "Error Trigger",
      "type": "n8n-nodes-base.errorTrigger",
      "typeVersion": 1,
      "position": [250, 300]
    },
    {
      "parameters": {
        "jsCode": "// Extract error details\nconst error = $json;\n\nreturn [{\n  json: {\n    workflow: error.workflow.name,\n    execution: error.execution.id,\n    error_message: error.execution.lastNodeExecuted + ': ' + error.execution.error.message,\n    timestamp: new Date().toISOString(),\n    retryable: error.execution.error.message.includes('timeout') || error.execution.error.message.includes('rate limit')\n  }\n}];"
      },
      "name": "Parse Error",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [450, 300]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "={{ $env.DISCORD_WEBHOOK_URL }}",
        "sendBody": true,
        "body": {
          "content": "🚨 Workflow Error",
          "embeds": [{
            "title": "={{ $json.workflow }}",
            "description": "={{ $json.error_message }}",
            "color": 16711680,
            "timestamp": "={{ $json.timestamp }}"
          }]
        }
      },
      "name": "Discord Alert",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [650, 300]
    },
    {
      "parameters": {
        "conditions": {
          "conditions": [{
            "leftValue": "={{ $json.retryable }}",
            "operator": {
              "type": "boolean",
              "operation": "true"
            }
          }]
        }
      },
      "name": "Is Retryable?",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2,
      "position": [650, 500]
    },
    {
      "parameters": {
        "operation": "insert",
        "table": "failed_executions",
        "columns": {
          "execution_id": "={{ $json.execution }}",
          "workflow": "={{ $json.workflow }}",
          "error": "={{ $json.error_message }}",
          "status": "pending_retry",
          "retry_at": "={{ new Date(Date.now() + 300000).toISOString() }}"
        }
      },
      "name": "Queue for Retry",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 2.4,
      "position": [850, 500]
    }
  ]
}
```

### 2.3 Trigger Schedules

#### Content Generation Schedule

```javascript
// n8n Cron Expressions
{
  "content_generation": {
    "daily_batch": "0 2 * * *",     // 2 AM daily - generate next day's content
    "weekly_planning": "0 1 * * 0",  // Sunday 1 AM - plan weekly content themes
    "trend_check": "0 */6 * * *"     // Every 6 hours - check trending topics
  },
  "publishing": {
    "queue_processor": "*/5 * * * *", // Every 5 minutes - check for due posts
    "story_posts": "0 */3 * * *",      // Every 3 hours - stories
    "feed_posts": "0 8,12,18,21 * * *" // Optimal times for feed
  },
  "analytics": {
    "hourly_sync": "0 * * * *",        // Hourly - sync engagement data
    "daily_report": "0 9 * * *",       // 9 AM - daily performance report
    "weekly_insights": "0 10 * * 1"    // Monday 10 AM - weekly insights
  },
  "engagement": {
    "comment_monitor": "*/10 * * * *", // Every 10 min - check comments
    "dm_processor": "*/15 * * * *",    // Every 15 min - process DMs
    "follower_sync": "0 */2 * * *"     // Every 2 hours - sync followers
  }
}
```

### 2.4 Cost Optimization Strategies

```javascript
// Cost control workflow node
{
  "parameters": {
    "jsCode": "// Daily cost tracking and limits\nconst DAILY_LIMITS = {\n  openai: 5.00,      // $5/day for captions\n  replicate: 10.00,  // $10/day for images\n  anthropic: 3.00,   // $3/day for chat\n  runway: 5.00       // $5/day for video\n};\n\nconst costs = $input.first().json.daily_costs;\n\n// Check limits and adjust quality\nconst adjustments = {};\n\nif (costs.openai > DAILY_LIMITS.openai) {\n  adjustments.caption_model = 'gpt-4o-mini'; // Downgrade\n} else {\n  adjustments.caption_model = 'gpt-4o';\n}\n\nif (costs.replicate > DAILY_LIMITS.replicate) {\n  adjustments.image_count = 1; // Reduce variations\n  adjustments.image_model = 'flux-schnell'; // Cheapest\n} else {\n  adjustments.image_count = 3;\n  adjustments.image_model = 'flux-dev';\n}\n\nif (costs.runway > DAILY_LIMITS.runway) {\n  adjustments.skip_video = true;\n} else {\n  adjustments.skip_video = false;\n}\n\nreturn [{ json: adjustments }];"
  }
}
```

#### API Cost Comparison Table

| Service | Endpoint | Cost per Request | Quality | Speed |
|---------|----------|------------------|---------|-------|
| **Image Generation** | | | | |
| Replicate FLUX Schnell | `black-forest-labs/flux-schnell` | $0.003 | Good | Fast (1-2s) |
| Replicate FLUX Dev | `black-forest-labs/flux-dev` | $0.03 | Excellent | Medium (5-10s) |
| Replicate FLUX Pro | `black-forest-labs/flux-pro` | $0.055 | Best | Slow (10-20s) |
| Stability AI Fast | `sd3-medium` | $0.02 | Good | Fast |
| Stability AI Ultra | `sd3-ultra` | $0.08 | Best | Medium |
| Leonardo AI | `/generations` | $0.01* | Good | Medium |
| **Caption Generation** | | | | |
| OpenAI GPT-4o Mini | `chat/completions` | $0.00015/1K tokens | Good | Fast |
| OpenAI GPT-4o | `chat/completions` | $0.005/1K tokens | Best | Fast |
| Anthropic Claude 3.5 Haiku | `messages` | $0.00025/1K tokens | Good | Fast |
| Anthropic Claude 3.5 Sonnet | `messages` | $0.003/1K tokens | Best | Fast |
| **Video Generation** | | | | |
| Replicate SVD | `stable-video-diffusion` | $0.05/second | Good | Slow |
| Runway Gen-2 | `/generation` | $0.20/second | Excellent | Medium |
| Runway Gen-3 | `/generation` | $0.50/second | Best | Medium |

*Leonardo: $8/month subscription for ~850 images

#### Smart Cost Routing

```python
# services/cost_optimizer.py
from enum import Enum
from dataclasses import dataclass
from typing import Optional
import redis

class QualityLevel(Enum):
    ECONOMY = "economy"      # Lowest cost
    STANDARD = "standard"    # Balanced
    PREMIUM = "premium"      # Best quality

@dataclass
class CostBudget:
    daily_limit: float
    current_spend: float
    priority: str  # engagement_growth, cost_saving, quality

class CostOptimizer:
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis = redis.from_url(redis_url)
        self.costs_key = "daily:costs"
        self.budget_key = "config:budget"
    
    def get_quality_level(self) -> QualityLevel:
        """Determine quality level based on budget"""
        current = float(self.redis.hget(self.costs_key, "total") or 0)
        budget = float(self.redis.get(self.budget_key) or 50.0)
        
        usage_percent = (current / budget) * 100
        
        if usage_percent > 90:
            return QualityLevel.ECONOMY
        elif usage_percent > 70:
            return QualityLevel.STANDARD
        else:
            return QualityLevel.PREMIUM
    
    def select_image_service(self, quality: QualityLevel) -> dict:
        """Select optimal image generation service"""
        services = {
            QualityLevel.ECONOMY: {
                "provider": "replicate",
                "model": "black-forest-labs/flux-schnell",
                "cost_per_image": 0.003,
                "settings": {
                    "num_inference_steps": 4,
                    "guidance_scale": 3.5
                }
            },
            QualityLevel.STANDARD: {
                "provider": "replicate",
                "model": "black-forest-labs/flux-dev",
                "cost_per_image": 0.03,
                "settings": {
                    "num_inference_steps": 28,
                    "guidance_scale": 3.5
                }
            },
            QualityLevel.PREMIUM: {
                "provider": "stability",
                "model": "sd3-ultra",
                "cost_per_image": 0.08,
                "settings": {
                    "cfg_scale": 7,
                    "steps": 50
                }
            }
        }
        return services[quality]
    
    def select_llm_service(self, quality: QualityLevel, use_case: str) -> dict:
        """Select optimal LLM service"""
        services = {
            QualityLevel.ECONOMY: {
                "provider": "openai",
                "model": "gpt-4o-mini",
                "cost_per_1k": 0.00015
            },
            QualityLevel.STANDARD: {
                "provider": "anthropic",
                "model": "claude-3-5-haiku-20241022",
                "cost_per_1k": 0.00025
            },
            QualityLevel.PREMIUM: {
                "provider": "anthropic",
                "model": "claude-3-5-sonnet-20241022",
                "cost_per_1k": 0.003
            }
        }
        
        # Adjust based on use case
        service = services[quality].copy()
        
        if use_case == "chat":
            # For chat, prefer cheaper models for most messages
            service["fallback"] = services[QualityLevel.ECONOMY]
        
        return service
    
    def track_cost(self, service: str, cost: float):
        """Track API costs"""
        pipe = self.redis.pipeline()
        pipe.hincrbyfloat(self.costs_key, service, cost)
        pipe.hincrbyfloat(self.costs_key, "total", cost)
        pipe.expire(self.costs_key, 86400)  # Reset daily
        pipe.execute()
    
    def should_generate_video(self) -> bool:
        """Decide if video generation fits budget"""
        current = float(self.redis.hget(self.costs_key, "total") or 0)
        budget = float(self.redis.get(self.budget_key) or 50.0)
        
        # Only generate videos if under 60% of budget
        return (current / budget) < 0.6
    
    def get_cost_report(self) -> dict:
        """Get daily cost breakdown"""
        costs = self.redis.hgetall(self.costs_key)
        return {
            service: float(cost) 
            for service, cost in costs.items()
        }

# Usage in content generation
optimizer = CostOptimizer()
quality = optimizer.get_quality_level()

# Adjust generation parameters
if quality == QualityLevel.ECONOMY:
    image_count = 1
    model = "flux-schnell"
elif quality == QualityLevel.STANDARD:
    image_count = 2
    model = "flux-dev"
else:
    image_count = 3
    model = "flux-pro"
```

---
