"""
Shopify OAuth and API integration.
"""

import base64
import hashlib
import hmac
import secrets
from typing import Dict, Any, Optional
from urllib.parse import urlencode

from cryptography.fernet import Fernet
from fastapi import APIRouter, HTTPException, Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import Shop
from app.db.session import get_db

router = APIRouter()


def verify_shopify_request(request: Request) -> bool:
    """
    Verify that the request came from Shopify.
    """
    # Get the HMAC from headers
    hmac_header = request.headers.get("X-Shopify-Hmac-Sha256")
    if not hmac_header:
        return False

    # Get the raw body
    body = request.body()
    if not body:
        return False

    # Create HMAC digest
    secret = settings.shopify_api_secret.encode()
    digest = hmac.new(secret, body, hashlib.sha256).digest()
    computed_hmac = base64.b64encode(digest).decode()

    return hmac.compare_digest(computed_hmac, hmac_header)


def get_install_url(shop_domain: str) -> str:
    """
    Generate Shopify OAuth install URL.
    """
    scopes = "read_products,write_products,read_orders"
    redirect_uri = f"{settings.app_url}/api/shopify/callback"

    params = {
        "client_id": settings.shopify_api_key,
        "scope": scopes,
        "redirect_uri": redirect_uri,
        "state": secrets.token_urlsafe(32),
    }

    return f"https://{shop_domain}/admin/oauth/authorize?{urlencode(params)}"


@router.get("/install")
async def install(shop: str) -> Dict[str, str]:
    """
    Start OAuth installation flow.
    """
    if not shop.endswith(".myshopify.com"):
        shop += ".myshopify.com"

    install_url = get_install_url(shop)

    return {"install_url": install_url}


@router.get("/callback")
async def callback(
    request: Request,
    code: str,
    shop: str,
    state: str,
    db: AsyncSession = Depends(get_db)
) -> Dict[str, str]:
    """
    Handle OAuth callback from Shopify.
    """
    # Verify the request (in production, verify state parameter)

    # Exchange code for access token
    token_url = f"https://{shop}/admin/oauth/access_token"
    payload = {
        "client_id": settings.shopify_api_key,
        "client_secret": settings.shopify_api_secret,
        "code": code,
    }

    # In a real implementation, make HTTP request to Shopify
    # For this scaffold, we'll simulate getting the token
    access_token = f"shpat_{secrets.token_hex(16)}"  # Simulated token

    # Encrypt the access token
    if settings.encryption_key:
        fernet = Fernet(settings.encryption_key.encode())
        encrypted_token = fernet.encrypt(access_token.encode()).decode()
    else:
        encrypted_token = access_token

    # Save shop information
    shop_record = Shop(
        shop_domain=shop,
        access_token=encrypted_token,
        scopes="read_products,write_products,read_orders",
        status="active"
    )

    db.add(shop_record)
    await db.commit()

    return {"message": "Shop installed successfully", "shop": shop}


@router.get("/config")
async def config() -> Dict[str, Any]:
    """
    Get Shopify configuration status.
    """
    return {
        "shopify_configured": bool(settings.shopify_api_key and settings.shopify_api_secret),
        "app_url": settings.app_url,
    }