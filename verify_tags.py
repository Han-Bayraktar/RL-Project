from src.tag_manager import TagManager
from src.db_manager import DBManager
import random

def verify_logic():
    print("Starting Tag Logic Verification...")
    tm = TagManager()
    db = DBManager()
    
    print("\n[Step 1] Creating Test User...")
    conn = db.get_connection()
    cursor = conn.cursor()
    test_user_id = 99999
    
    cursor.execute("DELETE FROM UserHistory WHERE user_id = ?", (test_user_id,))
    cursor.execute("DELETE FROM Users WHERE id = ?", (test_user_id,))
    
    cursor.execute("""
        INSERT INTO Users (id, Etiketler) 
        VALUES (?, ?)
    """, (test_user_id, ""))
    
    print(f"Test User {test_user_id} created.")
    
    print("\n[Step 2] Testing Add Logic (Rule: Immediate Addition)...")
    
    print("Action: Search 'bebek' (1st time)")
    log_search(db, test_user_id, 'bebek')
    tag = tm.process_interaction(test_user_id, 'bebek')
    print(f"Result: Tag Added? {tag}")
    assert tag == 'Anne/Bebek', "Error: Tag NOT added immediately on 1st search!"
    
    print("SUCCESS: Tag Addition Logic working correctly.")
    
    print("\n[Step 3] Testing Decay Logic (Rule: 0 matches in last 20)...")
    
    print("Action: Performing 19 unrelated searches ('haber')...")
    for i in range(19):
        log_search(db, test_user_id, 'haber')
    
    removed = tm.apply_decay(test_user_id, history_limit=20)
    print(f"Result after 19 unrelated searches: Removed {removed}")
    assert 'Anne/Bebek' not in removed, "Error: Tag removed too early!"
    
    print("Action: Performing 20th unrelated search...")
    log_search(db, test_user_id, 'haber')
    
    removed = tm.apply_decay(test_user_id, history_limit=20)
    print(f"Result after 20th unrelated search: Removed {removed}")
    assert 'Anne/Bebek' in removed, "Error: Tag NOT removed after 20 unrelated searches!"
    
    print("SUCCESS: Tag Decay Logic working correctly.")

    cursor.execute("DELETE FROM UserHistory WHERE user_id = ?", (test_user_id,))
    cursor.execute("DELETE FROM Users WHERE id = ?", (test_user_id,))
    conn.commit() 
    conn.close()
    print("\nVerification Complete with SUCCESS.")

def log_search(db, user_id, term):
    conn = db.get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO UserHistory (user_id, search_term, action_type) VALUES (?, ?, 'Search')", (user_id, term))
    c.close()
    conn.close()

if __name__ == "__main__":
    verify_logic()
