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
        
        self.ad_inventory = self._load_ad_inventory()
        self.action_space = spaces.Discrete(len(self.ad_inventory))
        
        self.all_tags = self._load_all_tags()
        self.n_tags = len(self.all_tags)
        self.tag_to_idx = {tag: i for i, tag in enumerate(self.all_tags)}
        
        print(f"Env Initialized: {len(self.ad_inventory)} Actions, {self.n_tags} Tags (Observation Dim)")
        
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
        conn = self.db.get_connection()
        tags = set()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT target_tags FROM Reklamlar")
            for row in cursor.fetchall():
                if row[0]:
                    for t in row[0].split(','):
                        tags.add(t.strip())
            cursor.execute("SELECT Etiketler FROM Users")
            for row in cursor.fetchall():
                if row[0]: 
                    for t in row[0].split(','):
                        tags.add(t.strip())
            conn.close()
        return sorted(list(tags))

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        
        self.current_user_id = np.random.randint(1, 1001)
        
        self.current_user_tags = self.tag_manager.get_user_tags(self.current_user_id)
        
        self.step_count = 0
        self.last_ad_type = None
        self.consecutive_count = 0
        self.current_intent_tag = None
        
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
        
        if ad_type == self.last_ad_type:
            self.consecutive_count += 1
        else:
            self.consecutive_count = 1
        self.last_ad_type = ad_type
        
        reward_multiplier = 1.0
        if self.consecutive_count == 2:
            reward_multiplier = 0.8
        elif self.consecutive_count >= 3:
            reward_multiplier = 0.2
            
        clicked = False
        match_score = 0
        ad_targets = ad['target_tags'].split(',')
        for t in ad_targets:
            if t in self.current_user_tags:
                match_score += 1
        
        prob = 0.05 + (match_score * 0.3)
        prob = min(prob, 0.90)
        
        if np.random.random() < prob:
            clicked = True
        
        search_term = self._simulate_search_term()
        new_tag = None
        if search_term:
            self._log_history(self.current_user_id, search_term, 'Search')
            new_tag = self.tag_manager.process_interaction(self.current_user_id, search_term)
            if new_tag and new_tag not in self.current_user_tags:
                 self.current_user_tags.append(new_tag)
                 
        removed_tags = self.tag_manager.apply_decay(self.current_user_id)
        if removed_tags:
            self.current_user_tags = self.tag_manager.get_user_tags(self.current_user_id)

        if clicked:
             self._log_history(self.current_user_id, f"Clicked Ad: {ad_type}", 'Click')

        reward = 0.0
        
        if clicked:
            reward = 1.0 * reward_multiplier
        else:
            if match_score == 0:
                churn_prob = 0.25
                if np.random.random() < churn_prob:
                    reward = -2.5
                else:
                    reward = -0.1
            else:
                reward = -0.1
        
        terminated = (self.step_count >= 20)
        truncated = False
        
        info = {
            'clicked': clicked, 
            'ad_type': ad_type, 
            'consecutive': self.consecutive_count,
            'reward': reward,
            'new_tag': new_tag if (new_tag and new_tag not in self.current_user_tags[:-1 if new_tag else 0]) else None,
            'removed_tags': removed_tags
        }
        
        return self._get_observation(), reward, terminated, truncated, info

    def _get_user_features(self, user_id):
        conn = self.db.get_connection()
        features = {}
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Users WHERE id = ?", (user_id,))
            pass 
            conn.close()
        return {} 

    def _simulate_search_term(self):
        
        if not hasattr(self, 'current_intent_tag') or self.current_intent_tag is None:
            if np.random.random() < 0.2:
                 all_tags = list(set(self.tag_manager.keyword_map.values()))
                 self.current_intent_tag = np.random.choice(all_tags)
            else:
                return None
        
        
        if np.random.random() < 0.8:
            keywords = [k for k, v in self.tag_manager.keyword_map.items() if v == self.current_intent_tag]
            return np.random.choice(keywords)
        else:
            self.current_intent_tag = None
            return None

    def _log_history(self, user_id, term, action):
        conn = self.db.get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO UserHistory (user_id, search_term, action_type) VALUES (?, ?, ?)", 
                           (user_id, term, action))
            conn.close()
