from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import schemas
import services

router = APIRouter(
    prefix="/egresos",
    tags=["HU-01 y HU-02 — Egresos y Reserva Fiscal"]
)

@router.post("/", response_model=schemas.EgresoCompleto)
def registrar_egreso(egreso: schemas.EgresoCreate, db: Session = Depends(get_db)):
    movimiento, detalles = services.registrar_egreso(
        db=db,
        id_empresa=egreso.id_empresa,
        monto_bruto=egreso.monto_bruto,
        fecha_transaccion=egreso.fecha_transaccion,
        descripcion=egreso.descripcion
    )

    return {
        "movimiento": movimiento,
        "detalles_fiscales": detalles
    }

@router.get("/empresa/{id_empresa}")
def listar_egresos(id_empresa: int, db: Session = Depends(get_db)):
    egresos = db.query(__import__('models').FlujoCajaReal).filter(
        __import__('models').FlujoCajaReal.id_empresa == id_empresa,
        __import__('models').FlujoCajaReal.tipo_movimiento == "Egreso"
    ).all()

    if not egresos:
        raise HTTPException(status_code=404, detail="No se encontraron egresos para esta empresa")

    return egresos