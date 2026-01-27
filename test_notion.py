#!/usr/bin/env python3
import requests
import os
import time
import sys

NOTION_API_KEY = open(os.path.expanduser("~/.config/notion/api_key")).read().strip()
NOTION_VERSION = "2022-06-28"
PAGE_ID = "2f5abc35fc1c80338424cde9ba291731"

HEADERS = {
    "Authorization": f"Bearer {NOTION_API_KEY}",
    "Content-Type": "application/json",
    "Notion-Version": NOTION_VERSION
}

print("Testing Notion API...", flush=True)

# 1. Clear blocks
print("Step 1: Clearing blocks...", flush=True)
blocks_url = f"https://api.notion.com/v1/blocks/{PAGE_ID}/children"
response = requests.get(blocks_url, headers=HEADERS)
print(f"GET blocks status: {response.status_code}", flush=True)

if response.status_code == 200:
    blocks = response.json().get("results", [])
    print(f"Found {len(blocks)} blocks", flush=True)
    for block in blocks:
        delete_url = f"https://api.notion.com/v1/blocks/{block['id']}"
        del_response = requests.delete(delete_url, headers=HEADERS)
        print(f"Deleted block {block['id'][:8]}: {del_response.status_code}", flush=True)
        time.sleep(0.1)

# 2. Add a simple block
print("\nStep 2: Adding test content...", flush=True)
test_blocks = {
    "children": [
        {
            "object": "block",
            "type": "heading_1",
            "heading_1": {
                "rich_text": [{"text": {"content": "Audio Systems Course: Test"}}]
            }
        },
        {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"text": {"content": "This is a test paragraph."}}]
            }
        }
    ]
}

add_url = f"https://api.notion.com/v1/blocks/{PAGE_ID}/children"
add_response = requests.patch(add_url, headers=HEADERS, json=test_blocks)
print(f"ADD blocks status: {add_response.status_code}", flush=True)

if add_response.status_code == 200:
    print("✅ Test successful!", flush=True)
else:
    print(f"❌ Error: {add_response.text}", flush=True)

print(f"\n🔗 View page: https://www.notion.so/{PAGE_ID.replace('-', '')}", flush=True)
