from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, Float, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AGV(Base):
    __tablename__ = "agvs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64), default="")
    status: Mapped[str] = mapped_column(String(32), default="空闲", comment="空闲/运行中/暂停/离线")
    current_node_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    current_x: Mapped[float] = mapped_column(Float, default=0.0)
    current_y: Mapped[float] = mapped_column(Float, default=0.0)
    speed: Mapped[float] = mapped_column(Float, default=1.0, comment="m/s")
    battery: Mapped[float] = mapped_column(Float, default=100.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "status": self.status,
            "current_node_id": self.current_node_id,
            "current_x": self.current_x,
            "current_y": self.current_y,
            "speed": self.speed,
            "battery": self.battery,
        }


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    agv_id: Mapped[int] = mapped_column(Integer, ForeignKey("agvs.id"))
    status: Mapped[str] = mapped_column(String(32), default="待规划", comment="待规划/已规划/执行中/已完成/已取消")
    start_node_id: Mapped[int] = mapped_column(Integer)
    end_node_id: Mapped[int] = mapped_column(Integer)
    path: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="JSON路径点序列")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "agv_id": self.agv_id,
            "status": self.status,
            "start_node_id": self.start_node_id,
            "end_node_id": self.end_node_id,
            "path": self.path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }
