import pyodbc

class DBManager:
    def __init__(self):
        server = 'localhost\SQLEXPRESS' 
        database = 'AbsensiDB'
        driver = '{ODBC Driver 17 for SQL Server}'
        
        self.conn_str = f'DRIVER={driver};SERVER={server};DATABASE={database};Trusted_Connection=yes;'
        
    def get_connection(self):
        return pyodbc.connect(self.conn_str)

    def login_user(self, user_id, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Name, Role FROM Users WHERE ID=? AND Password=?", (user_id, password))
        user = cursor.fetchone()
        conn.close()
        return user
    def get_student_attendance(self, student_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """
            SELECT c.ClassName, a.SessionNumber, a.Status 
            FROM Attendance a
            JOIN Classes c ON a.ClassID = c.ClassID
            WHERE a.StudentID = ?
            ORDER BY c.ClassName, a.SessionNumber
        """
        cursor.execute(query, (student_id,))
        data = cursor.fetchall()
        conn.close()
        return data

    def get_lecturer_classes(self, lecturer_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ClassID, ClassName FROM Classes WHERE LecturerID=?", (lecturer_id,))
        classes = cursor.fetchall()
        conn.close()
        return classes

    def get_students_in_class(self, class_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """
            SELECT u.ID, u.Name 
            FROM StudentClasses sc
            JOIN Users u ON sc.StudentID = u.ID
            WHERE sc.ClassID = ?
        """
        cursor.execute(query, (class_id,))
        students = cursor.fetchall()
        conn.close()
        return students

    def submit_attendance(self, class_id, session_num, attendance_data):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            
            for student_id, status in attendance_data.items():
                
                cursor.execute("SELECT 1 FROM Attendance WHERE ClassID=? AND SessionNumber=? AND StudentID=?", 
                               (class_id, session_num, student_id))
                if cursor.fetchone():
                    
                    cursor.execute("""
                        UPDATE Attendance SET Status=? 
                        WHERE ClassID=? AND SessionNumber=? AND StudentID=?
                    """, (status, class_id, session_num, student_id))
                else:
                    
                    cursor.execute("""
                        INSERT INTO Attendance (ClassID, SessionNumber, StudentID, Status) 
                        VALUES (?, ?, ?, ?)
                    """, (class_id, session_num, student_id, status))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            print("Error saving:", e)
            return False
        finally:
            conn.close()
            
    def get_student_recap(self, student_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = """
            SELECT c.ClassName, 
                   COUNT(a.SessionNumber) AS TotalSesi,
                   SUM(CASE WHEN a.Status = 'Hadir' THEN 1 ELSE 0 END) AS TotalHadir
            FROM Attendance a
            JOIN Classes c ON a.ClassID = c.ClassID
            WHERE a.StudentID = ?
            GROUP BY c.ClassName
        """
        cursor.execute(query, (student_id,))
        data = cursor.fetchall()
        conn.close()
        return data