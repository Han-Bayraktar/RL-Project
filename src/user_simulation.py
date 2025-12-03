import numpy as np

class User:
    def __init__(self, user_id, features):
        self.user_id = user_id
        self.features = features
    
    def simulate_click(self, ad_type):
        """
        Returns True (click) or False (no click) based on user features and ad type.
        ad_type: String matching one of the interest columns (e.g., 'Teknoloji', 'Moda')
        """
        prob = 0.05
        
        if ad_type in self.features and self.features[ad_type] == 1:
            prob += 0.45 
            
        prob = min(prob, 0.8)
        
        return np.random.random() < prob

