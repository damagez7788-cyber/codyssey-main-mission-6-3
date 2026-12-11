from contextlib import asynccontextmanager
from fastapi import FastAPI,Request,HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import RedirectResponse
from .database import Base,engine
from . import models
from .routers.auth import router as auth_router
from .routers.work import router as work_router
from .web import page
@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    yield
    engine.dispose()
app=FastAPI(title='내 프로젝트 작업 노트',lifespan=lifespan);app.include_router(auth_router);app.include_router(work_router)
@app.exception_handler(HTTPException)
async def http_error(request:Request,error:HTTPException):
    if error.status_code == 401:
        # Fixed flag keeps protected paths and parameters out of the login URL.
        return RedirectResponse('/login?required=1', status_code=303)
    return page(request,'error.html',{'message':str(error.detail)},error.status_code)
@app.exception_handler(RequestValidationError)
async def validation_error(request:Request,error):return page(request,'error.html',{'message':'입력 형식을 확인하고 양식을 다시 열어주세요.'},422)
