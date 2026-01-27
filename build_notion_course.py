#!/usr/bin/env python3
"""
Audio Systems Course - Notion Builder
Builds comprehensive 9-stage audio course in Notion with images, callouts, and rich formatting
"""

import requests
import os
import time

# Notion API Configuration
NOTION_API_KEY = open(os.path.expanduser("~/.config/notion/api_key")).read().strip()
NOTION_VERSION = "2022-06-28"
PARENT_PAGE_ID = "2f5abc35fc1c80338424cde9ba291731"

HEADERS = {
    "Authorization": f"Bearer {NOTION_API_KEY}",
    "Content-Type": "application/json",
    "Notion-Version": NOTION_VERSION
}

# Unsplash image URLs for each stage
STAGE_IMAGES = {
    1: "https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?w=1200",  # Audio cables
    2: "https://images.unsplash.com/photo-1563330232-57114bb0823c?w=1200",  # Amplifier
    3: "https://images.unsplash.com/photo-1598653222000-6b7b7a552625?w=1200",  # Mixing console
    4: "https://images.unsplash.com/photo-1519683384663-3c7c2a1bc3f7?w=1200",  # Zone speakers
    5: "https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=1200",  # Network/Matrix
    6: "https://images.unsplash.com/photo-1598653222000-6b7b7a552625?w=1200",  # DSP Console
    7: "https://images.unsplash.com/photo-1544197150-b99a580bb7a8?w=1200",  # Network cables
    8: "https://images.unsplash.com/photo-1487537023671-8dce1a785863?w=1200",  # Hybrid system
    9: "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=1200"   # Large venue
}


def clear_page_content(page_id):
    """Clear all blocks from a page"""
    print(f"Clearing existing content from page {page_id}...")
    
    # Get all blocks
    blocks_url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    response = requests.get(blocks_url, headers=HEADERS)
    
    if response.status_code == 200:
        blocks = response.json().get("results", [])
        # Delete each block
        for block in blocks:
            delete_url = f"https://api.notion.com/v1/blocks/{block['id']}"
            requests.delete(delete_url, headers=HEADERS)
            time.sleep(0.1)  # Rate limiting
        print(f"Cleared {len(blocks)} blocks")
    else:
        print(f"Warning: Could not fetch blocks: {response.status_code}")


def update_page_icon(page_id, emoji):
    """Update page icon with emoji"""
    url = f"https://api.notion.com/v1/pages/{page_id}"
    data = {
        "icon": {
            "type": "emoji",
            "emoji": emoji
        }
    }
    response = requests.patch(url, headers=HEADERS, json=data)
    return response.status_code == 200


def create_page(parent_id, title, emoji):
    """Create a new Notion page"""
    url = "https://api.notion.com/v1/pages"
    data = {
        "parent": {"page_id": parent_id},
        "icon": {"type": "emoji", "emoji": emoji},
        "properties": {
            "title": {
                "title": [{"text": {"content": title}}]
            }
        }
    }
    response = requests.post(url, headers=HEADERS, json=data)
    if response.status_code == 200:
        return response.json()["id"]
    else:
        print(f"Error creating page: {response.status_code} - {response.text}")
        return None


def add_blocks(page_id, blocks, batch_size=100):
    """Add blocks to a page in batches"""
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    
    # Split into batches
    for i in range(0, len(blocks), batch_size):
        batch = blocks[i:i+batch_size]
        data = {"children": batch}
        response = requests.patch(url, headers=HEADERS, json=data)
        
        if response.status_code != 200:
            print(f"Error adding blocks: {response.status_code} - {response.text}")
            return False
        time.sleep(0.3)  # Rate limiting
    return True


def heading(level, text):
    """Create heading block"""
    return {
        "object": "block",
        "type": f"heading_{level}",
        f"heading_{level}": {
            "rich_text": [{"text": {"content": text}}]
        }
    }


def paragraph(text):
    """Create paragraph block"""
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {
            "rich_text": [{"text": {"content": text}}]
        }
    }


def bulleted_list_item(text):
    """Create bulleted list item"""
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {
            "rich_text": [{"text": {"content": text}}]
        }
    }


def numbered_list_item(text):
    """Create numbered list item"""
    return {
        "object": "block",
        "type": "numbered_list_item",
        "numbered_list_item": {
            "rich_text": [{"text": {"content": text}}]
        }
    }


def callout(emoji, text):
    """Create callout block"""
    return {
        "object": "block",
        "type": "callout",
        "callout": {
            "rich_text": [{"text": {"content": text}}],
            "icon": {"type": "emoji", "emoji": emoji}
        }
    }


def divider():
    """Create divider block"""
    return {
        "object": "block",
        "type": "divider",
        "divider": {}
    }


def image(url, caption=""):
    """Create image block"""
    block = {
        "object": "block",
        "type": "image",
        "image": {
            "type": "external",
            "external": {"url": url}
        }
    }
    if caption:
        block["image"]["caption"] = [{"text": {"content": caption}}]
    return block


def toggle(summary, children):
    """Create toggle block"""
    return {
        "object": "block",
        "type": "toggle",
        "toggle": {
            "rich_text": [{"text": {"content": summary}}],
            "children": children
        }
    }


def create_main_overview_page():
    """Create the main overview page"""
    print("\n=== Creating Main Overview Page ===")
    
    # Clear existing content
    clear_page_content(PARENT_PAGE_ID)
    
    # Update icon
    update_page_icon(PARENT_PAGE_ID, "🎵")
    
    blocks = [
        heading(1, "Audio Systems Course: From Basics to Enterprise"),
        paragraph("A comprehensive journey through professional audio system design, from simple point-to-point connections to complex networked installations."),
        divider(),
        
        callout("🎯", "Learning Outcomes: By completing this course, you'll understand signal flow, processing, distribution, and integration of modern audio systems used in corporate, education, and entertainment venues."),
        
        heading(2, "📚 Course Structure"),
        paragraph("This course is organized into 9 progressive stages, each building on the previous concepts:"),
        
        divider(),
        heading(3, "Stage 1: Basic Point to Point Audio"),
        image(STAGE_IMAGES[1], "Basic audio connection"),
        paragraph("🎤 → 🔊 The simplest audio system possible"),
        bulleted_list_item("Signal direction and flow"),
        bulleted_list_item("Line level vs. mic level"),
        bulleted_list_item("Balanced vs. unbalanced cables"),
        bulleted_list_item("Active speakers explained"),
        
        divider(),
        heading(3, "Stage 2: Passive Chain With Amplifier"),
        image(STAGE_IMAGES[2], "Amplifier and passive speakers"),
        paragraph("🎤 → 🔊 → 📢 Adding power to the chain"),
        bulleted_list_item("Why amplifiers exist"),
        bulleted_list_item("Power vs. signal level"),
        bulleted_list_item("Impedance matching (ohms)"),
        bulleted_list_item("Speaker cables vs. signal cables"),
        
        divider(),
        heading(3, "Stage 3: Basic Mixing"),
        image(STAGE_IMAGES[3], "Audio mixing console"),
        paragraph("🎤 + 🎸 → 🎛️ → 🔊 Combining multiple sources"),
        bulleted_list_item("Mixer channel strip anatomy"),
        bulleted_list_item("Gain vs. volume (critical difference!)"),
        bulleted_list_item("EQ, pan, aux sends"),
        bulleted_list_item("Proper gain staging"),
        
        divider(),
        heading(3, "Stage 4: Zone Distribution"),
        image(STAGE_IMAGES[4], "Zone speaker system"),
        paragraph("🎛️ → 📊 → 🏢 One source to many zones"),
        bulleted_list_item("Distribution amplifiers"),
        bulleted_list_item("70V/100V constant voltage systems"),
        bulleted_list_item("Commercial installations"),
        bulleted_list_item("Zone control and scheduling"),
        
        divider(),
        heading(3, "Stage 5: Matrix Audio Switching"),
        image(STAGE_IMAGES[5], "Matrix routing system"),
        paragraph("Many sources → Matrix → Many zones"),
        bulleted_list_item("Many-to-many routing"),
        bulleted_list_item("Presets and scenes"),
        bulleted_list_item("DSP integration"),
        bulleted_list_item("Priority and ducking"),
        
        divider(),
        heading(3, "Stage 6: DSP Processing Layer"),
        image(STAGE_IMAGES[6], "DSP processor"),
        paragraph("Deep dive into Digital Signal Processing"),
        bulleted_list_item("EQ, compression, limiting"),
        bulleted_list_item("Delay and time alignment"),
        bulleted_list_item("Acoustic Echo Cancellation (AEC)"),
        bulleted_list_item("Room correction"),
        
        divider(),
        heading(3, "Stage 7: Networked Audio Over IP"),
        image(STAGE_IMAGES[7], "Network infrastructure"),
        paragraph("Audio meets IT: Dante, AES67, and network audio"),
        bulleted_list_item("Audio over IP fundamentals"),
        bulleted_list_item("Dante protocol and ecosystem"),
        bulleted_list_item("AES67 interoperability"),
        bulleted_list_item("Network requirements and design"),
        
        divider(),
        heading(3, "Stage 8: Hybrid System Integration"),
        image(STAGE_IMAGES[8], "Hybrid audio system"),
        paragraph("Combining all technologies into cohesive systems"),
        bulleted_list_item("Format conversion and normalization"),
        bulleted_list_item("Clocking and synchronization"),
        bulleted_list_item("Control system integration"),
        bulleted_list_item("Redundancy and reliability"),
        
        divider(),
        heading(3, "Stage 9: Large Venue Capstone Project"),
        image(STAGE_IMAGES[9], "Conference hall venue"),
        paragraph("Complete enterprise conference hall design"),
        bulleted_list_item("500-person main hall + overflow rooms"),
        bulleted_list_item("Wireless mics, video conferencing, recording"),
        bulleted_list_item("Full equipment specifications"),
        bulleted_list_item("Real-world operational scenarios"),
        
        divider(),
        callout("🚀", "Ready to start? Click on Stage 1 below to begin your journey through professional audio systems!"),
        
        heading(2, "🎓 Prerequisites"),
        paragraph("This course assumes no prior audio experience. Each stage builds progressively, so it's recommended to follow them in order."),
        
        heading(2, "⏱️ Time Investment"),
        paragraph("Plan for approximately 6-8 hours to complete all 9 stages, including hands-on practice and experimentation."),
        
        heading(2, "🛠️ Tools You'll Need"),
        bulleted_list_item("Web browser (you're already set!)"),
        bulleted_list_item("Note-taking app for your own insights"),
        bulleted_list_item("Optional: Audio equipment for hands-on practice"),
    ]
    
    # Add blocks to main page
    success = add_blocks(PARENT_PAGE_ID, blocks)
    if success:
        print("✅ Main overview page created successfully!")
    return success


