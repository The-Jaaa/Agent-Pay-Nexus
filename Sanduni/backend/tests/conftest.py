import os
from pathlib import Path


TEST_DB = Path(__file__).with_name("test_agentpay.db")
TEST_DB.unlink(missing_ok=True)
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["ADMIN_TOKEN"] = "test-admin"
os.environ["AGENTPAY_CATALOGUE"] = "basic"
for module in ("SHOPPING", "MERCHANT", "WALLET", "BANK", "AUDIT"):
    os.environ[f"{module}_SERVICE_TOKEN"] = f"test-{module.lower()}"
