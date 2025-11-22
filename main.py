from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict

app = FastAPI()

origins = [
    "http://127.0.0.1:5500",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory database for accounts
accounts: Dict[str, float] = {
    "Sadaf Shahab": 5000.0,
    "Maria Khan": 1000.0,
}

app.mount("/static", StaticFiles(directory="static"), name="static")

class DepositRequest(BaseModel):
    account_name: str
    amount: float

class AuthRequest(BaseModel):
    name: str
    pin_number: str

class TransferRequest(BaseModel):
    sender_name: str
    recipient_name: str
    amount: float


@app.get("/")
async def read_root():
    return FileResponse('static/index.html')


@app.post("/deposit")
async def deposit_funds(request: DepositRequest):
    if request.account_name not in accounts:
        raise HTTPException(status_code=404, detail="Account not found")
    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Deposit amount must be positive")
    accounts[request.account_name] += request.amount
    return {
        "message": f"Successfully deposited {request.amount} to {request.account_name}",
        "current_balance": accounts[request.account_name],
    }


@app.get("/balance/{account_name}")
async def get_balance(account_name: str):
    if account_name not in accounts:
        raise HTTPException(status_code=404, detail="Account not found")
    return {"account_name": account_name, "current_balance": accounts[account_name]}

@app.post("/authenticate")
async def authenticate_user(request: AuthRequest):
    # For demonstration purposes, using hardcoded credentials
    if request.name in accounts and request.pin_number == "1234":
        return {"message": "Authentication successful!"}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.post("/bank-transfer")
async def bank_transfer(request: TransferRequest):
    if request.sender_name not in accounts:
        raise HTTPException(status_code=404, detail="Sender account not found")
    if request.recipient_name not in accounts:
        raise HTTPException(status_code=404, detail="Recipient account not found")
    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Transfer amount must be positive")
    if accounts[request.sender_name] < request.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    accounts[request.sender_name] -= request.amount
    accounts[request.recipient_name] += request.amount

    # After transfer, authenticate the recipient
    try:
        auth_request = AuthRequest(name=request.recipient_name, pin_number="1234")
        await authenticate_user(auth_request)
        print(f"Successfully authenticated {request.recipient_name}")
    except HTTPException as e:
        print(f"Failed to authenticate {request.recipient_name}: {e.detail}")


    return {
        "message": f"Successfully transferred {request.amount} from {request.sender_name} to {request.recipient_name}",
        "sender_balance": accounts[request.sender_name],
        "recipient_balance": accounts[request.recipient_name],
    }
