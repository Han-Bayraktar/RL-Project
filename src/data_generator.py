import pandas as pd
import numpy as np
import random
from src.db_manager import DBManager

def generate_realistic_data(n_users=1000):
    """
    Generates 1000 users with age 18+ and correlated interests.
    Inserts them into MSSQL.
    Also generates Ads in MSSQL.
    """
    db = DBManager()
    
    users = []
    
    # Define interest pools by age group (Removed Child/Teen)
    interests_young_adult = ['Teknoloji', 'Moda', 'Seyahat', 'Kariyer', 'Finans', 'Spor', 'Oyun', 'Flort', 'Egitim', 'Sanat']
    interests_adult = ['Finans', 'Ev/Dekorasyon', 'Otomotiv', 'Anne/Bebek', 'Yemek', 'Seyahat', 'Haber', 'Teknoloji', 'Saglik', 'Yazilim']
    interests_senior = ['Saglik', 'Haber', 'Yemek', 'Seyahat', 'Finans', 'Torun/Hediye', 'TV', 'Bahce', 'Siyaset']

    print("Generating 1000 realistic users (18+)...")
    
    for i in range(1000):
        # Age distribution: 18-80
        age = int(np.random.choice(
            np.concatenate([
                np.random.randint(18, 25, 200),  # Gen Z
                np.random.randint(25, 40, 400),  # Millennial
                np.random.randint(40, 60, 250),  # Gen X
                np.random.randint(60, 80, 150)   # Boomer
            ])
        ))
        
        # Determine Age Group and Interests
        if 18 <= age < 25:
            age_group = '18-24'
            pool = interests_young_adult
            possible_devices = ['Mobil', 'PC', 'Tablet']
        elif 25 <= age < 40:
            age_group = '25-39'
            pool = list(set(interests_young_adult + interests_adult)) # Mix
            possible_devices = ['Mobil', 'PC', 'Tablet']
        elif 40 <= age < 60:
            age_group = '40-59'
            pool = interests_adult
            possible_devices = ['Mobil', 'PC', 'Tablet', 'TV']
        else:
            age_group = '60+'
            pool = interests_senior
            possible_devices = ['TV', 'Tablet', 'Mobil', 'PC']

        # Pick 2-5 random interests from the pool
        user_interests = random.sample(pool, k=random.randint(2, min(5, len(pool))))
        ilgi_alanlari = ';'.join(user_interests)
        
        # Initial Tags (derived directly from interests)
        initial_tags = ','.join(user_interests)
        
        # Randomized Behavioral Columns
        row = {
            'user_id': i + 1,
            'yas_araligi': age_group,
            'cinsiyet': np.random.choice(['Erkek', 'Kadin']),
            'ilgi_alanlari': ilgi_alanlari,
            'butce': np.random.choice(['Dusuk', 'Orta', 'Yuksek'], p=[0.2, 0.5, 0.3]),
            'cihaz': np.random.choice(possible_devices),
            'platform': np.random.choice(['Instagram', 'YouTube', 'TikTok', 'Google', 'Facebook', 'LinkedIn', 'Twitter']),
            'ilk_filtre': np.random.choice(['Fiyat', 'Populerlik', 'Yeni', 'Puan']),
            'indirim_duyarliligi': np.random.choice(['Evet', 'Hayir']),
            'yenilikcilik': np.random.choice(['Yuksek', 'Orta', 'Dusuk']),
            'risk_toleransi': np.random.choice(['Yuksek', 'Orta', 'Dusuk']),
            'etkilenme_kaynagi': np.random.choice(['Arkadas', 'Influencer', 'Reklam', 'Uzman', 'Aile']),
            'reklam_tepkisi': np.random.choice(['Tiklarim', 'Gecerim', 'Incelerim', 'Kaydederim']),
            
            # Previously static columns now randomized
            'odul_tipi': np.random.choice(['Anlik', 'Birikimli', 'Rozet', 'Statu']),
            'gecikmis_odul': np.random.choice(['Evet', 'Hayir', 'Kismen']),
            'durtusellik': np.random.choice(['Yuksek', 'Orta', 'Dusuk']),
            'aktif_saat': np.random.choice(['Sabah', 'Ogle', 'Aksam', 'Gece', 'Haftasonu']),
            'icerik_tipi': np.random.choice(['Video', 'Gorsel', 'Metin', 'Karisik'])
        }
        users.append(row)

    df_users = pd.DataFrame(users)
    
    # Insert users into DB
    print("Inserting users into MSSQL...")
    db.insert_users(df_users)
    
    # Generate Ads
    print("Generating Ads...")
    generate_ads(db)

def generate_ads(db):
    """
    Populates the Reklamlar table with 125 diverse ads.
    """
    categories = [
        'Teknoloji', 'Moda', 'Seyahat', 'Finans', 'Otomotiv', 
        'Anne/Bebek', 'Saglik', 'Haber', 'Yemek', 'Oyun', 
        'Spor', 'Egitim', 'Sanat', 'Ev/Dekorasyon', 'Yazilim'
    ]
    
    ad_inventory = []
    
    # 1. Generate base ads for each category
    for cat in categories:
        # Create ~8-9 ads per category to reach ~125
        templates = [
            f"En Yeni {cat} Urunleri", 
            f"{cat} Firsatlari", 
            f"Premium {cat} Hizmeti",
            f"Haftanin {cat} Onerisi",
            f"Indirimli {cat} Paketi",
            f"Ozel {cat} Koleksiyonu",
            f"{cat} Dunyasina Giris",
            f"Profesyonel {cat} Ekipmanlari",
            f"{cat} Tutkunlari Icin"
        ]
        
        for tmpl in templates:
            ad_inventory.append({
                'ad_type': cat,
                'target_tags': f"{cat},Genel", # Basic targeting
                'content': tmpl
            })
            
    # Add some cross-category complex ads to reach exactly 125 or add variety
    extras = [
        {'ad_type': 'Teknoloji', 'target_tags': 'Teknoloji,Oyun,Yazilim', 'content': 'Gaming Laptop Indirimi'},
        {'ad_type': 'Seyahat', 'target_tags': 'Seyahat,Finans', 'content': 'Mil Kazandiran Kredi Karti'},
        {'ad_type': 'Anne/Bebek', 'target_tags': 'Anne/Bebek,Saglik', 'content': 'Organik Bebek Bakim Seti'},
        {'ad_type': 'Spor', 'target_tags': 'Spor,Saglik,Diyet', 'content': 'Protein Tozu Kampanyasi'},
        {'ad_type': 'Ev/Dekorasyon', 'target_tags': 'Ev/Dekorasyon,Teknoloji', 'content': 'Akilli Ev Sistemleri'}
    ]
    ad_inventory.extend(extras)
    
    # Trim or ensure we have at least 125
    if len(ad_inventory) > 125:
        ad_inventory = ad_inventory[:125]
    
    conn = db.get_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("TRUNCATE TABLE Reklamlar")
            for ad in ad_inventory:
                sql = "INSERT INTO Reklamlar (ad_type, target_tags, content) VALUES (?, ?, ?)"
                cursor.execute(sql, (ad['ad_type'], ad['target_tags'], ad['content']))
            print(f"Inserted {len(ad_inventory)} ads.")
        except Exception as e:
            print(f"Error inserting ads: {e}")
        finally:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    generate_realistic_data()
