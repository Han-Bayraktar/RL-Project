import gymnasium as gym
from gymnasium import spaces
import pandas as pd
import numpy as np
from src.db_manager import DBManager
from src.tag_manager import TagManager
from src.user_simulation import User

class AdRecommendationEnv(gym.Env):
    def __init__(self):
        super(AdRecommendationEnv, self).__init__()
        
        self.db = DBManager()
        self.tag_manager = TagManager()
        
        # Load Ad Inventory from MSSQL
        self.ad_inventory = self._load_ad_inventory()
        self.action_space = spaces.Discrete(len(self.ad_inventory))
        
        # Load All Possible Tags to define Observation Space
        self.all_tags = self._load_all_tags()
        self.n_tags = len(self.all_tags)
        self.tag_to_idx = {tag: i for i, tag in enumerate(self.all_tags)}
        
        print(f"Env Initialized: {len(self.ad_inventory)} Actions, {self.n_tags} Tags (Observation Dim)")
        
        # Observation Space: Binary vector for each tag
        self.observation_space = spaces.Box(low=0, high=1, shape=(self.n_tags,), dtype=np.float32)
        
        self.current_user_id = None
        self.current_user_tags = []

    def _load_ad_inventory(self):
        conn = self.db.get_connection()
        ads = []
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, ad_type, target_tags FROM Reklamlar")
            for row in cursor.fetchall():
                ads.append({'id': row[0], 'ad_type': row[1], 'target_tags': row[2]})
            conn.close()
        return ads

    def _load_all_tags(self):
        # Combine tags from Users and Reklamlar to get full universe
        conn = self.db.get_connection()
        tags = set()
        if conn:
            cursor = conn.cursor()
            # From Ads
            cursor.execute("SELECT target_tags FROM Reklamlar")
            for row in cursor.fetchall():
                if row[0]:
                    for t in row[0].split(','):
                        tags.add(t.strip())
            # From Interest Pools (Hardcoded in Generator, but we can query Users too)
            cursor.execute("SELECT Etiketler FROM Users")
            for row in cursor.fetchall():
                if row[0]: # Sample first 100 to avoid huge scan if big, but 1000 is fine
                    for t in row[0].split(','):
                        tags.add(t.strip())
            conn.close()
        return sorted(list(tags))

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        
        # Pick random user id for a SESSION
        self.current_user_id = np.random.randint(1, 1001) # IDs 1 to 1000
        
        # Get current tags from DB
        self.current_user_tags = self.tag_manager.get_user_tags(self.current_user_id)
        
        # Reset Session State
        self.step_count = 0
        self.last_ad_type = None
        self.consecutive_count = 0
        
        return self._get_observation(), {}

    def _get_observation(self):
        obs = np.zeros(self.n_tags, dtype=np.float32)
        for tag in self.current_user_tags:
            if tag in self.tag_to_idx:
                obs[self.tag_to_idx[tag]] = 1.0
        return obs

    def step(self, action):
        self.step_count += 1
        
        ad = self.ad_inventory[action]
        ad_type = ad['ad_type']
        
        # --- 1. Habituation Logic (Dopamine Decay) ---
        if ad_type == self.last_ad_type:
            self.consecutive_count += 1
        else:
            self.consecutive_count = 1
        self.last_ad_type = ad_type
        
        # Calculate Reward Multiplier due to Boredom
        # 1st: 1.0, 2nd: 0.8, 3rd+: 0.2
        reward_multiplier = 1.0
        if self.consecutive_count == 2:
            reward_multiplier = 0.8
        elif self.consecutive_count >= 3:
            reward_multiplier = 0.2
            
        # --- 2. User Simulation ---
        # Check if ad target tags match user tags
        clicked = False
        match_score = 0
        ad_targets = ad['target_tags'].split(',')
        for t in ad_targets:
            if t in self.current_user_tags:
                match_score += 1
        
        # Probability based on match
        prob = 0.05 + (match_score * 0.3)
        prob = min(prob, 0.90)
        
        if np.random.random() < prob:
            clicked = True
        
        # --- 3. Tag Updates & History ---
        search_term = self._simulate_search_term()
        new_tag = None
        if search_term:
            self._log_history(self.current_user_id, search_term, 'Search')
            new_tag = self.tag_manager.process_interaction(self.current_user_id, search_term)
            if new_tag and new_tag not in self.current_user_tags:
                 self.current_user_tags.append(new_tag)
                 
        # Apply Decay Logic (verify tags are still valid based on history)
        # Only checking periodically (e.g., 10% chance) to avoid heavy DB load every step
        removed_tags = []
        if np.random.random() < 0.10: 
            removed_tags = self.tag_manager.apply_decay(self.current_user_id)
            if removed_tags:
                # Refresh tags after decay
                self.current_user_tags = self.tag_manager.get_user_tags(self.current_user_id)

        if clicked:
             self._log_history(self.current_user_id, f"Clicked Ad: {ad_type}", 'Click')

        # --- 4. Reward Calculation (Dopamine + Loss Aversion) ---
        reward = 0.0
        
        if clicked:
            # Positive Dopamine = 1.0 * Habituation Factor
            reward = 1.0 * reward_multiplier
        else:
            # Loss Aversion: "Bad" suggestions hurt more than "Good" ones help
            if match_score == 0:
                # Irrelevant Ad -> High Risk of Churn/Annoyance
                churn_prob = 0.25 # 25% chance to be "annoyed" enough to close/leave
                if np.random.random() < churn_prob:
                    reward = -2.5 # Big Penalty (Loss Aversion)
                else:
                    reward = -0.1 # Small penalty for ignored ad
            else:
                reward = -0.1 # Ignored but relevant-ish
        
        # --- 5. Termination ---
        # Episode ends after 20 steps (Session limit)
        terminated = (self.step_count >= 20)
        truncated = False
        
        info = {
            'clicked': clicked, 
            'ad_type': ad_type, 
            'consecutive': self.consecutive_count,
            'reward': reward,
            'new_tag': new_tag if (new_tag and new_tag not in self.current_user_tags[:-1 if new_tag else 0]) else None, # Simplified check
            'removed_tags': removed_tags
        }
        
        return self._get_observation(), reward, terminated, truncated, info

    def _get_user_features(self, user_id):
        # Fetch minimal needed for User class wrapper
        # We assume User class uses dictionary.
        conn = self.db.get_connection()
        features = {}
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Users WHERE id = ?", (user_id,))
            # We need column names mapping.
            # Simplified: Just need basic stuff or assume User class handles it.
            # Actually User.simulate_click uses interest_X but we changed schema.
            # We need to Adapter or update User class.
            # For now, let's just make simulate_click rely on self.current_user_tags logic above.
            pass 
            conn.close()
        return {} # Placeholder

    def _simulate_search_term(self):
        # Randomly pick a term from TagManager's dictionary
        # In reality, this would be more complex
        terms = list(self.tag_manager.keyword_map.keys())
        return np.random.choice(terms) if np.random.random() < 0.3 else None # 30% chance to search

    def _log_history(self, user_id, term, action):
        conn = self.db.get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO UserHistory (user_id, search_term, action_type) VALUES (?, ?, ?)", 
                           (user_id, term, action))
            conn.close()
