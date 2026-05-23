from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import date
import models

def calcular_reserva_fiscal(db: Session, id_empresa: int, monto_bruto: Decimal):
    impuestos = db.query(models.CatalogoImpuesto).filter(
        models.CatalogoImpuesto.id_empresa == id_empresa,
        models.CatalogoImpuesto.activo == True
    ).all()

    print(f"Impuestos encontrados: {len(impuestos)}")
    for i in impuestos:
        print(f"  - {i.nombre_impuesto}: {i.tasa_porcentual}%")

    detalles = []
    reserva_total = Decimal("0.00")

    for impuesto in impuestos:
        tasa = Decimal(str(impuesto.tasa_porcentual))
        monto_impuesto = (monto_bruto * tasa / 100).quantize(Decimal("0.01"))
        reserva_total += monto_impuesto
        detalles.append({
            "id_impuesto": impuesto.id_impuesto,
            "base_gravable": monto_bruto,
            "monto_impuesto": monto_impuesto,
            "tipo_aplicacion": "Retenido"
        })

    return reserva_total, detalles

def registrar_egreso(db: Session, id_empresa: int, monto_bruto: Decimal, fecha_transaccion: date, descripcion: str = None):
    reserva_fiscal, detalles = calcular_reserva_fiscal(db, id_empresa, monto_bruto)
    monto_neto = monto_bruto - reserva_fiscal

    movimiento = models.FlujoCajaReal(
        id_empresa=id_empresa,
        tipo_movimiento="Egreso",
        monto_bruto=monto_bruto,
        monto_neto=monto_neto,
        reserva_fiscal_retenida=reserva_fiscal,
        fecha_transaccion=fecha_transaccion,
        descripcion=descripcion
    )
    db.add(movimiento)
    db.flush()

    for detalle in detalles:
        detalle_fiscal = models.DetalleFiscalMovimiento(
            id_movimiento=movimiento.id_movimiento,
            id_impuesto=detalle["id_impuesto"],
            base_gravable=detalle["base_gravable"],
            monto_impuesto=detalle["monto_impuesto"],
            tipo_aplicacion=detalle["tipo_aplicacion"]
        )
        db.add(detalle_fiscal)

    db.commit()
    db.refresh(movimiento)

    return movimiento, detalles

def confirmar_recaudo(db: Session, id_factura: int):
    factura = db.query(models.FacturaRecaudo).filter(
        models.FacturaRecaudo.id_factura == id_factura
    ).first()

    if not factura:
        return None, None, None

    if factura.estado == "Recaudada":
        return factura, None, None

    reserva_fiscal, detalles = calcular_reserva_fiscal(db, factura.id_empresa, factura.monto_bruto)
    monto_neto = factura.monto_bruto - reserva_fiscal

    movimiento = models.FlujoCajaReal(
        id_empresa=factura.id_empresa,
        id_factura=factura.id_factura,
        tipo_movimiento="Ingreso",
        monto_bruto=factura.monto_bruto,
        monto_neto=monto_neto,
        reserva_fiscal_retenida=reserva_fiscal,
        fecha_transaccion=date.today(),
        descripcion=f"Recaudo factura {factura.numero_factura}"
    )
    db.add(movimiento)
    db.flush()

    for detalle in detalles:
        detalle_fiscal = models.DetalleFiscalMovimiento(
            id_movimiento=movimiento.id_movimiento,
            id_impuesto=detalle["id_impuesto"],
            base_gravable=detalle["base_gravable"],
            monto_impuesto=detalle["monto_impuesto"],
            tipo_aplicacion=detalle["tipo_aplicacion"]
        )
        db.add(detalle_fiscal)

    factura.estado = "Recaudada"
    db.commit()
    db.refresh(movimiento)
    db.refresh(factura)

    return factura, movimiento, detalles

def analizar_flujo_caja(db: Session, id_empresa: int, fecha_desde: date, fecha_hasta: date):
    movimientos = db.query(models.FlujoCajaReal).filter(
        models.FlujoCajaReal.id_empresa == id_empresa,
        models.FlujoCajaReal.fecha_transaccion >= fecha_desde,
        models.FlujoCajaReal.fecha_transaccion <= fecha_hasta
    ).order_by(models.FlujoCajaReal.fecha_transaccion).all()

    total_ingresos_brutos = Decimal("0.00")
    total_egresos_brutos = Decimal("0.00")
    total_reserva_fiscal = Decimal("0.00")

    for mov in movimientos:
        if mov.tipo_movimiento == "Ingreso":
            total_ingresos_brutos += mov.monto_bruto
        else:
            total_egresos_brutos += mov.monto_bruto
        total_reserva_fiscal += mov.reserva_fiscal_retenida

    liquidez_neta_real = total_ingresos_brutos - total_egresos_brutos - total_reserva_fiscal

    resumen = {
        "total_ingresos_brutos": total_ingresos_brutos,
        "total_egresos_brutos": total_egresos_brutos,
        "total_reserva_fiscal": total_reserva_fiscal,
        "liquidez_neta_real": liquidez_neta_real,
        "periodo_desde": fecha_desde,
        "periodo_hasta": fecha_hasta
    }

    return resumen, movimientos

def simular_impacto(db: Session, id_empresa: int, tipo_movimiento: str, monto_bruto: Decimal):
    reserva_fiscal, detalles = calcular_reserva_fiscal(db, id_empresa, monto_bruto)
    monto_neto = monto_bruto - reserva_fiscal

    return {
        "tipo_movimiento": tipo_movimiento,
        "monto_bruto": monto_bruto,
        "reserva_fiscal_estimada": reserva_fiscal,
        "monto_neto_estimado": monto_neto,
        "detalles_fiscales": detalles,
        "advertencia": "Esta es una simulación. Ningún dato fue guardado."
    }