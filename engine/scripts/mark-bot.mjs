// Althor mark bot + keeper: keeps the mainnet desks priced and settles what is due.
// Keeper duties each cycle: report the TSLA opening print 2 minutes after the NYSE open (needs a 100 USDG bond in the
// wallet), finalize unchallenged prints after 30 minutes, settle Weekend Swap trades whose print is final.
// Every cycle it reads the xyz:TSLA perp mark (Hyperliquid, trades 24/7) and the HYPE perp mark, checks TSLA against
// Yahoo Finance, and posts USDG-per-share prices (6 decimals) to the mainnet oracles:
//   MarkOracle        TSLA      (Weekend Swap, Recall Relay, Lien Margin collateral)
//   MarkOracle        HYPEPERP  (Lien Margin perp leg)
//   FreezeMarkOracle  TSLA      (Freeze Lending, its hedge)
// The desks reject marks older than 10 minutes, so the default cycle is 8 minutes.
//
//   node scripts/mark-bot.mjs            run forever
//   node scripts/mark-bot.mjs --once     one cycle, then exit
// Env: ALTHOR_MAINNET_KEY (key file path), MARK_INTERVAL_SEC (default 480), MAX_DIVERGENCE (default 0.08)
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { ethers } from "ethers";

const here = path.dirname(fileURLToPath(import.meta.url));
const M = JSON.parse(fs.readFileSync(path.join(here, "..", "data", "mainnet.json"), "utf8"));
const LOG = process.env.MARK_LOG || path.join(here, "..", "data", "mark-bot.log");
const RPC = "https://rpc.mainnet.chain.robinhood.com";
const keyFile = process.env.ALTHOR_MAINNET_KEY || path.join(os.homedir(), ".althor-mainnet", "deployer.key");
const INTERVAL = Number(process.env.MARK_INTERVAL_SEC || 480) * 1000;
const MAX_DIV = Number(process.env.MAX_DIVERGENCE || 0.08);
const MIN_ETH = ethers.parseEther("0.0003");

const provider = new ethers.JsonRpcProvider(RPC, 4663, { staticNetwork: true });
const wallet = new ethers.Wallet(fs.readFileSync(keyFile, "utf8").trim(), provider);
const abi = ["function set(address asset, uint256 price)", "function price(address asset, uint256 maxAge) view returns (uint256)"];
const mark = new ethers.Contract(M.addr.MarkOracle, abi, wallet);
const freezeMark = new ethers.Contract(M.addr.FreezeMarkOracle, abi, wallet);
const cal = new ethers.Contract(M.addr.NyseCalendar, ["function sessionAt(uint256) view returns (bool,uint256)", "function session(uint256) view returns (uint64,uint64)"], provider);
const opo = new ethers.Contract(M.addr.OpeningPrintOracle, ["function report(address,uint256,uint256)", "function finalize(address,uint256)", "function bond() view returns (uint256)",
  "function reports(address,uint256) view returns (address reporter,uint256 price,uint64 at,address challenger,uint256 challengePrice,bool resolved,bool final_)"], wallet);
const swap = new ethers.Contract(M.addr.WeekendSwap, ["function tradeCount() view returns (uint256)", "function settle(uint256)",
  "function trades(uint256) view returns (address buyer,address seller,address asset,uint256 qty,uint256 p0,uint256 px,uint256 alphaBps,uint256 collarBps,uint256 margin,uint256 session,uint64 at,bool settled)"], wallet);
const usdgT = new ethers.Contract(M.addr.USDG, ["function balanceOf(address) view returns (uint256)", "function allowance(address,address) view returns (uint256)", "function approve(address,uint256) returns (bool)"], wallet);

const log = (msg) => { const l = `${new Date().toISOString()} ${msg}`; console.log(l); fs.appendFileSync(LOG, l + "\n"); };
const usdg = (px) => ethers.parseUnits(px.toFixed(6), 6);

async function hl(dex) {
  const r = await fetch("https://api.hyperliquid.xyz/info", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(dex ? { type: "metaAndAssetCtxs", dex } : { type: "metaAndAssetCtxs" }) });
  const [meta, ctx] = await r.json();
  return Object.fromEntries(meta.universe.map((a, i) => [a.name, Number(ctx[i].markPx)]));
}
async function yahoo(sym) {
  const r = await fetch(`https://query1.finance.yahoo.com/v8/finance/chart/${sym}?interval=1d&range=1d`, { headers: { "user-agent": "Mozilla/5.0" } });
  return (await r.json()).chart.result[0].meta.regularMarketPrice;
}

