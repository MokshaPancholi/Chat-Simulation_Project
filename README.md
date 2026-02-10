# 🔐 Secure Communication System with Double-Layer Encryption
### Information Security Micro-Project

## 📋 Project Overview

A complete secure chat application demonstrating **end-to-end encryption** using a hybrid double-layer encryption system. Messages are encrypted before transmission and decrypted only at the authorized receiver's end.

### 🎯 Key Features

✅ **Two Authenticated Users** - User A and User B with separate login  
✅ **WhatsApp-Style UI** - Modern, intuitive chat interface  
✅ **Double-Layer Encryption** - Polyalphabetic Cipher + DES  
✅ **Cloud Storage** - MongoDB Atlas for encrypted messages  
✅ **Secure Flow** - Plaintext NEVER stored in database  
✅ **Automatic Decryption** - Messages decrypted only for authorized receiver  

---

## 🔒 Encryption Architecture

### **Encryption Flow (Sending Message)**

```
Plaintext Message
       ↓
[Layer 1: 7-Key Polyalphabetic Cipher]
  • Key selection: message_count % 7
  • Vigenère-style substitution
       ↓
Ciphertext1 (Intermediate)
       ↓
[Layer 2: DES Encryption]
  • 64-bit key
  • ECB mode with PKCS7 padding
       ↓
Ciphertext2 (Final - STORED IN CLOUD)
       ↓
MongoDB Atlas (Cloud Database)
```

### **Decryption Flow (Receiving Message)**

```
MongoDB Atlas (Cloud Database)
       ↓
Ciphertext2 (Retrieved)
       ↓
[Layer 2: DES Decryption]
  • Using same 64-bit key
       ↓
Ciphertext1 (Intermediate)
       ↓
[Layer 1: Polyalphabetic Decryption]
  • Using stored key_index
       ↓
Plaintext (Displayed to Authorized User)
```

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| **Frontend** | HTML5, CSS3, JavaScript |
| **Backend** | Python 3.8+, Django 4.2 |
| **Database** | MongoDB Atlas (Cloud NoSQL) |
| **Layer 1 Encryption** | Custom 7-Key Polyalphabetic Cipher |
| **Layer 2 Encryption** | DES (via PyCryptodome) |
| **Integrity** | SHA-256 Hash |
| **Authentication** | Django Auth System |

---

## 📦 Installation Guide

### **Prerequisites**

- Python 3.8 or higher
- pip package manager
- MongoDB Atlas account (free tier)

### **Step 1: Clone Repository**

```bash
git clone <your-repo-url>
cd Chat_Simulator
```

### **Step 2: Install Dependencies**

```bash
pip install -r requirements.txt
```

**Required packages:**
- Django==4.2.0
- pymongo==4.6.0
- pycryptodome==3.19.0

### **Step 3: Configure MongoDB**

1. Create MongoDB Atlas account at [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)
2. Create a free cluster
3. Get your connection string
4. Update in `Chat_Simulation_App/mongo_utils.py`:

```python
self.connection_string = "mongodb+srv://username:password@cluster.mongodb.net/"
```

5. Whitelist your IP address in MongoDB Atlas

### **Step 4: Run Database Migrations**

```bash
python manage.py migrate
```

### **Step 5: Create Users**

```bash
python setup_users.py
```

This creates:
- **User A**: username=`userA`, password=`password123`
- **User B**: username=`userB`, password=`password123`

### **Step 6: Start Server**

```bash
python manage.py runserver
```

### **Step 7: Access Application**

Open browser: **http://127.0.0.1:8000/**

---

## 🚀 Usage Guide

### **Login**

1. Go to http://127.0.0.1:8000/
2. Choose User A or User B section
3. Enter credentials:
   - Username: `userA` or `userB`
   - Password: `password123`

### **Sending Messages**

