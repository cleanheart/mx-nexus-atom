"""MX ATOM's strict no-paid-provider policy.

This module is an application-level allow gate. It does not magically make
online video rendering, Internet hosting, storage, or provider quotas free.
An operator must separately confirm that an endpoint is actually available
under its license/terms and that no payment credential can be charged.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum

class BackendKind(Enum):
    DEVICE = "device_local"
    SELF_HOSTED = "self_hosted_open_source"
    FREE_PROVIDER = "verified_free_provider"
    PAID_PROVIDER = "paid_provider"
    UNKNOWN = "unknown"

@dataclass(frozen=True)
class ExecutionOffer:
    task_id: str
    backend: BackendKind
    documented_free_allowance: bool
    estimated_billed_units: int
    requires_payment_method: bool
    operator_authorized: bool
    quota_remaining: int | None

class FreeOnlyError(PermissionError): pass

def authorize_zero_payment(offer: ExecutionOffer) -> bool:
    if type(offer) is not ExecutionOffer or type(offer.backend) is not BackendKind:
        raise FreeOnlyError("Invalid execution offer")
    if not isinstance(offer.task_id,str) or not offer.task_id.strip():
        raise FreeOnlyError("Missing task ID")
    if not offer.operator_authorized:
        raise FreeOnlyError("Operator authorization missing")
    if type(offer.estimated_billed_units) is not int or offer.estimated_billed_units != 0:
        raise FreeOnlyError("Billable usage forbidden")
    if offer.requires_payment_method:
        raise FreeOnlyError("Payment method is forbidden")
    if offer.backend in (BackendKind.PAID_PROVIDER,BackendKind.UNKNOWN):
        raise FreeOnlyError("Unverified or paid provider forbidden")
    if offer.backend is BackendKind.FREE_PROVIDER:
        if not offer.documented_free_allowance:
            raise FreeOnlyError("Published free allowance not verified")
        if type(offer.quota_remaining) is not int or offer.quota_remaining <= 0:
            raise FreeOnlyError("Free quota exhausted or unknown")
    elif offer.quota_remaining is not None and (type(offer.quota_remaining) is not int or offer.quota_remaining<0):
        raise FreeOnlyError("Invalid local quota")
    return True
