from datetime import datetime, date

from sqlalchemy import Date, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class PodcastRecord(Base):
    """
    最简单的播客记录数据模型（数据库表）:
    - id: 主键
    - podcast_title: 播客节目的名字（例如：得意忘形）
    - episode_title: 单集标题
    - episode_number: 集数（可选，方便排序）
    - url: 播客链接（可选）
    - listened_date: 听完的日期（只要日期，不关心具体时间）
    - notes: 笔记 / 想法（长文本）
    - created_at: 创建时间（记录何时写下这条记录）
    """

    __tablename__ = "podcast_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    podcast_title: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="播客节目名称"
    )
    episode_title: Mapped[str] = mapped_column(
        String(300), nullable=False, comment="单集标题"
    )
    episode_number: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="集数，可选"
    )
    url: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="本集链接，可选"
    )

    listened_date: Mapped[date | None] = mapped_column(
        Date, nullable=True, comment="听完日期"
    )

    notes: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="个人笔记"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False, comment="记录创建时间"
    )

