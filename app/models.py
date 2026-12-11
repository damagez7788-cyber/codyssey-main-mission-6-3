from datetime import datetime,timezone
from sqlalchemy import ForeignKey,String,Text
from sqlalchemy.orm import Mapped,mapped_column,relationship
from .database import Base
def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
class User(Base):
    __tablename__='users'
    id:Mapped[int]=mapped_column(primary_key=True)
    username:Mapped[str]=mapped_column(String(60),unique=True)
    password_hash:Mapped[str]=mapped_column(Text)
    # 사용자를 지우면 소유 프로젝트·하위 작업·세션을 함께 삭제한다.
    projects:Mapped[list['Project']]=relationship(back_populates='owner',cascade='all, delete-orphan')
    sessions:Mapped[list['LoginSession']]=relationship(back_populates='user',cascade='all, delete-orphan')
class Project(Base):
    __tablename__='projects'
    id:Mapped[int]=mapped_column(primary_key=True)
    owner_id:Mapped[int]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'))
    title:Mapped[str]=mapped_column(String(100))
    owner:Mapped[User]=relationship(back_populates='projects')
    tasks:Mapped[list['Task']]=relationship(back_populates='project',cascade='all, delete-orphan')
class Task(Base):
    __tablename__='tasks'
    id:Mapped[int]=mapped_column(primary_key=True)
    project_id:Mapped[int]=mapped_column(ForeignKey('projects.id',ondelete='CASCADE'))
    title:Mapped[str]=mapped_column(String(100))
    content:Mapped[str]=mapped_column(Text)
    status:Mapped[str]=mapped_column(String(20),default='in_progress')
    created_at:Mapped[str]=mapped_column(default=now)
    project:Mapped[Project]=relationship(back_populates='tasks')
class LoginSession(Base):
    __tablename__='login_sessions'
    token_hash:Mapped[str]=mapped_column(String(64),primary_key=True)
    user_id:Mapped[int]=mapped_column(ForeignKey('users.id',ondelete='CASCADE'))
    expires_at:Mapped[int]
    user:Mapped[User]=relationship(back_populates='sessions')
