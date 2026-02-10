# Chat SimulationProject
Cloud-Based Chat Simulation with Custom End-to-End Encryption using NoSQL Storage
# 🔒 Double-Layer Encryption Chat System
### Secure Communication System with Polyalphabetic Cipher + DES Encryption

## 📋 Project Overview

This project demonstrates a **double-layer hybrid encryption system** for secure cloud-based chat communication. It combines classical cryptography (Polyalphabetic Cipher) with modern symmetric encryption (DES) to achieve confidentiality and integrity.

### 🎯 Key Features

- **Two-Layer Encryption Architecture**
  - Layer 1: Custom Polyalphabetic Cipher with 7 rotating keys
  - Layer 2: DES (Data Encryption Standard) encryption
  
- **Security Features**
  - Dynamic key rotation (message count based)
  - SHA-256 integrity verification
  - Cloud-based encrypted storage (MongoDB Atlas)
  - AI-assisted security analysis

- **Academic Components**
  - Confidentiality (double encryption)
  - Integrity (hash verification)
  - Attack simulation (frequency analysis, known-plaintext, ciphertext-only)
  - Security metrics and reporting

## 🏗️ System Architecture

```
Plaintext Message
       ↓
[Layer 1: Polyalphabetic Cipher]
  - 7 rotating key combinations
  - Message count based selection
       ↓
Intermediate Ciphertext
       ↓
[Layer 2: DES Encryption]
  - 64-bit key
  - ECB mode with PKCS7 padding
       ↓
Final Ciphertext
       ↓
[Integrity Check: SHA-256]
       ↓
MongoDB Cloud Storage
```

## 🛠️ Technology Stack

- **Backend**: Django 4.2
- **Database**: MongoDB Atlas (Cloud NoSQL)
- **Encryption**: PyCryptodome (DES implementation)
- **Security**: SHA-256 hashing
- **AI Analysis**: Custom statistical analysis module

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- MongoDB Atlas account (free tier works)
- pip package manager

### Step 1: Clone Repository

```bash
git clone <your-repo-url>
cd Chat_Simulator
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

Required packages:
- Django==4.2.0
- pymongo==4.6.0
- pycryptodome==3.19.0

### Step 3: Configure MongoDB

1. Create MongoDB Atlas account at [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)
2. Create a free cluster
3. Get your connection string
4. Update in `Chat_Simulation_App/mongo_utils.py`:

```python
self.connection_string = "mongodb+srv://username:password@cluster.mongodb.net/"
```

5. Whitelist your IP address in MongoDB Atlas Network Access

### Step 4: Run Migrations

```bash
python manage.py migrate
```

### Step 5: Test the System

```bash
python test_complete_system.py
```

Expected output: All tests should pass ✅

### Step 6: Start Server

```bash
python manage.py runserver
```

Access at: http://127.0.0.1:8000/

## 🔐 Encryption System Details

### Layer 1: Polyalphabetic Cipher

**Base Keys:**
- K1 = "SECUREKEY"
- K2 = "CLOUDBASE"
- K3 = "NOSQLDATA"

**7 Key Combinations:**
1. K1
2. K2
3. K3
4. K1+K2 (numeric addition mod 26)
5. K2+K3
6. K1+K3
7. K1+K2+K3

**Key Selection:**
```python
key_index = message_count % 7
```

**Encryption Algorithm:**
```
For each character:
  ciphertext_char = (plaintext_char + key_char) mod 26
```

### Layer 2: DES Encryption

**Specifications:**
- Key Size: 64 bits (8 bytes)
- Block Size: 64 bits
- Mode: ECB (Electronic Codebook)
- Padding: PKCS7

**Process:**
1. Convert polyalphabetic ciphertext to bytes
2. Pad to 8-byte blocks
3. Encrypt with DES
4. Encode as hex string for storage

### Integrity Verification

**SHA-256 Hash:**
- Computed on final DES ciphertext
- Stored with each message
- Verified during decryption
- Detects tampering attempts

## 🌐 API Endpoints

### Basic Chat Operations

**Send Message**
```http
POST /api/send/
Content-Type: application/json

{
  "sender_id": "Alice",
  "receiver_id": "Bob",
  "message": "Hello World"
}

Response:
{
  "success": true,
  "encryption_info": {
    "encrypted_preview": "a3f5e7...",
    "polyalphabetic_key": "K1+K2",
    "des_encryption": "Applied",
    "integrity_hash": "e4b3d2...",
    "layers": 2
  }
}
```

**Get Messages**
```http
GET /api/messages/?sender_id=Alice&receiver_id=Bob&show_encrypted=false

Response:
{
  "success": true,
  "messages": [
    {
      "sender": "Alice",
      "message": "Hello World",
      "timestamp": "14:30:25",
      "is_encrypted": false,
      "integrity_verified": true
    }
  ],
  "total_count": 1,
  "encryption_layers": 2
}
```

**Get Statistics**
```http
GET /api/statistics/

Response:
{
  "success": true,
  "statistics": {
    "total_messages": 10,
    "encryption_layers": 2,
    "encryption": {
      "layer_1": {...},
      "layer_2": {...},
      "integrity": {...}
    },
    "key_distribution": {...}
  }
}
```

### AI Security Analysis

**Security Analysis**
```http
GET /api/ai-analysis/

Response:
{
  "success": true,
  "analysis": {
    "security_score": 87.5,
    "risk_level": "LOW",
    "metrics": {
      "entropy": 92.3,
      "key_diversity": 85.7,
      "pattern_resistance": 88.1,
      "repetition_resistance": 84.2
    },
    "recommendations": [...]
  }
}
```

**Attack Simulation**
```http
GET /api/attack-simulation/

