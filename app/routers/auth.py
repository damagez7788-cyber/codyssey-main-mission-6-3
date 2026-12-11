import os
from fastapi import APIRouter,Depends,Form,Request
from fastapi.responses import RedirectResponse
from ..database import get_db
from ..web import page,csrf_check
from ..auth.security import authenticate,new_session,digest
from ..models import LoginSession
router=APIRouter()
@router.get('/login')
def login_form(request: Request, required: bool = False):
    notice = '로그인이 필요하거나 세션이 만료되었습니다. 다시 로그인해주세요.' if required else None
    return page(request, 'login.html', {'notice': notice})
@router.post('/login')
def login(request:Request,username:str=Form(''),password:str=Form(''),csrf:str=Form(''),db=Depends(get_db)):
    csrf_check(request,csrf)
    if len(username)>60 or len(password)>200:return page(request,'login.html',{'error':'아이디 또는 비밀번호를 확인해주세요.'},400)
    user=authenticate(db,username,password)
    if user is None:return page(request,'login.html',{'error':'아이디 또는 비밀번호를 확인해주세요.'},400)
    old=request.cookies.get('session')
    if old:
        record=db.get(LoginSession,digest(old))
        if record:db.delete(record);db.commit()
    token=new_session(db,user);response=RedirectResponse('/projects',status_code=303)
    response.set_cookie('session',token,max_age=7200,httponly=True,samesite='lax',secure=os.getenv('SESSION_SECURE')=='1')
    return response
@router.post('/logout')
def logout(request:Request,csrf:str=Form(''),db=Depends(get_db)):
    csrf_check(request,csrf);token=request.cookies.get('session','');record=db.get(LoginSession,digest(token)) if token else None
    if record:db.delete(record);db.commit()
    response=RedirectResponse('/login',status_code=303);response.delete_cookie('session');return response
