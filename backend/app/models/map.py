import json
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, Float, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Map(Base):
    __tablename__ = "maps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), default="未命名地图")
    pixel_scale: Mapped[float] = mapped_column(Float, default=1.0, comment="1像素=多少厘米")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    nodes: Mapped[list["Node"]] = relationship("Node", back_populates="map", cascade="all, delete-orphan")
    edges: Mapped[list["Edge"]] = relationship("Edge", back_populates="map", cascade="all, delete-orphan")
    obstacles: Mapped[list["Obstacle"]] = relationship("Obstacle", back_populates="map", cascade="all, delete-orphan")

    def to_dict(self, with_relations=False):
        d = {
            "id": self.id,
            "name": self.name,
            "pixel_scale": self.pixel_scale,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if with_relations:
            d["nodes"] = [n.to_dict() for n in self.nodes]
            d["edges"] = [e.to_dict() for e in self.edges]
            d["obstacles"] = [o.to_dict() for o in self.obstacles]
        else:
            d["nodes"] = []
            d["edges"] = []
            d["obstacles"] = []
        return d


class Node(Base):
    __tablename__ = "nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    map_id: Mapped[int] = mapped_column(Integer, ForeignKey("maps.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(64), default="")
    x: Mapped[float] = mapped_column(Float)
    y: Mapped[float] = mapped_column(Float)
    node_type: Mapped[str] = mapped_column(String(32), default="普通", comment="充电点/装卸点/路口/普通")

    map: Mapped["Map"] = relationship("Map", back_populates="nodes")
    outgoing_edges: Mapped[list["Edge"]] = relationship(
        "Edge", back_populates="source_node", foreign_keys="Edge.source_node_id", cascade="all, delete-orphan"
    )
    incoming_edges: Mapped[list["Edge"]] = relationship(
        "Edge", back_populates="target_node", foreign_keys="Edge.target_node_id", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "map_id": self.map_id,
            "name": self.name,
            "x": self.x,
            "y": self.y,
            "node_type": self.node_type,
        }


class Edge(Base):
    __tablename__ = "edges"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    map_id: Mapped[int] = mapped_column(Integer, ForeignKey("maps.id", ondelete="CASCADE"))
    source_node_id: Mapped[int] = mapped_column(Integer, ForeignKey("nodes.id", ondelete="CASCADE"))
    target_node_id: Mapped[int] = mapped_column(Integer, ForeignKey("nodes.id", ondelete="CASCADE"))
    length: Mapped[float] = mapped_column(Float, default=0.0)
    max_speed: Mapped[float] = mapped_column(Float, default=1.0, comment="m/s")
    direction: Mapped[str] = mapped_column(String(16), default="双向", comment="双向/正向/反向")

    map: Mapped["Map"] = relationship("Map", back_populates="edges")
    source_node: Mapped["Node"] = relationship("Node", back_populates="outgoing_edges", foreign_keys=[source_node_id])
    target_node: Mapped["Node"] = relationship("Node", back_populates="incoming_edges", foreign_keys=[target_node_id])

    def to_dict(self):
        return {
            "id": self.id,
            "map_id": self.map_id,
            "source_node_id": self.source_node_id,
            "target_node_id": self.target_node_id,
            "length": self.length,
            "max_speed": self.max_speed,
            "direction": self.direction,
        }
