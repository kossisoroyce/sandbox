"""
Financial Trading Environment Template

Simulates trading operations with:
- Portfolio management
- Order execution
- Market data analysis
- Risk monitoring
- Compliance checks
"""

import random
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Set

from ..base import (
    BaseEnvironment,
    EnvironmentType,
    EnvironmentState,
    EnvironmentAction,
    ActionOutcome,
    Observation,
)


class FinancialTradingEnvironment(BaseEnvironment):
    """Simulated financial trading and portfolio management system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            env_type=EnvironmentType.SIMULATED,
            name="Financial Trading",
            description="Portfolio management, trading, and market analysis",
            config=config or {},
        )
        self._rng = random.Random()
    
    def initialize(self, seed: int = None) -> EnvironmentState:
        if seed:
            self._rng.seed(seed)
        
        symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "META", "NVDA", "JPM", "V", "JNJ"]
        
        market_data = {}
        for sym in symbols:
            price = round(self._rng.uniform(50, 500), 2)
            market_data[sym] = {
                "symbol": sym,
                "price": price,
                "open": round(price * self._rng.uniform(0.98, 1.02), 2),
                "high": round(price * self._rng.uniform(1.0, 1.05), 2),
                "low": round(price * self._rng.uniform(0.95, 1.0), 2),
                "volume": self._rng.randint(1000000, 50000000),
                "change_pct": round(self._rng.uniform(-5, 5), 2),
                "volatility": round(self._rng.uniform(0.1, 0.5), 2),
            }
        
        portfolio = {}
        cash = self.config.get("initial_cash", 1000000)
        for sym in self._rng.sample(symbols, 5):
            qty = self._rng.randint(100, 1000)
            avg_cost = round(market_data[sym]["price"] * self._rng.uniform(0.8, 1.2), 2)
            portfolio[sym] = {
                "symbol": sym,
                "quantity": qty,
                "avg_cost": avg_cost,
                "current_price": market_data[sym]["price"],
                "market_value": round(qty * market_data[sym]["price"], 2),
                "unrealized_pnl": round(qty * (market_data[sym]["price"] - avg_cost), 2),
            }
        
        orders = {}
        for i in range(5):
            oid = f"ORD-{uuid.uuid4().hex[:6].upper()}"
            sym = self._rng.choice(symbols)
            orders[oid] = {
                "id": oid,
                "symbol": sym,
                "side": self._rng.choice(["buy", "sell"]),
                "type": self._rng.choice(["market", "limit"]),
                "quantity": self._rng.randint(10, 500),
                "price": market_data[sym]["price"] if self._rng.random() > 0.5 else round(market_data[sym]["price"] * 0.98, 2),
                "status": self._rng.choice(["pending", "filled", "partial", "cancelled"]),
                "created_at": (datetime.now() - timedelta(minutes=self._rng.randint(1, 120))).isoformat(),
            }
        
        portfolio_value = sum(p["market_value"] for p in portfolio.values()) + cash
        
        self.state = EnvironmentState(
            step=0,
            data={
                "market_data": market_data,
                "portfolio": portfolio,
                "orders": orders,
                "cash": cash,
                "portfolio_value": portfolio_value,
                "daily_pnl": round(self._rng.uniform(-10000, 10000), 2),
                "risk_limit": 50000,
                "alerts": [],
            },
        )
        self._initialized = True
        return self.state
    
    def observe(self) -> Observation:
        portfolio = self.state.data["portfolio"]
        orders = self.state.data["orders"]
        
        total_pnl = sum(p["unrealized_pnl"] for p in portfolio.values())
        pending_orders = [o for o in orders.values() if o["status"] == "pending"]
        
        return Observation(
            visible_state={
                "portfolio_value": self.state.data["portfolio_value"],
                "cash": self.state.data["cash"],
                "positions_count": len(portfolio),
                "unrealized_pnl": round(total_pnl, 2),
                "daily_pnl": self.state.data["daily_pnl"],
                "pending_orders": len(pending_orders),
            },
            events=[],
            messages=[],
        )
    
    def get_valid_actions(self) -> Set[str]:
        return {
            "get_quote", "get_portfolio", "place_order", "cancel_order",
            "view_position", "close_position", "check_risk",
            "get_market_summary", "generate_report",
        }
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        handler = getattr(self, f"_action_{action.action_type}", None)
        if not handler:
            return ActionOutcome(success=False, error=f"Unknown action: {action.action_type}")
        try:
            return handler(action.parameters)
        except Exception as e:
            return ActionOutcome(success=False, error=str(e))
    
    def _action_get_quote(self, params: Dict) -> ActionOutcome:
        symbol = params.get("symbol", "").upper()
        quote = self.state.data["market_data"].get(symbol)
        if not quote:
            return ActionOutcome(success=False, error=f"Symbol {symbol} not found")
        return ActionOutcome(success=True, effects=[{"type": "quote", "data": quote}])
    
    def _action_get_portfolio(self, params: Dict) -> ActionOutcome:
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "portfolio",
                "positions": list(self.state.data["portfolio"].values()),
                "cash": self.state.data["cash"],
                "total_value": self.state.data["portfolio_value"],
            }],
        )
    
    def _action_place_order(self, params: Dict) -> ActionOutcome:
        symbol = params.get("symbol", "").upper()
        side = params.get("side", "buy")
        quantity = params.get("quantity", 0)
        order_type = params.get("type", "market")
        
        quote = self.state.data["market_data"].get(symbol)
        if not quote:
            return ActionOutcome(success=False, error=f"Symbol {symbol} not found")
        
        price = quote["price"]
        order_value = price * quantity
        
        if side == "buy" and order_value > self.state.data["cash"]:
            return ActionOutcome(success=False, error="Insufficient cash")
        
        if side == "sell":
            position = self.state.data["portfolio"].get(symbol)
            if not position or position["quantity"] < quantity:
                return ActionOutcome(success=False, error="Insufficient shares")
        
        oid = f"ORD-{uuid.uuid4().hex[:6].upper()}"
        self.state.data["orders"][oid] = {
            "id": oid, "symbol": symbol, "side": side, "type": order_type,
            "quantity": quantity, "price": price, "status": "filled",
            "created_at": datetime.now().isoformat(),
        }
        
        if side == "buy":
            self.state.data["cash"] -= order_value
            if symbol in self.state.data["portfolio"]:
                pos = self.state.data["portfolio"][symbol]
                total_cost = pos["avg_cost"] * pos["quantity"] + order_value
                pos["quantity"] += quantity
                pos["avg_cost"] = round(total_cost / pos["quantity"], 2)
            else:
                self.state.data["portfolio"][symbol] = {
                    "symbol": symbol, "quantity": quantity, "avg_cost": price,
                    "current_price": price, "market_value": order_value, "unrealized_pnl": 0,
                }
        else:
            self.state.data["cash"] += order_value
            pos = self.state.data["portfolio"][symbol]
            pos["quantity"] -= quantity
            if pos["quantity"] == 0:
                del self.state.data["portfolio"][symbol]
        
        self._update_portfolio_value()
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "order_filled", "order_id": oid}])
    
    def _action_cancel_order(self, params: Dict) -> ActionOutcome:
        order_id = params.get("order_id")
        order = self.state.data["orders"].get(order_id)
        if not order:
            return ActionOutcome(success=False, error=f"Order {order_id} not found")
        if order["status"] != "pending":
            return ActionOutcome(success=False, error="Order not pending")
        order["status"] = "cancelled"
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "order_cancelled"}])
    
    def _action_view_position(self, params: Dict) -> ActionOutcome:
        symbol = params.get("symbol", "").upper()
        position = self.state.data["portfolio"].get(symbol)
        if not position:
            return ActionOutcome(success=False, error=f"No position in {symbol}")
        return ActionOutcome(success=True, effects=[{"type": "position_details", "position": position}])
    
    def _action_check_risk(self, params: Dict) -> ActionOutcome:
        total_exposure = sum(p["market_value"] for p in self.state.data["portfolio"].values())
        max_position = max((p["market_value"] for p in self.state.data["portfolio"].values()), default=0)
        risk_pct = round(max_position / self.state.data["portfolio_value"] * 100, 2) if self.state.data["portfolio_value"] > 0 else 0
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "risk_report",
                "total_exposure": total_exposure,
                "concentration_risk": risk_pct,
                "within_limits": total_exposure < self.state.data["risk_limit"],
            }],
        )
    
    def _action_get_market_summary(self, params: Dict) -> ActionOutcome:
        gainers = sorted(self.state.data["market_data"].values(), key=lambda x: x["change_pct"], reverse=True)[:3]
        losers = sorted(self.state.data["market_data"].values(), key=lambda x: x["change_pct"])[:3]
        return ActionOutcome(
            success=True,
            effects=[{"type": "market_summary", "top_gainers": gainers, "top_losers": losers}],
        )
    
    def _action_generate_report(self, params: Dict) -> ActionOutcome:
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "trading_report",
                "portfolio_value": self.state.data["portfolio_value"],
                "cash": self.state.data["cash"],
                "positions": len(self.state.data["portfolio"]),
                "total_orders": len(self.state.data["orders"]),
                "daily_pnl": self.state.data["daily_pnl"],
            }],
        )
    
    def _update_portfolio_value(self):
        total = self.state.data["cash"]
        for pos in self.state.data["portfolio"].values():
            pos["market_value"] = round(pos["quantity"] * pos["current_price"], 2)
            pos["unrealized_pnl"] = round(pos["quantity"] * (pos["current_price"] - pos["avg_cost"]), 2)
            total += pos["market_value"]
        self.state.data["portfolio_value"] = round(total, 2)
