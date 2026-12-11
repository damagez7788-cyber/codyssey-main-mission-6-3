from sqlalchemy import select
from ..models import Project,Task
def projects(db,owner_id):return list(db.scalars(select(Project).where(Project.owner_id==owner_id).order_by(Project.id.desc())))
def project(db,id):return db.get(Project,id)
def task(db,id):return db.get(Task,id)
def save(db,value):db.add(value);db.commit();db.refresh(value);return value
def remove(db,value):db.delete(value);db.commit()
