import enum
from sqlalchemy import Column, Integer, ForeignKey, String, Float, Enum
from .user import User
from sqlalchemy.orm import validates, relationship
from ..database import Base


class SizeEnum(enum.Enum):
    A4 = "A4"
    A3 = "A3"
    Letter = "Letter"


class OrientationEnum(enum.Enum):
    landscape = "landscape"
    portrait = "portrait"


class CategoryEnum(enum.Enum):
    CT = "CT"
    MR = "MR"
    RX = "RX"
    MG = "MG"
    US = "US"


class Template(Base):
    __tablename__ = 'templates'

    template_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(String, nullable=True)
    size = Column(
        Enum(SizeEnum),
        nullable=False,
        default=SizeEnum.A4
    )
    orientation = Column(
        Enum(OrientationEnum),
        nullable=False,
        default=OrientationEnum.landscape
    )
    margin = Column(Float, nullable=False)
    rows = Column(Integer, nullable=False)
    columns = Column(Integer, nullable=False)
    category = Column(
        Enum(CategoryEnum),
        nullable=False,
        default=CategoryEnum.RX
    )
    margin_header = Column(Float, nullable=False, default=0)

    user = relationship(User, back_populates="templates")

    @validates('margin', 'rows', 'columns', 'margin_header')
    def validate_positive(self, key, value):
        if value < 0:
            raise ValueError(f"{key} no puede ser negativo")
        return value
