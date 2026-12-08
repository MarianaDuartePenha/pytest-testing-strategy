"""API HTTP mínima de cotação (FastAPI) sobre o domínio puro."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from ..application.ports import Clock, CouponRepository
from ..application.quote_order import QuoteOrder, QuoteOrderInput
from ..domain.errors import CouponNotFoundError, PricingError


class QuoteRequest(BaseModel):
    subtotal_cents: int = Field(gt=0, le=100_000_000, description="Subtotal em centavos")
    coupon_code: str | None = Field(default=None, max_length=40)


class QuoteResponse(BaseModel):
    subtotal_cents: int
    discount_cents: int
    shipping_cents: int
    total_cents: int
    free_shipping: bool
    coupon_code: str | None


def create_app(coupons: CouponRepository, clock: Clock) -> FastAPI:
    app = FastAPI(
        title="loja_01 Pricing API",
        version="1.0.0",
        description="Cálculo de desconto, frete e total com cupom (domínio puro + FastAPI).",
    )
    use_case = QuoteOrder(coupons, clock)

    @app.exception_handler(CouponNotFoundError)
    async def _not_found(request: Request, exc: CouponNotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"error": "coupon_not_found", "detail": str(exc)},
        )

    @app.exception_handler(PricingError)
    async def _domain_error(request: Request, exc: PricingError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"error": type(exc).__name__, "detail": str(exc)},
        )

    @app.get("/health", tags=["platform"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/quotes", response_model=QuoteResponse, tags=["pricing"])
    def create_quote(payload: QuoteRequest) -> QuoteResponse:
        quote = use_case.execute(
            QuoteOrderInput(
                subtotal_cents=payload.subtotal_cents,
                coupon_code=payload.coupon_code,
            )
        )
        return QuoteResponse(
            subtotal_cents=quote.subtotal_cents,
            discount_cents=quote.discount_cents,
            shipping_cents=quote.shipping_cents,
            total_cents=quote.total_cents,
            free_shipping=quote.free_shipping,
            coupon_code=quote.coupon_code,
        )

    return app
