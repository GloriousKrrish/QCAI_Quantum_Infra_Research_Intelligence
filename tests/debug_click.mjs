import { spawn } from 'node:child_process';
import { setTimeout as sleep } from 'node:timers/promises';

const CHROME_PATH = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const CDP_PORT = 9222;
const FRONTEND_URL = 'http://localhost:8080/quantum';

async function test() {
  const chromeProcess = spawn(CHROME_PATH, [
    '--headless=new',
    `--remote-debugging-port=${CDP_PORT}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-gpu',
    'about:blank'
  ], { stdio: 'ignore' });

  await sleep(1500);

  const listRes = await fetch(`http://127.0.0.1:${CDP_PORT}/json/list`);
  const targets = await listRes.json();
  const tab = targets.find(t => t.type === 'page') || targets[0];
  const ws = new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);

  let idCounter = 1;
  function send(method, params = {}) {
    return new Promise((resolve) => {
      const curId = idCounter++;
      const handler = (evt) => {
        const m = JSON.parse(evt.data);
        if (m.id === curId) {
          ws.removeEventListener('message', handler);
          resolve(m.result);
        }
      };
      ws.addEventListener('message', handler);
      ws.send(JSON.stringify({ id: curId, method, params }));
    });
  }

  await send('Page.enable');
  await send('Runtime.enable');
  await send('Page.navigate', { url: FRONTEND_URL });

  console.log('Waiting for initial simulation...');
  await sleep(6000);

  // Click on "4. Measurement Explorer"
  const clickRes = await send('Runtime.evaluate', {
    expression: `
      (() => {
        const buttons = Array.from(document.querySelectorAll('button'));
        const tabBtn = buttons.find(b => b.textContent && b.textContent.includes('Measurement Explorer'));
        if (!tabBtn) return { found: false };
        tabBtn.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window }));
        return { found: true, text: tabBtn.textContent };
      })()
    `,
    returnByValue: true
  });
  console.log('Click result:', clickRes);

  await sleep(1500);

  const domCheck = await send('Runtime.evaluate', {
    expression: `
      (() => {
        const text = document.body.innerText;
        return {
          hasTotalShots: text.includes('Total Projective Shots'),
          hasUnique: text.includes('Unique Bitstrings'),
          hasFreq: text.includes('Most Frequent Outcome'),
          slice: text.slice(text.indexOf('4. Measurement Explorer'), text.indexOf('4. Measurement Explorer') + 300)
        };
      })()
    `,
    returnByValue: true
  });
  console.log('DOM check after click:', domCheck);

  ws.close();
  chromeProcess.kill();
}

test().catch(console.error);

