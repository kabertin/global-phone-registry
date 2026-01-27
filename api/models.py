from sqlalchemy import (
    Column, String, Text, Date, DateTime, Boolean, Integer,
    ForeignKey, Numeric
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from .database import Base

# =========================
# USERS
# =========================

class User(Base):
    __tablename__ = "users"

    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name = Column(Text, nullable=False)
    national_id_number = Column(Text)
    national_id_country = Column(Text)
    date_of_birth = Column(Date)
    primary_phone = Column(Text, unique=True, nullable=False)
    primary_email = Column(Text, unique=True)
    password_hash = Column(Text, nullable=False)
    kyc_status = Column(Text, default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(Text, default="active")

    kyc_documents = relationship("KycDocument", back_populates="user")
    devices = relationship("DeviceOwnership", back_populates="user")


# =========================
# KYC DOCUMENTS
# =========================

class KycDocument(Base):
    __tablename__ = "kyc_documents"

    doc_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    doc_type = Column(Text)
    doc_number = Column(Text)
    country = Column(Text)
    image_front = Column(Text)
    image_back = Column(Text)
    selfie_image = Column(Text)
    verification_status = Column(Text, default="pending")
    verified_at = Column(DateTime(timezone=True))

    user = relationship("User", back_populates="kyc_documents")


# =========================
# DEVICES
# =========================

class Device(Base):
    __tablename__ = "devices"

    device_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    manufacturer = Column(Text)
    model = Column(Text)
    device_dna_hash = Column(Text, unique=True)
    os = Column(Text)
    os_version = Column(Text)
    first_seen = Column(DateTime(timezone=True), server_default=func.now())
    current_owner_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    device_status = Column(Text, default="active")
    last_seen_ip = Column(Text)
    last_seen_country = Column(Text)

    imeis = relationship("DeviceIMEI", back_populates="device")
    sims = relationship("DeviceSIM", back_populates="device")
    ownerships = relationship("DeviceOwnership", back_populates="device")
    incidents = relationship("DeviceIncident", back_populates="device")


# =========================
# DEVICE IMEIS
# =========================

class DeviceIMEI(Base):
    __tablename__ = "device_imeis"

    imei_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.device_id"))
    imei_number = Column(Text, unique=True)
    slot_number = Column(Integer)
    first_seen = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(Text, default="active")

    device = relationship("Device", back_populates="imeis")


# =========================
# DEVICE SIMS
# =========================

class DeviceSIM(Base):
    __tablename__ = "device_sims"

    sim_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.device_id"))
    imei_id = Column(UUID(as_uuid=True), ForeignKey("device_imeis.imei_id"))
    phone_number = Column(Text)
    carrier = Column(Text)
    country = Column(Text)
    first_seen = Column(DateTime(timezone=True), server_default=func.now())
    last_seen = Column(DateTime(timezone=True))
    status = Column(Text, default="active")

    device = relationship("Device", back_populates="sims")


# =========================
# DEVICE OWNERSHIP
# =========================

class DeviceOwnership(Base):
    __tablename__ = "device_ownership"

    ownership_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.device_id"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    start_date = Column(DateTime(timezone=True), server_default=func.now())
    end_date = Column(DateTime(timezone=True))
    transfer_method = Column(Text)
    proof_document = Column(Text)

    device = relationship("Device", back_populates="ownerships")
    user = relationship("User", back_populates="devices")


# =========================
# DEVICE INCIDENTS
# =========================

class DeviceIncident(Base):
    __tablename__ = "device_incidents"

    incident_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.device_id"))
    reported_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    incident_type = Column(Text)
    report_time = Column(DateTime(timezone=True), server_default=func.now())
    last_known_location = Column(Text)
    police_report = Column(Text)
    status = Column(Text, default="open")

    device = relationship("Device", back_populates="incidents")


# =========================
# REMOTE ACTIONS
# =========================

class RemoteAction(Base):
    __tablename__ = "remote_actions"

    action_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.device_id"))
    action_type = Column(Text)
    issued_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    issued_at = Column(DateTime(timezone=True), server_default=func.now())
    executed_at = Column(DateTime(timezone=True))
    status = Column(Text, default="pending")


# =========================
# FORENSIC DATA
# =========================

class ForensicData(Base):
    __tablename__ = "forensic_data"

    data_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.device_id"))
    action_id = Column(UUID(as_uuid=True), ForeignKey("remote_actions.action_id"))
    data_type = Column(Text)
    file_url = Column(Text)
    gps_location = Column(Text)
    captured_at = Column(DateTime(timezone=True), server_default=func.now())


# =========================
# SIM ALERTS
# =========================

class SimAlert(Base):
    __tablename__ = "sim_alerts"

    alert_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.device_id"))
    phone_number = Column(Text)
    message = Column(Text)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())
    delivery_status = Column(Text)


# =========================
# PAYMENTS
# =========================

class Payment(Base):
    __tablename__ = "payments"

    payment_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    amount = Column(Numeric)
    currency = Column(Text)
    method = Column(Text)
    purpose = Column(Text)
    status = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# =========================
# AUTH FACTORS
# =========================

class AuthFactor(Base):
    __tablename__ = "auth_factors"

    factor_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    type = Column(Text)
    secret = Column(Text)
    is_active = Column(Boolean, default=True)
