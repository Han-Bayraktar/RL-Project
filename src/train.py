import numpy as np
import matplotlib.pyplot as plt
from src.environment import AdRecommendationEnv
from src.agent import QLearningAgent

def train(n_episodes=10000):
    env = AdRecommendationEnv()
    agent = QLearningAgent(n_actions=env.action_space.n)
    
    rewards = []
    ctr_history = []
    window_size = 100
    
    print("Starting training...")
    
    for episode in range(n_episodes):
        state, _ = env.reset()
        
        action = agent.choose_action(state)
        
        next_state, reward, terminated, truncated, info = env.step(action)
        
        agent.learn(state, action, reward, next_state)
        
        rewards.append(reward)
        
        if (episode + 1) % window_size == 0:
            avg_reward = np.mean(rewards[-window_size:])
            ctr_history.append(avg_reward)
            print(f"Episode {episode+1}/{n_episodes} - CTR: {avg_reward:.2f} - Epsilon: {agent.epsilon:.2f}")
            
    plt.figure(figsize=(10, 6))
    plt.plot(range(0, n_episodes, window_size), ctr_history)
    plt.xlabel('Episodes')
    plt.ylabel('Click Through Rate (CTR)')
    plt.title('RL Agent Training Progress')
    plt.grid(True)
    plt.savefig('ctr_plot.png')
    print("Training complete. Plot saved to ctr_plot.png")

if __name__ == "__main__":
    train()
