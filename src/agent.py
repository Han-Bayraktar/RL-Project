import numpy as np
import random

class QLearningAgent:
    def __init__(self, n_actions, learning_rate=0.1, discount_factor=0.9, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.01, lr_decay=0.99995):
        self.q_table = {} 
        self.lr = learning_rate
        self.min_lr = 0.001
        self.lr_decay = lr_decay
        self.gamma = discount_factor
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        self.n_actions = n_actions

    def get_q_values(self, state):
        state_key = tuple(state.astype(int))
        if state_key not in self.q_table:
            self.q_table[state_key] = np.zeros(self.n_actions)
        return self.q_table[state_key]

    def choose_action(self, state):
        # Fallback to Epsilon-Greedy if needed, but Softmax is preferred now for stability
        if np.random.random() < self.epsilon:
            return np.random.randint(self.n_actions)
        else:
            q_values = self.get_q_values(state)
            max_q = np.max(q_values)
            actions_with_max_q = [i for i, q in enumerate(q_values) if q == max_q]
            return np.random.choice(actions_with_max_q)

    def choose_action_softmax(self, state, temperature=1.0):
        # Boltzmann Exploration
        # Higher temperature = more random, Lower = more greedy
        q_values = self.get_q_values(state)
        
        # Numerical stability (subtract max)
        exp_q = np.exp((q_values - np.max(q_values)) / temperature)
        probabilities = exp_q / np.sum(exp_q)
        
        return np.random.choice(self.n_actions, p=probabilities)

    def learn(self, state, action, reward, next_state):
        state_key = tuple(state.astype(int))
        next_state_key = tuple(next_state.astype(int))
        
        self.get_q_values(state) 
        self.get_q_values(next_state)
        
        current_q = self.q_table[state_key][action]
        max_next_q = np.max(self.q_table[next_state_key])
        
        new_q = current_q + self.lr * (reward + self.gamma * max_next_q - current_q)
        self.q_table[state_key][action] = new_q
        
        # Decay Epsilon (if using epsilon-greedy)
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
            
        # Decay Learning Rate
        if self.lr > self.min_lr:
            self.lr *= self.lr_decay

