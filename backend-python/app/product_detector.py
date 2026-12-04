"""
Automatic product interest and query intent detection
Based on actual IHP product knowledge base
"""

import re

# All products from manual_knowledge.json
PRODUCTS = {
    "kesar-honey": ["kesar", "saffron honey", "kesar honey"],
    "jamun-honey": ["jamun", "jamun honey", "black plum"],
    "acacia-honey": ["acacia", "acacia honey"],
    "ajwain-honey": ["ajwain", "ajwain honey", "carom seed"],
    "fennel-honey": ["fennel", "fennel honey", "saunf"],
    "multiflora-honey": ["multiflora", "multi flora", "wildflower honey", "forest honey"],
    
    "immunity-booster": ["immunity", "immunity booster", "immune system"],
    
    "breathe-pure-men": ["breathe pure men", "breathe pure for men", "aromatherapy men", "aroma men"],
    "breathe-pure-women": ["breathe pure women", "breathe pure for women", "aromatherapy women", "aroma women"],
    
    "aloe-vera-juice": ["aloe vera", "aloe vera juice"],
    "stevia-powder": ["stevia", "stevia powder", "sugar alternative"],
    
    # Gift hampers
    "wellness-gift-hamper": ["wellness hamper", "gift hamper", "wellness gift"],
    "token-of-love": ["token of love", "romantic gift"],
    "deluxe-wellness-hamper": ["deluxe hamper", "deluxe wellness"],
    "festive-cashew-honey-caddy": ["festive gift", "cashew honey caddy"],
    "honey-variety-basket": ["honey variety", "honey basket", "honey sampler"],
    "honey-gift-box": ["honey gift box", "honey box"],
    "sweetness-of-himalayas": ["sweetness of himalayas", "himalayan gift"],
    
    # General categories
    "himalayan-honey": ["himalayan honey", "honey"],
    "aromatherapy": ["aromatherapy", "essential oils", "roll on"],
    "wellness-products": ["wellness products", "wellness"],
    "gift-hampers": ["gift hamper", "hamper", "gift set"],
    
    # Specific ingredients
    "ashwagandha": ["ashwagandha", "withania"],
    "ginger": ["ginger", "adrak"],
    "turmeric": ["turmeric", "haldi"],
    "cinnamon": ["cinnamon", "dalchini"],
    "lavender": ["lavender"],
    "rose": ["rose", "gulab"],
    "sandalwood": ["sandalwood", "chandan"],
    "oud": ["oud"],
    "peppermint": ["peppermint"],
    "eucalyptus": ["eucalyptus"],
}

# Query intent patterns
QUERY_TYPES = {
    "price": [
        "price", "cost", "kitna", "kitne ka", "rate", "how much", 
        "mrp", "paisa", "rupees", "rs", "₹"
    ],
    "availability": [
        "available", "stock", "mil jayega", "kahan milega", "where can i buy",
        "in stock", "out of stock", "delivery", "ship"
    ],
    "benefits": [
        "benefit", "fayde", "good for", "help", "kaise", "kya hota hai",
        "use", "uses", "effect", "properties", "what does it do"
    ],
    "purchase": [
        "buy", "order", "purchase", "kharidna", "lena hai", "chahiye",
        "kaise kharidu", "how to buy", "place order", "cart", "checkout"
    ],
    "comparison": [
        "compare", "difference", "better", "vs", "or", "which one",
        "best", "comparison", "versus"
    ],
    "ingredients": [
        "ingredient", "made of", "contains", "composition", "what is in",
        "kya hai isme", "contents"
    ]
}

def detect_products_and_intent(user_message: str, bot_reply: str = ""):
    """
    Analyze user message to detect:
    1. Which product(s) user is asking about
    2. What is the user's intent (price, benefits, purchase, etc.)
    
    Args:
        user_message: User's message
        bot_reply: Bot's response (optional, can be used for better detection)
    
    Returns:
        dict: {
            'products': List of detected product IDs,
            'query_type': Detected intent,
            'confidence': 'high'|'medium'|'low'
        }
    """
    message_lower = user_message.lower()
    
    # Detect products mentioned
    detected_products = []
    product_scores = {}
    
    for product_id, keywords in PRODUCTS.items():
        score = 0
        for keyword in keywords:
            if keyword in message_lower:
                # Longer keywords get higher scores (more specific)
                score = max(score, len(keyword.split()))
        
        if score > 0:
            product_scores[product_id] = score
    
    # Sort by score and take top matches
    if product_scores:
        sorted_products = sorted(product_scores.items(), key=lambda x: x[1], reverse=True)
        # Take products with top 2 scores (avoid too many generic matches)
        max_score = sorted_products[0][1]
        detected_products = [p[0] for p in sorted_products if p[1] >= max_score - 1]
    
    # Detect query type/intent
    query_type = "general"
    intent_scores = {}
    
    for intent, keywords in QUERY_TYPES.items():
        score = 0
        for keyword in keywords:
            if keyword in message_lower:
                score += 1
        if score > 0:
            intent_scores[intent] = score
    
    if intent_scores:
        # Get intent with highest score
        query_type = max(intent_scores.items(), key=lambda x: x[1])[0]
    
    # Determine confidence
    confidence = "low"
    if detected_products and query_type != "general":
        confidence = "high"
    elif detected_products or query_type != "general":
        confidence = "medium"
    
    return {
        "products": detected_products[:5],  # Max 5 products to avoid noise
        "query_type": query_type,
        "confidence": confidence
    }

def get_product_display_name(product_id: str) -> str:
    """Convert product ID to display name"""
    display_names = {
        "kesar-honey": "Kesar Honey",
        "jamun-honey": "Jamun Honey",
        "acacia-honey": "Acacia Honey",
        "ajwain-honey": "Ajwain Honey",
        "fennel-honey": "Fennel Honey",
        "multiflora-honey": "Multiflora Honey",
        "immunity-booster": "Immunity Booster",
        "breathe-pure-men": "Breathe Pure (Men)",
        "breathe-pure-women": "Breathe Pure (Women)",
        "aloe-vera-juice": "Aloe Vera Juice",
        "stevia-powder": "Stevia Powder",
        "wellness-gift-hamper": "Wellness Gift Hamper",
        "token-of-love": "Token of Love Gift Box",
        "deluxe-wellness-hamper": "Deluxe Wellness Hamper",
        "himalayan-honey": "Himalayan Honey",
        "aromatherapy": "Aromatherapy Products",
        "wellness-products": "Wellness Products",
        "gift-hampers": "Gift Hampers"
    }
    return display_names.get(product_id, product_id.replace("-", " ").title())

# Test function
if __name__ == "__main__":
    # Test cases
    test_messages = [
        "Tell me about Kesar Honey",
        "What is the price of Immunity Booster?",
        "I want to buy Breathe Pure for men",
        "What are the benefits of Ashwagandha?",
        "Is Aloe Vera Juice available?",
        "Compare Kesar and Jamun honey",
        "Show me gift hampers",
    ]
    
    print("Testing Product Detector:\n")
    for msg in test_messages:
        result = detect_products_and_intent(msg)
        print(f"Message: {msg}")
        print(f"  Products: {result['products']}")
        print(f"  Intent: {result['query_type']}")
        print(f"  Confidence: {result['confidence']}\n")