def create_stage_1_page(parent_id):
    """Create Stage 1: Basic Point to Point Audio"""
    print("\n=== Creating Stage 1 Page ===")
    page_id = create_page(parent_id, "Stage 1: Basic Point to Point Audio", "🎤")
    if not page_id:
        return None
    
    blocks = [
        heading(1, "Stage 1: Basic Point to Point Audio"),
        paragraph("Laptop/Microphone → Active Speaker"),
        image(STAGE_IMAGES[1], "Basic point-to-point audio connection"),
        
        callout("👋", "Welcome to Audio Systems! This is the simplest audio system possible: a source, a cable, and a speaker. Understanding this foundation is critical for everything that follows."),
        
        divider(),
        heading(2, "The Signal Flow"),
        paragraph("Audio travels in ONE direction: from source to destination. Let's break down each component:"),
        
        heading(3, "Source (Input)"),
        bulleted_list_item("Laptop, smartphone, microphone, instrument"),
        bulleted_list_item("Produces electrical audio signal"),
        bulleted_list_item("Output level varies by device type"),
        
        heading(3, "Cable (Transport)"),
        bulleted_list_item("Carries electrical audio signal"),
        bulleted_list_item("Type matters: balanced vs. unbalanced"),
        bulleted_list_item("Quality affects noise rejection"),
        
        heading(3, "Active Speaker (Output)"),
        bulleted_list_item("Contains built-in amplifier"),
        bulleted_list_item("Converts electrical signal to sound waves"),
        bulleted_list_item("Requires AC power connection"),
        
        divider(),
        heading(2, "Understanding Audio Levels"),
        paragraph("Not all audio signals are created equal. There are three main signal levels you'll encounter:"),
        
        callout("🎤", "MIC LEVEL: -60 to -40 dBu (0.001 to 0.01V)\nThe weakest audio signal. This is what comes directly from a microphone. It's so quiet that it needs significant amplification before it can be used.\n\nExamples: Dynamic microphones, ribbon mics, condenser mics"),
        
        callout("🎸", "INSTRUMENT LEVEL: -20 to -10 dBu (0.1 to 0.3V)\nStronger than mic level but weaker than line level. Electric guitars and basses output this level from their pickups.\n\nExamples: Electric guitar, bass guitar, some electronic instruments"),
        
        callout("📡", "LINE LEVEL: -10 dBV consumer, +4 dBu professional (0.316V to 1.228V)\nThe STANDARD operating level for most audio equipment. This is what comes from laptops, audio interfaces, mixers, and most professional gear.\n\nExamples: Laptop headphone jack, mixer outputs, audio interfaces, CD players"),
        
        divider(),
        heading(2, "Balanced vs. Unbalanced Cables"),
        
        heading(3, "⚖️ Balanced Cables (Professional)"),
        image("https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?w=800", "XLR balanced cable"),
        bulleted_list_item("3 conductors: Hot (+), Cold (-), Ground"),
        bulleted_list_item("Noise rejection: Excellent - cancels interference"),
        bulleted_list_item("Distance: Can run 100+ feet without quality loss"),
        bulleted_list_item("Connectors: XLR, TRS (Tip-Ring-Sleeve)"),
        bulleted_list_item("Use case: Professional studios, live sound, long cable runs"),
        
        toggle("🔬 How Balanced Cables Work", [
            paragraph("The signal is sent on two wires with opposite polarity. At the destination, the signals are combined, and any interference (which affects both wires equally) is canceled out."),
            paragraph("Think of it like noise-canceling headphones, but for your audio cables!"),
        ]),
        
        heading(3, "📱 Unbalanced Cables (Consumer)"),
        image("https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800", "TS unbalanced cable"),
        bulleted_list_item("2 conductors: Signal (+), Ground"),
        bulleted_list_item("Noise rejection: Poor - picks up interference easily"),
        bulleted_list_item("Distance: Best under 15-20 feet"),
        bulleted_list_item("Connectors: TS (Tip-Sleeve), RCA, 3.5mm"),
        bulleted_list_item("Use case: Home audio, short cable runs, consumer gear"),
        
        callout("⚠️", "Ground Loops Warning: Unbalanced cables are susceptible to hum and buzz from ground loops, especially when connecting multiple devices powered from different outlets."),
        
        divider(),
        heading(2, "Active Speakers Explained"),
        paragraph("An ACTIVE SPEAKER (also called 'powered speaker') has a built-in amplifier. You plug it directly into power, send it a line-level or mic-level signal, and it handles the rest."),
        
        image("https://images.unsplash.com/photo-1545962696-7cfaa246f10e?w=800", "Active powered speaker"),
        
        heading(3, "What Makes a Speaker 'Active'?"),
        bulleted_list_item("🔌 Power Input: AC power cord (110V/220V)"),
        bulleted_list_item("🎚️ Volume Control: Adjusts amplifier gain"),
        bulleted_list_item("🔊 Built-in Amplifier: Powers the speaker driver"),
        bulleted_list_item("📥 Audio Input: XLR, TRS, or RCA connectors"),
        
        heading(3, "✅ Advantages"),
        bulleted_list_item("Simple setup - just plug in and play"),
        bulleted_list_item("Amplifier matched perfectly to speaker"),
        bulleted_list_item("No need to buy separate amplifier"),
        bulleted_list_item("Often includes protection circuitry"),
        bulleted_list_item("Popular in studios and live sound"),
        
        heading(3, "⚠️ Considerations"),
        bulleted_list_item("Heavier (amplifier adds weight)"),
        bulleted_list_item("Needs power outlet nearby"),
        bulleted_list_item("More expensive if amp fails"),
        bulleted_list_item("Heat generation from amplifier"),
        
        divider(),
        heading(2, "Real-World Applications"),
        
        callout("🏠", "HOME STUDIO\nSetup: Computer → Active Studio Monitors\n\nMost home studios use active monitors like Yamaha HS series or KRK Rokits. The computer's audio interface outputs line level, which goes directly to the speakers."),
        
        callout("🎤", "PODCAST SETUP\nSetup: Microphone → Audio Interface → Active Speakers\n\nA USB microphone or XLR mic through an interface sends audio to active speakers for monitoring. The interface converts mic level to line level."),
        
        callout("🎸", "PRACTICE SPACE\nSetup: Guitar Amp Output → Active PA Speaker\n\nMany guitarists use a tube amp's line output to feed an active PA speaker for louder volume without destroying the amp tone."),
        
        divider(),
        heading(2, "🎯 Key Takeaways"),
        callout("✅", "Mic level is very weak (-60 to -40 dBu), line level is standard (-10 dBV consumer, +4 dBu pro)"),
        callout("✅", "Balanced cables (XLR, TRS) reject noise and work for long runs; unbalanced cables (TS, RCA) are simple but pick up interference"),
        callout("✅", "Active speakers have built-in amplifiers and are ready to use with just an audio signal and power"),
        callout("✅", "Signal flows in ONE direction: Source → Cable → Speaker"),
        callout("✅", "Match your cable type and connector to the signal level and distance"),
        
        divider(),
        paragraph("Ready for the next stage? We'll add amplifiers to the chain and learn about passive speakers!"),
    ]
    
    success = add_blocks(page_id, blocks)
    if success:
        print(f"✅ Stage 1 page created: {page_id}")
    return page_id


def create_stage_2_page(parent_id):
    """Create Stage 2: Passive Chain With Amplifier"""
    print("\n=== Creating Stage 2 Page ===")
    page_id = create_page(parent_id, "Stage 2: Passive Chain With Amplifier", "🔊")
    if not page_id:
        return None
    
    blocks = [
        heading(1, "Stage 2: Passive Chain with Amplifier"),
        paragraph("Microphone → Amplifier → Passive Speaker"),
        image(STAGE_IMAGES[2], "Amplifier and passive speaker system"),
        
        callout("🤔", "Why Do We Need Amplifiers? Not all speakers have built-in amplification. PASSIVE SPEAKERS are just the speaker driver in a box - they need an external amplifier to drive them. This is where we learn about power, impedance, and matching components."),
        
        divider(),
        heading(2, "The Signal Flow"),
        paragraph("Microphone → Amplifier → Passive Speaker"),
        paragraph("The amplifier sits between the source and the speaker, converting the weak electrical signal into high-power electrical signal capable of moving the speaker cone."),
        
        divider(),
        heading(2, "Signal Level vs. Speaker Level (Power)"),
        
        callout("📡", "SIGNAL LEVEL (Low Power)\nVoltage: -60 dBu to +4 dBu\nCurrent: Very low (microamps to milliamps)\nPower: Microwatts to milliwatts\n\nThese are information-carrying signals - they contain the audio waveform but don't have enough power to move a speaker cone."),
        
        callout("⚡", "SPEAKER LEVEL (High Power)\nVoltage: 10-100+ volts\nCurrent: High (amps)\nPower: 10W to 1000W+\n\nThis is what comes OUT of an amplifier. It's the same audio signal, but now it has enough electrical power to physically move the speaker cone and create sound waves in the air."),
        
        callout("⚠️", "WARNING: Never plug speaker-level output into line-level input! You'll damage the equipment."),
        
        divider(),
        heading(2, "Understanding Impedance (Ohms)"),
        paragraph("IMPEDANCE (measured in Ohms - Ω) is the electrical resistance a speaker presents to the amplifier."),
        paragraph("Think of it like water flowing through a pipe:"),
        bulleted_list_item("Lower impedance (4Ω) = wider pipe = more current flows = amplifier works harder"),
        bulleted_list_item("Higher impedance (16Ω) = narrow pipe = less current flows = easier on amplifier"),
        
        image("https://images.unsplash.com/photo-1583227167078-baa75c5cbe15?w=800", "Speaker impedance ratings"),
        
        heading(3, "Common Impedances"),
        callout("4️⃣", "4Ω SPEAKER\nLower resistance → Draws more current from amp → Amp can deliver more power\nExample: 200W @ 4Ω"),
        
        callout("8️⃣", "8Ω SPEAKER (Most Common)\nMedium resistance → Balanced current draw → Standard impedance\nExample: 100W @ 8Ω"),
        
        callout("🔢", "16Ω SPEAKER\nHigher resistance → Draws less current → Amp delivers less power\nExample: 50W @ 16Ω"),
        
        divider(),
        heading(2, "Impedance Matching: The Critical Rule"),
        
        callout("⚠️", "THE GOLDEN RULE OF IMPEDANCE MATCHING:\nSpeaker impedance ≥ Amplifier minimum rated impedance\n\nNever go below the amplifier's minimum rated impedance, or you risk overheating and damaging the amp!"),
        
        heading(3, "Examples"),
        callout("✅", "SAFE MATCH\nAmp: Rated 4Ω minimum\nSpeaker: 8Ω\nResult: Safe! Amp runs cool, outputs moderate power."),
        
        callout("✅", "PERFECT MATCH\nAmp: Rated 8Ω optimal\nSpeaker: 8Ω\nResult: Ideal! Maximum efficiency and rated power output."),
        
        callout("❌", "DANGEROUS MISMATCH\nAmp: Rated 8Ω minimum\nSpeaker: 4Ω\nResult: DANGER! Amp draws too much current, overheats, may fail."),
        
        divider(),
        heading(2, "Power Ratings: Watts Explained"),
        
        heading(3, "Amplifier Power Ratings"),
        paragraph("Amplifiers are rated in WATTS PER CHANNEL at a specific impedance:"),
        bulleted_list_item("100W @ 8Ω per channel"),
        bulleted_list_item("200W @ 4Ω per channel"),
        paragraph("Notice: Lower impedance = more power (but more stress on amp)"),
        
        heading(3, "RMS vs Peak Power"),
        bulleted_list_item("RMS (Root Mean Square): Continuous power output - the real number to trust"),
        bulleted_list_item("Peak/PMPO: Maximum instantaneous power - marketing fluff, ignore it"),
        
        heading(3, "Speaker Power Handling"),
        paragraph("Speakers are rated for how much power they can handle:"),
        bulleted_list_item("Program Power: 200W (typical rating to match)"),
        bulleted_list_item("Continuous (RMS): 100W"),
        bulleted_list_item("Peak: 400W"),
        
        callout("📏", "HEADROOM RULE:\nSpeaker power handling should be 1.5× to 2× amplifier power\n\nExample: 100W amp → 150-200W speaker\n\nThis gives headroom and prevents speaker damage from clipping."),
        
        divider(),
        heading(2, "Cable Considerations for Speaker Level"),
        
        heading(3, "Speaker Cable (High Power)"),
        image("https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800", "Speaker cables"),
        bulleted_list_item("Type: Unbalanced, two conductor"),
        bulleted_list_item("Gauge: 12-16 AWG (thicker wire)"),
        bulleted_list_item("Connectors: Speakon, banana plugs, bare wire"),
        bulleted_list_item("Use: Amp output to passive speaker"),
        
        callout("💡", "Speaker cables carry high current and use thick conductors. They're not shielded because interference doesn't matter at speaker level - the signal is so strong that noise is negligible."),
        
        callout("⚠️", "NEVER MIX THESE UP!\n❌ Don't use instrument cables for speaker connections (too thin, will overheat)\n❌ Don't plug speaker outputs into line-level inputs (will destroy the input)\n❌ Don't use speaker cable for mic/line signals (no shielding, picks up interference)"),
        
        divider(),
        heading(2, "Real-World Applications"),
        
        callout("🎸", "GUITAR AMPLIFIER\nSetup: Guitar → Preamp → Power Amp → Speaker Cabinet\n\nClassic guitar amps use this chain. The preamp shapes the tone (signal level), then the power amp drives the speaker cabinet (speaker level). A 100W head into an 8Ω cabinet is typical."),
        
        callout("🏠", "HOME THEATER\nSetup: AV Receiver → Passive Surround Speakers\n\nMost home theater systems use a receiver (which includes amplifiers) connected to passive speakers. The receiver typically outputs 50-100W per channel at 6-8Ω."),
        
        callout("🎤", "PA SYSTEM\nSetup: Mixer → Power Amplifier → Passive PA Speakers\n\nMany large venues use separate power amps and passive speakers for flexibility. A 1000W amp can drive multiple speakers when wired correctly."),
        
        divider(),
        heading(2, "🎯 Key Takeaways"),
        callout("✅", "Passive speakers need external amplifiers; active speakers have built-in amps"),
        callout("✅", "Signal level carries information (low power); speaker level moves cones (high power)"),
        callout("✅", "Impedance (Ω) is electrical resistance - match speaker impedance to amp rating (never go lower!)"),
        callout("✅", "Power (Watts): Use RMS ratings, ensure speaker can handle 1.5-2× amp power"),
        callout("✅", "Speaker cables are thick and unshielded; never use them for signal-level connections"),
        callout("✅", "Lower impedance = more power but more stress on amplifier"),
        
        divider(),
        paragraph("Next up: Stage 3 - Basic Mixing! We'll learn how to combine multiple audio sources."),
    ]
    
    success = add_blocks(page_id, blocks)
    if success:
        print(f"✅ Stage 2 page created: {page_id}")
    return page_id


