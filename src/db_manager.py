import pyodbc
import pandas as pd

class DBManager:
    def __init__(self, server='localhost\\SQLEXPRESS', database='User-Data', trusted_connection='yes'):
        self.server = server
        self.database = database
        self.trusted_connection = trusted_connection
        self.connection_string = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};Database={database};Trusted_Connection={trusted_connection};'
        self.master_connection_string = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};Database=master;Trusted_Connection={trusted_connection};'

    def get_connection(self, use_master=False):
        conn_str = self.master_connection_string if use_master else self.connection_string
        try:
            return pyodbc.connect(conn_str, autocommit=True)
        except pyodbc.Error as e:
            print(f"Connection Error: {e}")
            return None

    def create_database(self):
        """Creates the User-Data database if it doesn't exist."""
        conn = self.get_connection(use_master=True)
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute(f"IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = '{self.database}') CREATE DATABASE [{self.database}]")
                print(f"Database '{self.database}' check/creation successful.")
            except pyodbc.Error as e:
                print(f"Error creating database: {e}")
            finally:
                cursor.close()
                conn.close()

    def create_tables(self):
        """Creates Users, Reklamlar, and UserHistory tables."""
        conn = self.get_connection()
        if conn:
            cursor = conn.cursor()
            try:
                # Users Table
                # Columns matching user_data.csv + Etiketler
                users_sql = """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Users' AND xtype='U')
                CREATE TABLE Users (
                    id INT PRIMARY KEY,
                    yas_araligi NVARCHAR(50),
                    cinsiyet NVARCHAR(20),
                    ilgi_alanlari NVARCHAR(MAX),
                    butce NVARCHAR(50),
                    cihaz NVARCHAR(50),
                    platform NVARCHAR(50),
                    ilk_filtre NVARCHAR(50),
                    indirim_duyarliligi NVARCHAR(20),
                    yenilikcilik NVARCHAR(50),
                    risk_toleransi NVARCHAR(50),
                    etkilenme_kaynagi NVARCHAR(50),
                    reklam_tepkisi NVARCHAR(50),
                    odul_tipi NVARCHAR(50),
                    gecikmis_odul NVARCHAR(50),
                    durtusellik NVARCHAR(20),
                    aktif_saat NVARCHAR(50),
                    icerik_tipi NVARCHAR(50),
                    Etiketler NVARCHAR(MAX) -- Dynamic tags for RL
                )
                """
                cursor.execute(users_sql)

                # Reklamlar Table
                reklamlar_sql = """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Reklamlar' AND xtype='U')
                CREATE TABLE Reklamlar (
                    id INT PRIMARY KEY IDENTITY(1,1),
                    ad_type NVARCHAR(100), -- Matches interest category
                    target_tags NVARCHAR(MAX), -- Tags this ad targets (e.g., 'Ebeveyn,Technology')
                    content NVARCHAR(255) -- Description
                )
                """
                cursor.execute(reklamlar_sql)

                # UserHistory Table
                history_sql = """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='UserHistory' AND xtype='U')
                CREATE TABLE UserHistory (
                    id INT PRIMARY KEY IDENTITY(1,1),
                    user_id INT,
                    search_term NVARCHAR(255),
                    action_type NVARCHAR(50), -- 'Search', 'Click', 'View'
                    timestamp DATETIME DEFAULT GETDATE(),
                    FOREIGN KEY (user_id) REFERENCES Users(id)
                )
                """
                cursor.execute(history_sql)

                print("Tables created successfully.")
            except pyodbc.Error as e:
                print(f"Error creating tables: {e}")
            finally:
                cursor.close()
                conn.close()

    def insert_users(self, df):
        """Bulk inserts users from a DataFrame."""
        conn = self.get_connection()
        if conn:
            cursor = conn.cursor()
            try:
                # Truncate table first for clean slate (optional, but good for dev)
                # Must truncate child table (UserHistory) first due to FK constraint
                cursor.execute("TRUNCATE TABLE UserHistory")
                cursor.execute("DELETE FROM Users") # DELETE is safer sometimes with constraints if truncate still fails, but truncate child first usually works. Let's use DELETE to be safe or Truncate both.
                # Actually, TRUNCATE is faster and resets identity.
                # cursor.execute("DBCC CHECKIDENT ('Users', RESEED, 0)") # Not needed for non-identity PK
                # Let's stick to TRUNCATE but correct order.
                # cursor.execute("TRUNCATE TABLE Users") -> Still might fail if FK exists and not disabled.
                # So usually: DELETE FROM UserHistory; DELETE FROM Users;
                cursor.execute("DELETE FROM UserHistory")
                cursor.execute("DELETE FROM Users") 
                
                for index, row in df.iterrows():
                    # Handle None/NaN values safely
                    row = row.fillna('')
                    
                    # Prepare Etiketler: Start with empty or derived from initial interests?
                    # User said: "Örneğin kullanıcı verisinde anne/ebeveyn yazan biri zaten ebeveyn etiketine sahip olacak"
                    # We will implement logic to populate this initially later. For now, empty string or formatted interests.
                    initial_tags = row['ilgi_alanlari'].replace(';', ',') if row['ilgi_alanlari'] else ''
                    
                    params = (
                        row['user_id'], row['yas_araligi'], row['cinsiyet'], row['ilgi_alanlari'], row['butce'],
                        row['cihaz'], row['platform'], row['ilk_filtre'], row['indirim_duyarliligi'], 
                        row['yenilikcilik'], row['risk_toleransi'], row['etkilenme_kaynagi'], row['reklam_tepkisi'],
                        row['odul_tipi'], row['gecikmis_odul'], row['durtusellik'], row['aktif_saat'], 
                        row['icerik_tipi'], initial_tags
                    )
                    
                    sql = """
                    INSERT INTO Users (id, yas_araligi, cinsiyet, ilgi_alanlari, butce, cihaz, platform, ilk_filtre, 
                                       indirim_duyarliligi, yenilikcilik, risk_toleransi, etkilenme_kaynagi, reklam_tepkisi, 
                                       odul_tipi, gecikmis_odul, durtusellik, aktif_saat, icerik_tipi, Etiketler)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """
                    cursor.execute(sql, params)
                print(f"Inserted {len(df)} users.")
            except pyodbc.Error as e:
                print(f"Error inserting users: {e}")
            finally:
                cursor.close()
                conn.close()

if __name__ == "__main__":
    db = DBManager()
    db.create_database()
    db.create_tables()
