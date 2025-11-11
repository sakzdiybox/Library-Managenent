import logging
import sqlite3
import hashlib


def create_connection(db_file="Library.db"):
    try:
        conn = sqlite3.connect(db_file)
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
        return None

def create_table():
    conn = create_connection()
    if conn:
        try:
            cursor = conn.cursor()
            # """Create users tables if not already exist."""
            cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                                username TEXT UNIQUE NOT NULL,
                                email TEXT UNIQUE NOT NULL,
                                password TEXT NOT NULL,
                                usertype TEXT NOT NULL,
                                user_state BOOLEAN DEFAULT TRUE NOT NULL,
                                Borrow_limit INTEGER DEFAULT 3 )''')
            """Create books, tables if not already exist."""

            cursor.execute("""
                                CREATE TABLE IF NOT EXISTS books_info (
                                    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                                    book_title TEXT NOT NULL UNIQUE,
                                    author_name TEXT NOT NULL,
                                    year TEXT NOT NULL,
                                    genere TEXT NOT NULL,
                                    oneline_summary TEXT NOT NULL DEFAULT 'One Line Summary',
                                    coverpage_img blob DEFAULT NULL,
                                    location TEXT NOT NULL,
                                    status INTEGER DEFAULT 1,
                                    copies INTEGER  DEFAULT 1)""")
            """Create transactions tables if not already exist."""

            cursor.execute("""CREATE TABLE IF NOT EXISTS transactions (
                trans_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                book_id INTEGER,
                borrow_date TEXT,
                return_date TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(book_id) REFERENCES books(id))""")
            # Insert Default Super Admin user.
            cursor.execute("INSERT INTO users (username, email, password,usertype) VALUES (?, ?, ?, ?)",
                           ('Admin', 'Admin@Library.com', hash_password('Admin'), 'Admin'))
            # Insert Default Books to start with.
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('Don Quixote', 'Miguel de Cervantes', '1605', 'Adventure, Satire', 'An aging nobleman becomes a self-styled knight-errant, blurring fantasy and reality.',10,'Chennai'))
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('A Tale of Two Cities', 'Charles Dickens', '1859', 'Historical fiction', 'Love and sacrifice set against the turbulence of the French Revolution.',10,'Chennai'))
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('The Lord of the Rings', 'J. R. R. Tolkien', '1954', 'Epic fantasy', 'A perilous quest to destroy a ring of power that threatens Middle‑earth.',10,'Chennai'))
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('The Little Prince', 'Antoine de Saint‑Exupéry', '1943', 'Novella, Allegory', 'A pilot meets a young prince and learns about love, loss, and seeing with the heart.',10,'Chennai'))
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('Harry Potter and the Philosopher''s Stone', 'J. K. Rowling', '1997', 'Fantasy', 'An orphan discovers he is a wizard and enters a world of magic and mystery.',10,'Chennai'))
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('And Then There Were None', 'Agatha Christie', '1939', 'Mystery, Crime', 'Ten strangers on an island are accused of crimes and die one by one.',10,'Chennai'))
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('The Hobbit', 'J. R. R. Tolkien', '1937', 'Fantasy', 'A reluctant hobbit joins dwarves on a treasure quest guarded by a dragon.',10,'Chennai'))
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('The Da Vinci Code', 'Dan Brown', '2003', 'Thriller, Mystery', 'A symbologist unravels a conspiracy hidden in art, history, and secret societies.',10,'Chennai'))
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('The Alchemist', 'Paulo Coelho', '1988', 'Allegorical novel, Adventure', 'A shepherd follows omens on a journey to find his Personal Legend.',10,'Chennai'))
            cursor.execute("insert into books_info (book_title,author_name,year,genere,oneline_summary,copies,location) values (?,?,?,?,?,?,?)",
                        ('To Kill a Mockingbird', 'Harper Lee', '1960', 'Southern Gothic, Coming‑of‑age', 'A child witnesses racial injustice in a small Southern town.',10,'Chennai'))
            conn.commit()
        except sqlite3.Error as e:
            print(f"Error creating table: {e}")
        finally:
            conn.close()

# Hashing a password using SHA256
def hash_password(password: str) -> str:
    try:
        return hashlib.sha256(password.encode()).hexdigest()
    except Exception as e:
        print(f"Error hashing password: {e}")
        return None

def register_user(username: str, email: str, password: str,usertype: str) -> str:
    try:
        hashed_password = hash_password(password)
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, email, password,usertype) VALUES (?, ?, ?, ?)",
                           (username, email, hashed_password, usertype))
            conn.commit()
            conn.close()
            return "Registration successful"
        else:
            conn.close()
            return "Failed to connect to database."
    except sqlite3.IntegrityError:
        conn.close()
        return "Username or Email already exists."

    except Exception as e:
        print(f"Error during registration: {e}")
        return "An error occurred during registration."

def verify_user(username: str, password: str) -> bool:
    try:
        hashed_password = hash_password(password)
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT usertype,user_id FROM users WHERE username=? AND password=?", (username, hashed_password))
            user = cursor.fetchone()
            conn.close()
            # return user is not None
            return user
        return False
    except Exception as e:
        print(f"Error verifying user: {e}")
        return False

def getallstaffnames():
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id,username FROM users WHERE usertype=? order by username asc,user_id asc",('Staff',))
            stafflist = cursor.fetchall()
            conn.close()
            return stafflist
        return False
    except Exception as e:
        print(f"Error getallstaffnames: {e}")
        logging.error(f"Error getallstaffnames: {e}")
        return False
def getallstudentnames():
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id,username FROM users WHERE usertype=? order by username asc,user_id asc",('Student',))
            studentlist = cursor.fetchall()
            conn.close()
            return studentlist
        return False
    except Exception as e:
        print(f"Error getallstudentnames: {e}")
        logging.error(f"Error getallstudentnames: {e}")
        return False
def getallusers():
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id,username FROM users WHERE usertype<>? order by username asc,user_id asc",('Admin',))
            stafflist = cursor.fetchall()
            conn.close()
            return stafflist
        return False
    except Exception as e:
        print(f"Error getallstaffnames: {e}")
        logging.error(f"Error getallstaffnames: {e}")
        return False
def getallBusers():
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("select DISTINCT t1.user_id, t2.username from transactions t1 LEFT JOIN users t2 on t1.user_id=t2.user_id where t1.return_date is NULL and t2.usertype <>'Admin'" )
            stafflist = cursor.fetchall()
            conn.close()
            return stafflist
        return False
    except Exception as e:
        print(f"Error getallstaffnames: {e}")
        logging.error(f"Error getallstaffnames: {e}")
        return False

def update_password(username: str, new_password: str) -> bool:
    try:
        hashed_password = hash_password(new_password)
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET password=? WHERE username=?", (hashed_password, username))
            conn.commit()
            conn.close()
            return True
        return False
    except Exception as e:
        print(f"Error updating password: {e}")
        return False

def add_book(bookname,bookauthor,bookgenere,bookcopies,booklocation,bookyear):
    try:
        """Add a new book to the library."""
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("insert into books_info (book_title,author_name,genere,copies,location,year) values (?,?,?,?,?,?)",
                        (bookname.capitalize(), bookauthor.capitalize(), bookgenere.capitalize(), bookcopies, booklocation.capitalize(),bookyear,))
            conn.commit()
            return True
        return False
    except Exception as e:
        logging.error(f"Error Adding Book: {e}")
        return e

def borrow_book(user_id, book_id,type):
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            #check borrow limit 3
            cursor.execute("SELECT count(*) as borrowed FROM transactions WHERE user_id = ? and return_date is NULL", (user_id,))
            borrowed = cursor.fetchone()
            if borrowed and borrowed[0] >=3:
                if type=='Student':
                    return f"You have already borrowed : {borrowed} books, Please consider returning books to library"
                else:
                    return f"User has already borrowed : {borrowed} books, Please ask them to return books to library"
            #check if already brwed
            cursor.execute("SELECT count(*) as borrowed FROM transactions WHERE user_id = ? and book_id = ? and return_date is NULL", (user_id,book_id))
            borrowed = cursor.fetchone()
            if borrowed and borrowed[0] >=1:
                return f"You have already borrowed : {borrowed} copy of this book, Please consider returning books to library"
            #check if book there
            cursor.execute("SELECT COPIES FROM books_info WHERE book_id = ? and status=1", (book_id,))
            book = cursor.fetchone()
            if book and book[0] >= 1:
                cursor.execute("INSERT INTO transactions (user_id, book_id, borrow_date) VALUES (?, ?, date('now'))", (user_id, book_id))
                cursor.execute("UPDATE books_info SET copies=copies-1 WHERE book_id = ?", (book_id,))
                conn.commit()
                return True
            return f"Book unavailable to borrow."
        return  f"Connection to database failed."
    except Exception as e:
        print(f"Error updating password: {e}")
        return False

def delete_book(book_id):
    try:
        # """Borrow a book from the library."""
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            # check for any outstanding books issued.
            cursor.execute("SELECT count(*) as borrowed FROM transactions WHERE book_id = ? and return_date is NULL", (book_id,))
            borrowed = cursor.fetchone()
            if borrowed and borrowed[0] >=1:
                return f"This book cannot be deleted from Inventory now : {borrowed} copies yet to be received."
            else:
                cursor.execute("UPDATE books_info SET status=0 WHERE book_id = ?", (book_id,))
                conn.commit()
                return True
        return  f"Connection to database failed."
    except Exception as e:
        print(f"Error updating password: {e}")
        return False

def return_book(self, user_id, book_id):
    try:
        """Return a return book."""
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM transactions WHERE user_id = ? AND book_id = ? AND return_date IS NULL", (user_id, book_id))
            transaction = cursor.fetchone()
            if transaction:
                cursor.execute("UPDATE transactions SET return_date = date('now') WHERE trans_id = ?", (transaction[0],))
                cursor.execute("UPDATE books_info SET copies=copies+1 WHERE book_id = ?", (book_id,))
                conn.commit()
                return True
            return False
        return False
    except Exception as e:
        print(f"Error updating password: {e}")
        return False

def get_all_books(self):
    try:
        # get all books
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("select book_id,book_title,author_name,year,genere,location,copies,oneline_summary from books_info where status=1")
            books=cursor.fetchall()
            conn.close()
            return books
    except Exception as e:
        conn.close()
        logging.error(f"Error Searching Book: {e}")
        return e

def get_activebooks_title(self):
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("select book_id,book_title from books_info where status=1 order by book_title asc")
            books=cursor.fetchall()
            conn.close()
            return books
    except Exception as e:
        conn.close()
        logging.error(f"Error Searching Book: {e}")
        return e

def get_borrowedbooks_title(self,userid):
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("select t1.book_id, t2.book_title from transactions t1 LEFT JOIN books_info t2 on t1.book_id=t2.book_id where t1.return_date is NULL and t1.user_id=?", (userid,))
            books=cursor.fetchall()
            conn.close()
            return books
    except Exception as e:
        conn.close()
        logging.error(f"Error Searching Book: {e}")
        return e
def get_bookdetails(bookid):
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("select book_title,author_name,year,genere,location,copies,oneline_summary from books_info where book_id=?", (bookid,))
            books=cursor.fetchone()
            conn.close()
            return books
    except Exception as e:
        conn.close()
        logging.error(f"Error Searching Book: {e}")
        return e

def Get_all_staff(self):
    try:
        sqlquery = "SELECT DISTINCT t1.user_id, t1.username,  t1.email, t1.Borrow_limit, (SELECT COUNT(*) FROM transactions t2 WHERE t2.user_id = t1.user_id AND t2.return_date IS NULL) AS Books_Borrowed FROM users t1 LEFT JOIN transactions t2 ON t1.user_id = t2.user_id WHERE t1.usertype = 'Staff'"
        logging.info(sqlquery)
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute(sqlquery)
        return cursor.fetchall()
    except Exception as e:
        logging.info(f"Error Get_all_staff: {e}")
        return False

def Get_all_student(self):
    try:
        sqlquery = "SELECT DISTINCT t1.user_id, t1.username,  t1.email, t1.Borrow_limit, (SELECT COUNT(*) FROM transactions t2 WHERE t2.user_id = t1.user_id AND t2.return_date IS NULL) AS Books_Borrowed FROM users t1 LEFT JOIN transactions t2 ON t1.user_id = t2.user_id WHERE t1.usertype = 'Student'"
        logging.info(sqlquery)
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute(sqlquery)
        return cursor.fetchall()
    except Exception as e:
        logging.info(f"Error Get_all_student: {e}")
        return False

def Get_Books_Lent(self):
    try:
        sqlquery = ("select t1.book_id,t3.book_title,t2.username,t1.borrow_date,date(t1.borrow_date,'+7 days') as 'DueDate' FROM "
                    "transactions t1 LEFT JOIN users t2 on t1.user_id = t2.user_id JOIN books_info t3 on "
                    "t1.book_id=t3.book_id where t1.return_date is NULL order by DueDate ASC")
        logging.info(sqlquery)
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute(sqlquery)
        return cursor.fetchall()
    except Exception as e:
        logging.info(f"Error Get_all_student: {e}")
        return False

def update_book(bookname,bookauthor,bookgenere,bookcopies,booklocation,bookyear,summary,bookid):
    try:
        """update book details to the library."""
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("update books_info set book_title=?,author_name=?,genere=?,copies=?,location=?,year=?,oneline_summary=? where book_id=? ",
                        (bookname.capitalize(), bookauthor.capitalize(), bookgenere.capitalize(), bookcopies, booklocation.capitalize(),bookyear,summary,bookid,))
            conn.commit()
            return True
        return False
    except Exception as e:
        logging.error(f"Error update Book: {e}")
        return e
def convert_to_binary(filename):
    with open(filename, "rb") as f:
        return f.read()
def update_image(bookid, filepath):
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            blob = convert_to_binary(filepath)
            cursor.execute("UPDATE books_info set coverpage_img=? where book_id=?", (blob,bookid,))
            conn.commit()
            return True
    except Exception as e:
        logging.error(f"Error Update Image: {e}")
def search_books(self, searchkey):
    try:
        conn = create_connection()
        if not conn:
            raise Exception("Database connection failed.")

        cursor = conn.cursor()
        query = """
            SELECT * FROM books_info
            WHERE status=1 and (CAST(book_id AS TEXT) LIKE ? 
               OR book_title LIKE ? 
               OR author_name LIKE ? 
               OR genere LIKE ?)
        """
        key = f"%{searchkey}%"
        cursor.execute(query, (key, key, key, key))
        books = cursor.fetchall()
        conn.close()
        return books
    except Exception as e:
        print(f"Error Searching Book: {e}")
        return []

def retrieve_image(img_id):
    try:
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT coverpage_img FROM books_info WHERE book_id=?", (img_id,))
            record = cursor.fetchone()
            if record:
                conn.close()
                return record[0]
            conn.close()
            return None
        return None
    except Exception as e:
        logging.error("retrieve_image"f"Error Searching Book: {e}")
        return e