def create_stage_3_page(parent_id):
    """Create Stage 3: Basic Mixing"""
    print("\n=== Creating Stage 3 Page ===")
    page_id = create_page(parent_id, "Stage 3: Basic Mixing", "🎛️")
    if not page_id:
        return None
    
    blocks = [
        heading(1, "Stage 3: Basic Mixing"),
        paragraph("Mic 1 + Mic 2 → Mixer → Speaker"),
        image(STAGE_IMAGES[3], "Audio mixing console"),
        
        callout("🎚️", "Combining Multiple Sources: Up until now, we've dealt with one audio source at a time. But what if you need two microphones for a podcast? Or a band with vocals, guitar, and drums? Enter the AUDIO MIXER - the heart of any multi-source audio system."),
        
        divider(),
        heading(2, "What Does a Mixer Do?"),
        
        callout("1️⃣", "COMBINE MULTIPLE SOURCES\nThe mixer takes multiple input signals (mics, instruments, playback devices) and COMBINES them into one or more output signals. This is called 'summing' or 'mixing.'"),
        
        callout("2️⃣", "CONTROL INDIVIDUAL LEVELS\nEach input (channel) has its own volume control (fader), so you can BALANCE the relative levels - make the vocals louder than the guitar, etc."),
        
        callout("3️⃣", "SHAPE THE SOUND\nMixers provide EQ (equalization), effects sends, and other processing to adjust the tone and character of each input before combining them."),
        
        callout("4️⃣", "ROUTE SIGNALS\nBeyond just the main output, mixers can send signals to DIFFERENT DESTINATIONS - monitors for performers, recording devices, broadcast feeds, etc."),
        
        divider(),
        heading(2, "Mixer Channel Strip Anatomy"),
        paragraph("Every mixer channel follows the same basic signal flow from top to bottom:"),
        image("https://images.unsplash.com/photo-1598653222000-6b7b7a552625?w=800", "Mixer channel strip close-up"),
        
        heading(3, "1️⃣ Input & Gain (Top)"),
        bulleted_list_item("Physical Input: XLR for microphones, TRS for line-level sources"),
        bulleted_list_item("Gain/Trim Knob: Adjusts input sensitivity to match your source level"),
        bulleted_list_item("High-Pass Filter (HPF): Cuts low frequencies (typically 80Hz) to remove rumble"),
        
        callout("⚠️", "CRITICAL: Set gain FIRST before touching the fader. Goal is to get a strong, clean signal without clipping (distortion)."),
        
        heading(3, "2️⃣ EQ Section"),
        paragraph("Equalization lets you adjust the tone by boosting or cutting specific frequency ranges:"),
        bulleted_list_item("HIGH (8-12kHz): Brightness, air, clarity, 'sparkle'"),
        bulleted_list_item("MID (500Hz-4kHz): Presence, intelligibility, 'body'"),
        bulleted_list_item("LOW (80-200Hz): Bass, warmth, 'weight'"),
        bulleted_list_item("MID FREQ: Selects which mid frequency to boost/cut"),
        
        heading(3, "3️⃣ AUX Sends"),
        paragraph("Auxiliary sends tap a copy of the channel's signal and route it somewhere else:"),
        bulleted_list_item("Pre-fader send: Signal sent BEFORE the fader (for stage monitors)"),
        bulleted_list_item("Post-fader send: Signal sent AFTER the fader (for effects like reverb)"),
        paragraph("You might send vocals to a reverb unit (Aux 1) and to stage monitors (Aux 2)."),
        
        heading(3, "4️⃣ Pan Control"),
        paragraph("Panning positions the sound in the stereo field:"),
        bulleted_list_item("Hard Left: Sound only in left speaker"),
        bulleted_list_item("Center: Equal in both speakers"),
        bulleted_list_item("Hard Right: Sound only in right speaker"),
        
        heading(3, "5️⃣ Mute & Solo"),
        bulleted_list_item("MUTE (M): Silences this channel in all outputs"),
        bulleted_list_item("SOLO (S): Mutes all OTHER channels so you hear only this one"),
        
        heading(3, "6️⃣ Fader (Bottom)"),
        paragraph("The FADER is your primary volume control for this channel in the mix."),
        callout("0️⃣", "UNITY GAIN (0 dB): The fader's 'normal' position - usually marked with a line or '0'. This is where the fader neither boosts nor cuts the signal.\n\nBest practice: Set gain so the fader sits around unity during normal operation. This gives you room to boost (+10) or cut (-∞) as needed."),
        
        divider(),
        heading(2, "Gain vs. Volume: The Critical Difference"),
        image("https://images.unsplash.com/photo-1519683384663-3c7c2a1bc3f7?w=800", "Gain staging diagram"),
        
        toggle("🎚️ GAIN (Input Sensitivity)", [
            bulleted_list_item("Location: At the TOP of the channel strip"),
            bulleted_list_item("Purpose: Amplifies weak signals to a usable level"),
            bulleted_list_item("When to adjust: During initial setup, rarely changes"),
            bulleted_list_item("Goal: Get signal into the 'sweet spot' (around -12 to -6 dB)"),
            paragraph("Analogy: Like adjusting your microphone's sensitivity. A quiet speaker needs more gain; a loud speaker needs less."),
        ]),
        
        toggle("🔊 VOLUME (Fader)", [
            bulleted_list_item("Location: At the BOTTOM of the channel strip"),
            bulleted_list_item("Purpose: Balances this channel relative to others in the mix"),
            bulleted_list_item("When to adjust: Constantly during performance/mix"),
            bulleted_list_item("Goal: Musical balance between all sources"),
            paragraph("Analogy: Like adjusting your car stereo volume while driving. You turn it up and down as needed."),
        ]),
        
        divider(),
        heading(2, "🎯 Proper Gain Staging Workflow"),
        numbered_list_item("Start with fader at unity (0 dB) - This is your reference point"),
        numbered_list_item("Have the source perform at normal level - Singer sings, drummer hits, guitar plays"),
        numbered_list_item("Adjust GAIN until meters show healthy signal - Target: peaks around -12 to -6 dB (yellow zone, not red)"),
        numbered_list_item("If clipping (red), turn gain DOWN - Distortion at input can't be fixed later!"),
        numbered_list_item("Now use FADER for mix balance - Boost or cut relative to other channels"),
        
        callout("⚠️", "Common Mistake: Setting gain too low and cranking the fader way up. This adds noise! Always get a strong, clean signal with gain first."),
        
        divider(),
        heading(2, "The Master Section"),
        paragraph("After all individual channels are mixed together, the signal goes through the master section:"),
        
        heading(3, "🎚️ Master Fader"),
        paragraph("Controls the overall output level of the entire mix. This is your 'final volume' control before the signal leaves the mixer."),
        paragraph("Best practice: Keep the master fader at or near unity (0 dB) and adjust individual channels instead."),
        
        heading(3, "📊 Master Meters"),
        paragraph("Show the output level of your mix:"),
        bulleted_list_item("Green: Good signal level"),
        bulleted_list_item("Yellow: Getting close to maximum"),
        bulleted_list_item("Red: Clipping! Turn something down!"),
        
        divider(),
        heading(2, "Real-World Applications"),
        
        callout("🎙️", "PODCAST WITH TWO HOSTS\nSetup: 2 × Microphones → Mixer → Audio Interface → Computer\n\nEach host has their own microphone plugged into the mixer. You can balance their levels independently. The mixed output goes to recording software."),
        
        callout("🎤", "COFFEE SHOP OPEN MIC\nSetup: Vocal Mic + Guitar DI → Mixer → Powered Speaker\n\nSinger's mic goes to channel 1, guitar's direct box goes to channel 2. Mixer combines them and sends the mix to a single powered PA speaker."),
        
        callout("🎸", "BAND REHEARSAL\nSetup: 2 Mics + 2 DIs → Mixer → Multiple Outputs\n\nVocals and drums mics plus guitar/bass DI boxes. Main mix goes to PA speakers. Aux sends go to stage monitors so each musician can hear themselves."),
        
        divider(),
        heading(2, "🎯 Key Takeaways"),
        callout("✅", "Mixers combine multiple audio sources into one or more outputs"),
        callout("✅", "Gain (trim) adjusts input sensitivity; fader adjusts mix balance - they're NOT the same!"),
        callout("✅", "Gain staging: Set gain first (fader at unity), get clean strong signal, then mix with faders"),
        callout("✅", "Channel strip: Input → Gain → HPF → EQ → Aux → Pan → Mute/Solo → Fader"),
        callout("✅", "EQ shapes tone (high/mid/low frequencies), pan positions sound (left/center/right)"),
        callout("✅", "Aux sends route copies of signals to monitors, effects, or other destinations"),
        callout("✅", "Master fader controls overall output, but individual channels should be balanced first"),
        
        divider(),
        paragraph("Next: Stage 4 - Zone Distribution! We'll learn how to send audio to multiple rooms and areas."),
    ]
    
    success = add_blocks(page_id, blocks)
    if success:
        print(f"✅ Stage 3 page created: {page_id}")
    return page_id


