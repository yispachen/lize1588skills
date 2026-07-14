#!/usr/bin/env node
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);

function parseArgs(argv) {
  const args = {};
  for (let i = 2; i < argv.length; i += 1) {
    const key = argv[i];
    if (!key.startsWith("--")) continue;
    const name = key.slice(2).replace(/-([a-z])/g, (_, ch) => ch.toUpperCase());
    const next = argv[i + 1];
    if (!next || next.startsWith("--")) {
      args[name] = true;
    } else {
      args[name] = next;
      i += 1;
    }
  }
  return args;
}

function fail(reason, details = {}) {
  process.stderr.write(JSON.stringify({ ok: false, reason, ...details }, null, 2));
  process.exit(2);
}

function findDownloaded(downloadDir, extensions) {
  if (!fs.existsSync(downloadDir)) return null;
  const files = fs
    .readdirSync(downloadDir)
    .map((name) => path.join(downloadDir, name))
    .filter((file) => fs.statSync(file).isFile());
  files.sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
  return files.find((file) => extensions.includes(path.extname(file).toLowerCase())) || null;
}

async function main() {
  const args = parseArgs(process.argv);
  if (!args.input) fail("missing_input");
  if (!args.outputDir) fail("missing_output_dir");

  fs.mkdirSync(args.outputDir, { recursive: true });
  const profileRoot =
    process.env.TURBOSCRIBE_PROFILE_ROOT ||
    path.join(process.env.USERPROFILE || process.env.HOME || process.cwd(), ".codex", "browser-profiles", "turboscribe");
  const profileDir = path.join(profileRoot, args.profile || "default");
  fs.mkdirSync(profileDir, { recursive: true });

  let chromium;
  try {
    ({ chromium } = await import("playwright"));
  } catch (error) {
    const runtimeNodeModules = path.join(
      process.env.USERPROFILE || process.env.HOME || "",
      ".cache",
      "codex-runtimes",
      "codex-primary-runtime",
      "dependencies",
      "node",
      "node_modules",
    );
    const skillNodeModules = path.join(__dirname, "..", ".tools", "node", "node_modules");
    const extraPaths = [skillNodeModules, runtimeNodeModules].filter(Boolean);
    try {
      const resolved = require.resolve("playwright", { paths: extraPaths });
      ({ chromium } = require(resolved));
    } catch (fallbackError) {
      fail("playwright_missing", {
        message: String(error?.message || error),
        fallbackMessage: String(fallbackError?.message || fallbackError),
        searchedPaths: extraPaths,
      });
    }
  }

  const browser = await chromium.launchPersistentContext(profileDir, {
    headless: false,
    acceptDownloads: true,
  });
  const page = browser.pages()[0] || (await browser.newPage());
  const traceDir = path.join(args.outputDir, "trace");
  await browser.tracing.start({ screenshots: true, snapshots: true });

  try {
    await page.goto("https://turboscribe.ai/zh-CN/dashboard", { waitUntil: "domcontentloaded", timeout: 60000 });

    const bodyText = await page.locator("body").innerText({ timeout: 10000 }).catch(() => "");
    if (/captcha|验证码|verify you are human|robot/i.test(bodyText)) {
      fail("captcha_or_bot_check");
    }
    if (/登录|sign in|log in/i.test(bodyText) && !/dashboard|上传|transcribe|转录|转译/i.test(bodyText)) {
      fail("not_logged_in");
    }
    if (/limit|quota|额度|已用完|upgrade|升级/i.test(bodyText)) {
      if (args.manualAccountSwitch) {
        process.stderr.write("TurboScribe quota/login state needs manual handling. Switch account in the opened browser, then press Enter here.\n");
        await new Promise((resolve) => process.stdin.once("data", resolve));
      } else {
        fail("quota_or_upgrade_prompt");
      }
    }

    const input = page.locator('input[type="file"]').first();
    await input.setInputFiles(args.input, { timeout: 60000 });

    const mode = String(args.mode || "whale").toLowerCase();
    const modeMatcher = new RegExp(mode, "i");
    const modeControl = page.getByText(modeMatcher).first();
    if (await modeControl.count().catch(() => 0)) {
      await modeControl.click({ timeout: 5000 }).catch(() => {});
    }

    const startButton = page
      .getByRole("button", { name: /transcribe|转录|转译|开始|upload|上传/i })
      .first();
    await startButton.click({ timeout: 30000 });

    await page
      .getByText(/complete|完成|download|下载|export|导出/i)
      .first()
      .waitFor({ timeout: 30 * 60 * 1000 });

    const downloadDir = path.join(args.outputDir, "downloads");
    fs.mkdirSync(downloadDir, { recursive: true });
    const downloadButton = page.getByRole("button", { name: /download|下载|export|导出|txt|srt/i }).first();
    const [download] = await Promise.all([
      page.waitForEvent("download", { timeout: 60000 }),
      downloadButton.click({ timeout: 30000 }),
    ]);
    const suggested = download.suggestedFilename();
    const downloadPath = path.join(downloadDir, suggested);
    await download.saveAs(downloadPath);

    const txt = path.extname(downloadPath).toLowerCase() === ".txt" ? downloadPath : findDownloaded(downloadDir, [".txt"]);
    const srt = path.extname(downloadPath).toLowerCase() === ".srt" ? downloadPath : findDownloaded(downloadDir, [".srt"]);

    const payload = {
      ok: true,
      engine: "turboscribe",
      profile: args.profile || "default",
      mode,
      downloaded_path: downloadPath,
      text_path: txt || downloadPath,
      srt_path: srt || null,
    };
    fs.writeFileSync(path.join(args.outputDir, "turboscribe_result.json"), JSON.stringify(payload, null, 2), "utf8");
    process.stdout.write(JSON.stringify(payload));
  } catch (error) {
    const screenshotPath = path.join(args.outputDir, "failure.png");
    await page.screenshot({ path: screenshotPath, fullPage: true }).catch(() => {});
    const tracePath = path.join(traceDir, "trace.zip");
    fs.mkdirSync(traceDir, { recursive: true });
    await browser.tracing.stop({ path: tracePath }).catch(() => {});
    fail("turboscribe_automation_failed", {
      message: String(error?.message || error),
      screenshot_path: screenshotPath,
      trace_path: tracePath,
    });
  } finally {
    await browser.close().catch(() => {});
  }
}

main();
