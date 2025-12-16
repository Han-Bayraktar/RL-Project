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

    def apply_decay(self, user_id, history_limit=50):
        """
        Removes tags that haven't been reinforced by recent interactions.
        1. Get current tags.
        2. Get last N search terms.
        3. Keep tag only if a related keyword appears in recent history.
        """
        current_tags = self.get_user_tags(user_id)
        if not current_tags:
            return

        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # valid_tags = set()
        # It's more efficient to fetch history once
        try:
             query = "SELECT TOP ? search_term FROM UserHistory WHERE user_id = ? AND action_type = 'Search' ORDER BY timestamp DESC"
             cursor.execute(query, (history_limit, user_id))
             recent_searches = [row[0].lower() for row in cursor.fetchall()]
        except:
             conn.close()
             return

        tags_to_keep = []
        
        # Reverse map for easier lookup: Tag -> [keywords]
        tag_keywords = {}
        for k, v in self.keyword_map.items():
            if v not in tag_keywords:
                tag_keywords[v] = []
            tag_keywords[v].append(k)

        for tag in current_tags:
            # Check if this tag is supported by any recent search
            is_supported = False
            related_keywords = tag_keywords.get(tag, [])
            
            for term in recent_searches:
                for keyword in related_keywords:
                    if keyword in term:
                        is_supported = True
                        break
                if is_supported:
                    break
            
            if is_supported:
                tags_to_keep.append(tag)
            # else:
            #    print(f"Tag decayed for User {user_id}: {tag}")
        
        # Calculate removed tags
        removed_tags = list(set(current_tags) - set(tags_to_keep))

        # If changes needed, update DB
        if removed_tags:
            new_tags_str = ",".join(tags_to_keep)
            try:
                cursor.execute("UPDATE Users SET Etiketler = ? WHERE user_id = ?", (new_tags_str, user_id))
                conn.commit()
            except Exception as e:
                print(f"Error updating tags: {e}")
        
        conn.close()
        return removed_tags
