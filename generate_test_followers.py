"""
Generate test follower data to demonstrate pagination with 2000+ followers
This creates realistic test data based on the actual API structure
"""
import pickle
import random
from datetime import datetime

def generate_test_followers(num_followers=2000):
    """Generate test follower data"""
    followers = {}
    
    for i in range(num_followers):
        # Generate random address
        user_addr = f"0x{random.randint(0, 16**40):040x}"
        
        # Generate realistic values
        equity = random.uniform(500, 10000000)
        all_time_pnl = random.uniform(-equity * 0.5, equity * 2)
        current_pnl = random.uniform(-equity * 0.2, equity * 0.5)
        days = random.randint(1, 1000)
        
        follower = {
            'user': user_addr,
            'vaultEquity': str(equity),
            'allTimePnl': str(all_time_pnl),
            'pnl': str(current_pnl),
            'daysFollowing': days
        }
        
        followers[user_addr] = follower
    
    # Save to cache file
    with open('followers_cache.pkl', 'wb') as f:
        pickle.dump(followers, f)
    
    print(f"✅ Generated {num_followers} test followers")
    print(f"💾 Saved to followers_cache.pkl")
    return followers

if __name__ == "__main__":
    followers = generate_test_followers(2000)
    print(f"\n📊 Sample follower:")
    sample = list(followers.values())[0]
    for key, value in sample.items():
        print(f"  {key}: {value}")
