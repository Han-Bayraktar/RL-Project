from src.environment import AdRecommendationEnv
import numpy as np

def verify_sim():
    print("Starting Simulation Verification (50 Episodes)...")
    env = AdRecommendationEnv()
    
    total_tags_added = 0
    total_tags_decayed = 0
    
    for episode in range(50):
        obs, info = env.reset()
        user_id = env.current_user_id
        initial_tags = list(env.current_user_tags)
        
        print(f"\nEpisode {episode+1} (User {user_id}): Start Tags: {initial_tags}")
        
        added_tags = set()
        
        for step in range(20):
            action = env.action_space.sample()
            obs, reward, done, truncated, info = env.step(action)
            
            if info.get('new_tag'):
                tag = info['new_tag']
                print(f"  Step {step}: TAG ADDED -> {tag}")
                added_tags.add(tag)
                total_tags_added += 1
            
            if info.get('removed_tags'):
                for rt in info['removed_tags']:
                    print(f"  Step {step}: TAG REMOVED -> {rt}")
                    total_tags_decayed += 1

            if done:
                break
        
        final_tags = list(env.current_user_tags)
        print(f"  End Tags: {final_tags}")
        print(f"  Tags Gained this Session: {added_tags}")

    print(f"\nSimulation Complete.")
    print(f"Total Tags Added in 50 Episodes: {total_tags_added}")
    print(f"Total Tags Decayed in 50 Episodes: {total_tags_decayed}")
    
    if total_tags_decayed == 0:
        print("ALERT: No tags decayed. The decay condition might be too strict or simulation too short.")

if __name__ == "__main__":
    verify_sim()
