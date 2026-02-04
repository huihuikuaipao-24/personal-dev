from datetime import date, datetime

from pydantic import BaseModel, HttpUrl, Field  # pyright: ignore[reportMissingImports]


class PodcastRecordBase(BaseModel):
    """公共字段：新增和返回时都会用到的一部分。"""

    podcast_title: str = Field(..., max_length=200, description="播客节目名称")
    episode_title: str = Field(..., max_length=300, description="单集标题")
    episode_number: int | None = Field(
        default=None, description="集数，可选"
    )
    url: HttpUrl | None = Field(
        default=None, description="本集链接，可选"
    )
    listened_date: date | None = Field(
        default=None, description="听完日期"
    )
    notes: str | None = Field(
        default=None, description="个人笔记"
    )


class PodcastRecordCreate(PodcastRecordBase):
    """创建记录时使用的请求体模型。"""

    pass


class PodcastRecordRead(PodcastRecordBase):
    """返回给前端时使用的模型。"""

    id: int
    created_at: datetime

    class Config:
        from_attributes = True

