AES-256-GCM 是一种广泛使用的对称加密算法模式，提供**机密性**（Encryption）和**完整性认证**（Authentication）。

### 核心结论
*   **算法**: AES (Advanced Encryption Standard)
*   **密钥长度**: 256 位 (32 字节)
*   **工作模式**: GCM (Galois/Counter Mode)
*   **特点**: 高性能、支持并行计算、同时输出密文和认证标签（Tag），防止数据被篡改。
*   **适用场景**: TLS 1.2/1.3, SSH, 数据库加密, 文件存储加密。

---

### Python 实现示例 (使用 `cryptography` 库)

这是目前最推荐的 Python 加密库。

#### 1. 安装依赖
```bash
pip install cryptography
```

#### 2. 代码示例
```python
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os
import base64

def aes_256_gcm_encrypt(plaintext: bytes, key: bytes) -> dict:
    """
    使用 AES-256-GCM 加密数据
    :param plaintext: 原始明文
    :param key: 32字节的密钥 (AES-256)
    :return: 包含 nonce 和 ciphertext+tag 的字典
    """
    if len(key) != 32:
        raise ValueError("Key must be 32 bytes for AES-256")

    # AESGCM 会自动处理 nonce (通常 12 字节) 和 Tag (通常 16 字节)
    aesgcm = AESGCM(key)
    
    # nonce 是随机生成的，每次加密都应不同
    nonce = os.urandom(12)
    
    # encrypt 返回: ciphertext + tag (附加在末尾)
    ct_with_tag = aesgcm.encrypt(nonce, plaintext, None)
    
    return {
        "nonce": base64.b64encode(nonce).decode('utf-8'),
        "ciphertext": base64.b64encode(ct_with_tag).decode('utf-8')
    }

def aes_256_gcm_decrypt(data: dict, key: bytes) -> bytes:
    """
    解密 AES-256-GCM 数据
    """
    if len(key) != 32:
        raise ValueError("Key must be 32 bytes for AES-256")

    nonce = base64.b64decode(data["nonce"])
    ct_with_tag = base64.b64decode(data["ciphertext"])
    
    aesgcm = AESGCM(key)
    
    try:
        # decrypt 会验证 Tag，如果数据被篡改会抛出 InvalidTag 异常
        plaintext = aesgcm.decrypt(nonce, ct_with_tag, None)
        return plaintext
    except Exception as e:
        raise ValueError(f"Decryption failed or data tampered: {e}")

# --- 测试 ---
if __name__ == "__main__":
    # 生成一个安全的随机密钥
    key = os.urandom(32)  # 256 bits
    
    message = b"Hello, AES-256-GCM is secure!"
    
    # 加密
    encrypted_data = aes_256_gcm_encrypt(message, key)
    print(f"Encrypted: {encrypted_data}")
    
    # 解密
    decrypted_message = aes_256_gcm_decrypt(encrypted_data, key)
    print(f"Decrypted: {decrypted_message.decode('utf-8')}")
```

---

### Node.js 实现示例 (原生支持)

Node.js 内置了 `crypto` 模块，无需额外安装。

```javascript
const crypto = require('crypto');

function encrypt(text, keyHex) {
    // keyHex 应该是 64 字符的十六进制字符串 (32 字节)
    const key = Buffer.from(keyHex, 'hex');
    
    // 生成随机 nonce (12 bytes)
    const iv = crypto.randomBytes(12);
    
    // 创建 cipher
    const cipher = crypto.createCipheriv('aes-256-gcm', key, iv);
    
    let encrypted = cipher.update(text, 'utf8', 'hex');
    encrypted += cipher.final('hex');
    
    // 获取 auth tag
    const tag = cipher.getAuthTag();
    
    // 组合: IV + Tag + Ciphertext
    return {
        iv: iv.toString('hex'),
        tag: tag.toString('hex'),
        content: encrypted
    };
}

function decrypt(dataObj, keyHex) {
    const key = Buffer.from(keyHex, 'hex');
    const iv = Buffer.from(dataObj.iv, 'hex');
    const tag = Buffer.from(dataObj.tag, 'hex');
    
    const decipher = crypto.createDecipheriv('aes-256-gcm', key, iv);
    decipher.setAuthTag(tag);
    
    let decrypted = decipher.update(dataObj.content, 'hex', 'utf8');
    decrypted += decipher.final('utf8');
    
    return decrypted;
}

// 测试
const key = crypto.randomBytes(32).toString('hex');
const text = "Hello World";
const encData = encrypt(text, key);
console.log("Encrypted:", encData);
console.log("Decrypted:", decrypt(encData, key));
```

---

### 关键注意事项

1. **Nonce (IV) 唯一性**: 
   - GCM 模式下，**绝对不要重复使用相同的 Key + Nonce 组合**。否则会导致密钥流重用，攻击者可轻易恢复明文并伪造消息。
   - 每次加密必须生成新的随机 Nonce（推荐 96-bit / 12-byte）。

2. **Tag 长度**: 
   - 默认通常为 16 字节 (128 bit)。可根据安全需求调整为 12、13、14 或 15 字节，但不建议低于 12 字节。

3. **关联数据 (AAD)**: 
   - GCM 支持 Associated Data (AAD)，即不需要加密但需要认证完整性的数据（如 HTTP Header、版本号等）。在调用加密函数时传入 AAD 参数即可。

4. **性能**: 
   - AES-GCM 在硬件支持 AES-NI 指令集的 CPU 上速度极快，适合高并发场景。

如需其他语言（Java, Go, C++）的实现或有特定场景问题，请告诉我。