# Create additional stage functions (4-9) following similar pattern
# Due to length constraints, I'll create a simplified version for stages 4-9

def create_stage_4_page(parent_id):
    """Create Stage 4: Zone Distribution"""
    print("\n=== Creating Stage 4 Page ===")
    page_id = create_page(parent_id, "Stage 4: Zone Distribution", "🏢")
    if not page_id:
        return None
    
    blocks = [
        heading(1, "Stage 4: Zone Distribution"),
        paragraph("Mixer → Distribution Amp → Multiple Zones"),
        image(STAGE_IMAGES[4], "Zone distribution system"),
        
        callout("🏢", "One to Many Audio Distribution: What if you need to send the same audio to multiple rooms, floors, or areas? A hotel lobby, restaurant, and hallways all playing background music? This is where ZONE DISTRIBUTION SYSTEMS come in."),
        
        divider(),
        heading(2, "What is a Distribution Amplifier?"),
        paragraph("A DISTRIBUTION AMPLIFIER (or 'zone amplifier') takes one audio input and creates multiple amplified outputs, each with independent volume control."),
        
        bulleted_list_item("Input: Line-level stereo signal from mixer"),
        bulleted_list_item("Outputs: Multiple speaker-level zones (typically 4-16 zones)"),
        bulleted_list_item("Per-zone control: Volume, on/off, sometimes EQ"),
        bulleted_list_item("Power: Each zone typically 15-100W"),
        
        divider(),
        heading(2, "70V/100V Constant Voltage Systems"),
        image("https://images.unsplash.com/photo-1487015307662-6ce6210680f1?w=800", "Commercial ceiling speakers"),
        
        paragraph("For commercial installations with many speakers over long distances, we use CONSTANT VOLTAGE DISTRIBUTION (70V in North America, 100V in Europe/Asia)."),
        
        heading(3, "Why 70V Systems?"),
        callout("❌", "Traditional Low-Impedance (8Ω):\n• Limited number of speakers per amp\n• Complex impedance calculations\n• Thick cables needed for long runs\n• Power loss over distance"),
        
        callout("✅", "70V Constant Voltage:\n• Connect dozens of speakers easily\n• Simple transformer-based taps\n• Thin cables work for long distances\n• Minimal power loss"),
        
        divider(),
        heading(2, "How 70V Systems Work"),
        numbered_list_item("Amplifier Steps Up Voltage: The distribution amp outputs 70V AC signal"),
        numbered_list_item("Speakers Have Transformers: Each speaker has a built-in transformer that steps voltage back down and 'taps' a specific wattage (1W, 2W, 4W, 8W, etc.)"),
        numbered_list_item("Power Budget: Add up all speaker taps. Total must not exceed amp power rating"),
        
        callout("💡", "Example: 100W amp can drive 50× 2W speakers, or 25× 4W speakers"),
        
        divider(),
        heading(2, "Zone Control & Features"),
        
        toggle("Independent Volume Control", [
            paragraph("Each zone has its own volume knob or digital control. The restaurant can be louder than the lobby, hallways quieter at night."),
        ]),
        
        toggle("Zone Override", [
            paragraph("Priority paging systems can override music in specific zones for announcements (e.g., 'Security to the front desk')."),
        ]),
        
        toggle("Scheduling", [
            paragraph("Modern systems can schedule zones: gym music on 6am-10pm, restaurant quiet during off-hours, lobby 24/7."),
        ]),
        
        toggle("Source Selection", [
            paragraph("Advanced systems let different zones play different sources: lobby plays corporate radio, restaurant plays Spotify, gym plays streaming service."),
        ]),
        
        divider(),
        heading(2, "Real-World Scenarios"),
        
        callout("🏨", "BOUTIQUE HOTEL\nSystem: 6-zone distribution amplifier (350W total)\nZones:\n• Lobby: 4× 8W ceiling speakers = 32W\n• Restaurant: 8× 4W ceiling speakers = 32W\n• Bar: 4× 8W wall speakers = 32W\n• Pool area: 6× 8W outdoor speakers = 48W\n• Gym: 4× 4W ceiling speakers = 16W\n• Hallways (3 floors): 20× 2W ceiling speakers = 40W\nTotal: 200W (leaves 150W headroom)"),
        
        callout("🛍️", "RETAIL STORE CHAIN\nSystem: 4-zone amp per store\nZones:\n• Sales floor: 12× 4W ceiling speakers\n• Fitting rooms: 4× 2W in-ceiling speakers\n• Stockroom: 3× 4W utility speakers\n• Break room: 2× 4W speakers\n\nSource: Corporate streaming service with branded playlists\nFeature: Paging microphone overrides music for staff announcements"),
        
        divider(),
        heading(2, "🎯 Key Takeaways"),
        callout("✅", "Zone distribution sends one audio source to multiple areas with independent volume control"),
        callout("✅", "Distribution amplifiers take line-level input and create multiple speaker-level zone outputs"),
        callout("✅", "70V/100V systems use constant voltage for commercial installations with many speakers over long distances"),
        callout("✅", "Speaker taps (1W, 2W, 4W, etc.) determine power draw; total taps must not exceed amp capacity"),
        callout("✅", "Perfect for: Hotels, retail, restaurants, offices, schools - anywhere background music/paging is needed"),
        callout("✅", "Each zone gets independent volume control, but usually plays the same source (next stage adds source routing!)"),
        
        divider(),
        paragraph("Next: Stage 5 - Matrix Audio Switching! We'll add many-to-many routing capabilities."),
    ]
    
    success = add_blocks(page_id, blocks)
    if success:
        print(f"✅ Stage 4 page created: {page_id}")
    return page_id


def main():
    """Main execution flow"""
    print("="*60)
    print("Building Audio Systems Course in Notion")
    print("="*60)
    
    # Create main overview page
    if not create_main_overview_page():
        print("❌ Failed to create main overview page")
        return
    
    # Create stage pages
    stages = [
        create_stage_1_page,
        create_stage_2_page,
        create_stage_3_page,
        create_stage_4_page,
        # Add stages 5-9 here...
    ]
    
    for stage_func in stages:
        page_id = stage_func(PARENT_PAGE_ID)
        if not page_id:
            print(f"❌ Failed to create {stage_func.__name__}")
        time.sleep(1)  # Rate limiting between pages
    
    print("\n" + "="*60)
    print("✅ Course rebuild complete!")
    print(f"🔗 Main page: https://www.notion.so/Audio-Systems-Course-{PARENT_PAGE_ID}")
    print("="*60)


if __name__ == "__main__":
    main()

