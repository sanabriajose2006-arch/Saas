from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from database import get_db
import models
import schemas

router = APIRouter(
    prefix="/facturas",
    tags=["HU-03, HU-04 y HU-06 — Gestión de Facturas"]
)

@router.post("/", response_model=schemas.FacturaResponse)
def crear_factura(factura: schemas.FacturaCreate, db: Session = Depends(get_db)):
    existente = db.query(models.FacturaRecaudo).filter(
        models.FacturaRecaudo.id_empresa == factura.id_empresa,
        models.FacturaRecaudo.numero_factura == factura.numero_factura
    ).first()
    if existente:
        raise HTTPException(status_code=400, detail="Ya existe una factura con ese número para esta empresa")

    nueva_factura = models.FacturaRecaudo(
        id_empresa=factura.id_empresa,
        numero_factura=factura.numero_factura,
        monto_bruto=factura.monto_bruto,
        iva_estimado=factura.iva_estimado,
        fecha_emision=factura.fecha_emision,
        fecha_vencimiento=factura.fecha_vencimiento,
        estado="Pendiente"
    )
    db.add(nueva_factura)
    db.commit()
    db.refresh(nueva_factura)
    return nueva_factura


@router.get("/pendientes/{id_empresa}", response_model=list[schemas.FacturaResponse])
def listar_pendientes(id_empresa: int, db: Session = Depends(get_db)):
    hoy = date.today()

    db.query(models.FacturaRecaudo).filter(
        models.FacturaRecaudo.id_empresa == id_empresa,
        models.FacturaRecaudo.estado == "Pendiente",
        models.FacturaRecaudo.fecha_vencimiento < hoy
    ).update({"estado": "Retrasada"})
    db.commit()

    facturas = db.query(models.FacturaRecaudo).filter(
        models.FacturaRecaudo.id_empresa == id_empresa,
        models.FacturaRecaudo.estado == "Pendiente"
    ).order_by(models.FacturaRecaudo.fecha_vencimiento).all()

    if not facturas:
        raise HTTPException(status_code=404, detail="No hay facturas pendientes")

    return facturas


@router.get("/retrasadas/{id_empresa}", response_model=list[schemas.FacturaResponse])
def listar_retrasadas(id_empresa: int, db: Session = Depends(get_db)):
    hoy = date.today()

    db.query(models.FacturaRecaudo).filter(
        models.FacturaRecaudo.id_empresa == id_empresa,
        models.FacturaRecaudo.estado == "Pendiente",
        models.FacturaRecaudo.fecha_vencimiento < hoy
    ).update({"estado": "Retrasada"})
    db.commit()

    facturas = db.query(models.FacturaRecaudo).filter(
        models.FacturaRecaudo.id_empresa == id_empresa,
        models.FacturaRecaudo.estado == "Retrasada"
    ).order_by(models.FacturaRecaudo.fecha_vencimiento).all()

    if not facturas:
        raise HTTPException(status_code=404, detail="No hay facturas retrasadas")

    return facturas


@router.put("/{id_factura}", response_model=schemas.FacturaResponse)
def actualizar_factura(id_factura: int, datos: schemas.FacturaActualizar, db: Session = Depends(get_db)):
    factura = db.query(models.FacturaRecaudo).filter(
        models.FacturaRecaudo.id_factura == id_factura
    ).first()

    if not factura:
        raise HTTPException(status_code=404, detail="Factura no encontrada")

    if datos.fecha_vencimiento:
        factura.fecha_vencimiento = datos.fecha_vencimiento

    db.commit()
    db.refresh(factura)
    return factura