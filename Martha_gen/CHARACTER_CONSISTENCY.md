# Character Consistency System for AI Image Generation

## The Problem
AI image models generate different-looking people each time because they don't have a consistent "memory" of the character.

## Solutions

### 1. SEED NUMBER (Basic Consistency)
- Use the same random seed for generations
- Pro: Free, works with all models
- Con: Still varies between models, limited consistency

### 2. REFERENCE IMAGE (Best for Replicate)
- Upload a base image of the character
- Use it as reference for all generations
- Pro: Strong consistency
- Con: Requires initial character creation

### 3. DETAILED PROMPT TEMPLATE (Essential)
- Include exact physical descriptions
- Same features every time
- Pro: Works with all models
- Con: Need very detailed description

### 4. LORA / CUSTOM MODEL (Advanced)
- Train a custom model on character images
- Pro: Best consistency
- Con: Expensive, technical

## Recommended Approach for Nour 2amar

### Step 1: Create Base Character Images
```bash
# Generate 5-10 base images with different outfits/settings
# Save these as "reference images"
```

### Step 2: Use Reference Image Feature
```python
# In Replicate API, use 'image' parameter with reference URL
input_data = {
    'prompt': 'same woman wearing yoga outfit...',
    'image': 'https://your-reference-image.jpg',  # <-- KEY!
    'strength': 0.7  # How much to follow reference
}
```

### Step 3: Consistent Prompt Structure
```
"Portrait of NOUR, [AGE]-year-old Egyptian woman, [SPECIFIC FEATURES], 
wearing [OUTFIT], at [LOCATION], same face as reference, 
consistent features, photorealistic, 8k"
```

### Step 4: Character Seed (Optional)
```python
import random
# Generate once, save forever
CHARACTER_SEED = 123456  # Fixed seed for consistency
```

## Implementation in Our System

### Database Table for Consistency
```sql
CREATE TABLE character_references (
    id INTEGER PRIMARY KEY,
    character_id TEXT,
    reference_image_url TEXT,
    description TEXT,
    seed INTEGER,
    created_at TIMESTAMP
);
```

### Features to Add
1. Reference image upload/management
2. Seed number storage
3. "Same character" mode toggle
4. Consistency strength slider
5. Character gallery (multiple refs)

## Model-Specific Notes

### FLUX Models
- Good at following detailed prompts
- Supports reference images via IP-Adapter
- Seed helps but not perfect

### Imagen 4
- Excellent at photorealism
- Character consistency is good with detailed prompts
- No reference image feature yet

### SDXL with ControlNet
- Best for character consistency
- Requires ControlNet setup
- Most technical option

## Quick Win: Consistency Prompt Template

Replace generic prompts with:

```
"Professional photo of NOUR 2AMAR, exactly the same woman from reference, 
26 years old, Egyptian, long dark brown wavy hair, hazel brown eyes, 
slim athletic build, defined cheekbones, warm smile, 
wearing [outfit], at [location], same face, consistent features, 
photorealistic, 8k, Instagram aesthetic"
```

Key phrases:
- "exactly the same woman from reference"
- "same face, consistent features"
- Detailed physical description every time
