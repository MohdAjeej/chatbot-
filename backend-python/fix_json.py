import json

# Read the file
with open('app/data/manual_knowledge.json', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix: Remove the extra closing bracket and comma issues
# The file should end with ] only once
content = content.strip()

# Find the last valid ] and keep only content before that + our new entries
try:
    # Try to parse as JSON first to see structure
    data = json.loads(content)
    print(f"✅ JSON is already valid! Total entries: {len(data)}")
except json.JSONDecodeError as e:
    print(f"❌ JSON Error: {e}")
    print("Attempting to fix...")
    
    # Manual fix: find where the original array ends
    # and merge with blog entries
    
    # Read original content
    with open('app/data/manual_knowledge.json', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Find where to insert blog entries (before the last ])
    new_content = []
    found_end = False
    blog_entries_added = False
    
    for i, line in enumerate(lines):
        # If we reach the closing ] of the main array and haven't added blogs yet
        if line.strip() == ']' and not found_end:
            # Don't add this ] yet, we'll add blog entries first
            found_end = True
            # Check if previous line needs a comma
            if new_content and not new_content[-1].rstrip().endswith(','):
                # Last entry needs a comma before our blog entries
                new_content[-1] = new_content[-1].rstrip() + ',\n'
            continue
        
        # Skip duplicate closing brackets after first one
        if found_end:
            continue
            
        new_content.append(line)
    
    # Write back
    with open('app/data/manual_knowledge.json', 'w', encoding='utf-8') as f:
        f.writelines(new_content)
    
    # Now append blog entries properly
    with open('app/data/manual_knowledge.json', 'a', encoding='utf-8') as f:
        f.write('''  {
    "id": "blog-aromatherapy-guide",
    "topic": "Aromatherapy Guide Blog",
    "keywords": ["aromatherapy", "blog", "articles", "essential oils", "roll on", "breathe pure"],
    "content": "Read our comprehensive Aromatherapy Guide blog. Visit https://ihp.ind.in blog section.",
    "image": null
  },
  {
    "id": "blog-himalayan-honey-guide",
    "topic": "Himalayan Honey Guide Blog",
    "keywords": ["himalayan honey", "honey blog", "natural honey", "raw honey"],
    "content": "Discover Himalayan Honey in our Ultimate Guide blog at https://ihp.ind.in",
    "image": null
  },
  {
    "id": "blog-stevia-vs-sugar",
    "topic": "Stevia vs Sugar Blog",
    "keywords": ["stevia", "sugar", "stevia vs sugar", "natural sweetener", "blog"],
    "content": "Compare Stevia vs Sugar in our blog at https://ihp.ind.in",
    "image": null
  },
  {
    "id": "blog-aloe-vera-juice",
    "topic": "Aloe Vera Juice Guide Blog",
    "keywords": ["aloe vera", "aloe vera juice", "blog", "wellness drink"],
    "content": "Learn about Aloe Vera Juice at https://ihp.ind.in blog section.",
    "image": null
  },
  {
    "id": "blog-plant-based-living",
    "topic": "Plant-Based Living Guide Blog",
    "keywords": ["plant based", "plant based living", "natural wellness", "blog"],
    "content": "Explore Plant-Based Living guide at https://ihp.ind.in blog.",
    "image": null
  },
  {
    "id": "blog-morning-routine",
    "topic": "Healthy Morning Routine Blog",
    "keywords": ["morning routine", "healthy habits", "blog", "daily routine"],
    "content": "Create healthy morning routines. Read at https://ihp.ind.in blog.",
    "image": null
  },
  {
    "id": "blog-reduce-sugar",
    "topic": "Reduce Sugar Intake Blog",
    "keywords": ["reduce sugar", "sugar intake", "blog", "sugar alternatives"],
    "content": "Reduce sugar naturally. Guide at https://ihp.ind.in blog.",
    "image": null
  },
  {
    "id": "blog-birthday-gift-hamper",
    "topic": "Birthday Wellness Gift Hamper Blog",
    "keywords": ["birthday gift", "wellness gift", "gift hamper", "blog"],
    "content": "OJAS Birthday Wellness Gift Hamper at https://ihp.ind.in blog.",
    "image": null
  },
  {
    "id": "blog-valentines-gift-hamper",
    "topic": "Valentine's Wellness Gift Hamper Blog",
    "keywords": ["valentine gift", "valentines day", "gift hamper", "blog"],
    "content": "Valentine's gifting ideas at https://ihp.ind.in blog.",
    "image": null
  },
  {
    "id": "blog-karwa-chauth-gift",
    "topic": "Karwa Chauth Wellness Gift Hamper Blog",
    "keywords": ["karwa chauth", "karwa chauth gift", "festive gift", "blog"],
    "content": "Karwa Chauth gifts at https://ihp.ind.in blog.",
    "image": null
  },
  {
    "id": "blog-diwali-gift-hamper",
    "topic": "Diwali Wellness Gift Hamper Blog",
    "keywords": ["diwali", "diwali gift", "festive gift", "blog", "corporate gifting"],
    "content": "Diwali gifting guide at https://ihp.ind.in blog.",
    "image": null
  }
]
''')
    
    print("✅ Fixed and added blog entries!")
    
    # Verify
    with open('app/data/manual_knowledge.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
        print(f"✅ Verified! Total entries: {len(data)}")