1. Type message in input field
2. Click "Send 🔐" button
3. Message is automatically:
   - Encrypted with 7-key polyalphabetic cipher
   - Re-encrypted with DES
   - Stored in MongoDB (encrypted only)

### **Receiving Messages**

1. Messages appear automatically (auto-refresh every 3 seconds)
2. Messages are decrypted automatically for display
3. Original plaintext shown only to authorized user

### **Toggle Encrypted View**

- Use "Show Encrypted" toggle in encryption bar
- Shows encrypted ciphertext instead of plaintext
- Useful for demonstration purposes

---

## 🔐 Security Features

### **1. Double-Layer Encryption**

**Layer 1: 7-Key Polyalphabetic Cipher**
- Base keys: K1, K2, K3
- 7 combinations: K1, K2, K3, K1+K2, K2+K3, K1+K3, K1+K2+K3
- Dynamic key rotation based on message count
- Formula: `key_index = message_count % 7`

**Layer 2: DES Encryption**
- Standard: NIST FIPS 46-3
- Key size: 64 bits (8 bytes)
- Block size: 64 bits
- Mode: ECB with PKCS7 padding

### **2. Integrity Verification**

- SHA-256 hash generated for each message
- Stored with encrypted message
- Verified during decryption
- Detects tampering attempts

### **3. Secure Storage**

- Only encrypted messages stored in cloud
- Plaintext NEVER stored in database
- MongoDB Atlas provides:
  - Encrypted connections (TLS/SSL)
  - Automatic backups
  - Access control
  - Geographic distribution

### **4. Authentication**

- Django's built-in authentication system
- Session-based security
- Password hashing (PBKDF2)
- User-specific message isolation

---

## 📊 API Endpoints

### **Authentication**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/login/` | GET/POST | User login page |
| `/logout/` | GET | Logout current user |

### **Chat Operations**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat/` | GET | Main chat interface |
| `/api/send/` | POST | Send encrypted message |
| `/api/messages/` | GET | Retrieve and decrypt messages |
| `/api/user-info/` | GET | Get current user info |

### **Analysis & Statistics**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/statistics/` | GET | System statistics |
| `/api/ai-analysis/` | GET | Security analysis |
| `/api/security-report/` | GET | Comprehensive report |
| `/api/encryption-demo/` | GET | Demo encryption steps |

---

## 🎓 Academic Demonstration

### **Key Concepts Demonstrated**

1. **Classical Cryptography**
   - Polyalphabetic cipher (Vigenère-style)
   - Key rotation and management
   - Substitution techniques

2. **Modern Cryptography**
   - Symmetric encryption (DES)
   - Block cipher operations
   - Padding schemes (PKCS7)

3. **Information Security Services**
   - **Confidentiality**: Double encryption
   - **Integrity**: SHA-256 hashing
   - **Authentication**: Django auth system

4. **Cloud Computing**
   - NoSQL database (MongoDB Atlas)
   - Cloud storage security
   - Distributed systems

### **For Presentation/Viva**

**Opening Statement:**
> "This project demonstrates secure communication using a hybrid double-layer encryption system. Messages undergo two independent encryption processes - first a classical 7-key polyalphabetic cipher with dynamic rotation, then modern DES encryption - before being stored in the cloud. This ensures that even if one layer is compromised, the second provides security."

**Key Points to Emphasize:**

1. **No Plaintext Storage**: "Plaintext never touches the database"
2. **Defense in Depth**: "Two independent encryption layers"
3. **Key Rotation**: "Dynamic key selection prevents pattern recognition"
4. **End-to-End**: "Decryption only at authorized receiver"

**Expected Questions & Answers:**

**Q: Why use DES instead of AES?**
**A:** "DES is used for educational demonstration of symmetric encryption concepts. I acknowledge AES-256 is the modern standard for production systems. DES was chosen to demonstrate block cipher principles while maintaining project scope."

**Q: How does key rotation work?**
**A:** "Each user has a message counter. The system uses `key_index = message_count % 7` to cycle through 7 different key combinations, ensuring consecutive messages use different keys."

