# Caption Generation System for Nour 2amar
# Bilingual: English + Arabic
# Multiple styles with auto-translation
# Topic-based captions

# Topic-specific caption templates
TOPIC_TEMPLATES = {
    'cairo': {
        'name': 'Cairo / Egypt / Location',
        'templates': [
            "Cairo mornings hit different 🌅🇪🇬",
            "Home is where the heart is ❤️ #Cairo",
            "Tagammo3 finest hour ✨",
            "Egyptian beauty, global mindset 🌍",
            "This city has my heart 🌆",
            "Proudly representing Cairo 🌟",
            "Where tradition meets modern wellness 🕌✨",
            "Cairo vibes are unmatched 🔥",
        ]
    },
    'wellness': {
        'name': 'Wellness / Self-care',
        'templates': [
            "Your journey to wellness starts with one step ✨",
            "Self-care isn't selfish, it's necessary 💕",
            "Small habits create big changes 🌱",
            "Be the energy you want to attract ✨",
            "Every sunrise is a new beginning 🌅",
            "Invest in yourself, it pays the best interest 💎",
            "Mind ✓ Body ✓ Soul ✓",
            "Wellness is a journey, not a destination 🌸",
        ]
    },
    'yoga': {
        'name': 'Yoga / Pilates / Fitness',
        'templates': [
            "Find your balance 🧘‍♀️✨",
            "Strength comes from within 💪",
            "Breathe in peace, breathe out stress 🌸",
            "Yoga is my therapy 🧘‍♀️",
            "Flexibility is the key to life 🔑",
            "Pilates body loading... 🤸‍♀️",
            "Sweat today, shine tomorrow ✨",
            "Movement is medicine 💊",
        ]
    },
    'food': {
        'name': 'Food / Healthy Eating',
        'templates': [
            "Fuel your body, feed your soul 🥗",
            "Healthy is the new sexy 💚",
            "Eat clean, feel amazing ✨",
            "Nourishment over numbers 🌱",
            "Good food = good mood 😊",
            "Healthy habits start here 🥑",
            "Your body is a temple 🏛️",
            "Clean eating, clear mind 🧠",
        ]
    },
    'model': {
        'name': 'Model / Influencer / Brand',
        'templates': [
            "Confidence level: Self-love 💕",
            "Main character energy activated ✨",
            "Unapologetically me 💁‍♀️",
            "Queen energy activated 👑",
            "Living my best life 🌟",
            "Radiating positive vibes only ✨",
            "Owning my power today 💪",
            "Authenticity is my brand ✨",
        ]
    },
    'trending': {
        'name': 'Trending / Viral',
        'templates': [
            "POV: You're living your best life ✨",
            "Tell me you're {wellness} without telling me 💁‍♀️",
            "That girl energy activated ✨",
            "Soft life era continues 🌸",
            "Main character moment ✨",
            "Not me being iconic again 💅",
            "Vibes on point today ✨",
            "Certified baddie behavior 👑",
        ]
    },
}

