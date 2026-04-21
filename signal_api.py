from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Dict, List

app = FastAPI()

pair = ["XAUUSD", "EURUSD", "USDJPY", "GBPUSD"]

required_strategy = ["MACD", "SMC", "SCALP"]

direction = ["BUY", "SELL"]


class Trade(BaseModel):
    pair: str
    direction: str
    confidence: str
    strategy: str
    notes: Optional[str]

signal: Dict[str, List["Trade"]] = {}

@app.post("/signal")
def add_signal(trade: Trade):
    if trade.pair not in pair:
        raise HTTPException(status_code=400, detail="Unsupported currency pair")
    if trade.direction not in direction:
        raise HTTPException(status_code=400, detail="Invalid trade direction")
    if trade.strategy not in required_strategy:
        raise HTTPException(status_code=400, detail="Unsupported trading strategy")
    if trade.pair not in signal:
        signal[trade.pair] = []
    signal[trade.pair].append(trade)
    return trade

@app.get("/signal/{pair}")
def get_signal(pair: str):
    if pair not in signal:
        raise HTTPException(status_code=404, detail="No signals found for this currency pair")
    return signal[pair] 

@app.delete("/signal/{pair}")
def delete_signal(pair: str):   
    if pair not in signal:
        raise HTTPException(status_code=404, detail="No signals found for this currency pair")
    del signal[pair]
    return {"detail": "Signals deleted for the currency pair"}

@app.get("/signals")
def list_signals(strategy: str = Query(default=None), direction: str = Query(default=None), limit: int=10):
    all_signals: List[Trade] = []
    for trades in signal.values():
        all_signals.extend(trades)
    if strategy:
        all_signals = [trade for trade in all_signals if trade.strategy == strategy]
    if direction:
        all_signals = [trade for trade in all_signals if trade.direction == direction]
    return all_signals[:limit]