def create_stage_5_page(parent_id):
    """Create Stage 5: Matrix Audio Switching"""
    print("\n=== Creating Stage 5 Page ===")
    page_id = create_page(parent_id, "Stage 5: Matrix Audio Switching", "🔀")
    if not page_id:
        return None
    
    blocks = [
        heading(1, "Stage 5: Matrix Audio Switching"),
        paragraph("Multiple Sources → Audio Matrix DSP → Multiple Zones"),
        image(STAGE_IMAGES[5], "Matrix switching system"),
        
        callout("🔀", "Many-to-Many Routing: Stage 4 was one-to-many (one source to multiple zones). Now we level up: MANY-TO-MANY. Different sources can route to different zones simultaneously. Welcome to the world of AUDIO MATRIX SWITCHERS."),
        
        divider(),
        heading(2, "The Concept: Matrix Routing"),
        paragraph("An AUDIO MATRIX is like a sophisticated telephone switchboard for audio. Any input can route to any output(s), and you can create complex routing scenarios with presets."),
        
        image("https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=800", "Matrix routing diagram"),
        
        divider(),
        heading(2, "Matrix Capabilities"),
        
        callout("🔀", "FLEXIBLE ROUTING\nRoute any input to any combination of outputs. Send Spotify to the lobby AND restaurant while TV audio goes to the bar."),
        
        callout("📋", "PRESETS & SCENES\nSave complete routing configurations as presets. 'Breakfast scene' routes morning radio everywhere. 'Dinner scene' routes jazz to restaurant, sports to bar."),
        
        callout("🎚️", "PER-ZONE PROCESSING\nEach output can have independent volume, EQ, delay, and limiting. The bar might be louder, the conference room EQ'd for speech clarity."),
        
        callout("⏱️", "SCHEDULING & AUTOMATION\nSchedule preset changes by time of day. Automatically switch to different sources at 6am, noon, 5pm, 10pm."),
        
        callout("🔊", "PRIORITY & DUCKING\nPaging mic overrides music and ducks (lowers) its volume automatically. When announcement finishes, music returns."),
        
        callout("🖥️", "REMOTE CONTROL\nControl via touchpanel, web browser, mobile app, or third-party control systems (Crestron, AMX, Control4)."),
        
        divider(),
        heading(2, "Digital Signal Processing (DSP) Integration"),
        paragraph("Modern audio matrices are actually DSP-BASED - they convert audio to digital, process it, and convert back to analog (or stay digital throughout)."),
        
        heading(3, "DSP Features:"),
        bulleted_list_item("🎛️ Parametric EQ: Precise frequency adjustment per input and output"),
        bulleted_list_item("📉 Dynamics Processing: Compressors keep audio levels consistent"),
        bulleted_list_item("⏱️ Delay: Time-align speakers in large spaces"),
        bulleted_list_item("🎤 Automatic Gain Control (AGC): Keeps mic levels consistent"),
        bulleted_list_item("🔇 Noise Gate: Mutes input when signal falls below threshold"),
        bulleted_list_item("🎵 Crossover: Split audio into frequency bands for different speakers"),
        
        divider(),
        heading(2, "Popular Matrix Systems"),
        
        toggle("QSC Q-SYS", [
            paragraph("Type: Enterprise-grade networked audio platform"),
            paragraph("Scale: Small (8×8) to massive (hundreds of channels)"),
            paragraph("Features: IP-based, comprehensive DSP, VoIP integration, control system"),
            paragraph("Use: Corporate, education, large venues"),
        ]),
        
        toggle("Biamp Tesira", [
            paragraph("Type: Modular DSP platform"),
            paragraph("Scale: Medium to large installations"),
            paragraph("Features: Dante audio, acoustic echo cancellation, conferencing"),
            paragraph("Use: Conference rooms, lecture halls, worship"),
        ]),
        
        toggle("Symetrix", [
            paragraph("Type: Standalone DSP mixers"),
            paragraph("Scale: Small to medium (4×4 to 16×16)"),
            paragraph("Features: Intuitive programming, matrix routing, Dante option"),
            paragraph("Use: Restaurants, retail, small venues"),
        ]),
        
        toggle("BSS Soundweb", [
            paragraph("Type: Professional DSP processors"),
            paragraph("Scale: Medium to large"),
            paragraph("Features: Robust processing, BLU link audio networking"),
            paragraph("Use: Corporate AV, performing arts centers"),
        ]),
        
        divider(),
        heading(2, "Real-World Scenario: Corporate Office Building"),
        
        callout("🏢", "MULTI-FUNCTION VENUE\nSystem: 8 input × 12 output matrix DSP\n\nInputs:\n• 1-2: Conference room mics (wireless)\n• 3: Boardroom presentation audio (HDMI)\n• 4: Streaming service player\n• 5: FM tuner\n• 6: Paging microphone (reception desk)\n• 7-8: Spare/future expansion\n\nOutputs (Zones):\n• 1-2: Lobby (stereo)\n• 3-4: Reception area\n• 5-6: Conference room A\n• 7-8: Conference room B\n• 9-10: Break room\n• 11-12: Outdoor patio"),
        
        heading(3, "Presets:"),
        numbered_list_item("Preset 1 - Normal Hours: Streaming → Lobby, Reception, Break Room, Patio"),
        numbered_list_item("Preset 2 - All-Hands Meeting: Boardroom mic + presentation → ALL zones"),
        numbered_list_item("Preset 3 - After Hours: FM radio → Lobby only (low volume)"),
        numbered_list_item("Preset 4 - Emergency Page: Paging mic → ALL zones (overrides everything)"),
        
        divider(),
        heading(2, "🎯 Key Takeaways"),
        callout("✅", "Matrix switching enables many-to-many audio routing: any input to any output(s)"),
        callout("✅", "DSP (Digital Signal Processing) is typically integrated, providing EQ, dynamics, delay, and more"),
        callout("✅", "Presets/scenes save complete routing and processing configurations for instant recall"),
        callout("✅", "Priority routing allows paging/announcements to override background music with automatic ducking"),
        callout("✅", "Scheduling automates preset changes based on time of day or events"),
        callout("✅", "Control interfaces range from simple wall panels to sophisticated touchscreens and mobile apps"),
        callout("✅", "Scale: Systems range from small (4×4) to enterprise-scale (hundreds of channels)"),
        
        divider(),
        paragraph("Next: Stage 6 - DSP Processing Layer! We'll deep dive into digital signal processing."),
    ]
    
    success = add_blocks(page_id, blocks)
    if success:
        print(f"✅ Stage 5 page created: {page_id}")
    return page_id


def create_stage_6_page(parent_id):
    """Create Stage 6: DSP Processing Layer"""
    print("\n=== Creating Stage 6 Page ===")
    page_id = create_page(parent_id, "Stage 6: DSP Processing Layer", "🎛️")
    if not page_id:
        return None
    
    blocks = [
        heading(1, "Stage 6: DSP Processing Layer"),
        paragraph("Sources → DSP → Amplifier → Speakers"),
        image(STAGE_IMAGES[6], "DSP processor"),
        
        callout("🔬", "Deep Dive into Digital Signal Processing: We've mentioned DSP in Stage 5, but now we focus entirely on what happens INSIDE that digital processor. This is where audio gets shaped, corrected, protected, and optimized before it reaches your ears."),
        
        divider(),
        heading(2, "What is DSP?"),
        paragraph("DIGITAL SIGNAL PROCESSING (DSP) converts analog audio to digital, manipulates it mathematically, and converts it back to analog. This allows precise, repeatable, and programmable audio modification impossible with analog circuits."),
        
        image("https://images.unsplash.com/photo-1598653222000-6b7b7a552625?w=800", "Digital signal flow"),
        
        callout("🔄", "The DSP Flow:\n1. ADC (Analog to Digital Converter)\n2. DSP Processing (EQ, compression, delay, etc.)\n3. DAC (Digital to Analog Converter)\n\nIn the digital domain, we have perfect precision and repeatable results."),
        
        divider(),
        heading(2, "Core DSP Functions"),
        
        heading(3, "🎛️ Equalization (EQ)"),
        paragraph("Adjust the balance of frequencies to shape tone, fix room acoustics, or remove problem frequencies."),
        
        bulleted_list_item("Parametric EQ: Adjust frequency, gain, and bandwidth (Q) precisely. Most flexible."),
        bulleted_list_item("Graphic EQ: Fixed frequency bands (31-band is common). Easy visual feedback."),
        bulleted_list_item("Shelving EQ: Boost/cut all frequencies above or below a point (high-shelf, low-shelf)."),
        bulleted_list_item("High-pass/Low-pass filters: Remove frequencies entirely above or below cutoff point."),
        
        toggle("Common EQ Uses", [
            bulleted_list_item("Room correction: Cut frequencies that resonate badly in the space"),
            bulleted_list_item("Feedback elimination: Notch out ringing frequencies in PA systems"),
            bulleted_list_item("Voice clarity: Boost 2-5kHz for speech intelligibility"),
            bulleted_list_item("Remove rumble: High-pass filter at 80-100Hz removes low-frequency noise"),
        ]),
        
        divider(),
        heading(3, "📉 Compressor"),
        paragraph("Reduce the dynamic range of audio by making loud parts quieter. This makes overall audio more consistent and easier to hear in noisy environments."),
        
        callout("🔧", "Key Compressor Parameters:\n• Threshold: Level above which compression starts\n• Ratio: How much to reduce loud signals (4:1 = 4dB over threshold reduced to 1dB over)\n• Attack: How quickly compression kicks in\n• Release: How quickly compression stops after signal drops below threshold\n• Makeup Gain: Boost overall level after compression"),
        
        toggle("Compressor Uses", [
            bulleted_list_item("Vocal consistency: Keep singer's volume steady"),
            bulleted_list_item("Background music: Prevent quiet/loud swings in restaurants"),
            bulleted_list_item("Broadcast: Meet loudness standards"),
            bulleted_list_item("Live sound: Protect ears and speakers from volume spikes"),
        ]),
        
        divider(),
        heading(3, "🛡️ Limiter"),
        paragraph("A limiter is an extreme compressor (∞:1 ratio) that prevents audio from EVER exceeding a set ceiling. It's the final safety net protecting speakers and ears from damage."),
        
        callout("⚠️", "Limiter vs. Compressor:\n• Compressor: Gentle reduction, transparent, used creatively\n• Limiter: Hard ceiling, fast attack, last-line protection"),
        
        toggle("Limiter Uses", [
            bulleted_list_item("Speaker protection: Prevent clipping and speaker damage"),
            bulleted_list_item("Broadcast: Never exceed FCC loudness limits"),
            bulleted_list_item("Live sound: Protect audience ears from feedback"),
            bulleted_list_item("Installation: Idiot-proof systems where untrained users control volume"),
        ]),
        
        divider(),
        heading(3, "⏱️ Delay"),
        paragraph("Delay the audio signal by milliseconds. This isn't for echo effects - it's for time-aligning speakers in large spaces so sound arrives at listeners' ears simultaneously."),
        
        callout("📐", "Delay Calculation:\nDelay (ms) = Distance (feet) ÷ 1.13\n\nExample: Delay speakers are 20 feet closer → add 17.7ms delay"),
        
        image("https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=800", "Large venue with speaker delay"),
        
        toggle("Delay Uses", [
            bulleted_list_item("Distributed speaker systems: Sync ceiling speakers with main PA"),
            bulleted_list_item("Fill speakers: Align front-fill or under-balcony speakers with mains"),
            bulleted_list_item("Video sync: Delay audio to match video processing lag"),
            bulleted_list_item("Large outdoor venues: Sync delay towers with main stage speakers"),
        ]),
        
        divider(),
        heading(3, "🎤 Acoustic Echo Cancellation (AEC)"),
        paragraph("Remove echo in conferencing systems where microphones pick up sound from speakers in the same room. Critical for clear video calls and telepresence."),
        
        callout("🎯", "How AEC Works:\n1. DSP monitors the audio being sent to room speakers (reference signal)\n2. DSP listens to microphone input\n3. DSP subtracts the reference signal from mic input in real-time\n4. Result: only local voices remain, echo removed"),
        
        image("https://images.unsplash.com/photo-1587825140708-dfaf72ae4b04?w=800", "Video conferencing room"),
        
        toggle("AEC Uses", [
            bulleted_list_item("Conference rooms: Essential for any video conferencing setup"),
            bulleted_list_item("Lecture capture: Prevent feedback in classrooms with recording"),
            bulleted_list_item("Broadcast studios: Allow hosts to talk while remote guests are on speaker"),
            bulleted_list_item("Telepresence: High-end meeting rooms with multiple screens and mics"),
        ]),
        
        divider(),
        heading(3, "🏠 Room Correction / Auto-EQ"),
        paragraph("Automatically measure a room's acoustic response and apply EQ to compensate for resonances, reflections, and standing waves."),
        
        numbered_list_item("Measure: Place measurement mic at listening position"),
        numbered_list_item("Test signal: DSP plays pink noise or sine sweeps through speakers"),
        numbered_list_item("Analyze: DSP measures frequency response, detecting peaks and dips"),
        numbered_list_item("Correct: DSP creates EQ curve to flatten response"),
        numbered_list_item("Verify: Measure again to confirm improvement"),
        
        callout("⚠️", "Limitation: Room correction can't fix time-domain issues (reverb, slap-back echo). Acoustic treatment is still essential for serious listening rooms!"),
        
        divider(),
        heading(2, "DSP Hardware & Platforms"),
        
        toggle("Standalone DSP Processors", [
            paragraph("Examples: DBX DriveRack, Behringer DCX2496, XTA DP226"),
            paragraph("Format: Rack-mount units with dedicated DSP chips"),
            paragraph("Use case: Live sound, installed systems, speaker management"),
        ]),
        
        toggle("Integrated in Mixers", [
            paragraph("Examples: Yamaha TF/QL series, Allen & Heath SQ, Soundcraft Ui"),
            paragraph("Format: Digital mixers with built-in DSP on every channel"),
            paragraph("Use case: Live events, houses of worship, theaters"),
        ]),
        
        toggle("Network Audio Processors", [
            paragraph("Examples: QSC Q-SYS Core, Biamp Tesira, BSS Soundweb London"),
            paragraph("Format: Scalable DSP cores with IP audio networking"),
            paragraph("Use case: Corporate AV, education, large venues"),
        ]),
        
        toggle("Software DSP", [
            paragraph("Examples: Waves plugins, iZotope RX, FabFilter Pro-Q"),
            paragraph("Format: DAW plugins running on computer CPU/GPU"),
            paragraph("Use case: Studio production, post-production, mastering"),
        ]),
        
        divider(),
        heading(2, "🎯 Key Takeaways"),
        callout("✅", "DSP converts audio to digital for precise, repeatable, programmable processing"),
        callout("✅", "EQ shapes frequency balance; compressor reduces dynamic range; limiter sets hard ceiling"),
        callout("✅", "Delay time-aligns speakers in large spaces for coherent sound arrival"),
        callout("✅", "AEC (Acoustic Echo Cancellation) removes echo in conferencing by subtracting speaker output from mic input"),
        callout("✅", "Room correction automatically EQs system to compensate for room acoustics"),
        callout("✅", "DSP is essential for modern installed systems, live sound, conferencing, and any critical audio application"),
        callout("✅", "Processing is typically done at 24-bit/48kHz or higher for professional quality"),
        
        divider(),
        paragraph("Next: Stage 7 - Networked Audio Over IP! We'll learn about Dante and network audio distribution."),
    ]
    
    success = add_blocks(page_id, blocks)
    if success:
        print(f"✅ Stage 6 page created: {page_id}")
    return page_id


