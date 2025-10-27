import hashlib
from datetime import datetime
from firebase_config import db  # Asegúrate de tener firebase_config.py correctamente configurado

class Block:
    def __init__(self, block_id, level, previous_hash):
        self.block_id = block_id
        self.level = level
        self.timestamp = datetime.now().isoformat()
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = f"{self.block_id}{self.level}{self.timestamp}{self.previous_hash}"
        return hashlib.sha256(block_string.encode()).hexdigest()

    def to_dict(self):
        return {
            "id": self.block_id,
            "level": self.level,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "hash": self.hash
        }

class Blockchain:
    def __init__(self):
        self.chain = []
        self.email = None
        self.estado_actual = {}

    def add_block(self, level):
        previous_hash = self.chain[-1]["hash"] if self.chain else "0"
        block_id = len(self.chain) + 1
        block = Block(block_id, level, previous_hash)
        self.chain.append(block.to_dict())

    def verify_integrity(self):
        if not self.chain:
            print("⚠️ Cadena vacía. No se puede verificar integridad.")
            return False

        for i in range(1, len(self.chain)):
            prev = self.chain[i - 1]
            curr = self.chain[i]
            expected_hash = hashlib.sha256(
                f"{curr['id']}{curr['level']}{curr['timestamp']}{curr['previous_hash']}".encode()
            ).hexdigest()
            if curr["previous_hash"] != prev["hash"] or curr["hash"] != expected_hash:
                print(f"❌ Integridad rota en bloque {i}")
                return False

        if "level" in self.estado_actual:
            ultimo_nivel = self.chain[-1]["level"]
            if self.estado_actual["level"] > ultimo_nivel:
                print("⚠️ Nivel actual excede la cadena registrada. Posible manipulación.")
                return False

        print("✅ Cadena verificada correctamente")
        return True

    def save_chain(self, slot_index, user_email):
        try:
            self.email = user_email
            doc_ref = db.collection("blockchains").document(f"{user_email}_slot_{slot_index}")
            doc_ref.set({
                "email": self.email,
                "chain": self.chain
            })
            print(f"✅ Cadena guardada en Firebase para {user_email} slot {slot_index}")
        except Exception as e:
            print(f"❌ Error al guardar cadena en Firebase: {e}")

    def load_chain(self, slot_index, user_email):
        try:
            doc_id = f"{user_email}_slot_{slot_index}"
            doc = db.collection("blockchains").document(doc_id).get()
            if doc.exists:
                data = doc.to_dict()
                self.chain = data.get("chain", [])
                self.email = user_email
                return True
            else:
                self.chain = []
                self.email = None
                return False
        except Exception as e:
            self.chain = []
            self.email = None
            print(f"❌ Error al cargar cadena: {e}")
            return False