Response:
{
  "success": true,
  "attack_simulations": {
    "frequency_analysis": {
      "resistance": 91.5,
      "note": "High resistance..."
    },
    "known_plaintext": {...},
    "ciphertext_only": {...}
  }
}
```

**Security Report**
```http
GET /api/security-report/

Response:
{
  "success": true,
  "report": {
    "executive_summary": {...},
    "detailed_metrics": {...},
    "encryption_system": {
      "architecture": "Double-Layer Hybrid Encryption",
      "layer_1": {...},
      "layer_2": {...},
      "integrity": {...}
    }
  }
}
```

**Encryption Demo**
```http
GET /api/encryption-demo/?text=Hello&message_num=3

Response:
{
  "success": true,
  "demonstration": {
    "original_plaintext": "Hello",
    "encryption_steps": {
      "step_1_polyalphabetic": {...},
      "step_2_des": {...},
      "step_3_integrity": {...}
    },
    "final_ciphertext": "...",
    "decrypted_plaintext": "Hello",
    "verification": "SUCCESS"
  }
}
```

## 🧪 Testing

### Run Complete Test Suite

```bash
python test_complete_system.py
```

Tests include:
1. ✅ Module imports
2. ✅ Encryption/decryption cycles
3. ✅ Key rotation (7 keys)
4. ✅ Integrity verification
5. ✅ Database connection
6. ✅ Complete workflow
7. ✅ System information
8. ✅ Encryption flow demonstration

### Manual Testing

```python
from Chat_Simulation_App.encryption import PolyalphabeticEncryption

# Initialize
encryptor = PolyalphabeticEncryption()

# Encrypt
result = encryptor.encrypt("Test Message", 0)
print(result['ciphertext'])
print(result['key_used'])
print(result['integrity_hash'])

# Decrypt
plaintext = encryptor.decrypt(
    result['ciphertext'],
    result['key_index'],
    result['integrity_hash']
)
print(plaintext)  # "Test Message"
```

## 📊 For Academic Presentation

### Key Points to Highlight

1. **Hybrid Encryption Architecture**
   - Combines classical and modern cryptography
   - Two-layer security approach
   - Demonstrates defense-in-depth

2. **Security Features (CIA Triad)**
   - **Confidentiality**: Double-layer encryption
   - **Integrity**: SHA-256 hash verification
   - **Availability**: Cloud-based storage (MongoDB Atlas)

3. **Key Rotation**
   - 7 unique key combinations
   - Dynamic, deterministic selection
   - Increases cryptanalysis difficulty

4. **AI Security Analysis**
   - Entropy calculation
   - Key diversity analysis
   - Pattern detection
   - Attack simulation

### Demo Flow for Presentation

1. **Show Encryption Process**
   ```bash
   # Use encryption demo endpoint
   curl http://127.0.0.1:8000/api/encryption-demo/?text=SecretMessage&message_num=0
   ```

2. **Demonstrate Message Exchange**
   - Open web interface
   - Send messages between users
   - Toggle encrypted/decrypted view

3. **Show Security Analysis**
   ```bash
   # Get AI security analysis
   curl http://127.0.0.1:8000/api/ai-analysis/
   ```

4. **Display Attack Resistance**
   ```bash
   # Show attack simulations
   curl http://127.0.0.1:8000/api/attack-simulation/
   ```

5. **Generate Security Report**
   ```bash
   # Get comprehensive report
   curl http://127.0.0.1:8000/api/security-report/
   ```

## ⚠️ Important Notes

### For Viva/Defense

**When asked about DES:**
- "DES is used for educational demonstration of symmetric encryption"
- "Production systems should use AES-256 instead of DES"
- "DES has a 56-bit effective key size, which is vulnerable to brute-force"
- "We chose DES to demonstrate cryptographic concepts, not for production security"

**When asked about security:**
- "This is an academic project demonstrating encryption concepts"
- "Real-world systems should use TLS/SSL for transport security"
- "The polyalphabetic cipher demonstrates classical cryptography evolution"
- "Double-layer encryption shows defense-in-depth principle"

### Limitations (Be Honest)

1. **DES is outdated** - Use AES-256 in production
2. **ECB mode** - Should use CBC or GCM in production
3. **No authentication** - Real systems need user authentication
4. **No perfect forward secrecy** - Consider implementing key exchange protocols

## 📚 References

- NIST Special Publication 800-67: DES
- Shannon's Information Theory (entropy)
- Modern Cryptography: Theory and Practice
- MongoDB Documentation
- Django Security Best Practices

## 🤝 Contributing

This is an academic project. Suggestions for improvements:
- Implement AES-256 instead of DES
- Add user authentication (JWT)
- Implement key exchange (Diffie-Hellman)
- Add rate limiting
- Implement perfect forward secrecy

## 📝 License

Educational project - All rights reserved

## 👨‍💻 Author

[Your Name]
[Your University]
[Your Email]

## 🎓 Academic Context

**Course**: Cryptography and Network Security
**Topic**: Secure Communication Systems
**Concepts Demonstrated**:
- Symmetric encryption (DES)
- Classical cryptography (Polyalphabetic cipher)
- Key management and rotation
- Cryptographic hash functions (SHA-256)
- Cloud-based secure storage
- Security analysis and metrics

---

**Last Updated**: February 2026
**Version**: 2.0 (Double-Layer Encryption)