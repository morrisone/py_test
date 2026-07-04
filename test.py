from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding

# 密钥处理，将密钥填充到 16 字节以满足 AES-128 要求
key_str = "!@#$%^&*()_+{}[]"
key = key_str.ljust(16, '0').encode()

# 要加密的内容
plaintext = "1480ccfa4b1a".encode()

# 创建 AES ECB 模式的加密器
cipher = Cipher(algorithms.AES(key), modes.ECB(), backend=default_backend())
encryptor = cipher.encryptor()

# 使用 PKCS7 进行填充
padder = padding.PKCS7(128).padder()
padded_plaintext = padder.update(plaintext) + padder.finalize()

# 进行加密操作
ciphertext = encryptor.update(padded_plaintext) + encryptor.finalize()

# 将加密后的字节结果转换为十六进制字符串
hex_ciphertext = ciphertext.hex()

print("加密后的十六进制密文:", hex_ciphertext)
