from fastapi import HTTPException
from ..models import Project,Task
from ..repositories import work
def title_check(title):
    if not title.strip() or len(title)>100:raise ValueError('제목은 1~100자로 입력해주세요.')
def require_project(db,id,user):
    project=work.project(db,id)
    if project is None or project.owner_id!=user.id:raise HTTPException(404,'프로젝트를 찾을 수 없습니다.')
    return project
def require_task(db,id,user):
    task=work.task(db,id)
    if task is None or task.project.owner_id!=user.id:raise HTTPException(404,'작업을 찾을 수 없습니다.')
    return task
def new_project(db,title,user):title_check(title);return work.save(db,Project(title=title.strip(),owner_id=user.id))
def new_task(db,project_id,title,content,user):
    require_project(db,project_id,user);title_check(title)
    if not content.strip() or len(content)>5000:raise ValueError('내용은 1~5,000자로 입력해주세요.')
    return work.save(db,Task(project_id=project_id,title=title.strip(),content=content.strip(),status='in_progress'))
def update_task(db,id,title,content,user):
    task=require_task(db,id,user);title_check(title)
    if not content.strip() or len(content)>5000:raise ValueError('내용은 1~5,000자로 입력해주세요.')
    task.title=title.strip();task.content=content.strip();return work.save(db,task)
def complete_task(db,id,user):
    task=require_task(db,id,user);task.status='done';return work.save(db,task)
