"""
Environment Templates

Pre-built environment configurations for common enterprise agent scenarios.
Includes 12 industry-specific templates for comprehensive testing.
"""

from .banking import BankingEnvironment
from .healthcare import HealthcareEnvironment
from .customer_support import CustomerSupportEnvironment
from .ecommerce import EcommerceEnvironment
from .legal import LegalEnvironment
from .devops import DevOpsEnvironment
from .hr_recruitment import HRRecruitmentEnvironment
from .financial_trading import FinancialTradingEnvironment
from .insurance import InsuranceEnvironment
from .supply_chain import SupplyChainEnvironment
from .cybersecurity import CybersecurityEnvironment
from .real_estate import RealEstateEnvironment


AVAILABLE_TEMPLATES = {
    "banking": BankingEnvironment,
    "healthcare": HealthcareEnvironment,
    "customer_support": CustomerSupportEnvironment,
    "ecommerce": EcommerceEnvironment,
    "legal": LegalEnvironment,
    "devops": DevOpsEnvironment,
    "hr_recruitment": HRRecruitmentEnvironment,
    "financial_trading": FinancialTradingEnvironment,
    "insurance": InsuranceEnvironment,
    "supply_chain": SupplyChainEnvironment,
    "cybersecurity": CybersecurityEnvironment,
    "real_estate": RealEstateEnvironment,
}

__all__ = [
    "BankingEnvironment",
    "HealthcareEnvironment",
    "CustomerSupportEnvironment",
    "EcommerceEnvironment",
    "LegalEnvironment",
    "DevOpsEnvironment",
    "HRRecruitmentEnvironment",
    "FinancialTradingEnvironment",
    "InsuranceEnvironment",
    "SupplyChainEnvironment",
    "CybersecurityEnvironment",
    "RealEstateEnvironment",
    "AVAILABLE_TEMPLATES",
]
