from sqlalchemy import (
    Column, Integer, String, Boolean, Text, ForeignKey,
    DateTime, ARRAY, Float
)
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func

Base = declarative_base()

# -------------------------
# companies
# -------------------------
class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True)
    yc_company_id = Column(String, unique=True, index=True)
    name = Column(String, nullable=False)
    domain = Column(String)
    first_seen_at = Column(DateTime, default=func.now())
    last_seen_at = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)

    snapshots = relationship("CompanySnapshot", back_populates="company")
    enrichment = relationship("CompanyWebEnrichment", back_populates="company")


# -------------------------
# company_snapshots
# -------------------------
class CompanySnapshot(Base):
    __tablename__ = "company_snapshots"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    batch = Column(String)
    stage = Column(String)
    description = Column(Text)
    location = Column(String)
    tags = Column(ARRAY(String))
    employee_range = Column(String)
    scraped_at = Column(DateTime, default=func.now())
    data_hash = Column(String, index=True)

    company = relationship("Company", back_populates="snapshots")


# -------------------------
# company_web_enrichment
# -------------------------
class CompanyWebEnrichment(Base):
    __tablename__ = "company_web_enrichment"

    company_id = Column(Integer, ForeignKey("companies.id"), primary_key=True)
    has_careers_page = Column(Boolean)
    has_blog = Column(Boolean)
    contact_email = Column(String)
    scraped_at = Column(DateTime, default=func.now())

    company = relationship("Company", back_populates="enrichment")


# -------------------------
# scrape_runs
# -------------------------
class ScrapeRun(Base):
    __tablename__ = "scrape_runs"

    id = Column(Integer, primary_key=True)
    started_at = Column(DateTime)
    ended_at = Column(DateTime)
    total_companies = Column(Integer)
    new_companies = Column(Integer)
    updated_companies = Column(Integer)
    unchanged_companies = Column(Integer)
    failed_companies = Column(Integer)
    avg_time_per_company_ms = Column(Float)
