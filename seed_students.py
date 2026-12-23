import bcrypt
from db import get_connection

students = [
    "Adarsh.k",
    "Adit krishna.E",
    "Aflaha Mansoor.KP",
    "Ajayan.V",
    "Anupama.KP",
    "Anuranjana.PV",
    "Archana.A",
    "Devaprayag.M",
    "Faiza shifa puthiyottil",
    "Kashinath K roopesh",
    "Megna K",
    "Midhun Madhav.C",
    "Mosa Sidan MK",
    "Mohammed salthe Rayyan.PT",
    "Niranjan.P",
    "Nithin raj.T",
    "Nived R Nair",
    "Pranav.K",
    "Rithul.T",
    "Sarath chandra.M",
    "Vinayak.OS",
    "Vishnu.V",
    "Maneesh.BP",
    "Aniq Mohammed.P"
]

con = get_connection()
cur = con.cursor()

for i, name in enumerate(students, start=1):

    admission = f"AIPA{i:03d}"
    username = admission
    password = "Welcome@123"

    # Find existing student
    cur.execute("""
        SELECT student_id
        FROM student
        WHERE admission_no = %s
    """, (admission,))

    result = cur.fetchone()

    if result:
        student_id = result[0]
    else:
        cur.execute("""
            INSERT INTO student
            (admission_no, student_name)
            VALUES (%s, %s)
        """, (admission, name))

        student_id = cur.lastrowid

    # Create encrypted password
    hashed = bcrypt.hashpw(
        password.encode(),
        bcrypt.gensalt()
    ).decode()

    # Create student login
    cur.execute("""
        INSERT INTO app_user
        (username, password_hash, role, student_id)
        VALUES (%s, %s, 'student', %s)

        ON DUPLICATE KEY UPDATE
        password_hash = VALUES(password_hash),
        student_id = VALUES(student_id)
    """, (username, hashed, student_id))

con.commit()

cur.close()
con.close()

print("SUCCESS!")
print("24 student accounts created.")
print("Username: AIPA001 to AIPA024")
print("Password: Welcome@123")