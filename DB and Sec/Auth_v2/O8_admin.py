from O1_auth_database import SessionLocal
import O2_auth_model
import O5_utils
# from passlib.context import CryptContext

# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

db = SessionLocal()

admin = O2_auth_model.User(
    username="admin",
    email="admin@gmail.com",
    hashedPassword=O5_utils.hash_password("admin123"),
    role="admin"
)

db.add(admin)
db.commit()
db.refresh(admin)
db.close()