import gymnasium as gym
from gymnasium import spaces
import pandas as pd
import numpy as np
from src.user_simulation import User

class AdRecommendationEnv(gym.Env):
    def __init__(self, users_csv='data/processed_users.csv'):
        super(AdRecommendationEnv, self).__init__()
        
        try:
            self.users_df = pd.read_csv(users_csv)
        except FileNotFoundError:
            raise FileNotFoundError(f"Could not find {users_csv}. Please run data_generator.py first.")
            
        self.n_users = len(self.users_df)
        
        non_interest_cols = ['id', 'user_id', 'yas_araligi', 'cinsiyet', 'ilgi_alanlari', 'butce', 'cihaz', 
                             'platform', 'ilk_filtre', 'indirim_duyarliligi', 'yenilikcilik', 'risk_toleransi', 
                             'etkilenme_kaynagi', 'reklam_tepkisi', 'odul_tipi', 'gecikmis_odul', 'durtusellik', 
                             'aktif_saat', 'icerik_tipi']
        
        self.interest_cols = [col for col in self.users_df.columns if col not in non_interest_cols]
        self.n_interests = len(self.interest_cols)
        
        print(f"Environment initialized with {self.n_interests} ad types: {self.interest_cols}")
        
        self.action_space = spaces.Discrete(self.n_interests)
        
        self.observation_space = spaces.Box(low=0, high=1, shape=(self.n_interests,), dtype=np.float32)
        
        self.current_user = None
        
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        
        user_idx = np.random.randint(0, self.n_users)
        user_data = self.users_df.iloc[user_idx]
        self.current_user = User(user_data['user_id'], user_data)
        
        state = np.array([self.current_user.features[col] for col in self.interest_cols], dtype=np.float32)
        
        return state, {}

    def step(self, action):
        ad_type = self.interest_cols[action]
        
        clicked = self.current_user.simulate_click(ad_type)
        
        reward = 1 if clicked else 0
        
        terminated = True 
        truncated = False
        
        info = {'clicked': clicked, 'ad_type': ad_type}
        
        return self.observation_space.sample(), reward, terminated, truncated, info