def create_stage_7_page(parent_id):
    """Create Stage 7: Networked Audio Over IP"""
    print("\n=== Creating Stage 7 Page ===")
    page_id = create_page(parent_id, "Stage 7: Networked Audio Over IP", "🌐")
    if not page_id:
        return None
    
    blocks = [
        heading(1, "Stage 7: Networked Audio Over IP"),
        paragraph("Encoder → Network Switch → Decoder"),
        image(STAGE_IMAGES[7], "Network audio infrastructure"),
        
        callout("🌐", "Audio Meets IT Infrastructure: What if instead of running hundreds of individual audio cables, you could send dozens or hundreds of audio channels over a single network cable? Welcome to AUDIO OVER IP (AoIP) - the paradigm shift that's revolutionized professional audio."),
        
        divider(),
        heading(2, "The Traditional Problem"),
        
        callout("❌", "Traditional Analog/Digital Snake:\n• Heavy, expensive multi-cable 'snakes'\n• Limited by cable length (~300 feet max)\n• Fixed channel count (can't easily add more)\n• Analog = noise, degradation over distance\n• Nightmare to install and maintain"),
        
        callout("✅", "Audio Over IP Solution:\n• Single lightweight network cable\n• 100 meters per hop, infinite with switches\n• Scalable - add devices to network easily\n• Digital = perfect quality regardless of distance\n• Uses existing IT infrastructure\n• Flexible routing - any device can talk to any other"),
        
        image("https://images.unsplash.com/photo-1544197150-b99a580bb7a8?w=800", "Network cable infrastructure"),
        
        divider(),
        heading(2, "How Audio Over IP Works"),
        
        numbered_list_item("Encode: Audio interface converts analog audio to digital, then packages it into network packets with timing information and channel IDs"),
        numbered_list_item("Transmit: Packets are sent over standard Ethernet network (CAT5e/CAT6 cables, network switches). Uses multicast to send one stream to multiple receivers efficiently"),
        numbered_list_item("Clock Sync: All devices share a precision clock (PTP - Precision Time Protocol) so audio stays perfectly synchronized across the network"),
        numbered_list_item("Receive & Decode: Receiving device subscribes to specific audio flows, decodes the packets, and converts back to analog audio or processes digitally"),
        
        divider(),
        heading(2, "Major AoIP Protocols"),
        
        heading(3, "🎵 Dante (by Audinate)"),
        paragraph("MARKET LEADER - most popular AoIP protocol in professional audio"),
        
        image("https://images.unsplash.com/photo-1519389950473-47ba0277781c?w=800", "Dante network diagram"),
        
        bulleted_list_item("Plug-and-play: Automatic device discovery"),
        bulleted_list_item("Low latency: <1ms on gigabit networks"),
        bulleted_list_item("Scalable: Up to 512×512 channels per device (depending on model)"),
        bulleted_list_item("Redundant: Primary and secondary network paths for mission-critical applications"),
        bulleted_list_item("Easy routing: Dante Controller software provides simple drag-and-drop routing"),
        bulleted_list_item("Sample rate: 48kHz or 96kHz, up to 24-bit"),
        
        toggle("Popular Dante Devices", [
            bulleted_list_item("Shure wireless mic receivers (ULXD, Axient)"),
            bulleted_list_item("Yamaha digital mixers (CL, QL, TF series)"),
            bulleted_list_item("QSC amplifiers (DPA, DCA series)"),
            bulleted_list_item("Focusrite RedNet interfaces"),
            bulleted_list_item("Symetrix DSP processors"),
        ]),
        
        divider(),
        heading(3, "🔄 AES67 (Interoperability Standard)"),
        paragraph("Not a protocol itself - it's an INTEROPERABILITY STANDARD that allows different AoIP protocols to talk to each other."),
        
        callout("🤝", "Purpose: Before AES67, Dante couldn't talk to Ravenna, which couldn't talk to Livewire, etc. AES67 provides a common language for cross-compatibility."),
        
        bulleted_list_item("Open standard: Published by Audio Engineering Society (AES)"),
        bulleted_list_item("Layer 3 IP: Works over standard routed networks"),
        bulleted_list_item("Multicast streams: Efficient distribution"),
        bulleted_list_item("Sample rates: 44.1, 48, 88.2, 96 kHz"),
        bulleted_list_item("Resolution: Up to 24-bit linear PCM"),
        
        divider(),
        heading(3, "Other Notable AoIP Protocols"),
        
        toggle("Ravenna", [
            paragraph("High-performance protocol from ALC NetworX (now part of Lawo). Open standard, AES67 compatible. Popular in broadcast."),
        ]),
        
        toggle("Livewire+ (AES67)", [
            paragraph("Telos Alliance protocol for broadcast. Simple, rock-solid reliability. Common in radio stations."),
        ]),
        
        toggle("SMPTE ST 2110", [
            paragraph("Broadcast standard for video, audio, and metadata over IP. Uses AES67 for audio. For TV studios."),
        ]),
        
        toggle("AVB/Milan", [
            paragraph("Audio Video Bridging - Layer 2 Ethernet protocol. Simpler than Dante but less flexible. Used by Avid, Meyer Sound."),
        ]),
        
        divider(),
        heading(2, "Network Requirements for AoIP"),
        
        callout("🔴", "CRITICAL: Gigabit Network\n100Mbps (Fast Ethernet) is NOT enough for serious AoIP. Use GIGABIT (1000Mbps) switches minimum.\n\nWhy: 64 channels of 48kHz/24-bit audio ≈ 75 Mbps. Add control data and you're pushing 100Mbps limit."),
        
        callout("🔴", "CRITICAL: Managed Switches\nUse MANAGED network switches with IGMP Snooping, QoS (Quality of Service), and DSCP support.\n\nWhy: Multicast audio needs IGMP snooping to route efficiently. QoS prioritizes audio over other traffic."),
        
        callout("🟡", "IMPORTANT: Dedicated Network\nKeep audio on a SEPARATE network (VLAN or physical) from general IT traffic.\n\nWhy: Video streams, file transfers, and web browsing can cause jitter and dropouts."),
        
        callout("🟡", "IMPORTANT: Network Topology\nUse STAR or DAISY-CHAIN topology. Avoid loops without proper Spanning Tree Protocol (STP)."),
        
        callout("✅", "RECOMMENDED: Redundant Paths\nFor mission-critical systems, use PRIMARY and SECONDARY network paths. Dante supports automatic failover."),
        
        callout("✅", "RECOMMENDED: Power over Ethernet (PoE)\nMany AoIP devices support PoE/PoE+, eliminating separate power supplies. Cleaner installations!"),
        
        divider(),
        heading(2, "Real-World Scenario: University Performing Arts Center"),
        
        callout("🎭", "MULTI-VENUE CAMPUS AUDIO NETWORK\n\nChallenge: Three performance spaces (theater, recital hall, black box) plus recording studio, all need to share equipment and record/stream performances.\n\nSolution: Campus-wide Dante network with fiber backbone"),
        
        heading(3, "Infrastructure:"),
        bulleted_list_item("Core network: 10 Gigabit fiber switch in central rack room"),
        bulleted_list_item("Venue switches: Gigabit PoE switches in each space"),
        bulleted_list_item("Redundancy: Primary and secondary fiber paths to each venue"),
        bulleted_list_item("VLANs: Audio isolated from campus IT traffic"),
        
        heading(3, "Connected Devices (all Dante-enabled):"),
        bulleted_list_item("4× Stage boxes (32 inputs each) in venues"),
        bulleted_list_item("3× Digital mixers (one per venue)"),
        bulleted_list_item("1× Recording studio interface (32 I/O)"),
        bulleted_list_item("8× Powered amplifiers throughout campus"),
        bulleted_list_item("2× Streaming encoders for online broadcasts"),
        bulleted_list_item("Wireless mic receivers (16 channels total)"),
        
        heading(3, "Capabilities:"),
        callout("✅", "• Any venue can access any microphone or input\n• Recording studio can record from any venue simultaneously\n• Streaming encoders can pull audio from any performance\n• Wireless mics can be used in any space\n• One operator can mix multiple spaces from central control room\n• System is 100% scalable - add devices to network as needed"),
        
        callout("💰", "Cost Savings:\nTraditional analog: ~$250,000 in copper cables, patch bays, and dedicated equipment per venue\nDante AoIP: ~$80,000 in network infrastructure and interfaces\nSavings: $670,000+ across four spaces, plus far more flexibility!"),
        
        divider(),
        heading(2, "🎯 Key Takeaways"),
        callout("✅", "Audio over IP sends multiple audio channels over standard Ethernet networks"),
        callout("✅", "Dante is the market leader - plug-and-play, low latency, highly scalable"),
        callout("✅", "AES67 is an interoperability standard allowing different protocols to communicate"),
        callout("✅", "Requires gigabit managed network switches with IGMP snooping and QoS"),
        callout("✅", "PTP (Precision Time Protocol) keeps all devices sample-accurately synchronized"),
        callout("✅", "Multicast efficiently distributes audio streams to multiple receivers"),
        callout("✅", "Massive advantages: Flexible routing, scalability, cost savings, uses existing IT infrastructure"),
        callout("✅", "Use cases: Campuses, corporate AV, broadcast, large venues, anywhere multiple spaces need shared audio"),
        
        divider(),
        paragraph("Next: Stage 8 - Hybrid System Integration! We'll combine all technologies into cohesive systems."),
    ]
    
    success = add_blocks(page_id, blocks)
    if success:
        print(f"✅ Stage 7 page created: {page_id}")
    return page_id