# General templates (fallback)
CAPTION_TEMPLATES = {
    'inspirational': [
        "Your journey to {wellness} starts with one step ✨",
        "Small habits create big changes 🌱",
        "Be the energy you want to attract ✨",
        "Every sunrise is a new beginning 🌅",
        "Invest in yourself, it pays the best interest 💎",
    ],
    'question': [
        "What's your favorite {activity}? 🌟",
        "Morning person or night owl? 🌙☀️",
        "How do you recharge? 🔋",
        "What's your wellness ritual? ✨",
        "Cairo mornings hit different, right? 🌅",
    ],
    'storytelling': [
        "This morning at {location}... ☀️",
        "Finding peace in {activity} 🧘‍♀️",
        "Another beautiful day in {city} ✨",
        "When {activity} becomes your therapy 🌸",
        "Tagammo3 vibes are unmatched 🌆",
    ],
    'educational': [
        "3 benefits of {activity}: Mind ✓ Body ✓ Soul ✓",
        "Pro tip: Start your day with {activity} ☀️",
        "Wellness isn't a destination, it's a journey 🌱",
        "Your body deserves this care 💕",
        "Health is wealth they say 💎",
    ],
    'casual_fun': [
        "Just me being me 😌✨",
        "This is my happy place 🌸",
        "Main character energy activated ✨",
        "Living my best life, one {activity} at a time 🌟",
        "Cairo girl doing Cairo things 🌆",
    ],
    'gratitude': [
        "Grateful for these moments 🙏✨",
        "Blessed to call {city} home 🌆",
        "Thankful for this journey 🌸",
        "Appreciating the little things today ✨",
        "So much to be grateful for 🙏",
    ],
    'confidence': [
        "Confidence level: Self-love 💕",
        "Unapologetically me ✨",
        "Owning my power today 💪",
        "Radiating positive vibes only ✨",
        "Queen energy activated 👑",
    ],
    'cultural': [
        "Egyptian beauty, global mindset 🌍",
        "Proudly representing {city} 🌆",
        "Where tradition meets wellness 🌸",
        "Tagammo3 finest ✨",
        "Cairo vibes are different 🔥",
    ],
}

LOCATION_REPLACEMENTS = {
    'Tagammo3': 'التجمع',
    'New Cairo': 'القاهرة الجديدة',
    'Cairo': 'القاهرة',
    'Nile corniche': 'كورنيش النيل',
    'yoga studio': 'استوديو اليوغا',
    'rooftop': 'الروف',
    'cafe': 'المقهى',
    'restaurant': 'المطعم',
}

ACTIVITY_REPLACEMENTS = {
    'yoga': 'اليوغا',
    'pilates': 'البيلاتس',
    'wellness': 'العافية',
    'fitness': 'اللياقة',
    'meditation': 'التأمل',
    'self-care': 'العناية بالنفس',
    'healthy living': 'الحياة الصحية',
}

STYLE_EMOJIS = {
    'yoga leggings': '🧘‍♀️',
    'linen pants': '🌸',
    'blazer': '✨',
    'maxi dress': '👗',
    'pilates suit': '🤸‍♀️',
}

SETTING_EMOJIS = {
    'yoga studio': '🧘‍♀️',
    'Tagammo3 rooftop': '🌆',
    'New Cairo cafe': '☕',
    'Nile corniche': '🌊',
    'healthy restaurant': '🥗',
}

def get_random_caption_style():
    """Get random caption style and template"""
    import random
    style = random.choice(list(CAPTION_TEMPLATES.keys()))
    template = random.choice(CAPTION_TEMPLATES[style])
    return style, template

def format_caption_english(template, style, setting, location='Cairo'):
    """Format English caption with variables"""
    replacements = {
        '{wellness}': 'wellness',
        '{activity}': 'wellness' if 'yoga' not in style else 'yoga',
        '{location}': location,
        '{city}': 'Cairo',
        '{setting}': setting,
    }
    
    caption = template
    for key, value in replacements.items():
        caption = caption.replace(key, value)
    
    return caption

def get_caption_by_topic(topic='general'):
    """Get a random caption based on selected topic"""
    import random
    
    if topic and topic in TOPIC_TEMPLATES:
        # Use topic-specific templates
        templates = TOPIC_TEMPLATES[topic]['templates']
        caption = random.choice(templates)
        return caption, topic
    else:
        # Use general templates with random style
        style, template = get_random_caption_style()
        caption = format_caption_english(template, 'wellness', 'Cairo', 'Cairo')
        return caption, style

def get_topic_name(topic_key):
    """Get display name for topic"""
    if topic_key in TOPIC_TEMPLATES:
        return TOPIC_TEMPLATES[topic_key]['name']
    return 'General'

# Example usage:
# caption, topic = get_caption_by_topic('wellness')
# english = format_caption_english(caption, 'yoga leggings', 'Tagammo3 rooftop', 'Cairo')
# Then translate to Arabic
