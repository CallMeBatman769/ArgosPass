# ArgosPass

**ArgosPass** is a lightweight, educational command-line password manager written in Python. It combines **Argon2id** for password-based key derivation, **AES-256-GCM** for authenticated encryption, and **SQLite** for local data storage.

The project was developed to explore practical cryptography, secure password handling, and database management in Python.

> [!WARNING]
> **Educational Project — Not Production Ready**
>
> ArgosPass is a learning and portfolio project, not production-grade security software. It has known security limitations and should not be used as your primary password manager or to store sensitive, real-world credentials.

---

## Features

- **Master Password Authentication**
  - Uses Argon2id to derive a 256-bit encryption key from the master password.
  - Generates a random 16-byte salt for key derivation.
  - Verifies the master password using an encrypted verification value.

- **Authenticated Encryption**
  - Uses AES-256-GCM to encrypt stored passwords.
  - Generates a unique, random 12-byte nonce for every encryption operation.
  - Provides confidentiality and integrity protection through authenticated encryption.

- **Local Database Storage**
  - Uses SQLite to store encrypted password entries.
  - Supports structured records containing an ID, website, encrypted password, and optional note.
  - Uses parameterized SQL queries.

- **Interactive Command-Line Interface**
  - Add password entries with optional notes.
  - Delete entries by website or database ID.
  - Display and decrypt stored entries.
  - Clear and redraw the terminal interface.
  - Exit the application through the command menu.

---

## Technologies

| Technology | Purpose |
| :--- | :--- |
| Python | Core programming language |
| Argon2id | Password-based key derivation |
| AES-256-GCM | Authenticated encryption |
| SQLite3 | Local database storage |
| `argon2-cffi` | Argon2id implementation |
| `cryptography` | Cryptographic operations |

---

## Project Structure

The following files are generated locally when the application is initialized:

| File | Description |
| :--- | :--- |
| `ArgosPass.py` | Main application |
| `Argos.db` | SQLite database containing encrypted password records |
| `Salt.txt` | Base64-encoded master password salt |
| `TestThis.txt` | Base64-encoded encrypted master password verification value |

---

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd ArgosPass
```

### 2. Install dependencies

```bash
pip install cryptography argon2-cffi
```

### 3. Run ArgosPass

```bash
python ArgosPass.py
```

On first launch, the application will guide you through the master password setup process.

On subsequent launches, you will be prompted to enter your existing master password.

---

## CLI Commands

ArgosPass uses a numbered command interface.

| Command | Description |
| :--- | :--- |
| `1 <website> <password> [note]` | Add a new password entry |
| `2 <website>` | Delete entries matching a website |
| `3 <id>` | Delete an entry using its database ID |
| `4` | Decrypt and display all saved entries |
| `cls` / `clear` | Clear and redraw the terminal |
| `99` | Exit the application |

**Example:**

```text
1 github.com MySecurePassword Personal account
```

The note is optional.

> The exact argument order and input format depend on the command implementation. Refer to the application's menu prompts for the authoritative usage instructions.

---

## Security Architecture

ArgosPass combines several established cryptographic components:

1. **Key Derivation:** Argon2id derives a 256-bit key from the user's master password and a randomly generated salt.
2. **Encryption:** AES-256-GCM encrypts individual password entries.
3. **Nonce Generation:** Each encryption operation uses a randomly generated 12-byte nonce.
4. **Authentication:** GCM authentication tags allow the application to detect unauthorized modifications to encrypted data.
5. **Storage:** Encrypted records are stored locally in an SQLite database.

The master password itself is not intended to be stored directly. Instead, the application uses the derived encryption key to verify successful authentication.

---

## Known Limitations

ArgosPass is an educational implementation and has several security limitations:

- **Offline Password Guessing:** `TestThis.txt` contains an encrypted, fixed verification string (`IF_YOU_CAN_READ_THIS`). An attacker with access to this file can use it to test guesses against the master password offline.

- **Missing Associated Data (AAD):** AES-GCM currently uses `None` for associated data. Consequently, encrypted password records are not cryptographically bound to metadata such as their database ID or website.

- **Terminal Exposure:** Passwords entered through standard terminal input may remain visible in terminal history, scrollback, or process memory.

- **Memory Management:** Python strings are immutable, and sensitive values are not explicitly zeroed from memory after use.

- **Master Password Setup:** The current implementation uses recursion when handling master passwords that do not meet the minimum length requirement. A loop would be more appropriate.

- **Limited Threat Protection:** The application does not currently implement comprehensive protections against malware, keyloggers, memory extraction, or other endpoint compromises.

---

## Project Goals

ArgosPass was built as a practical learning project to explore:

- Password-based key derivation with Argon2id.
- Symmetric encryption using AES-GCM.
- Secure random number generation and nonce handling.
- Local database management with SQLite.
- Python application architecture and CLI development.
- The practical security considerations involved in building password management software.

---

**ArgosPass — A practical exploration of cryptography and secure software development.**