"""Jinja 응답과 폼의 이중 제출 CSRF 검사."""
from pathlib import Path
import secrets
from fastapi import HTTPException,Request
from fastapi.templating import Jinja2Templates
templates=Jinja2Templates(directory=str(Path(__file__).parent/'templates'))
def page(request:Request,name:str,context:dict|None=None,status_code:int=200):
    token=request.cookies.get('csrf') or secrets.token_urlsafe(32)
    response=templates.TemplateResponse(request=request,name=name,context={'csrf':token,**(context or {})},status_code=status_code)
    response.set_cookie('csrf',token,httponly=True,samesite='strict',max_age=7200)
    return response
def csrf_check(request:Request,token:str):
    cookie=request.cookies.get('csrf','')
    if not cookie or not secrets.compare_digest(cookie,token):raise HTTPException(403,'입력 확인이 만료됐습니다. 양식을 다시 열어주세요.')
    origin=request.headers.get('origin')
    if origin and origin!=str(request.base_url).rstrip('/'):raise HTTPException(403,'다른 사이트에서 보낸 요청을 거절했습니다.')
