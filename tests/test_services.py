import pytest
from decimal import Decimal
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base
import models
import services

DATABASE_TEST_URL = "sqlite:///./test.db"

engine_test = create_engine(
    DATABASE_TEST_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine_test)
    session = TestingSessionLocal()

    empresa = models.Empresa(
        nombre_empresa="Empresa Test",
        nit_rut="123456789-0"
    )
    session.add(empresa)
    session.flush()

    impuesto_iva = models.CatalogoImpuesto(
        id_empresa=empresa.id_empresa,
        nombre_impuesto="IVA",
        tipo_impuesto="IVA",
        tasa_porcentual=Decimal("19.00"),
        activo=True
    )
    impuesto_rete = models.CatalogoImpuesto(
        id_empresa=empresa.id_empresa,
        nombre_impuesto="Retención",
        tipo_impuesto="RETEFUENTE",
        tasa_porcentual=Decimal("2.50"),
        activo=True
    )
    session.add(impuesto_iva)
    session.add(impuesto_rete)
    session.commit()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine_test)


def test_calcular_reserva_fiscal(db):
    empresa = db.query(models.Empresa).first()
    monto_bruto = Decimal("1000000.00")

    reserva, detalles = services.calcular_reserva_fiscal(db, empresa.id_empresa, monto_bruto)

    assert reserva == Decimal("215000.00")
    assert len(detalles) == 2
    assert detalles[0]["monto_impuesto"] == Decimal("190000.00")
    assert detalles[1]["monto_impuesto"] == Decimal("25000.00")


def test_registrar_egreso(db):
    empresa = db.query(models.Empresa).first()
    monto_bruto = Decimal("1000000.00")

    movimiento, detalles = services.registrar_egreso(
        db=db,
        id_empresa=empresa.id_empresa,
        monto_bruto=monto_bruto,
        fecha_transaccion=date.today(),
        descripcion="Test egreso"
    )

    assert movimiento.tipo_movimiento == "Egreso"
    assert movimiento.monto_bruto == monto_bruto
    assert movimiento.monto_neto == Decimal("785000.00")
    assert movimiento.reserva_fiscal_retenida == Decimal("215000.00")
    assert len(detalles) == 2


def test_confirmar_recaudo(db):
    empresa = db.query(models.Empresa).first()

    factura = models.FacturaRecaudo(
        id_empresa=empresa.id_empresa,
        numero_factura="FAC-TEST-001",
        monto_bruto=Decimal("2000000.00"),
        iva_estimado=Decimal("380000.00"),
        fecha_emision=date.today(),
        fecha_vencimiento=date.today(),
        estado="Pendiente"
    )
    db.add(factura)
    db.commit()

    factura_actualizada, movimiento, detalles = services.confirmar_recaudo(db, factura.id_factura)

    assert factura_actualizada.estado == "Recaudada"
    assert movimiento.tipo_movimiento == "Ingreso"
    assert movimiento.monto_bruto == Decimal("2000000.00")
    assert movimiento.monto_neto == Decimal("1570000.00")
    assert movimiento.reserva_fiscal_retenida == Decimal("430000.00")


def test_confirmar_recaudo_ya_recaudada(db):
    empresa = db.query(models.Empresa).first()

    factura = models.FacturaRecaudo(
        id_empresa=empresa.id_empresa,
        numero_factura="FAC-TEST-002",
        monto_bruto=Decimal("2000000.00"),
        iva_estimado=Decimal("380000.00"),
        fecha_emision=date.today(),
        fecha_vencimiento=date.today(),
        estado="Recaudada"
    )
    db.add(factura)
    db.commit()

    factura_actualizada, movimiento, detalles = services.confirmar_recaudo(db, factura.id_factura)

    assert factura_actualizada.estado == "Recaudada"
    assert movimiento is None


def test_simular_impacto(db):
    empresa = db.query(models.Empresa).first()
    monto_bruto = Decimal("10000000.00")

    resultado = services.simular_impacto(
        db=db,
        id_empresa=empresa.id_empresa,
        tipo_movimiento="Ingreso",
        monto_bruto=monto_bruto
    )

    assert resultado["monto_neto_estimado"] == Decimal("7850000.00")
    assert resultado["reserva_fiscal_estimada"] == Decimal("2150000.00")
    assert len(resultado["detalles_fiscales"]) == 2
    assert resultado["advertencia"] == "Esta es una simulación. Ningún dato fue guardado."


def test_analizar_flujo_caja(db):
    empresa = db.query(models.Empresa).first()

    movimiento1 = models.FlujoCajaReal(
        id_empresa=empresa.id_empresa,
        tipo_movimiento="Ingreso",
        monto_bruto=Decimal("5000000.00"),
        monto_neto=Decimal("3925000.00"),
        reserva_fiscal_retenida=Decimal("1075000.00"),
        fecha_transaccion=date(2026, 5, 1)
    )
    movimiento2 = models.FlujoCajaReal(
        id_empresa=empresa.id_empresa,
        tipo_movimiento="Egreso",
        monto_bruto=Decimal("1000000.00"),
        monto_neto=Decimal("785000.00"),
        reserva_fiscal_retenida=Decimal("215000.00"),
        fecha_transaccion=date(2026, 5, 15)
    )
    db.add(movimiento1)
    db.add(movimiento2)
    db.commit()

    resumen, movimientos = services.analizar_flujo_caja(
        db=db,
        id_empresa=empresa.id_empresa,
        fecha_desde=date(2026, 1, 1),
        fecha_hasta=date(2026, 12, 31)
    )

    assert resumen["total_ingresos_brutos"] == Decimal("5000000.00")
    assert resumen["total_egresos_brutos"] == Decimal("1000000.00")
    assert resumen["total_reserva_fiscal"] == Decimal("1290000.00")
    assert resumen["liquidez_neta_real"] == Decimal("2710000.00")
    assert len(movimientos) == 2