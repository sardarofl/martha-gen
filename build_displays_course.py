#!/usr/bin/env python3
import requests
import time
import os

NOTION_KEY = open(os.path.expanduser("~/.config/notion/api_key")).read().strip()
PARENT_PAGE_ID = "2f5abc35fc1c8065b08fdc0b37dd3e18"
HEADERS = {
    "Authorization": f"Bearer {NOTION_KEY}",
    "Content-Type": "application/json",
    "Notion-Version": "2025-09-03"
}

def create_page(parent_id, title, icon_emoji, children):
    url = "https://api.notion.com/v1/pages"
    data = {
        "parent": {"page_id": parent_id},
        "properties": {"title": {"title": [{"text": {"content": title}}]}},
        "icon": {"type": "emoji", "emoji": icon_emoji},
        "children": children[:100]
    }
    r = requests.post(url, headers=HEADERS, json=data)
    return r.json()["id"] if r.status_code == 200 else None

def add_blocks(page_id, children):
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    requests.patch(url, headers=HEADERS, json={"children": children[:100]})
    time.sleep(0.3)

def h(level, text):
    return {"object": "block", "type": f"heading_{level}", f"heading_{level}": {"rich_text": [{"text": {"content": text}}]}}

def p(text):
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"text": {"content": text}}]}}

