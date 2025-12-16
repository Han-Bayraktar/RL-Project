import numpy as np
import matplotlib.pyplot as plt
import time
from src.environment import AdRecommendationEnv
from src.agent import QLearningAgent

def train(n_episodes=20000):
    env = AdRecommendationEnv()
    agent = QLearningAgent(n_actions=env.action_space.n)
    
    rewards = []
    ctr_history = []
    window_size = 100
    
    print("Starting training with Softmax & LR Decay...")
    
    temperature = 2.0 # Start high for exploration
    min_temp = 0.01
    temp_decay = 0.9995

    for episode in range(n_episodes):
        state, _ = env.reset()
        
        # Use Softmax Exploration
        action = agent.choose_action_softmax(state, temperature)
        
        next_state, reward, terminated, truncated, info = env.step(action)
        
        agent.learn(state, action, reward, next_state)
        
        rewards.append(reward)
        
        # Decay Temperature (Annealing)
        if temperature > min_temp:
            temperature *= temp_decay
        
        if (episode + 1) % window_size == 0:
            avg_reward = np.mean(rewards[-window_size:])
            ctr_history.append(avg_reward)
            print(f"Episode {episode+1}/{n_episodes} - CTR: {avg_reward:.2f} - Temp: {temperature:.2f} - LR: {agent.lr:.4f}")
            
    plt.figure(figsize=(10, 6))
    plt.plot(range(0, n_episodes, window_size), ctr_history)
    plt.xlabel('Episodes')
    plt.ylabel('Click Through Rate (CTR)')
    plt.title('RL Agent Training (Softmax + LR Decay)')
    plt.grid(True)
    plt.savefig('ctr_plot.png')
    print("Training complete. Plot saved to ctr_plot.png")


# Generator for Flask App (Streaming)
def train_generator(n_episodes=20000):
    env = AdRecommendationEnv()
    # Reset Environment state
    try:
        env.reset() 
    except:
        pass # In case session setup fails initially

    agent = QLearningAgent(n_actions=env.action_space.n)
    
    rewards = []
    window_size = 100
    
    yield {'type': 'log', 'payload': "Starting training with Softmax & LR Decay..."}
    
    temperature = 2.0 
    min_temp = 0.01
    temp_decay = 0.9995

    for episode in range(n_episodes):
        state, _ = env.reset()
        
        action = agent.choose_action_softmax(state, temperature)
        
        next_state, reward, terminated, truncated, info = env.step(action)
        
        agent.learn(state, action, reward, next_state)
        
        rewards.append(reward)
        
        # Log specific events to the terminal stream
        if info.get('clicked'):
             yield {'type': 'log', 'payload': f"User {env.current_user_id} Clicked: {info['ad_type']} (Reward: {reward:.2f})"}
        
        # Log Tag Updates
        if info.get('new_tag'):
            yield {'type': 'log', 'payload': f"User {env.current_user_id}: Added tag '{info['new_tag']}'"}
        
        if info.get('removed_tags'):
            for tag in info['removed_tags']:
                yield {'type': 'log', 'payload': f"User {env.current_user_id}: Decayed/Removed tag '{tag}'"}
        
        if temperature > min_temp:
            temperature *= temp_decay
        
        if (episode + 1) % window_size == 0:
            avg_reward = np.mean(rewards[-window_size:])
            log_msg = f"Ep {episode+1}: CTR {avg_reward:.2f} | Temp {temperature:.2f} | LR {agent.lr:.4f}"
            
            # Yield both a log line AND a data point for the chart
            yield {'type': 'log', 'payload': log_msg}
            yield {'type': 'metric', 'payload': {'episode': episode+1, 'ctr': float(avg_reward)}}
            
            # Tiny sleep to allow UI to breathe, but much faster than before
            time.sleep(0.001)
            
            # User Request: Pause for 1 second every 2000 episodes to prevent browser freeze
            if (episode + 1) % 5000 == 0: # Increased to 5000 since we reduced load
                 yield {'type': 'log', 'payload': "--- Pausing for 1 second to let browser catch up ---"}
                 time.sleep(1.0)

if __name__ == "__main__":
    train()