**Q: What if database is compromised?**
**A:** "Attacker would only see double-encrypted ciphertext. They would need to break both DES encryption AND identify the correct polyalphabetic key from 7 possibilities for each message."

---

## 📸 Screenshots

### Login Page
- Separate sections for User A and User B
- Modern gradient design
- Security features highlighted

### Chat Interface
- WhatsApp-style UI
- Real-time message display
- Encryption status indicator
- Toggle encrypted/decrypted view

### Encryption Bar
- Current key information
- Message count
- Toggle for encrypted view

---

## 🧪 Testing

### Manual Testing

1. **Login as User A**
   ```
   Username: userA
   Password: password123
   ```

2. **Send message**: "Hello from User A"

3. **Open new browser/incognito window**

4. **Login as User B**
   ```
   Username: userB
   Password: password123
   ```

5. **Verify**: Message appears (decrypted automatically)

6. **Reply as User B**: "Hello from User B"

7. **Check User A's window**: Reply appears

### Encryption Verification

1. Toggle "Show Encrypted" in chat
2. Observe encrypted ciphertext (hex format)
3. Toggle back to see plaintext
4. Use browser DevTools Network tab to see API responses

### API Testing

```bash
# Demo encryption process
curl http://127.0.0.1:8000/api/encryption-demo/?text=TestMessage&message_num=0

# Get security analysis
curl -H "Cookie: sessionid=YOUR_SESSION" \
     http://127.0.0.1:8000/api/ai-analysis/
```

---

## 🎯 Project Objectives Met

✅ Two authenticated users (User A & User B)  
✅ Separate login pages with authentication  
✅ WhatsApp-style chat interface  
✅ User-specific message display  
✅ Double-layer encryption (Polyalphabetic + DES)  
✅ Plaintext never stored in database  
✅ Encrypted messages stored in cloud (MongoDB)  
✅ Automatic decryption for authorized receiver  
✅ Bidirectional secure communication  
✅ Confidentiality demonstrated  
✅ Suitable for Information Security course  
✅ Demonstrates Cloud Computing concepts  

---

## ⚠️ Important Notes

### **For Academic Evaluation**

This is an **educational project** demonstrating cryptographic concepts. For production systems:

- Use **AES-256** instead of DES
- Implement **key exchange protocols** (Diffie-Hellman, RSA)
- Use **authenticated encryption** (GCM mode)
- Add **perfect forward secrecy**
- Implement **certificate-based authentication**

### **DES Disclaimer**

DES is used for educational purposes to demonstrate symmetric encryption. Modern systems should use AES-256 due to DES's 56-bit effective key size being vulnerable to brute-force attacks.

---

## 📚 References

- NIST FIPS 46-3: Data Encryption Standard (DES)
- Shannon's Information Theory
- Cryptography and Network Security - William Stallings
- MongoDB Documentation
- Django Security Best Practices

---

## 👨‍💻 Project Information

**Subject**: Basics of Information Security & Cloud Computing  
**Type**: Micro-Project  
**Level**: Computer Engineering (Undergraduate)  

**Concepts Covered**:
- Classical Cryptography (Polyalphabetic Cipher)
- Modern Cryptography (DES)
- Key Management & Rotation
- Secure Communication Protocols
- Cloud-based Storage Security
- Authentication & Authorization
- Integrity Verification (Hashing)

---

## 🎓 Academic Contribution

This project serves as a practical implementation of theoretical concepts learned in:

1. **Information Security**
   - Encryption algorithms
   - Security services (CIA triad)
   - Attack vectors and defenses

2. **Cloud Computing**
   - NoSQL databases
   - Cloud storage security
   - Distributed systems

3. **Software Engineering**
   - Full-stack development
   - RESTful APIs
   - User authentication

---

**Last Updated**: February 2026  
**Version**: 2.0 (Complete Double-Layer System with Authentication)