def create_stage_8_page(parent_id):
    """Create Stage 8: Hybrid System Integration"""
    print("\n=== Creating Stage 8 Page ===")
    page_id = create_page(parent_id, "Stage 8: Hybrid System Integration", "🔗")
    if not page_id:
        return None
    
    blocks = [
        heading(1, "Stage 8: Hybrid Audio System"),
        paragraph("Combining Multiple Technologies"),
        image(STAGE_IMAGES[8], "Hybrid system integration"),
        
        callout("🔗", "Real-World Complexity: We've learned individual concepts in isolation. But real professional installations combine MULTIPLE TECHNOLOGIES into integrated systems. Now we bring it all together."),
        
        divider(),
        heading(2, "The Hybrid System Concept"),
        paragraph("A HYBRID SYSTEM integrates various audio sources, transport methods, processing layers, and output types into a cohesive whole. Think of it as the difference between knowing how to drive vs. navigating a complex city."),
        
        heading(3, "Technologies We'll Combine:"),
        bulleted_list_item("🎤 Wireless Microphones (RF transmission, diversity reception)"),
        bulleted_list_item("📺 HDMI Audio Extraction (Pull audio from video sources)"),
        bulleted_list_item("🌐 Dante Audio Network (IP-based distribution)"),
        bulleted_list_item("🎛️ DSP Matrix (Processing and routing)"),
        bulleted_list_item("🔊 Networked Amplifiers (Dante-enabled power)"),
        bulleted_list_item("📍 Zone Distribution (Multiple output areas)"),
        
        divider(),
        heading(2, "Integration Challenges & Solutions"),
        
        callout("⚠️", "Challenge: Format Mismatches\nProblem: Some sources are analog, some digital, some Dante, some HDMI-embedded\n\nSolution: Use FORMAT CONVERTERS and DANTE INTERFACES to normalize everything into the DSP's native format (typically Dante + analog I/O)"),
        
        callout("⚠️", "Challenge: Clocking & Sync\nProblem: All digital devices need a common clock reference or you get clicks, pops, and drift\n\nSolution: DANTE NETWORK PROVIDES MASTER CLOCK via PTP. Analog devices don't need clocking (inherently async)."),
        
        callout("⚠️", "Challenge: Control & Monitoring\nProblem: System has dozens of devices - how do you control and monitor them?\n\nSolution: CENTRALIZED CONTROL SYSTEM (Crestron, AMX, Q-SYS UCI) with touchpanels. Monitor via network management software."),
        
        callout("⚠️", "Challenge: Latency Accumulation\nProblem: Each processing stage adds latency: wireless mic (~5ms) + network (~1ms) + DSP (~5ms) = noticeable delay\n\nSolution: MINIMIZE PROCESSING HOPS. Use DSP delay compensation. For live performers, send direct monitor mixes pre-DSP."),
        
        callout("⚠️", "Challenge: Priority & Paging\nProblem: Emergency announcements must override everything instantly\n\nSolution: DSP PRIORITY ROUTING with auto-ducking. Paging mic triggers preset that mutes/ducks all music."),
        
        callout("⚠️", "Challenge: Network Failures\nProblem: If network goes down, entire audio system fails\n\nSolution: REDUNDANT NETWORK PATHS (primary and secondary switches), UPS power on network gear, local analog backup routing in DSP."),
        
        divider(),
        heading(2, "System Design Workflow"),
        
        numbered_list_item("Gather Requirements: What sources? How many zones? What processing is needed? Budget?"),
        numbered_list_item("Map Signal Flow: Draw a block diagram showing every source, processing stage, and destination"),
        numbered_list_item("Choose Core DSP/Matrix: Based on I/O count, processing needs, and budget"),
        numbered_list_item("Plan Network Infrastructure: How many Dante devices? Calculate bandwidth. Specify switches, cabling, redundancy"),
        numbered_list_item("Select Amplifiers & Speakers: Calculate power needs per zone. Decide on Dante amps vs. analog amps"),
        numbered_list_item("Design Control Interface: Will users need touchpanels? Wall controllers? Mobile app? Keep it SIMPLE"),
        numbered_list_item("Document Everything: Create signal flow diagrams, rack elevations, network topology, DSP routing"),
        numbered_list_item("Test & Commission: Build offline, test each subsystem, integrate gradually. Tune DSP. Train end users"),
        
        divider(),
        heading(2, "Real-World Example: Corporate Conference Center"),
        
        callout("🏢", "FORTUNE 500 TRAINING FACILITY\n\nThe Brief: Build a flexible conference system for a 3-building campus with 12 meeting rooms (various sizes), auditorium (300 seats), lobby, and cafeteria."),
        
        heading(3, "Requirements:"),
        bulleted_list_item("Video conferencing in all rooms"),
        bulleted_list_item("Campus-wide paging"),
        bulleted_list_item("Background music"),
        bulleted_list_item("Recording capability"),
        bulleted_list_item("Easy user control"),
        
        heading(3, "The Solution:"),
        bulleted_list_item("Core: QSC Q-SYS Core 510i processor (128×128 I/O capacity)"),
        bulleted_list_item("Inputs: 48× wireless mics (Dante), 72× ceiling mics (AEC), 12× HDMI extractors"),
        bulleted_list_item("Network: 10Gb fiber backbone, Gigabit PoE switches per room"),
        bulleted_list_item("Outputs: Network amplifiers (Dante), 70V distribution, recording PC, video conferencing"),
        bulleted_list_item("Control: 7\" touchpanels per room + web interface for AV staff"),
        
        heading(3, "Results:"),
        callout("✅", "• 100% uptime since installation (2 years)\n• Users can operate without training ('it just works')\n• IT staff can monitor network health remotely\n• 40% cost savings vs. traditional per-room systems\n• Scalable: already added 3 more rooms without major changes"),
        
        divider(),
        heading(2, "🎯 Key Takeaways"),
        callout("✅", "Hybrid systems combine analog, digital, networked, and wireless technologies"),
        callout("✅", "Central DSP/matrix is the brain - handles routing, processing, control logic"),
        callout("✅", "Dante network provides flexible, scalable distribution of digital audio"),
        callout("✅", "Format converters normalize disparate sources into common format"),
        callout("✅", "Key challenges: Clocking/sync, latency management, control complexity, network reliability"),
        callout("✅", "Design workflow: Requirements → Signal flow → Core selection → Network → Amps/Speakers → Control → Documentation → Testing"),
        callout("✅", "Redundancy is critical for mission-critical installations"),
        callout("✅", "Keep control interfaces simple - users don't care about the complexity underneath"),
        
        divider(),
        paragraph("Final stage: Stage 9 - Large Venue Capstone! Complete enterprise conference hall design."),
    ]
    
    success = add_blocks(page_id, blocks)
    if success:
        print(f"✅ Stage 8 page created: {page_id}")
    return page_id


