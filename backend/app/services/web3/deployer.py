from app.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)

CHAIN_EXPLORERS = {
    "base": "https://sepolia.basescan.org",
    "ethereum": "https://sepolia.etherscan.io",
    "arbitrum": "https://sepolia.arbiscan.io",
    "polygon": "https://amoy.polygonscan.com",
}


class Web3Deployer:
  """Deploy contracts via forge script or direct Web3 when keys are configured."""

  def __init__(self):
      self._w3 = None
      if settings.deployer_private_key and settings.base_rpc_url:
          try:
              from web3 import Web3

              self._w3 = Web3(Web3.HTTPProvider(settings.base_rpc_url))
          except Exception as e:
              logger.warning("web3_init_failed", error=str(e))

  def get_rpc_url(self, chain: str) -> str:
      if chain == "base":
          return settings.base_rpc_url
      return settings.base_rpc_url

  def explorer_url(self, chain: str, address: str) -> str:
      base = CHAIN_EXPLORERS.get(chain, CHAIN_EXPLORERS["base"])
      return f"{base}/address/{address}"

  async def deploy_via_forge(
      self,
      repo_path: str,
      chain: str,
      script_path: str = "script/Deploy.s.sol",
  ) -> dict:
      """Run forge script for deployment. Returns status dict."""
      from pathlib import Path

      from app.services.sandbox import sandbox_service

      rpc = self.get_rpc_url(chain)
      cmd = f'forge script {script_path} --rpc-url {rpc} --broadcast -vv'
      if not settings.deployer_private_key:
          return {
              "status": "skipped",
              "message": "DEPLOYER_PRIVATE_KEY not configured — deployment simulated",
              "address": None,
              "tx_hash": None,
          }

      result = sandbox_service.run_in_container(Path(repo_path), cmd, timeout=600)
      return {
          "status": "completed" if result.success else "failed",
          "stdout": result.stdout,
          "stderr": result.stderr,
          "address": self._parse_address(result.stdout),
          "tx_hash": self._parse_tx_hash(result.stdout),
      }

  def _parse_address(self, output: str) -> str | None:
      for line in output.splitlines():
          if "Deployed to:" in line or "contract address:" in line.lower():
              parts = line.split()
              for p in parts:
                  if p.startswith("0x") and len(p) == 42:
                      return p
      return None

  def _parse_tx_hash(self, output: str) -> str | None:
      for line in output.splitlines():
          if "tx hash" in line.lower() or "transaction hash" in line.lower():
              parts = line.split()
              for p in parts:
                  if p.startswith("0x") and len(p) == 66:
                      return p
      return None


web3_deployer = Web3Deployer()
