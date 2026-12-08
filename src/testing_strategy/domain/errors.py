"""Erros de domínio do cálculo de preço."""


class PricingError(Exception):
    """Erro base do domínio de preços."""


class InvalidCouponError(PricingError):
    """Cupom malformado ou valor inválido."""


class CouponNotFoundError(PricingError):
    """Código de cupom não existe no repositório."""


class CouponInactiveError(PricingError):
    """Cupom desativado."""


class CouponExpiredError(PricingError):
    """Cupom fora da validade."""


class CouponMinimumNotMetError(PricingError):
    """Subtotal abaixo do mínimo exigido pelo cupom."""
