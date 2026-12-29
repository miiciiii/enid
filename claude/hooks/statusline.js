#!/usr/bin/env node
// Claude Code status line. No dependencies, no network, at most one git call.
'use strict';

const { execFileSync } = require('child_process');

// Tokyo Night palette (24-bit colour)
const rgb = (hex) => (text) =>
  `\x1b[38;2;${parseInt(hex.slice(0, 2), 16)};${parseInt(hex.slice(2, 4), 16)};${parseInt(hex.slice(4, 6), 16)}m${text}\x1b[0m`;

const blue = rgb('7aa2f7');
const purple = rgb('bb9af7');
const cyan = rgb('7dcfff');
const green = rgb('9ece6a');
const yellow = rgb('e0af68');
const red = rgb('f7768e');
const text = rgb('c0caf5');
const muted = rgb('737aa2');
const faint = rgb('414868');

const SEP = ` ${faint('│')} `;
const BAR_WIDTH = 10;

const isNum = (v) => typeof v === 'number' && Number.isFinite(v);
const clean = (v) => (typeof v === 'string' ? v.replace(/[\x00-\x1f\x7f-\x9f]/g, '').trim() : '');
const level = (pct) => (pct >= 85 ? red : pct >= 60 ? yellow : green);

function modelSegment(data) {
  const name = clean(data.model?.display_name) || clean(data.model?.id);
  const effort = clean(data.effort?.level);
  if (!name) return '';
  return purple(name) + (effort ? ` ${muted(effort)}` : '');
}

// Project folder name, followed by the sub-path when the cwd is below it.
function dirSegment(project, current) {
  const norm = (p) => p.replace(/\\/g, '/').replace(/\/+$/, '');
  const root = norm(project || current);
  if (!root) return '';
  const cur = norm(current || project);
  let label = root.split('/').pop() || root;
  if (cur.toLowerCase().startsWith(`${root.toLowerCase()}/`)) {
    label += cur.slice(root.length);
  } else if (cur.toLowerCase() !== root.toLowerCase()) {
    label = cur.split('/').pop() || cur;
  }
  return blue(label);
}

function gitSegment(dir) {
  if (!dir) return '';
  let out = '';
  try {
    out = execFileSync(
      'git',
      [
        '--no-optional-locks',
        // Keep the LFS filter from running during status.
        '-c', 'filter.lfs.clean=',
        '-c', 'filter.lfs.smudge=',
        '-c', 'filter.lfs.process=',
        '-c', 'filter.lfs.required=false',
        '-C', dir,
        'status', '--porcelain=v2', '--branch', '--ignore-submodules=dirty',
      ],
      { encoding: 'utf8', timeout: 500, maxBuffer: 4 * 1024 * 1024, stdio: ['ignore', 'pipe', 'ignore'], windowsHide: true },
    );
  } catch (err) {
    // Timeout or oversized output: use whatever arrived. Not a repo: empty.
    out = typeof err.stdout === 'string' ? err.stdout : '';
  }

  let head = '';
  let oid = '';
  let dirty = false;
  for (const line of out.split('\n')) {
    if (line.startsWith('# branch.head ')) head = line.slice(14);
    else if (line.startsWith('# branch.oid ')) oid = line.slice(13);
    else if (line && !line.startsWith('#')) dirty = true;
  }
  if (head === '(detached)') head = oid.slice(0, 7);
  head = clean(head);
  if (!head) return '';
  return cyan(head) + (dirty ? ` ${yellow('●')}` : '');
}

function contextSegment(data) {
  const raw = data.context_window?.used_percentage;
  if (!isNum(raw)) return '';
  const pct = Math.min(100, Math.max(0, raw));
  const filled = Math.round((pct / 100) * BAR_WIDTH);
  const color = level(pct);
  return `${muted('ctx')} ${color('━'.repeat(filled))}${faint('━'.repeat(BAR_WIDTH - filled))} ${color(`${Math.round(pct)}%`)}`;
}

// Local reset time: "10PM", or "Sat 10PM" with the day. Minutes show only when not zero.
function resetTime(epochSeconds, withDay) {
  if (!isNum(epochSeconds) || epochSeconds * 1000 <= Date.now()) return '';
  const t = new Date(Math.round(epochSeconds / 60) * 60000);
  const m = t.getMinutes();
  const time = `${t.getHours() % 12 || 12}${m ? `:${String(m).padStart(2, '0')}` : ''}${t.getHours() < 12 ? 'AM' : 'PM'}`;
  return withDay ? `${['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][t.getDay()]} ${time}` : time;
}

function limitSegment(label, window, withDay) {
  const pct = window?.used_percentage;
  if (!isNum(pct)) return '';
  const reset = resetTime(window.resets_at, withDay);
  return `${muted(label)} ${level(pct)(`${Math.round(pct)}%`)}` + (reset ? ` ${muted(reset)}` : '');
}

// Shown only without subscription limits, where the cost is what you pay.
function costSegment(data) {
  const usd = data.cost?.total_cost_usd;
  if (data.rate_limits?.five_hour || data.rate_limits?.seven_day) return '';
  if (!isNum(usd) || usd < 0.005) return '';
  return text(`$${usd.toFixed(2)}`);
}

const visibleLength = (s) => s.replace(/\x1b\[[0-9;]*m/g, '').length;

function render(data) {
  const current = clean(data.workspace?.current_dir) || clean(data.cwd);
  const project = clean(data.workspace?.project_dir);

  const where = [modelSegment(data), dirSegment(project, current), gitSegment(current || project)].filter(Boolean);
  const usage = [
    contextSegment(data),
    limitSegment('5h', data.rate_limits?.five_hour),
    limitSegment('7d', data.rate_limits?.seven_day, true),
    costSegment(data),
  ].filter(Boolean);

  const line = [...where, ...usage].join(SEP);
  // Wrap into two rows only if the terminal width is known and too small.
  const columns = Number(process.env.COLUMNS);
  if (columns > 0 && visibleLength(line) > columns - 4 && where.length && usage.length) {
    return `${where.join(SEP)}\n${usage.join(SEP)}`;
  }
  return line;
}

let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => { input += chunk; });
process.stdin.on('error', () => {});
process.stdin.on('end', () => {
  try {
    const data = JSON.parse(input.replace(/^\uFEFF/, ''));
    if (data && typeof data === 'object') process.stdout.write(render(data));
  } catch {
    // Bad input: print nothing rather than an error.
  }
});
