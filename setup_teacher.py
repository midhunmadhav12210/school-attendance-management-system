import bcrypt
from db import get_connection

con = get_connection()
cur = con.cursor(dictionary=True)

cur.execute("""
    SELECT teacher_id
    FROM teacher
    WHERE email = %s
""", ("adwaith@aipa.edu",))

teacher = cur.fetchone()

if teacher is None:
    print("Teacher not found. Check MySQL database.")
else:
    username = "adwaith"
    password = "Adwaith@123"

    hashed = bcrypt.hashpw(
        password.encode(),
        bcrypt.gensalt()
    ).decode()

    cur.execute("""
        INSERT INTO app_user
        (username, password_hash, role, teacher_id)
        VALUES (%s, %s, 'teacher', %s)
        ON DUPLICATE KEY UPDATE
        password_hash = VALUES(password_hash)
    """, (username, hashed, teacher["teacher_id"]))

    con.commit()
    print("Teacher account created successfully!")
    print("Username: adwaith")
    print("Password: Adwaith@123")

cur.close()
con.close()