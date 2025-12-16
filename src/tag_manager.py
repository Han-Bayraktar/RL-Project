from src.db_manager import DBManager

class TagManager:
    def __init__(self):
        self.db = DBManager()
        
        # Rule-based mapping: Search Term -> Tag
        self.keyword_map = {
            'bebek': 'Anne/Bebek',
            'bez': 'Anne/Bebek',
            'mama': 'Anne/Bebek',
            'oyun': 'Oyun',
            'gta': 'Oyun',
            'steam': 'Oyun',
            'bitcoin': 'Finans',
            'dolar': 'Finans',
            'borsa': 'Finans',
            'moda': 'Moda',
            'kombin': 'Moda',
            'zara': 'Moda',
            'araba': 'Otomotiv',
            'bmw': 'Otomotiv',
            'suv': 'Otomotiv',
            'tatil': 'Seyahat',
            'ucak': 'Seyahat',
            'otel': 'Seyahat',
            'yemek': 'Yemek',
            'tarif': 'Yemek',
            'restoran': 'Yemek',
            'haber': 'Haber',
            'siyaset': 'Haber'
        }

    def process_interaction(self, user_id, search_term):
        """
        Analyzes search term and updates user tags.
        """
        search_term = search_term.lower()
        new_tag = None
        
        # Check against keywords
        for keyword, tag in self.keyword_map.items():
            if keyword in search_term:
                new_tag = tag
                break
        
        if new_tag:
            self.add_tag(user_id, new_tag)
            return new_tag
        return None

    def add_tag(self, user_id, new_tag):
        """Adds a tag to the user if they don't have it."""
        conn = self.db.get_connection()
        if conn:
            cursor = conn.cursor()
            try:
                # Get current tags
                cursor.execute("SELECT Etiketler FROM Users WHERE id = ?", (user_id,))
                row = cursor.fetchone()
                if row:
                    current_tags = row[0] if row[0] else ""
                    tag_list = current_tags.split(',') if current_tags else []
                    
                    if new_tag not in tag_list:
                        tag_list.append(new_tag)
                        updated_tags = ','.join(tag_list)
                        
                        cursor.execute("UPDATE Users SET Etiketler = ? WHERE id = ?", (updated_tags, user_id))
                        print(f"User {user_id}: Added tag '{new_tag}'")
            except Exception as e:
                print(f"Error adding tag: {e}")
            finally:
                cursor.close()
                conn.close()

    def get_user_tags(self, user_id):
        """Returns list of tags for a user."""
        conn = self.db.get_connection()
        tags = []
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT Etiketler FROM Users WHERE id = ?", (user_id,))
                row = cursor.fetchone()
                if row and row[0]:
                    tags = row[0].split(',')
            except Exception as e:
                print(f"Error fetching tags: {e}")
            finally:
                cursor.close()
                conn.close()
        return tags

    def decay_tags(self, user_id):
        # Placeholder for decay logic (e.g., remove tag if not used in last 100 interaction steps)
        # This would require querying UserHistory for specific tag-related keywords in the last X records.
        pass