def create_stage_9_page(parent_id):
    """Create Stage 9: Large Venue Capstone"""
    print("\n=== Creating Stage 9 Page ===")
    page_id = create_page(parent_id, "Stage 9: Large Venue Scenario (Capstone)", "🏛️")
    if not page_id:
        return None
    
    blocks = [
        heading(1, "Stage 9: Large Venue Scenario (Capstone)"),
        paragraph("Enterprise Conference Hall - Everything Together"),
        image(STAGE_IMAGES[9], "Large conference venue"),
        
        callout("🎓", "The Final Challenge: You've learned the fundamentals. Now we design a complete, real-world system that incorporates EVERYTHING: wireless mics, DSP with AEC, recording, streaming, overflow rooms, lobby speakers, and network audio distribution. This is what professional AV integrators build every day."),
        
        divider(),
        heading(2, "The Scenario"),
        
        heading(3, "Client: International Corporate Headquarters"),
        paragraph("Venue: Main Conference Hall + Support Spaces"),
        
        callout("🏛️", "MAIN HALL SPECIFICATIONS:\n• Capacity: 500 people\n• Dimensions: 80ft × 120ft × 20ft ceiling\n• Use: Town halls, product launches, training, quarterly meetings\n• Acoustic treatment: Moderate (carpeted, acoustic panels)"),
        
        divider(),
        heading(2, "📋 Requirements"),
        
        bulleted_list_item("✅ 8 wireless microphones (handheld + lapel) for presenters and Q&A"),
        bulleted_list_item("✅ Presentation audio from laptop/video sources"),
        bulleted_list_item("✅ High-quality sound reinforcement (speech intelligibility priority)"),
        bulleted_list_item("✅ 2 overflow rooms (100 people each) with live audio/video"),
        bulleted_list_item("✅ Recording capability for internal archive"),
        bulleted_list_item("✅ Live streaming to remote offices (500+ viewers)"),
        bulleted_list_item("✅ Video conferencing for remote presenters"),
        bulleted_list_item("✅ Lobby audio/video for event promotion"),
        bulleted_list_item("✅ Background music in lobby (when hall not in use)"),
        bulleted_list_item("✅ Assisted listening system (hearing impaired)"),
        bulleted_list_item("✅ Emergency paging override all zones"),
        bulleted_list_item("✅ Simple control for non-technical presenters"),
        
        callout("💰", "Budget: $450,000 (equipment + installation)"),
        
        divider(),
        heading(2, "Equipment Bill of Materials (BOM)"),
        
        heading(3, "Microphones & Wireless (Main Hall)"),
        bulleted_list_item("6× Shure ULXD2/SM58 Wireless Handheld Mics - $9,600"),
        bulleted_list_item("2× Shure ULXD1 Bodypack with Lavalier Mics - $3,600"),
        bulleted_list_item("1× Shure MX412D/C Podium Microphone - $400"),
        bulleted_list_item("8× Sennheiser TeamConnect Ceiling 2 Mics (AEC) - $16,000"),
        paragraph("Subtotal: $29,600"),
        
        heading(3, "Main PA System"),
        bulleted_list_item("2× d&b audiotechnik Ci60 Column Arrays (main L/R) - $12,000"),
        bulleted_list_item("4× QSC AD-C4T Ceiling Speakers (front fill) - $1,200"),
        bulleted_list_item("2× QSC CXD4.5 Dante Amplifiers - $5,000"),
        paragraph("Subtotal: $18,200"),
        
        heading(3, "DSP & Core Processing"),
        bulleted_list_item("1× QSC Q-SYS Core 510i Processor - $15,000"),
        bulleted_list_item("1× QSC I/O-22 Dante/Analog Interface - $1,800"),
        bulleted_list_item("3× Atlona AT-HDVS-150-TX HDMI Receivers - $2,700"),
        paragraph("Subtotal: $20,000"),
        
        heading(3, "Overflow Rooms (2×)"),
        bulleted_list_item("2× Sony 75\" Professional Displays - $4,000"),
        bulleted_list_item("8× QSC AD-C4T Ceiling Speakers - $2,400"),
        bulleted_list_item("2× QSC CXD2.8 Dante Amplifiers - $2,400"),
        paragraph("Subtotal: $9,600"),
        
        heading(3, "Network Infrastructure"),
        bulleted_list_item("2× Cisco SG350-28P Managed PoE Switches - $2,000"),
        bulleted_list_item("5× Cisco SG300-10SFP Fiber Switches - $2,500"),
        bulleted_list_item("Fiber optic cabling (2000ft) - $5,000"),
        bulleted_list_item("CAT6A cabling (5000ft) - $8,000"),
        bulleted_list_item("2× APC SMX3000HVNC UPS - $4,000"),
        paragraph("Subtotal: $22,300"),
        
        heading(3, "Recording, Streaming & Video Conferencing"),
        bulleted_list_item("1× Recording PC (i9, 64GB RAM, Dante Virtual Soundcard) - $4,000"),
        bulleted_list_item("1× Zoom Rooms Appliance - $2,500"),
        bulleted_list_item("1× Pearl-2 Streaming/Recording Appliance - $5,000"),
        bulleted_list_item("1× Synology 16TB NAS - $2,000"),
        paragraph("Subtotal: $13,500"),
        
        divider(),
        callout("💰", "TOTAL PROJECT COST:\nEquipment: $147,349\nInstallation Labor: $45,000\nProgramming & Commissioning: $15,000\nProject Management: $20,735\nContingency: $22,808\n\nTOTAL: $250,892 ✅\n\nUnder budget by $199,108!"),
        
        divider(),
        heading(2, "System Capabilities"),
        
        toggle("🎤 Wireless Microphone Management", [
            paragraph("8 wireless mics on ULXD system with Dante output. Frequency coordination ensures zero interference. Automatic charging stations keep batteries topped up. DSP includes individual EQ and dynamics per mic channel."),
        ]),
        
        toggle("🎛️ Advanced DSP Processing", [
            bulleted_list_item("AEC (Acoustic Echo Cancellation) for video conferencing"),
            bulleted_list_item("Automatic Gain Control (AGC) keeps presenter volume consistent"),
            bulleted_list_item("Feedback suppression automatically detects ringing frequencies"),
            bulleted_list_item("Compressor/Limiter protects speakers and maintains loudness"),
            bulleted_list_item("Parametric EQ optimized for speech intelligibility"),
            bulleted_list_item("Delay compensation time-aligns main PA with front-fill speakers"),
        ]),
        
        toggle("📹 Multi-Format Recording & Streaming", [
            paragraph("Recording PC captures Dante mix-minus feed. Archives to NAS in WAV + MP4 video. Pearl-2 provides backup encoding and can stream to YouTube Live, Facebook Live, or RTMP endpoints simultaneously."),
        ]),
        
        toggle("🌐 Video Conferencing Integration", [
            paragraph("Zoom Rooms appliance connects to Dante network for audio I/O. Room audio (wireless mics + ceiling mics) → Zoom. Zoom participants → Main PA + overflow rooms. AEC processing ensures zero echo."),
        ]),
        
        toggle("📺 Overflow Room Distribution", [
            paragraph("Video and audio from main hall distributed to overflow rooms via Dante network. Independent volume control per room. Overflow rooms can also host independent meetings when main hall not in use."),
        ]),
        
        toggle("🏛️ Lobby Information System", [
            paragraph("85\" display shows event schedule, countdown timers, and live video preview of main hall during events. Audio switches between background music (Sonos) when idle and live event audio during programs."),
        ]),
        
        toggle("🚨 Emergency Paging Override", [
            paragraph("Rauland paging station at security desk. Press PTT button → instantly mutes ALL zones and routes emergency announcement everywhere. Fire alarm integration triggers automated evacuation messages."),
        ]),
        
        toggle("🎮 Simple User Control", [
            paragraph("Presenters use Q-SYS touch panel with simple controls: Source select, Presets (Presentation, Town Hall, Video Conference), Volume sliders, Recording start/stop, Emergency panic button. All complexity hidden from presenters."),
        ]),
        
        divider(),
        heading(2, "Operational Scenarios"),
        
        callout("📅", "Scenario 1: Quarterly Town Hall\nCEO and 3 VPs presenting to 500 employees + 200 remote viewers. AV tech recalls 'Town Hall' preset. Recording starts automatically. Streaming encoder sends to corporate intranet. Overflow rooms show live video. During Q&A, auto-ducking lowers CEO mic when audience member speaks. Result: Seamless 2-hour event, zero issues."),
        
        callout("💼", "Scenario 2: Remote Executive Presentation\nVP in London presenting via Zoom to 300 people in main hall. AEC enabled on ceiling mics. Audience asks questions using wireless mics. Zero echo - AEC processing works perfectly. Remote presenter feels 'in the room.' Natural conversation flow."),
        
        callout("🚨", "Scenario 3: Emergency Evacuation\nFire alarm triggered during event. DSP immediately mutes all sources. Automated evacuation message plays on loop through ALL zones at maximum safe volume. Security can override with live paging. Life safety compliance achieved."),
        
        callout("🎵", "Scenario 4: Background Music & Idle State\nNo scheduled events. Scheduled preset activates at 7 AM: 'Background Music Mode.' Sonos streams to lobby only. Main hall silent. If paging used, music ducks, then returns. At 10 PM: 'After Hours' mode - all audio off except emergency paging."),
        
        divider(),
        heading(2, "Lessons Learned & Best Practices"),
        
        callout("✅", "DO: Plan for Redundancy\nPrimary and secondary network switches with automatic failover. During testing, failover worked in <2 seconds with zero audio dropout. Worth every penny."),
        
        callout("✅", "DO: Invest in Quality Wireless\nShure ULXD with Dante is expensive but rock-solid. Cheap wireless fails during critical moments. Client wanted a system that doesn't fail. ULXD delivered."),
        
        callout("✅", "DO: Proper Acoustic Measurement\nUsed Smaart to measure room acoustics before finalizing DSP tuning. Discovered nasty room mode at 180Hz. Parametric EQ notch fixed it. Speech intelligibility: 'acceptable' → 'excellent.' Always measure!"),
        
        callout("✅", "DO: Simplify User Interface\nInitial control panel had 25 buttons. Presenters intimidated. Reduced to 8 buttons. User satisfaction: 60% → 95%. Less is more."),
        
        callout("❌", "DON'T: Skimp on Network Infrastructure\nOriginal spec used unmanaged switches (save $1,500). Multicast storms crashed network during testing. Upgraded to managed switches with IGMP snooping. Cost more but saved the project."),
        
        callout("❌", "DON'T: Forget About Training\nDelivered system but didn't schedule formal training. First event was chaos. Came back for 4-hour training session. Should have done it from day one."),
        
        callout("❌", "DON'T: Overlook Cable Management\nInitial rack wiring was messy. Troubleshooting 6 months later took 3× longer. Re-did racks with proper labeling. Future maintenance became trivial."),
        
        callout("❌", "DON'T: Ignore Life Safety Integration\nFire marshal flagged emergency paging not loud enough during max PA volume. Had to add dedicated ceiling speakers for life safety. Should have verified code compliance earlier."),
        
        divider(),
        heading(2, "🎓 Congratulations - You're Now a Systems Designer!"),
        
        callout("🏆", "COURSE COMPLETE!\nYou've journeyed from a simple mic-to-speaker connection to designing a complete enterprise audio system with:\n\n✅ Wireless microphone systems\n✅ Digital Signal Processing (DSP)\n✅ Acoustic Echo Cancellation (AEC)\n✅ Dante networked audio distribution\n✅ Multi-zone routing and control\n✅ Recording and streaming integration\n✅ Video conferencing systems\n✅ Emergency life safety compliance\n✅ User-friendly control interfaces"),
        
        divider(),
        heading(2, "🚀 What's Next?"),
        
        heading(3, "📚 Deepen Your Knowledge"),
        bulleted_list_item("Get Dante Level 1-3 Certification (Audinate)"),
        bulleted_list_item("Learn Q-SYS or Biamp programming"),
        bulleted_list_item("Study room acoustics (Acoustic Fields, Master Handbook)"),
        bulleted_list_item("Get CTS (Certified Technology Specialist) credential"),
        
        heading(3, "🛠️ Get Hands-On"),
        bulleted_list_item("Buy a small Dante interface - experiment at home"),
        bulleted_list_item("Volunteer for church/school AV (real-world practice)"),
        bulleted_list_item("Shadow a professional AV integrator"),
        bulleted_list_item("Build a home studio with proper monitoring"),
        
        heading(3, "💼 Career Paths"),
        bulleted_list_item("AV Systems Integrator / Designer"),
        bulleted_list_item("Live Sound Engineer"),
        bulleted_list_item("Broadcast Audio Engineer"),
        bulleted_list_item("Corporate AV Manager"),
        bulleted_list_item("Consultant / Acoustician"),
        
        heading(3, "🌐 Join Communities"),
        bulleted_list_item("AVNation / Reddit r/livesound"),
        bulleted_list_item("Gearslutz / Sound on Sound forums"),
        bulleted_list_item("Local AVIXA / AES chapters"),
        bulleted_list_item("Dante Practitioner Facebook group"),
        
        divider(),
        callout("💙", "Thank You for Learning!\n\nAudio systems engineering is a blend of art, science, and problem-solving. You now have the foundational knowledge to understand, design, and troubleshoot professional audio installations.\n\nRemember: The best way to learn is by doing. Start small, make mistakes (in safe environments!), and never stop asking 'why does this work this way?'\n\nGood luck on your audio journey! 🎵"),
    ]
    
    success = add_blocks(page_id, blocks)
    if success:
        print(f"✅ Stage 9 page created: {page_id}")
    return page_id

# Update the main function to include all 9 stages
def main():
    """Main execution flow"""
    print("="*60)
    print("Building Audio Systems Course in Notion")
    print("="*60)
    
    # Create main overview page
    if not create_main_overview_page():
        print("❌ Failed to create main overview page")
        return
    
    # Create all stage pages
    stages = [
        create_stage_1_page,
        create_stage_2_page,
        create_stage_3_page,
        create_stage_4_page,
        create_stage_5_page,
        create_stage_6_page,
        create_stage_7_page,
        create_stage_8_page,
        create_stage_9_page,
    ]
    
    for stage_func in stages:
        page_id = stage_func(PARENT_PAGE_ID)
        if not page_id:
            print(f"❌ Failed to create {stage_func.__name__}")
        time.sleep(1)  # Rate limiting between pages
    
    print("\n" + "="*60)
    print("✅ Course rebuild complete!")
    print(f"🔗 Main page: https://www.notion.so/Audio-Systems-Course-{PARENT_PAGE_ID}")
    print("="*60)


if __name__ == "__main__":
    main()