def b(text):
    return {"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"text": {"content": text}}]}}

def c(emoji, text):
    return {"object": "block", "type": "callout", "callout": {"rich_text": [{"text": {"content": text}}], "icon": {"type": "emoji", "emoji": emoji}, "color": "blue_background"}}

def d():
    return {"object": "block", "type": "divider", "divider": {}}

def img(url):
    return {"object": "block", "type": "image", "image": {"type": "external", "external": {"url": url}}}

print("Building Displays Course...")

# Main overview page
overview = [
    c("🎯", "Professional LED Display Systems Course\nFrom application categories to complete command center design."),
    d(),
    h(2, "Course Structure"),
    h(3, "Part 1: LED Application Categories (7 Types)"),
    b("Direct View LED Video Walls"),
    b("Digital Signage LED"),
    b("Hospitality LED"),
    b("Interactive LED"),
    b("Conferencing LED"),
    b("Rental and Staging LED"),
    b("Transparent and Creative LED"),
    h(3, "Part 2: LED Technology Types"),
    b("SMD, DIP, COB, GOB structures"),
    b("Pixel pitch logic and selection"),
    b("Application decision matrix"),
    h(3, "Part 3: LED System Architecture (10 Stages)"),
    b("Stage 1-10: From basic drive to command center"),
    d(),
    img("https://images.unsplash.com/photo-1558346490-a72e53ae2d4f?w=1200"),
]
page_id = create_page(PARENT_PAGE_ID, "Course Overview", "📺", overview[:50])

# Category pages
cats = [
    ("Direct View LED Video Wall", "🎬", [
        c("💡", "Control rooms, broadcast, command centers, indoor stages, outdoor billboards"),
        h(2, "Key Traits"),
        b("Modular cabinets that connect seamlessly"),
        b("High brightness (500-7000 nits)"),
        b("Processor driven (not plug-and-play)"),
        b("Multi-source capable"),
        h(2, "Pixel Pitch"),
        b("Indoor: 0.9mm to 2.5mm for close viewing"),
        b("Outdoor: 2.9mm to 10mm for distance"),
        h(2, "Purpose"),
        p("Performance display - 24/7 operation, mission-critical visibility, real-time content."),
        img("https://images.unsplash.com/photo-1558346490-a72e53ae2d4f?w=1200"),
    ]),
    ("Digital Signage LED", "🛍️", [
        c("💡", "Retail, airports, menu boards, lobbies"),
        h(2, "Key Traits"),
        b("All-in-one systems (display + player)"),
        b("Built-in media player"),
        b("Scheduling focused"),
        b("Limited live switching"),
        h(2, "Purpose"),
        p("Playback display - pre-loaded content, timed playlists, automated operation."),
        img("https://images.unsplash.com/photo-1555421689-d68471e189f2?w=1200"),
    ]),
    ("Hospitality LED", "🏨", [
        c("💡", "Ballrooms, hotels, conference halls"),
        h(2, "Key Traits"),
        b("Lightweight modular panels"),
        b("Fast installation and tear-down"),
        b("Rental-friendly design"),
        b("Preset resolutions (1920×1080, etc.)"),
        h(2, "Purpose"),
        p("Speed and flexibility - setup in hours, adapt to different spaces, reusable."),
        img("https://images.unsplash.com/photo-1519167758481-83f29da8fd21?w=1200"),
    ]),
    ("Interactive LED", "🖐️", [
        c("💡", "Museums, showrooms, education"),
        h(2, "Key Traits"),
        b("Touch layers (capacitive or IR)"),
        b("Camera-based gesture sensors"),
        b("Software integration"),
        b("Multi-touch capable"),
        h(2, "Purpose"),
        p("Engagement display - audience participation, data visualization, immersive experiences."),
        img("https://images.unsplash.com/photo-1581092916141-5f58c7a96ec0?w=1200"),
    ]),
    ("Conferencing LED", "💼", [
        c("💡", "Meeting rooms, lecture halls"),
        h(2, "Key Traits"),
        b("All-in-one design (no separate controller needed)"),
        b("Built-in audio and camera integration"),
        b("Fine pitch (1.2-1.8mm)"),
        b("UC certified (Zoom, Teams)"),
        h(2, "Purpose"),
        p("TV replacement - seamless videoconferencing, cable-free mounting, enterprise integration."),
        img("https://images.unsplash.com/photo-1542744173-8e7e53415bb0?w=1200"),
    ]),
    ("Rental and Staging LED", "🎪", [
        c("💡", "Concerts, events, temporary stages"),
        h(2, "Key Traits"),
        b("Fast locks (magnetic or mechanical)"),
        b("High refresh rate (3840Hz+)"),
        b("Rugged frames (tour-grade)"),
        b("Transport cases (road-ready)"),
        h(2, "Purpose"),
        p("Event durability - withstand repeated setup/teardown, camera-friendly, weather-resistant."),
        img("https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3?w=1200"),
    ]),
    ("Transparent and Creative LED", "✨", [
        c("💡", "Shop windows, architecture, stage backdrops"),
        h(2, "Key Traits"),
        b("Mesh panels (70-85% transparency)"),
        b("Custom shapes and curves"),
        b("Lower resolution (wider pitch)"),
        b("High brightness (visible in daylight)"),
        h(2, "Purpose"),
        p("Visual impact - see-through displays, artistic installations, brand activations."),
        img("https://images.unsplash.com/photo-1618005198919-d3d4b5a92ead?w=1200"),
    ]),
]

for title, emoji, content in cats:
    create_page(PARENT_PAGE_ID, title, emoji, content)
    time.sleep(0.5)

# Technology page
tech_content = [
    c("🔬", "Understanding LED Technology Structures"),
    d(),
    h(2, "SMD (Surface Mount Device)"),
    p("RGB diodes in one tiny package"),
    b("✅ Low cost, wide availability, good viewing angle"),
    b("❌ Lower protection, impact sensitive"),
    b("Use: Indoor and standard outdoor"),
    d(),
    h(2, "DIP (Dual In-line Package)"),
    p("Separate RGB lamps (legacy tech)"),
    b("✅ Very bright, outdoor durable"),
    b("❌ Large pitch, poor close viewing"),
    b("Use: Billboards, highway signage"),
    p("Rule: Built for sun visibility."),
    d(),
    h(2, "COB (Chip On Board)"),
    p("Chip mounted directly on PCB"),
    b("✅ High reliability, better contrast, smooth surface"),
    b("❌ Higher cost, harder repair"),
    b("Use: Fine pitch control rooms, premium walls"),
    p("Rule: Premium indoor solution."),
    d(),
    h(2, "GOB (Glue On Board)"),
    p("COB with protective resin coating"),
    b("✅ Impact resistant, dust/water resistant"),
    b("❌ Slight image softness, higher price"),
    b("Use: Public spaces, interactive walls"),
    d(),
    h(2, "Pixel Pitch Logic"),
    c("📏", "Small Pitch = Close viewing + Indoor + Higher cost\nLarge Pitch = Far viewing + Outdoor + Lower cost"),
    d(),
    h(2, "Application Decision Matrix"),
    b("Control Room → COB or Fine Pitch SMD"),
    b("Retail Signage → SMD"),
    b("Outdoor Billboard → DIP or Outdoor SMD"),
    b("Conference Room → Fine Pitch SMD or COB"),
    b("Rental Events → High refresh SMD"),
    b("Public Interactive → GOB"),
]
create_page(PARENT_PAGE_ID, "LED Technology Types", "🔬", tech_content)
time.sleep(0.5)

# System architecture stages (10 compact pages)
stages = [
    ("Stage 1: Direct Drive", "1️⃣", [
        c("🎯", "Laptop → Controller → LED Cabinet"),
        p("Teach: LED is not HDMI. Controller creates pixel data. Resolution is virtual."),
        img("https://images.unsplash.com/photo-1558346490-a72e53ae2d4f?w=800"),
        b("LED displays don't have fixed resolution like monitors"),
        b("Controller translates video signal to pixel commands"),
        b("Each cabinet receives its portion of the image"),
    ]),
    ("Stage 2: Scaling", "2️⃣", [
        c("🎯", "Laptop → Controller → Multiple Cabinets"),
        p("Teach: Tiles, pitch vs size, physical size ≠ resolution"),
        b("Cabinets tile together to form one large canvas"),
        b("Pixel pitch determines viewing distance, not resolution"),
        b("Physical dimensions calculated from cabinet count × size"),
    ]),
    ("Stage 3: Load Management", "3️⃣", [
        c("🎯", "Controller → Sending Card → Cabinets"),
        p("Teach: Port limits, pixel capacity, cable distance"),
        b("Sending cards have maximum pixel capacity (e.g., 2.3M pixels)"),
        b("Each output port has cable length limits (typically 100m)"),
        b("Large walls require multiple sending cards"),
    ]),
    ("Stage 4: Processor Separation", "4️⃣", [
        c("🎯", "Sources → Processor → Controller → Wall"),
        p("Rule: Processor talks to sources, Controller talks to LED."),
        b("Video processor handles inputs (HDMI, SDI, etc.)"),
        b("LED controller handles pixel mapping and output"),
        b("Separation allows upgrading either independently"),
    ]),
    ("Stage 5: Multi-Input Switching", "5️⃣", [
        c("🎯", "Multiple Sources → Processor → Controller → Wall"),
        p("Teach: Presets, layouts, picture-in-picture"),
        b("Switch between multiple sources seamlessly"),
        b("Save presets for common layouts"),
        b("PIP/PBP for multi-source display"),
    ]),
    ("Stage 6: Mapping", "6️⃣", [
        c("🎯", "Processor → Mapping Software → Wall"),
        p("Teach: Pixel mapping, logical vs physical order, rotation/flipping"),
        b("Map logical pixels to physical cabinet positions"),
        b("Correct for irregular shapes or gaps"),
        b("Rotate/flip individual sections"),
    ]),
    ("Stage 7: Multi-Wall Distribution", "7️⃣", [
        c("🎯", "Processor → Multiple Controllers → Walls"),
        p("Teach: Sync, frame alignment, broadcast usage"),
        b("Synchronize multiple LED walls"),
        b("Frame-accurate alignment across displays"),
        b("Common in broadcast studios and control rooms"),
    ]),
    ("Stage 8: LED Over IP", "8️⃣", [
        c("🎯", "Sources → IP Encoders → Network → LED Nodes → Wall"),
        p("Teach: Scalability, redundancy, fiber backbone"),
        b("Distribute video over network infrastructure"),
        b("Scalable to hundreds of endpoints"),
        b("Redundant paths for mission-critical applications"),
    ]),
    ("Stage 9: Control Layer", "9️⃣", [
        c("🎯", "Control Panel → Control Processor → LED System"),
        p("Teach: Brightness scheduling, presets, health monitoring"),
        b("Automated brightness based on time of day"),
        b("Preset recall for common scenarios"),
        b("Monitor cabinet temperature and status"),
    ]),
    ("Stage 10: Command Center", "🔟", [
        c("🎯", "Complete redundant system"),
        p("Main wall + backup controller + redundant power + redundant network + monitoring PC"),
        c("⚡", "Teach: System resilience"),
        b("Primary and backup LED controllers with auto-failover"),
        b("Dual power supplies per cabinet"),
        b("Redundant network paths"),
        b("Health monitoring station"),
        b("Hot-swappable components"),
        p("Result: Zero downtime for mission-critical operations."),
    ]),
]

for title, emoji, content in stages:
    create_page(PARENT_PAGE_ID, title, emoji, content)
    time.sleep(0.4)

print("✅ Complete!")
print(f"🔗 https://www.notion.so/Displays-{PARENT_PAGE_ID}")
