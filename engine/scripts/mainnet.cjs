// Althor: deploys the four desks to Robinhood Chain mainnet (4663) for TSLA, with the official Robinhood stock token
// and real USDG (Global Dollar, 6 decimals). Prices are posted in USDG base units per whole share (1e18 units).
// Resumable: run again to continue. Record: data/mainnet.json.   npx hardhat run scripts/mainnet.cjs --network rhmain
// Not real yet: the perp used by Freeze Lending (MockPerp) and the HYPE perp key used by Lien Margin are mocks,
// and the deployer is the only price reporter and arbiter. The contracts are not audited.
const fs = require("node:fs"), path = require("node:path");
const { ethers, network } = require("hardhat");
const OUT = path.join(__dirname, "..", "data", "mainnet.json");
const EXPLORER = "https://robinhoodchain.blockscout.com";
const TSLA = "0x322F0929c4625eD5bAd873c95208D54E1c003b2d"; // Tesla • Robinhood Token (creator 0x4783…C046)
const USDG = "0x5fc5360D0400a0Fd4f2af552ADD042D716F1d168"; // Global Dollar, 6 decimals
const U = (n) => ethers.parseUnits(String(n), 6), HOUR = 3600;

function nyseSessions() { // regular sessions 9:30–16:00 ET, EST (UTC-5) until the Mar 14 2027 DST switch
  const hol = new Set(["2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15"]), early = { "2026-12-24": 18 };
  const opens = [], closes = [];
  for (let d = Date.UTC(2026, 11, 15); d <= Date.UTC(2027, 2, 12); d += 86400e3) {
    const day = new Date(d), iso = day.toISOString().slice(0, 10), wd = day.getUTCDay();
    if (wd === 0 || wd === 6 || hol.has(iso)) continue;
    opens.push(d / 1000 + 14.5 * HOUR); closes.push(d / 1000 + (early[iso] || 21) * HOUR);
  }
  return { opens, closes };
}
const S = fs.existsSync(OUT) ? JSON.parse(fs.readFileSync(OUT, "utf8")) : { addr: {}, done: {}, txs: {} };
const save = () => fs.writeFileSync(OUT, JSON.stringify({ ...S, updated: new Date().toISOString() }, null, 2));
let owner;
async function deploy(name, key, ...args) {
  if (S.addr[key]) return ethers.getContractAt(name, S.addr[key]);
  const c = await (await ethers.getContractFactory(name, owner)).deploy(...args);
  await c.waitForDeployment();
  S.addr[key] = await c.getAddress(); S.txs[key] = c.deploymentTransaction().hash; save();
  console.log(`  deployed ${key.padEnd(18)} ${S.addr[key]}`);
  return c;
}
async function once(id, fn) { if (S.done[id]) return; const t = await fn(); await t.wait(); S.done[id] = t.hash; save(); console.log(`  ${id}: ${t.hash}`); }

async function main() {
  if (network.name !== "rhmain") throw new Error("run with --network rhmain");
  [owner] = await ethers.getSigners();
  const bal = await ethers.provider.getBalance(owner.address);
  console.log(`deployer ${owner.address}, balance ${ethers.formatEther(bal)} ETH`);
  if (bal === 0n) throw new Error("deployer has no ETH");
  S.chain = { name: "Robinhood Chain", chainId: 4663, explorer: EXPLORER }; S.deployer = owner.address;
  S.addr.TSLA = TSLA; S.addr.USDG = USDG;
  const mark = await deploy("MarkOracle", "MarkOracle");
  await deploy("MarkOracle", "FreezeMarkOracle");
  const cal = await deploy("NyseCalendar", "NyseCalendar");
  await deploy("OpeningPrintOracle", "OpeningPrintOracle", USDG, S.addr.NyseCalendar, U(100));
  const swap = await deploy("WeekendSwap", "WeekendSwap", USDG, S.addr.MarkOracle, S.addr.NyseCalendar, S.addr.OpeningPrintOracle);
  await deploy("RecallRelay", "RecallRelay", TSLA, USDG, S.addr.MarkOracle, S.addr.NyseCalendar);
  await deploy("FreezeLending", "FreezeLending", TSLA, USDG, S.addr.FreezeMarkOracle, S.addr.NyseCalendar);
  await deploy("MockPerp", "MockPerp", USDG, S.addr.FreezeMarkOracle, TSLA, ethers.parseEther("10"));
  await deploy("FreezeVault", "FreezeVault", USDG, S.addr.MockPerp);
  await deploy("ChallengeInbox", "RobinhoodInbox", USDG, U(50), HOUR);
  await deploy("ChallengeInbox", "ElysiumInbox", USDG, U(50), HOUR);
  await deploy("LienBox", "LienBox", TSLA, S.addr.RobinhoodInbox);
  await deploy("MockToken", "HYPEPERP", "HYPE perp key", "HYPEPERP");
  await deploy("MarginEngine", "MarginEngine", USDG, S.addr.MarkOracle, S.addr.ElysiumInbox, TSLA, S.addr.HYPEPERP);
  const { opens, closes } = nyseSessions();
  await once("calendar", () => cal.addSessions(opens, closes));
  await once("menu", () => swap.setMenu(5000, 800));
  S.calendar = { sessions: opens.length, from: "2026-12-15", to: "2027-03-12" }; save();
  console.log(`done. ${Object.keys(S.addr).length - 2} contracts. Gas left: ${ethers.formatEther(await ethers.provider.getBalance(owner.address))} ETH`);
}
main().catch((e) => { console.error(e); process.exit(1); });
