"""
Database models for the Shopify App Scaffold.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Shop(Base):
    """
    Shopify shop information.
    """
    __tablename__ = "shops"

    id = Column(Integer, primary_key=True, index=True)
    shop_domain = Column(String, unique=True, index=True, nullable=False)
    shop_name = Column(String, nullable=True)
    access_token = Column(Text, nullable=True)  # Encrypted
    scopes = Column(String, nullable=True)
    status = Column(String, default="inactive")  # active, inactive
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Generic CRUD model template
# This is a base class that can be extended for specific entities
class BaseCRUDModel(Base):
    """
    Base model for CRUD operations.

    Extend this class to create specific entity models.
    """
    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Example CRUD model - Products
class Product(BaseCRUDModel):
    """
    Example product model for CRUD operations.
    """
    __tablename__ = "products"

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(String(50), nullable=False)
    sku = Column(String(100), unique=True, nullable=True)
    shop_id = Column(Integer, nullable=False)  # Reference to shop