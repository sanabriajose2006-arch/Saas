from sqlalchemy import Column, Integer, String, Numeric, Boolean, Date, Text, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Empresa(Base):
    __tablename__ = "empresas"

    id_empresa     = Column(Integer, primary_key=True, index=True)
    nombre_empresa = Column(String(200), nullable=False)
    nit_rut        = Column(String(50), nullable=False, unique=True)
    created_at     = Column(TIMESTAMP, server_default=func.now())
    updated_at     = Column(TIMESTAMP, server_default=func.now())

    impuestos  = relationship("CatalogoImpuesto", back_populates="empresa")
    facturas   = relationship("FacturaRecaudo", back_populates="empresa")
    movimientos = relationship("FlujoCajaReal", back_populates="empresa")


class CatalogoImpuesto(Base):
    __tablename__ = "catalogo_impuestos"

    id_impuesto     = Column(Integer, primary_key=True, index=True)
    id_empresa      = Column(Integer, ForeignKey("empresas.id_empresa"), nullable=False)
    nombre_impuesto = Column(String(100), nullable=False)
    tipo_impuesto   = Column(String(30), nullable=False)
    tasa_porcentual = Column(Numeric(5, 2), nullable=False)
    activo          = Column(Boolean, default=True)
    created_at      = Column(TIMESTAMP, server_default=func.now())
    updated_at      = Column(TIMESTAMP, server_default=func.now())

    empresa  = relationship("Empresa", back_populates="impuestos")
    detalles = relationship("DetalleFiscalMovimiento", back_populates="impuesto")


class FacturaRecaudo(Base):
    __tablename__ = "facturas_recaudo"

    id_factura        = Column(Integer, primary_key=True, index=True)
    id_empresa        = Column(Integer, ForeignKey("empresas.id_empresa"), nullable=False)
    numero_factura    = Column(String(50), nullable=False)
    monto_bruto       = Column(Numeric(18, 2), nullable=False)
    iva_estimado      = Column(Numeric(18, 2), nullable=False, default=0)
    fecha_emision     = Column(Date, nullable=False)
    fecha_vencimiento = Column(Date, nullable=False)
    estado            = Column(String(20), nullable=False, default="Pendiente")
    created_at        = Column(TIMESTAMP, server_default=func.now())
    updated_at        = Column(TIMESTAMP, server_default=func.now())

    empresa     = relationship("Empresa", back_populates="facturas")
    movimientos = relationship("FlujoCajaReal", back_populates="factura")


class FlujoCajaReal(Base):
    __tablename__ = "flujo_caja_real"

    id_movimiento           = Column(Integer, primary_key=True, index=True)
    id_empresa              = Column(Integer, ForeignKey("empresas.id_empresa"), nullable=False)
    id_factura              = Column(Integer, ForeignKey("facturas_recaudo.id_factura"), nullable=True)
    tipo_movimiento         = Column(String(10), nullable=False)
    monto_bruto             = Column(Numeric(18, 2), nullable=False)
    monto_neto              = Column(Numeric(18, 2), nullable=False)
    reserva_fiscal_retenida = Column(Numeric(18, 2), nullable=False, default=0)
    fecha_transaccion       = Column(Date, nullable=False)
    descripcion             = Column(Text, nullable=True)
    created_at              = Column(TIMESTAMP, server_default=func.now())
    updated_at              = Column(TIMESTAMP, server_default=func.now())

    empresa  = relationship("Empresa", back_populates="movimientos")
    factura  = relationship("FacturaRecaudo", back_populates="movimientos")
    detalles = relationship("DetalleFiscalMovimiento", back_populates="movimiento")


class DetalleFiscalMovimiento(Base):
    __tablename__ = "detalle_fiscal_movimiento"

    id_detalle      = Column(Integer, primary_key=True, index=True)
    id_movimiento   = Column(Integer, ForeignKey("flujo_caja_real.id_movimiento"), nullable=False)
    id_impuesto     = Column(Integer, ForeignKey("catalogo_impuestos.id_impuesto"), nullable=False)
    base_gravable   = Column(Numeric(18, 2), nullable=False)
    monto_impuesto  = Column(Numeric(18, 2), nullable=False)
    tipo_aplicacion = Column(String(20), nullable=False, default="Retenido")
    created_at      = Column(TIMESTAMP, server_default=func.now())
    updated_at      = Column(TIMESTAMP, server_default=func.now())

    movimiento = relationship("FlujoCajaReal", back_populates="detalles")
    impuesto   = relationship("CatalogoImpuesto", back_populates="detalles")