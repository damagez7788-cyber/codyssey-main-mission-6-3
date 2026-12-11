"""학습용 계정만 생성. 존재하는 계정·기록은 바꾸지 않는다."""
from sqlalchemy import select
from app.database import Base,engine,SessionLocal
from app.models import User
from app.auth.security import hash_password
def seed():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        for name in ['jun_demo','other_demo']:
            if db.scalar(select(User).where(User.username==name)) is None:db.add(User(username=name,password_hash=hash_password('Learn-2026-demo!')))
        db.commit()
    print('학습용 계정 준비 완료. 기존 계정은 변경하지 않았습니다.')
if __name__=='__main__':seed()
