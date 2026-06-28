from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, Float, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Obstacle(Base):
    __tablename__ = "obstacles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    map_id: Mapped[int] = mapped_column(Integer, ForeignKey("maps.id", ondelete="CASCADE"))
    x: Mapped[float] = mapped_column(Float, default=0.0)
    y: Mapped[float] = mapped_column(Float, default=0.0)
    width: Mapped[float] = mapped_column(Float, default=80.0)
    height: Mapped[float] = mapped_column(Float, default=80.0)
    rotation: Mapped[float] = mapped_column(Float, default=0.0)

    map: Mapped["Map"] = relationship("Map", back_populates="obstacles")

    def to_dict(self):
        return {
            "id": self.id,
            "map_id": self.map_id,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "rotation": self.rotation,
        }
