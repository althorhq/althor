// Replaces OpeningPrintOracle (bond 100 -> 10 USDG) and the WeekendSwap that points at it, on Robinhood Chain mainnet.
// The old pair stays on chain, unused, and is recorded under data/mainnet.json "superseded".
const fs = require("node:fs"), path = require("node:path");
const { ethers, network } = require("hardhat");
const OUT = path.join(__dirname, "..", "data", "mainnet.json");
async function main() {
  if (network.name !== "rhmain") throw new Error("run with --network rhmain");
  const S = JSON.parse(fs.readFileSync(OUT, "utf8")); const [owner] = await ethers.getSigners();
  const save = () => fs.writeFileSync(OUT, JSON.stringify({ ...S, updated: new Date().toISOString() }, null, 2));
  S.superseded = S.superseded || {}; S.txs = S.txs || {}; S.done = S.done || {};
  if (!S.done.printBond10) {
    if (!S.superseded.OpeningPrintOracle) { S.superseded.OpeningPrintOracle = S.addr.OpeningPrintOracle; S.superseded.WeekendSwap = S.addr.WeekendSwap; save(); }
    const opo = await (await ethers.getContractFactory("OpeningPrintOracle", owner)).deploy(S.addr.USDG, S.addr.NyseCalendar, ethers.parseUnits("10", 6));
    await opo.waitForDeployment(); S.addr.OpeningPrintOracle = await opo.getAddress(); S.txs.OpeningPrintOracle = opo.deploymentTransaction().hash; save();
    console.log("OpeningPrintOracle", S.addr.OpeningPrintOracle, "bond", ethers.formatUnits(await opo.bond(), 6), "USDG");
    const swap = await (await ethers.getContractFactory("WeekendSwap", owner)).deploy(S.addr.USDG, S.addr.MarkOracle, S.addr.NyseCalendar, S.addr.OpeningPrintOracle);
    await swap.waitForDeployment(); S.addr.WeekendSwap = await swap.getAddress(); S.txs.WeekendSwap = swap.deploymentTransaction().hash; save();
    console.log("WeekendSwap", S.addr.WeekendSwap);
    const t = await swap.setMenu(5000, 800); await t.wait(); S.done.menu2 = t.hash;
    S.done.printBond10 = true; save();
  }
  console.log("gas left", ethers.formatEther(await ethers.provider.getBalance(owner.address)), "ETH");
}
main().catch((e) => { console.error(e); process.exit(1); });
