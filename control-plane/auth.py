from fastapi import Header, HTTPException

async def verify_token(authorization: str = Header(None)):
    if not authorization:
        # For dev/demo purposes, we might allow no auth or check a mock token
        # In production, verify JWT or API Key here
        # raise HTTPException(status_code=401, detail="Unauthorized")
        pass
    return {"user_id": "demo_user", "org_id": "demo_org"}
