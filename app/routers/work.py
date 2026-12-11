from fastapi import APIRouter,Depends,Form,Request
from fastapi.responses import RedirectResponse
from ..database import get_db
from ..auth.security import current_user
from ..web import page,csrf_check
from ..repositories import work
from ..services import work as service
router=APIRouter()
@router.get('/')
def home(request:Request):return page(request,'home.html')
@router.get('/projects')
def projects(request:Request,user=Depends(current_user),db=Depends(get_db)):return page(request,'projects.html',{'projects':work.projects(db,user.id),'user':user})
@router.post('/projects')
def new_project(request:Request,title:str=Form(''),csrf:str=Form(''),user=Depends(current_user),db=Depends(get_db)):
    csrf_check(request,csrf)
    try:project=service.new_project(db,title,user)
    except ValueError as error:return page(request,'error.html',{'message':str(error)},422)
    return RedirectResponse(f'/projects/{project.id}',status_code=303)
@router.get('/projects/{id:int}')
def project(id:int,request:Request,user=Depends(current_user),db=Depends(get_db)):return page(request,'project.html',{'project':service.require_project(db,id,user),'user':user})
@router.post('/projects/{id:int}/tasks')
def create_task(id:int,request:Request,title:str=Form(''),content:str=Form(''),csrf:str=Form(''),user=Depends(current_user),db=Depends(get_db)):
    csrf_check(request,csrf)
    try:task=service.new_task(db,id,title,content,user)
    except ValueError as error:return page(request,'error.html',{'message':str(error)},422)
    return RedirectResponse(f'/tasks/{task.id}',status_code=303)
@router.get('/tasks/{id:int}')
def task(id:int,request:Request,user=Depends(current_user),db=Depends(get_db)):return page(request,'task.html',{'task':service.require_task(db,id,user),'user':user})
@router.get('/tasks/{id:int}/edit')
def edit_form(id:int,request:Request,user=Depends(current_user),db=Depends(get_db)):return page(request,'task_edit.html',{'task':service.require_task(db,id,user),'user':user})
@router.post('/tasks/{id:int}/edit')
def edit(id:int,request:Request,title:str=Form(''),content:str=Form(''),csrf:str=Form(''),user=Depends(current_user),db=Depends(get_db)):
    csrf_check(request,csrf)
    try:service.update_task(db,id,title,content,user)
    except ValueError as error:return page(request,'error.html',{'message':str(error)},422)
    return RedirectResponse(f'/tasks/{id}',status_code=303)
@router.post('/tasks/{id:int}/complete')
def complete(id:int,request:Request,csrf:str=Form(''),user=Depends(current_user),db=Depends(get_db)):
    csrf_check(request,csrf);service.complete_task(db,id,user);return RedirectResponse(f'/tasks/{id}',status_code=303)
@router.post('/tasks/{id:int}/delete')
def delete_task(id:int,request:Request,csrf:str=Form(''),user=Depends(current_user),db=Depends(get_db)):
    csrf_check(request,csrf);task=service.require_task(db,id,user);parent=task.project_id;work.remove(db,task);return RedirectResponse(f'/projects/{parent}',status_code=303)
