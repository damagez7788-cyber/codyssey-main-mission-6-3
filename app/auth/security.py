"""표준 scrypt 비밀번호·서버측 DB 세션. 쿠키는 추측 불가능한 임의 토큰."""
import hashlib
import hmac
import secrets
import time
from fastapi import Depends,HTTPException,Request
from sqlalchemy import select,delete
from ..database import get_db
from ..models import User,LoginSession
def hash_password(password):
    salt=secrets.token_bytes(16);derived=hashlib.scrypt(password.encode(),salt=salt,n=16384,r=8,p=1)
    return salt.hex()+':'+derived.hex()
def verify_password(password,stored):
    try:
        salt,expected=stored.split(':');derived=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
        return hmac.compare_digest(derived,expected)
    except (ValueError,TypeError):return False
def digest(token):return hashlib.sha256(token.encode()).hexdigest()
def new_session(db,user):
    db.execute(delete(LoginSession).where(LoginSession.expires_at<=int(time.time())))
    token=secrets.token_urlsafe(32);db.add(LoginSession(token_hash=digest(token),user_id=user.id,expires_at=int(time.time())+7200));db.commit();return token
def current_user(request:Request,db=Depends(get_db)):
    token=request.cookies.get('session','')
    record=db.get(LoginSession,digest(token)) if token else None
    if record is None or record.expires_at<=int(time.time()):raise HTTPException(401,'로그인이 필요합니다.')
    return db.get(User,record.user_id)
def authenticate(db,username,password):
    user=db.scalar(select(User).where(User.username==username))
    # 없는 계정도 해시 연산을 수행해 계정 존재 시간 차이를 줄인다.
    if user is None:hash_password(password);return None
    return user if verify_password(password,user.password_hash) else None
