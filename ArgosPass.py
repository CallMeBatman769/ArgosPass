import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from argon2.low_level import hash_secret_raw, Type
import sys
import base64
import sqlite3

TEST_STRING = "IF_YOU_CAN_READ_THIS"
TEST_FILE = "TestThis.txt"
DB_PATH = "Argos.db"

if not os.path.exists(DB_PATH):
    with open(DB_PATH, "w") as f:
        f.close()
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website TEXT NOT NULL,
                encrypted_password BLOB NOT NULL,
                note TEXT
            )
        """)

def Decrypt(Key, data):
    nonce = data[:12]

    data = data[12:]

    aes = AESGCM(Key)

    decrypted = aes.decrypt(nonce, data, None)

    return decrypted

def Encrypt(Key, data):
    nonce = os.urandom(12)
    data = data.encode()
    aes = AESGCM(Key)

    encrypted = aes.encrypt(nonce, data, None)

    encrypted = nonce + encrypted
    return encrypted

def CheckTest(Key):
    data = None
    with open(TEST_FILE, "r") as f:
        data = f.read()

    if data == None:
        print("Test file is empty!")
        return False

    decrypted = Decrypt(Key, base64.b64decode(data)).decode()

    if decrypted != TEST_STRING:
        print("Invalid key")
        return False
    print("Key seems correct!")
    return True

def Der_Key(password, salt):
    derived_key = hash_secret_raw(
        secret=password.encode(),
        salt=salt,
        time_cost=3,
        memory_cost=65536,
        parallelism=4,
        hash_len=32,
        type=Type.ID
    )
    return derived_key

def KeySetup():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")

    print("Welcome to ArgosPass")
    print("Lets setup a password!")
    print("Please enter your password bellow!")
    passw = input(">>>      ")

    if len(passw) < 8:
        print("The password must be 8 characters or longer!")
        return KeySetup()

    print("Alright, password has been setup!")
    salt = os.urandom(16)
    with open("Salt.txt", "w") as f:
        f.write(base64.b64encode(salt).decode())
    deriv_key = Der_Key(passw, salt)
    encrypted = Encrypt(deriv_key, TEST_STRING)
    with open(TEST_FILE, "w") as f:
        f.write(base64.b64encode(encrypted).decode())
    MainCLI()
    return deriv_key, salt

def StartCheck():
    if not os.path.exists(TEST_FILE):
        return KeySetup()

    else:
        print("Please enter your password bellow")
        passw = input(">>>      ")
        salt = None
        with open("Salt.txt", "r") as f:
            salt = f.read()
        if salt == None:
            print("Couldnt get the salt")
            sys.exit(0)
        salt = base64.b64decode(salt)
        key = Der_Key(passw, salt)
        if CheckTest(key) == False:
            sys.exit(0)
        return key, salt



def add_password(key, password, website, note):
    encrypted_pass = Encrypt(key, password)

    try:
        cur.execute(
            "INSERT INTO passwords (website, encrypted_password, note) VALUES (?, ?, ?)",
            (website, encrypted_pass, note)
        )
        conn.commit()
        print("Added password!")
    except Exception as e:
        print(f"Error while adding password! {e}")

def delete_passwords(website):
    try:
        cur.execute("DELETE FROM passwords WHERE website = ?", (website,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Failed: {e}")
        return False
def delete_password_id(id):
    try:
        cur.execute("DELETE FROM passwords WHERE id = ?", (id,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False


def list_password(key):
    cur.execute("SELECT id, website, encrypted_password, note FROM passwords ORDER BY id ASC")

    rows = cur.fetchall()

    if not rows:
        print("No saved passwords found!")
        return

    for row_id, website, encrypted_password, note in rows:
        decrypted_pass = Decrypt(key, encrypted_password)
        print(f"{website} : {decrypted_pass.decode()} | {note} | ID:{row_id}")

    
def MainCLI():
        if os.name == "nt":
            os.system("cls")
        else:
            os.system("clear")
        print("""
1.  Add password
2.  Remove passwords with matching website
3   Remove password with ID
4.  List passwords
cls/clear
99. Exit""")


def main():
    MainCLI()
    key, salt = StartCheck()
    while True:
        try:
            option = str(input(">>>     "))

            if option.startswith("1"):
                args = option.split(' ', maxsplit=3)
                if len(args) < 3:
                    print("Correct usage: 1 <website_url> <password>")
                    continue
                if len(args) == 4:
                    add_password(key, args[2], args[1], args[3])
                else:
                    add_password(key, args[2], args[1], "")
            elif option.startswith("2"):
                args = option.split(' ')
                if len(args) < 2:
                    print("Correct usage: 2 <ID>")
                    continue
                else:
                    print("Deleting passwords...")
                    if delete_passwords(args[1]):
                        print("Successfully deleted password(s)")
                    else:
                        print("Failed to delete password(s)")

            elif option.startswith("3"):
                args = option.split(' ')
                if len(args) < 2:
                    print("Correct usage: 2 <website to delete password from>")
                    continue
                if delete_password_id(args[1]):
                    print("Deleted password!")
                else:
                    print("Failed to delete password!")
            elif option == "4":
                list_password(key)
            elif option == "99":
                print("\nBye!")
                sys.exit(0)
            elif option == "cls" or option == "clear":
                MainCLI()
            
        except KeyboardInterrupt:
            print("\nBye!")
            sys.exit(0)


if __name__ == "__main__":
    main()