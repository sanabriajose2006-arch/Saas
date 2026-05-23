from pydantic import BaseModel
from datetime import date
from typing import Optional
from decimal import Decimal

class EgresoCreate(BaseModel):
    id_empresa: int
    monto_bruto: Decimal
    fecha_transaccion: date
    descripcion: Optional[str] = None

class EgresoResponse(BaseModel):
    id_movimiento: int
    id_empresa: int
    tipo_movimiento: str
    monto_bruto: Decimal
    monto_neto: Decimal
    reserva_fiscal_retenida: Decimal
    fecha_transaccion: date
    descripcion: Optional[str] = None

    class Config:
        from_attributes = True

class DetalleFiscalResponse(BaseModel):
    id_impuesto: int
    base_gravable: Decimal
    monto_impuesto: Decimal
    tipo_aplicacion: str

    class Config:
        from_attributes = True

class EgresoCompleto(BaseModel):
    movimiento: EgresoResponse
    detalles_fiscales: list[DetalleFiscalResponse]

class FacturaCreate(BaseModel):
    id_empresa: int
    numero_factura: str
    monto_bruto: Decimal
    iva_estimado: Decimal = Decimal("0.00")
    fecha_emision: date
    fecha_vencimiento: date

class FacturaResponse(BaseModel):
    id_factura: int
    id_empresa: int
    numero_factura: str
    monto_bruto: Decimal
    iva_estimado: Decimal
    fecha_emision: date
    fecha_vencimiento: date
    estado: str

    class Config:
        from_attributes = True

class FacturaActualizar(BaseModel):
    fecha_vencimiento: Optional[date] = None
    nota_seguimiento: Optional[str] = None

class ConfirmarRecaudoResponse(BaseModel):
    factura: FacturaResponse
    movimiento: EgresoResponse
    detalles_fiscales: list[DetalleFiscalResponse]

    class Config:
        from_attributes = True

class FlujoCajaResumen(BaseModel):
    total_ingresos_brutos: Decimal
    total_egresos_brutos: Decimal
    total_reserva_fiscal: Decimal
    liquidez_neta_real: Decimal
    periodo_desde: date
    periodo_hasta: date

class DetalleFlujo(BaseModel):
    id_movimiento: int
    tipo_movimiento: str
    monto_bruto: Decimal
    monto_neto: Decimal
    reserva_fiscal_retenida: Decimal
    fecha_transaccion: date
    descripcion: Optional[str] = None

    class Config:
        from_attributes = True

class FlujoCajaCompleto(BaseModel):
    resumen: FlujoCajaResumen
    movimientos: list[DetalleFlujo]

class SimuladorInput(BaseModel):
    id_empresa: int
    tipo_movimiento: str
    monto_bruto: Decimal
    fecha_estimada: date

class SimuladorResponse(BaseModel):
    tipo_movimiento: str
    monto_bruto: Decimal
    reserva_fiscal_estimada: Decimal
    monto_neto_estimado: Decimal
    detalles_fiscales: list[DetalleFiscalResponse]
    advertencia: str = "Esta es una simulación. Ningún dato fue guardado."