async function cycle() {
  const [xyz, main, ref] = await Promise.all([hl("xyz"), hl(), yahoo("TSLA").catch(() => null)]);
  const tsla = xyz["xyz:TSLA"], hype = main["HYPE"];
  if (!(tsla > 0) || !(hype > 0)) throw new Error(`bad marks tsla=${tsla} hype=${hype}`);
  if (ref && Math.abs(tsla / ref - 1) > MAX_DIV) { log(`SKIP tsla perp ${tsla} vs yahoo ${ref}: more than ${MAX_DIV * 100}% apart`); return; }
  const bal = await provider.getBalance(wallet.address);
  if (bal < MIN_ETH) log(`WARN gas low: ${ethers.formatEther(bal)} ETH left on ${wallet.address}`);
  let nonce = await provider.getTransactionCount(wallet.address, "pending");
  const txs = [
    await mark.set(M.addr.TSLA, usdg(tsla), { nonce: nonce++ }),
    await mark.set(M.addr.HYPEPERP, usdg(hype), { nonce: nonce++ }),
    await freezeMark.set(M.addr.TSLA, usdg(tsla), { nonce: nonce++ }),
  ];
  const rc = await Promise.all(txs.map((t) => t.wait()));
  const fee = rc.reduce((a, r) => a + r.fee, 0n);
  log(`posted TSLA ${tsla} (yahoo ${ref ?? "n/a"}) HYPE ${hype} | fee ${ethers.formatEther(fee)} ETH | gas left ${ethers.formatEther(bal - fee)} | ${txs[0].hash}`);
}


// Opening print of the current session: the first 1-minute TSLA candle at or after the NYSE open (Yahoo Finance).
async function openingPrint(openTs) {
  const r = await fetch(`https://query1.finance.yahoo.com/v8/finance/chart/TSLA?interval=1m&period1=${openTs}&period2=${openTs + 600}`, { headers: { "user-agent": "Mozilla/5.0" } });
  const q = (await r.json()).chart.result[0]; const ts = q.timestamp || [], o = q.indicators.quote[0].open || [];
  for (let i = 0; i < ts.length; i++) if (ts[i] >= openTs && o[i] > 0) return o[i];
  return null;
}
let lastNote = "";
const note = (m) => { if (m !== lastNote) { log(m); lastNote = m; } };
async function keeper() {
  const now = Math.floor(Date.now() / 1000);
  const [inSession, idx] = await cal.sessionAt(now);
  // 1. report today's opening print, 2 minutes after the open
  if (inSession) {
    const [open] = await cal.session(idx);
    const r = await opo.reports(M.addr.TSLA, idx);
    if (r.reporter === ethers.ZeroAddress && now >= Number(open) + 120) {
      const bond = await opo.bond(), bal = await usdgT.balanceOf(wallet.address);
      if (bal < bond) note(`PRINT waiting: needs ${ethers.formatUnits(bond, 6)} USDG bond in ${wallet.address} (has ${ethers.formatUnits(bal, 6)})`);
      else {
        const px = await openingPrint(Number(open));
        if (!px) note(`PRINT waiting: no opening candle yet for session ${idx}`);
        else {
          if ((await usdgT.allowance(wallet.address, M.addr.OpeningPrintOracle)) < bond) await (await usdgT.approve(M.addr.OpeningPrintOracle, ethers.MaxUint256)).wait();
          const t = await opo.report(M.addr.TSLA, idx, usdg(px)); await t.wait();
          log(`PRINT reported session ${idx}: TSLA opened at ${px} | ${t.hash}`);
        }
      }
    }
  }
  // 2. finalize unchallenged prints after the 30-minute window (this session and the previous one)
  for (const s of [Number(idx), Number(idx) - 1]) {
    if (s < 0) continue;
    const r = await opo.reports(M.addr.TSLA, s);
    if (r.reporter !== ethers.ZeroAddress && !r.final_ && r.challenger === ethers.ZeroAddress && now >= Number(r.at) + 1800) {
      const t = await opo.finalize(M.addr.TSLA, s); await t.wait(); log(`PRINT finalized session ${s}: ${ethers.formatUnits(r.price, 6)} | ${t.hash}`);
    }
    if (r.challenger !== ethers.ZeroAddress && !r.resolved) note(`PRINT session ${s} is CHALLENGED at ${ethers.formatUnits(r.challengePrice, 6)}: the arbiter has to resolve it`);
  }
  // 3. settle Weekend Swap trades whose opening print is final
  const n = Number(await swap.tradeCount());
  for (let i = 0; i < n; i++) {
    const t = await swap.trades(i); if (t.settled) continue;
    const r = await opo.reports(t.asset, t.session);
    if (r.final_) { const x = await swap.settle(i); await x.wait(); log(`SWAP settled trade ${i} on print ${ethers.formatUnits(r.price, 6)} | ${x.hash}`); }
  }
}

const once = process.argv.includes("--once");
log(`mark bot ${wallet.address}, every ${INTERVAL / 1000}s`);
for (;;) {
  try { await cycle(); } catch (e) { log(`ERROR marks: ${e.shortMessage || e.message}`); }
  try { await keeper(); } catch (e) { log(`ERROR keeper: ${e.shortMessage || e.message}`); }
  if (once) break;
  await new Promise((r) => setTimeout(r, INTERVAL));
}
