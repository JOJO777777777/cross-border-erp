/* 跨境智造 ERP · 前端应用（无外部依赖，桌面 / 手机自适应） */
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));

const ICONS = {
  dashboard: '<path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9 21v-6h6v6"/>',
  orders: '<path d="M6 3h12l2 4v14H4V7z"/><path d="M4 7h16"/><path d="M9 12h6M9 16h4"/>',
  products: '<path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/>',
  inventory: '<path d="M3 8l9-4 9 4v8l-9 4-9-4z"/><path d="M3 12l9 4 9-4M12 16v4"/>',
  purchases: '<path d="M4 4h16v4H4z"/><path d="M6 8v12h12V8"/><path d="M9 13h6"/>',
  logistics: '<path d="M3 7h11v10H3z"/><path d="M14 10h4l3 3v4h-7z"/><circle cx="7" cy="18" r="2"/><circle cx="18" cy="18" r="2"/>',
  finance: '<path d="M3 6h18v12H3z"/><path d="M3 10h18"/><path d="M7 15h4"/>',
  analytics: '<path d="M4 20V11M10 20V5M16 20v-7M22 20V8"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1-2 2-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.5V21h-3v-.1a1.7 1.7 0 0 0-1-1.5 1.7 1.7 0 0 0-1.9.3l-.1.1-2-2 .1-.1a1.7 1.7 0 0 0 .3-1.9 1.7 1.7 0 0 0-1.5-1H3v-3h.1a1.7 1.7 0 0 0 1.5-1 1.7 1.7 0 0 0-.3-1.9l-.1-.1 2-2 .1.1a1.7 1.7 0 0 0 1.9.3H9a1.7 1.7 0 0 0 1-1.5V3h3v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.9-.3l.1-.1 2 2-.1.1a1.7 1.7 0 0 0-.3 1.9V9a1.7 1.7 0 0 0 1.5 1H21v3h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
  box: '<path d="M3 8l9-4 9 4v8l-9 4-9-4z"/>',
  alert: '<path d="M12 3L2 20h20z"/><path d="M12 9v5M12 17h.01"/>',
  truck: '<path d="M3 7h11v10H3z"/><path d="M14 10h4l3 3v4h-7z"/>',
  chart: '<path d="M4 20V11M10 20V5M16 20v-7M22 20V8"/>',
  wallet: '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M16 12h2"/>',
  trend: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
  empty: '<path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4"/>',
  agent: '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M18 16l.8 2.2L21 19l-2.2.8L18 22l-.8-2.2L15 19l2.2-.8z"/>',
};
const icon = (name) => `<svg viewBox="0 0 24 24">${ICONS[name] || ICONS.box}</svg>`;

const NAV = [
  { id: 'dashboard', label: '工作台', sub: '经营总览与实时数据', icon: 'dashboard' },
  { id: 'agent', label: 'AI Agent', sub: '智能运营诊断与自动执行', icon: 'agent' },
  { id: 'orders', label: '订单管理', sub: '多平台订单全生命周期', icon: 'orders' },
  { id: 'products', label: '商品管理', sub: 'SKU 与定价中心', icon: 'products' },
  { id: 'inventory', label: '库存管理', sub: '多仓库存与调拨预警', icon: 'inventory' },
  { id: 'purchases', label: '采购管理', sub: '供应商与采购入库', icon: 'purchases' },
  { id: 'logistics', label: '物流发货', sub: '发货与轨迹跟踪', icon: 'logistics' },
  { id: 'finance', label: '财务核算', sub: '成本、佣金与净利润', icon: 'finance' },
  { id: 'analytics', label: '数据分析', sub: '销售、平台与利润洞察', icon: 'analytics' },
  { id: 'settings', label: '系统设置', sub: '汇率、平台与数据备份', icon: 'settings' },
];
const TABS = ['dashboard', 'orders', 'products', 'inventory'];
const STATUS_STYLE = {
  '待发货': 'badge-warning', '待付款': 'badge-gray', '已发货': 'badge-info',
  '已完成': 'badge-success', '已取消': 'badge-gray', '退款': 'badge-danger',
  '待到货': 'badge-warning', '运输中': 'badge-info', '已入库': 'badge-success',
  '已签收': 'badge-success', '在售': 'badge-success', '下架': 'badge-gray',
};
const PALETTE = ['#4f46e5', '#0ea5e9', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#14b8a6', '#f97316', '#ec4899'];

const state = {
  data: {}, view: 'dashboard', page: 1, pageSize: 12,
  filters: { orderStatus: '全部', orderPlatform: '全部', orderSearch: '', productSearch: '', productCat: '全部',
             invWarehouse: '全部', invSearch: '', invTab: '库存', purchaseStatus: '全部', shipStatus: '全部', finSearch: '' },
  agent: { briefing: null, history: { messages: [], actions: [] }, tab: 'chat' },
};

/* ---------- 基础工具 ---------- */
async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
    body: options.body ? JSON.stringify(options.body) : undefined,
  });
  const json = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(json.error || `请求失败 (${res.status})`);
  return json;
}
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const cfg = () => state.data.config || {};
const fx = (cur) => (cfg().fx || {})[cur] || 1;
const cny = (amount, cur = 'CNY') => Number(amount || 0) * fx(cur);
const fmt = (n, digits = 2) => Number(n || 0).toLocaleString('zh-CN', { minimumFractionDigits: digits, maximumFractionDigits: digits });
const money = (n, digits = 2) => '¥' + fmt(n, digits);
const fmtCur = (n, cur) => `${cur || 'CNY'} ${fmt(n, 2)}`;
const pct = (n) => fmt(n, 1) + '%';
const pad2 = (n) => String(n).padStart(2, '0');
const localDate = (d) => `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
const ym = (d) => localDate(d).slice(0, 7);
const today = () => localDate(new Date());
const badge = (text) => `<span class="badge ${STATUS_STYLE[text] || 'badge-primary'}">${esc(text)}</span>`;
const getById = (table, id) => (state.data[table] || []).find((r) => r.id === Number(id));
const productName = (id) => getById('products', id)?.name || '—';
const productSku = (id) => getById('products', id)?.sku || '—';
const warehouseName = (id) => getById('warehouses', id)?.name || '—';
const supplierName = (id) => getById('suppliers', id)?.name || '—';

function toast(msg, type = '') {
  const el = document.createElement('div');
  el.className = 'toast ' + type;
  el.textContent = msg;
  $('#toastWrap').appendChild(el);
  setTimeout(() => el.remove(), 2800);
}
function catchErr(e) { toast(e.message || '操作失败', 'error'); }

function orderFinance(o) {
  const r = fx(o.currency);
  const revenue = (o.unit_price || 0) * (o.qty || 1) * r;
  const cost = (getById('products', o.product_id)?.cost || 0) * (o.qty || 1);
  const commission = revenue * (o.commission_rate || 0);
  const shipping = (o.shipping_fee || 0) * r;
  const profit = revenue - cost - commission - shipping;
  return { revenue, cost, commission, shipping, profit, margin: revenue ? (profit / revenue) * 100 : 0, rate: r };
}
function validOrders() { return (state.data.orders || []).filter((o) => o.status !== '已取消' && o.status !== '退款'); }
function monthOf(s) { return String(s || '').slice(0, 7); }
function currentMonth() { return today().slice(0, 7); }
function totalExpense(from, to) {
  return (state.data.expenses || []).filter((e) => (!from || e.date >= from) && (!to || e.date <= to))
    .reduce((s, e) => s + cny(e.amount, e.currency), 0);
}
function stockFor(pid, wid) {
  const row = (state.data.inventory || []).find((i) => i.product_id === Number(pid) && i.warehouse_id === Number(wid));
  return row ? row.available : 0;
}
function productStock(pid) {
  return (state.data.inventory || []).filter((i) => i.product_id === Number(pid))
    .reduce((s, i) => s + (i.available || 0), 0);
}
function lowStockItems() {
  return (state.data.inventory || []).filter((i) => i.available <= (i.safety ?? 10))
    .sort((a, b) => a.available - b.available);
}

/* ---------- 弹窗与表单 ---------- */
function openModal(title, body, foot = '') {
  $('#modalTitle').textContent = title;
  $('#modalBody').innerHTML = body;
  $('#modalFoot').innerHTML = foot;
  $('#modalMask').classList.add('show');
}
function closeModal() { $('#modalMask').classList.remove('show'); }

function fieldHtml(f, val) {
  const v = val ?? f.value ?? '';
  const req = f.required ? ' <span class="req">*</span>' : '';
  const cls = `form-field ${f.full ? 'full' : ''}`;
  let input = '';
  if (f.type === 'select') {
    const opts = (typeof f.options === 'function' ? f.options() : f.options || []).map((o) => {
      const val = typeof o === 'object' ? o.value : o;
      const lab = typeof o === 'object' ? o.label : o;
      return `<option value="${esc(val)}" ${String(v) === String(val) ? 'selected' : ''}>${esc(lab)}</option>`;
    }).join('');
    input = `<select name="${f.name}" ${f.required ? 'required' : ''}>${f.placeholder ? `<option value="">${esc(f.placeholder)}</option>` : ''}${opts}</select>`;
  } else if (f.type === 'textarea') {
    input = `<textarea name="${f.name}" rows="3" placeholder="${esc(f.placeholder || '')}" ${f.required ? 'required' : ''}>${esc(v)}</textarea>`;
  } else {
    input = `<input name="${f.name}" type="${f.type || 'text'}" value="${esc(v)}" placeholder="${esc(f.placeholder || '')}" ${f.step ? `step="${f.step}"` : ''} ${f.required ? 'required' : ''} ${f.min !== undefined ? `min="${f.min}"` : ''}>`;
  }
  return `<div class="${cls}"><label>${esc(f.label)}${req}</label>${input}${f.hint ? `<div class="form-hint">${esc(f.hint)}</div>` : ''}</div>`;
}
function openForm(title, fields, values, submitText, onSubmit) {
  const body = `<form id="erpForm"><div class="form-grid">${fields.map((f) => fieldHtml(f, values?.[f.name])).join('')}</div></form>`;
  const foot = `<button class="btn" id="formCancel">取消</button><button class="btn btn-primary" id="formSubmit">${esc(submitText)}</button>`;
  openModal(title, body, foot);
  $('#formCancel').onclick = closeModal;
  $('#formSubmit').onclick = async () => {
    const form = $('#erpForm');
    if (!form.reportValidity()) return;
    const payload = {};
    new FormData(form).forEach((v, k) => { payload[k] = v; });
    const btn = $('#formSubmit');
    btn.disabled = true; btn.textContent = '保存中...';
    try { await onSubmit(payload); closeModal(); } catch (e) { catchErr(e); btn.disabled = false; btn.textContent = submitText; }
  };
}
function confirmAction(title, text, onConfirm) {
  openModal(title, `<p style="margin:0;color:var(--muted)">${text}</p>`,
    `<button class="btn" id="cfCancel">取消</button><button class="btn btn-danger" id="cfOk">确认</button>`);
  $('#cfCancel').onclick = closeModal;
  $('#cfOk').onclick = async () => { try { await onConfirm(); closeModal(); } catch (e) { catchErr(e); } };
}

/* ---------- 图表（纯 SVG，跟随主题变量） ---------- */
function lineChart(values, labels) {
  const W = 620, H = 210, pad = { l: 48, r: 14, t: 14, b: 28 };
  const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
  const max = Math.max(...values, 1) * 1.15;
  const x = (i) => pad.l + (values.length <= 1 ? iw / 2 : (i / (values.length - 1)) * iw);
  const y = (v) => pad.t + ih - (v / max) * ih;
  const pts = values.map((v, i) => `${x(i)},${y(v)}`).join(' ');
  const area = `${pad.l},${pad.t + ih} ${pts} ${x(values.length - 1)},${pad.t + ih}`;
  const grid = [0, .25, .5, .75, 1].map((t) => {
    const gy = pad.t + ih * (1 - t);
    return `<line x1="${pad.l}" y1="${gy}" x2="${W - pad.r}" y2="${gy}" stroke="var(--border)" stroke-width="1"/>
            <text x="${pad.l - 8}" y="${gy + 4}" text-anchor="end" fill="var(--muted)" font-size="10">${fmt(max * t, 0)}</text>`;
  }).join('');
  const step = Math.max(1, Math.ceil(labels.length / 7));
  const xlab = labels.map((l, i) => (i % step === 0 || i === labels.length - 1)
    ? `<text x="${x(i)}" y="${H - 6}" text-anchor="middle" fill="var(--muted)" font-size="10">${esc(l)}</text>` : '').join('');
  const dots = values.map((v, i) => `<circle cx="${x(i)}" cy="${y(v)}" r="3.2" fill="var(--primary)" stroke="var(--card)" stroke-width="1.5"><title>${esc(labels[i])}: ¥${fmt(v)}</title></circle>`).join('');
  return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet">
    <defs><linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="var(--primary)" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="var(--primary)" stop-opacity="0"/>
    </linearGradient></defs>
    ${grid}<polygon points="${area}" fill="url(#areaGrad)"/>
    <polyline points="${pts}" fill="none" stroke="var(--primary)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
    ${dots}${xlab}
  </svg>`;
}
function donutChart(items) {
  const total = items.reduce((s, i) => s + i.value, 0) || 1;
  const R = 68, r = 46, cx = 92, cy = 92;
  let start = -Math.PI / 2, paths = '';
  items.forEach((it, idx) => {
    const ang = (it.value / total) * Math.PI * 2;
    const end = start + ang;
    const large = ang > Math.PI ? 1 : 0;
    const p = (rad, a) => `${cx + rad * Math.cos(a)},${cy + rad * Math.sin(a)}`;
    if (ang > 0.0001) {
      paths += `<path d="M ${p(R, start)} A ${R} ${R} 0 ${large} 1 ${p(R, end)} L ${p(r, end)} A ${r} ${r} 0 ${large} 0 ${p(r, start)} Z" fill="${PALETTE[idx % PALETTE.length]}"><title>${esc(it.label)}: ¥${fmt(it.value)}</title></path>`;
    }
    start = end;
  });
  return `<svg class="donut-svg" viewBox="0 0 184 184">${paths}
    <text x="${cx}" y="${cy - 4}" text-anchor="middle" fill="var(--muted)" font-size="10">合计</text>
    <text x="${cx}" y="${cy + 15}" text-anchor="middle" fill="var(--text)" font-size="14" font-weight="700">¥${fmt(total, 0)}</text>
  </svg>`;
}
function barChart(labels, a, b) {
  const W = 620, H = 210, pad = { l: 46, r: 12, t: 14, b: 28 };
  const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
  const max = Math.max(...a, ...b, 1) * 1.15;
  const group = iw / Math.max(labels.length, 1);
  const bw = Math.min(22, group * 0.3);
  const gy = (t) => pad.t + ih * (1 - t);
  const grid = [0, .25, .5, .75, 1].map((t) => `<line x1="${pad.l}" y1="${gy(t)}" x2="${W - pad.r}" y2="${gy(t)}" stroke="var(--border)"/>
    <text x="${pad.l - 7}" y="${gy(t) + 4}" text-anchor="end" fill="var(--muted)" font-size="10">${fmt(max * t, 0)}</text>`).join('');
  const bars = labels.map((l, i) => {
    const cx = pad.l + group * i + group / 2;
    const h1 = (a[i] / max) * ih, h2 = (b[i] / max) * ih;
    return `<rect x="${cx - bw - 2}" y="${pad.t + ih - h1}" width="${bw}" height="${h1}" rx="3" fill="var(--primary)"><title>${esc(l)} 营收 ¥${fmt(a[i])}</title></rect>
            <rect x="${cx + 2}" y="${pad.t + ih - h2}" width="${bw}" height="${h2}" rx="3" fill="var(--success)"><title>${esc(l)} 利润 ¥${fmt(b[i])}</title></rect>
            <text x="${cx}" y="${H - 6}" text-anchor="middle" fill="var(--muted)" font-size="10">${esc(l)}</text>`;
  }).join('');
  return `<svg viewBox="0 0 ${W} ${H}">${grid}${bars}</svg>`;
}

/* ---------- 表格构造 ---------- */
function table(cols, rows, emptyText = '暂无数据') {
  if (!rows.length) return `<div class="empty-state">${icon('empty')}<div>${esc(emptyText)}</div></div>`;
  return `<div class="table-wrap"><table>
    <thead><tr>${cols.map((c) => `<th>${esc(c.label)}</th>`).join('')}</tr></thead>
    <tbody>${rows.map((r, idx) => `<tr>${cols.map((c) => `<td data-label="${esc(c.label)}">${typeof c.render === 'function' ? c.render(r, idx) : c.render}</td>`).join('')}</tr>`).join('')}</tbody>
  </table></div>`;
}
function pager(total) {
  const pages = Math.max(1, Math.ceil(total / state.pageSize));
  if (state.page > pages) state.page = pages;
  const from = total ? (state.page - 1) * state.pageSize + 1 : 0;
  const to = Math.min(state.page * state.pageSize, total);
  return `<div class="pager"><span>显示第 ${from}-${to} 条，共 ${total} 条</span>
    <div class="pager-btns">
      <button class="btn btn-xs" data-page="prev" ${state.page <= 1 ? 'disabled' : ''}>上一页</button>
      <span style="align-self:center;padding:0 4px">${state.page} / ${pages}</span>
      <button class="btn btn-xs" data-page="next" ${state.page >= pages ? 'disabled' : ''}>下一页</button>
    </div></div>`;
}
function paginate(list) {
  const start = (state.page - 1) * state.pageSize;
  return list.slice(start, start + state.pageSize);
}
function csvDownload(filename, headers, rows) {
  const cell = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
  const csv = '\ufeff' + [headers.map(cell).join(','), ...rows.map((r) => r.map(cell).join(','))].join('\r\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
  a.download = filename; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  toast('导出成功', 'success');
}

/* ---------- 各视图 ---------- */
function agentBriefCard(limit = 6) {
  const b = state.agent.briefing;
  const acts = (b?.actions || []).slice(0, limit);
  const badgeCls = { high: 'badge-danger', medium: 'badge-warning', info: 'badge-info' };
  return `<div class="card agent-brief" style="margin-bottom:14px">
    <div class="card-head">
      <div><h3><span class="agent-spark">${icon('agent')}</span> AI Agent 今日经营简报</h3>
        <div class="sub">基于实时订单、库存与财务数据自动巡检 · 建议可一键执行</div></div>
      <button class="btn btn-sm btn-primary" data-go="agent">进入 Agent 中心</button>
    </div>
    <div class="card-body">
      ${acts.length ? `<div class="agent-cards">${acts.map((a) => `
        <div class="agent-card level-${a.level}">
          <div class="agent-card-top"><span class="badge ${badgeCls[a.level] || 'badge-info'}">${esc(a.tag)}</span><strong>${esc(a.title)}</strong></div>
          <div class="agent-card-detail">${esc(a.detail)}</div>
          ${a.action ? `<button class="btn btn-xs btn-success" data-agent-action="${esc(a.action.type)}" data-agent-payload="${esc(JSON.stringify(a.action.payload))}">${esc(a.action.label)}</button>` : ''}
        </div>`).join('')}</div>`
        : '<div class="muted" style="font-size:12px">正在生成经营简报…</div>'}
    </div>
  </div>`;
}

function viewDashboard() {
  const orders = validOrders();
  const month = currentMonth();
  const mOrders = orders.filter((o) => monthOf(o.created_at) === month);
  const mRevenue = mOrders.reduce((s, o) => s + orderFinance(o).revenue, 0);
  const mProfit = mOrders.reduce((s, o) => s + orderFinance(o).profit, 0) - totalExpense(month + '-01', month + '-31');
  const mMargin = mRevenue ? (mProfit / mRevenue) * 100 : 0;
  const prevMonth = ym(new Date(new Date().getFullYear(), new Date().getMonth() - 1, 1));
  const pRevenue = orders.filter((o) => monthOf(o.created_at) === prevMonth).reduce((s, o) => s + orderFinance(o).revenue, 0);
  const growth = pRevenue ? ((mRevenue - pRevenue) / pRevenue) * 100 : 0;

  // 近 14 天趋势
  const days = [], labels = [], values = [];
  const base = new Date();
  for (let i = 13; i >= 0; i--) {
    const d = new Date(base); d.setDate(base.getDate() - i);
    const key = localDate(d);
    days.push(key); labels.push(key.slice(5));
    values.push(orders.filter((o) => String(o.created_at).slice(0, 10) === key).reduce((s, o) => s + orderFinance(o).revenue, 0));
  }
  const platformData = (cfg().platforms || []).map((p) => ({
    label: p, value: orders.filter((o) => o.platform === p).reduce((s, o) => s + orderFinance(o).revenue, 0),
  })).filter((x) => x.value > 0).sort((a, b) => b.value - a.value);
  const pending = (state.data.orders || []).filter((o) => o.status === '待发货');
  const low = lowStockItems();
  const inTransit = (state.data.purchases || []).filter((p) => p.status !== '已入库');

  return `
  <div class="kpi-grid">
    <div class="card kpi"><div class="kpi-label">本月销售额</div><div class="kpi-value num">${money(mRevenue, 0)}</div>
      <div class="kpi-foot">环比 <span class="${growth >= 0 ? 'trend-up' : 'trend-down'}">${growth >= 0 ? '↑' : '↓'} ${pct(Math.abs(growth))}</span> · ${mOrders.length} 笔订单</div>
      <div class="kpi-icon tone-indigo">${icon('trend')}</div></div>
    <div class="card kpi"><div class="kpi-label">本月净利润</div><div class="kpi-value num ${mProfit >= 0 ? 'text-success' : 'text-danger'}">${money(mProfit, 0)}</div>
      <div class="kpi-foot">已扣佣金 / 运费 / 运营费</div>
      <div class="kpi-icon tone-green">${icon('wallet')}</div></div>
    <div class="card kpi"><div class="kpi-label">本月毛利率</div><div class="kpi-value num">${pct(mMargin)}</div>
      <div class="kpi-foot">净利 / 销售额</div>
      <div class="kpi-icon tone-blue">${icon('chart')}</div></div>
    <div class="card kpi"><div class="kpi-label">待处理事项</div><div class="kpi-value num">${pending.length + low.length}</div>
      <div class="kpi-foot"><span class="text-warning fw700">${pending.length} 待发货</span> · <span class="text-danger fw700">${low.length} 低库存</span></div>
      <div class="kpi-icon tone-amber">${icon('alert')}</div></div>
  </div>
  ${agentBriefCard(2)}
  <div class="dash-grid">
    <div class="card">
      <div class="card-head"><div><h3>近 14 天销售趋势</h3><div class="sub">按订单折算人民币统计</div></div><span class="badge badge-primary">实时</span></div>
      <div class="card-body"><div class="chart-box">${lineChart(values, labels)}</div></div>
    </div>
    <div class="card">
      <div class="card-head"><div><h3>平台销售占比</h3><div class="sub">全平台累计营收</div></div></div>
      <div class="card-body" style="display:flex;align-items:center;gap:14px;flex-wrap:wrap">
        ${donutChart(platformData)}
        <div style="flex:1;min-width:130px" class="mini-list">
          ${platformData.slice(0, 6).map((p, i) => `<div class="mini-row"><i style="width:9px;height:9px;border-radius:3px;background:${PALETTE[i % PALETTE.length]};flex-shrink:0"></i>
            <span class="label">${esc(p.label)}</span><span class="val num">${money(p.value, 0)}</span></div>`).join('')}
        </div>
      </div>
    </div>
  </div>
  <div class="dash-grid">
    <div class="card">
      <div class="card-head"><h3>待发货订单</h3><button class="btn btn-xs" data-go="orders">查看全部</button></div>
      ${table([
        { label: '订单号', render: (o) => `<strong>${esc(o.order_no)}</strong>` },
        { label: '平台', render: (o) => badge(o.platform) },
        { label: '商品', render: (o) => esc(productName(o.product_id)) },
        { label: '金额', render: (o) => `<span class="num">${fmtCur(o.unit_price * o.qty, o.currency)}</span>` },
        { label: '操作', render: (o) => `<button class="btn btn-xs btn-success" data-ship="${o.id}">一键发货</button>` },
      ], pending.slice(0, 5), '太棒了，暂无待发货订单')}
    </div>
    <div class="card">
      <div class="card-head"><h3>库存预警与在途采购</h3><button class="btn btn-xs" data-go="inventory">库存管理</button></div>
      <div class="card-body">
        ${low.length ? `<div style="font-size:12px;font-weight:700;margin-bottom:9px" class="text-danger">低库存 SKU（${low.length}）</div>
        <div class="mini-list">${low.slice(0, 5).map((i) => `<div class="mini-row">
          <span class="label">${esc(productSku(i.product_id))} · ${esc(warehouseName(i.warehouse_id))}</span>
          <span class="badge badge-danger num">剩 ${i.available}</span></div>`).join('')}</div>` : '<div class="muted" style="font-size:13px">库存充足，暂无预警</div>'}
        <div style="font-size:12px;font-weight:700;margin:16px 0 9px">采购在途（${inTransit.length} 单）</div>
        <div class="mini-list">${inTransit.slice(0, 3).map((p) => `<div class="mini-row">
          <span class="label">${esc(p.order_no)} · ${esc(productSku(p.product_id))}</span>
          <span class="val num">${p.qty} 件</span></div>`).join('') || '<span class="muted" style="font-size:12px">暂无在途采购</span>'}</div>
      </div>
    </div>
  </div>`;
}

function viewOrders() {
  const f = state.filters;
  let list = [...(state.data.orders || [])].reverse();
  if (f.orderStatus !== '全部') list = list.filter((o) => o.status === f.orderStatus);
  if (f.orderPlatform !== '全部') list = list.filter((o) => o.platform === f.orderPlatform);
  const q = (f.orderSearch || '').trim().toLowerCase();
  if (q) list = list.filter((o) => [o.order_no, o.buyer, o.country, productSku(o.product_id), productName(o.product_id), o.tracking_no]
    .some((v) => String(v || '').toLowerCase().includes(q)));
  const eff = list.filter((o) => o.status !== '已取消' && o.status !== '退款');
  const totalRev = eff.reduce((s, o) => s + orderFinance(o).revenue, 0);
  const totalProfit = eff.reduce((s, o) => s + orderFinance(o).profit, 0);

  const cols = [
    { label: '订单号', render: (o) => `<div class="sku-cell"><strong>${esc(o.order_no)}</strong><small>${String(o.created_at).slice(0, 16)}</small></div>` },
    { label: '平台', render: (o) => badge(o.platform) },
    { label: '买家 / 国家', render: (o) => `<div class="sku-cell"><strong>${esc(o.buyer || '—')}</strong><small>${esc(o.country || '')}</small></div>` },
    { label: '商品', render: (o) => `<div class="sku-cell"><strong>${esc(productName(o.product_id))}</strong><small>${esc(productSku(o.product_id))} × ${o.qty}</small></div>` },
    { label: '订单金额', render: (o) => `<div class="sku-cell"><strong class="num">${fmtCur(o.unit_price * o.qty, o.currency)}</strong><small class="num">≈ ${money(orderFinance(o).revenue)}</small></div>` },
    { label: '预估利润', render: (o) => `<span class="num fw700 ${orderFinance(o).profit >= 0 ? 'text-success' : 'text-danger'}">${money(orderFinance(o).profit)}</span>` },
    { label: '状态', render: (o) => badge(o.status) },
    { label: '物流单号', render: (o) => o.tracking_no ? `<span class="num" style="font-size:12px">${esc(o.tracking_no)}</span>` : '<span class="muted">—</span>' },
    { label: '操作', render: (o) => `<div class="row-actions">
      ${o.status === '待发货' ? `<button class="btn btn-xs btn-success" data-ship="${o.id}">发货</button>` : ''}
      <button class="btn btn-xs" data-detail-order="${o.id}">详情</button>
      <button class="btn btn-xs" data-edit-order="${o.id}">编辑</button>
      <button class="btn btn-xs btn-danger" data-del="orders" data-id="${o.id}">删</button>
    </div>` },
  ];
  return `
  <div class="card">
    <div class="toolbar">
      <div class="seg">${['全部', '待发货', '已发货', '已完成', '已取消', '退款'].map((s) =>
        `<button class="${f.orderStatus === s ? 'active' : ''}" data-filter="orderStatus" data-value="${s}">${s}</button>`).join('')}</div>
      <select class="filter-select" data-filter="orderPlatform">
        <option value="全部">全部平台</option>
        ${(cfg().platforms || []).map((p) => `<option ${f.orderPlatform === p ? 'selected' : ''}>${esc(p)}</option>`).join('')}
      </select>
      <input class="filter-input" data-filter="orderSearch" value="${esc(f.orderSearch)}" placeholder="订单号 / SKU / 买家">
      <div class="spacer"></div>
      <button class="btn btn-sm" id="syncAmazon">同步 Amazon</button>
      <button class="btn btn-sm" id="syncMercadoLibre">同步美客多</button>
      <button class="btn btn-sm" id="exportOrders">导出 CSV</button>
      <button class="btn btn-primary btn-sm" id="addOrder">${icon('plus')} 新增订单</button>
    </div>
    <div style="padding:9px 16px;border-bottom:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;gap:18px;flex-wrap:wrap">
      <span>当前筛选 <strong>${list.length}</strong> 单</span><span>销售额 <strong class="num">${money(totalRev)}</strong></span>
      <span>预估净利润 <strong class="num text-success">${money(totalProfit)}</strong></span>
    </div>
    ${table(cols, paginate(list), '没有符合条件的订单')}
    ${pager(list.length)}
  </div>`;
}

function viewProducts() {
  const f = state.filters;
  let list = [...(state.data.products || [])];
  if (f.productCat !== '全部') list = list.filter((p) => p.category === f.productCat);
  const q = (f.productSearch || '').trim().toLowerCase();
  if (q) list = list.filter((p) => [p.sku, p.name, p.category, p.platform].some((v) => String(v || '').toLowerCase().includes(q)));
  const cats = ['全部', ...new Set((state.data.products || []).map((p) => p.category).filter(Boolean))];
  const cols = [
    { label: 'SKU', render: (p) => `<strong class="num">${esc(p.sku)}</strong>` },
    { label: '商品名称', render: (p) => `<div class="sku-cell"><strong>${esc(p.name)}</strong><small>${esc(p.category || '未分类')}</small></div>` },
    { label: '主平台', render: (p) => badge(p.platform) },
    { label: '采购成本', render: (p) => `<span class="num">${money(p.cost)}</span>` },
    { label: '销售价', render: (p) => `<span class="num fw700">${fmtCur(p.price, p.currency)}</span>` },
    { label: '毛利率', render: (p) => { const m = p.price * fx(p.currency) ? (1 - p.cost / (p.price * fx(p.currency))) * 100 : 0; return `<span class="num ${m > 0 ? 'text-success' : 'text-danger'}">${pct(m)}</span>`; } },
    { label: '总库存', render: (p) => { const s = productStock(p.id); return `<span class="badge ${s <= 20 ? 'badge-danger' : 'badge-success'} num">${s}</span>`; } },
    { label: '状态', render: (p) => badge(p.status) },
    { label: '操作', render: (p) => `<div class="row-actions">
      <button class="btn btn-xs" data-edit-product="${p.id}">编辑</button>
      <button class="btn btn-xs btn-danger" data-del="products" data-id="${p.id}">删</button></div>` },
  ];
  return `<div class="card">
    <div class="toolbar">
      <input class="filter-input" data-filter="productSearch" value="${esc(f.productSearch)}" placeholder="搜索 SKU / 商品名">
      <select class="filter-select" data-filter="productCat">${cats.map((c) => `<option ${f.productCat === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select>
      <div class="spacer"></div>
      <button class="btn btn-sm" id="exportProducts">导出 CSV</button>
      <button class="btn btn-primary btn-sm" id="addProduct">${icon('plus')} 新增商品</button>
    </div>
    ${table(cols, paginate(list), '暂无商品')}
    ${pager(list.length)}
  </div>`;
}

function viewInventory() {
  const f = state.filters;
  const whs = state.data.warehouses || [];
  const cols = [
    { label: 'SKU / 商品', render: (i) => `<div class="sku-cell"><strong class="num">${esc(productSku(i.product_id))}</strong><small>${esc(productName(i.product_id))}</small></div>` },
    { label: '仓库', render: (i) => warehouseName(i.warehouse_id) },
    { label: '可用库存', render: (i) => `<strong class="num ${i.available <= (i.safety ?? 10) ? 'text-danger' : ''}">${i.available}</strong>` },
    { label: '在途', render: (i) => `<span class="num">${i.inbound || 0}</span>` },
    { label: '安全库存', render: (i) => `<span class="num muted">${i.safety ?? 10}</span>` },
    { label: '状态', render: (i) => i.available <= 0 ? badge('缺货') : (i.available <= (i.safety ?? 10) ? badge('预警') : badge('充足')) },
    { label: '操作', render: (i) => `<div class="row-actions">
      <button class="btn btn-xs btn-success" data-adjust="${i.id}" data-delta="1">入库</button>
      <button class="btn btn-xs" data-adjust="${i.id}" data-delta="-1">出库</button>
      <button class="btn btn-xs" data-transfer="${i.product_id}" data-wid="${i.warehouse_id}">调拨</button></div>` },
  ];
  let body;
  if (f.invTab === '库存') {
    let list = [...(state.data.inventory || [])];
    if (f.invWarehouse !== '全部') list = list.filter((i) => String(i.warehouse_id) === String(f.invWarehouse));
    const q = (f.invSearch || '').trim().toLowerCase();
    if (q) list = list.filter((i) => [productSku(i.product_id), productName(i.product_id), warehouseName(i.warehouse_id)].some((v) => String(v).toLowerCase().includes(q)));
    list.sort((a, b) => a.available - b.available);
    body = table(cols, paginate(list), '暂无库存记录') + pager(list.length);
  } else {
    const logs = [...(state.data.stock_logs || [])].reverse();
    body = table([
      { label: '时间', render: (l) => `<span style="font-size:12px">${esc(l.created_at)}</span>` },
      { label: 'SKU', render: (l) => `<strong class="num">${esc(productSku(l.product_id))}</strong>` },
      { label: '仓库', render: (l) => warehouseName(l.warehouse_id) },
      { label: '类型', render: (l) => badge(l.type) },
      { label: '变动', render: (l) => `<strong class="num ${l.change > 0 ? 'text-success' : 'text-danger'}">${l.change > 0 ? '+' : ''}${l.change}</strong>` },
      { label: '备注', render: (l) => esc(l.note || '—') },
    ], paginate(logs), '暂无库存流水') + pager(logs.length);
  }
  return `<div class="card">
    <div class="toolbar">
      <div class="seg"><button class="${f.invTab === '库存' ? 'active' : ''}" data-filter="invTab" data-value="库存">库存明细</button>
        <button class="${f.invTab === '流水' ? 'active' : ''}" data-filter="invTab" data-value="流水">出入库流水</button></div>
      <select class="filter-select" data-filter="invWarehouse"><option value="全部">全部仓库</option>
        ${whs.map((w) => `<option value="${w.id}" ${String(f.invWarehouse) === String(w.id) ? 'selected' : ''}>${esc(w.name)}</option>`).join('')}</select>
      <input class="filter-input" data-filter="invSearch" value="${esc(f.invSearch)}" placeholder="SKU / 商品 / 仓库">
      <div class="spacer"></div>
      <button class="btn btn-sm" id="invTransfer">调拨</button>
      <button class="btn btn-primary btn-sm" id="invAdjust">${icon('plus')} 库存调整</button>
    </div>
    ${body}
  </div>`;
}

function viewPurchases() {
  const f = state.filters;
  let list = [...(state.data.purchases || [])].reverse();
  if (f.purchaseStatus !== '全部') list = list.filter((p) => p.status === f.purchaseStatus);
  const cols = [
    { label: '采购单号', render: (p) => `<strong class="num">${esc(p.order_no)}</strong>` },
    { label: '供应商', render: (p) => esc(supplierName(p.supplier_id)) },
    { label: '商品', render: (p) => `<div class="sku-cell"><strong>${esc(productName(p.product_id))}</strong><small>${esc(productSku(p.product_id))}</small></div>` },
    { label: '入库仓', render: (p) => warehouseName(p.warehouse_id) },
    { label: '数量', render: (p) => `<span class="num fw700">${p.qty}</span>` },
    { label: '采购金额', render: (p) => `<span class="num">${money(cny(p.unit_cost, p.currency) * p.qty)}</span>` },
    { label: '状态', render: (p) => badge(p.status) },
    { label: '预计到货', render: (p) => esc(p.eta || '—') },
    { label: '操作', render: (p) => `<div class="row-actions">
      ${p.status !== '已入库' ? `<button class="btn btn-xs btn-success" data-receive="${p.id}">确认入库</button>` : ''}
      <button class="btn btn-xs" data-edit-purchase="${p.id}">编辑</button>
      <button class="btn btn-xs btn-danger" data-del="purchases" data-id="${p.id}">删</button></div>` },
  ];
  return `<div class="card">
    <div class="toolbar">
      <div class="seg">${['全部', '待到货', '运输中', '已入库'].map((s) => `<button class="${f.purchaseStatus === s ? 'active' : ''}" data-filter="purchaseStatus" data-value="${s}">${s}</button>`).join('')}</div>
      <div class="spacer"></div>
      <button class="btn btn-primary btn-sm" id="addPurchase">${icon('plus')} 新增采购单</button>
    </div>
    ${table(cols, paginate(list), '暂无采购单')}
    ${pager(list.length)}
  </div>`;
}

function viewLogistics() {
  const f = state.filters;
  let list = [...(state.data.shipments || [])].reverse();
  if (f.shipStatus !== '全部') list = list.filter((s) => s.status === f.shipStatus);
  const cols = [
    { label: '追踪号', render: (s) => `<strong class="num">${esc(s.tracking_no)}</strong>` },
    { label: '订单号', render: (s) => { const o = getById('orders', s.order_id); return esc(o?.order_no || '—'); } },
    { label: '平台 / 国家', render: (s) => { const o = getById('orders', s.order_id); return `<div class="sku-cell"><strong>${esc(o?.platform || '—')}</strong><small>${esc(o?.country || '')}</small></div>`; } },
    { label: '承运商', render: (s) => esc(s.carrier || '—') },
    { label: '运费', render: (s) => `<span class="num">${fmtCur(s.shipping_fee, 'USD')}</span>` },
    { label: '状态', render: (s) => badge(s.status) },
    { label: '发货时间', render: (s) => `<span style="font-size:12px">${String(s.shipped_at).slice(0, 16)}</span>` },
    { label: '操作', render: (s) => `<div class="row-actions">
      <button class="btn btn-xs" data-copy="${esc(s.tracking_no)}">复制单号</button>
      ${s.status !== '已签收' ? `<button class="btn btn-xs btn-success" data-deliver="${s.id}">标记签收</button>` : ''}
    </div>` },
  ];
  const pending = (state.data.orders || []).filter((o) => o.status === '待发货');
  return `
  <div class="card" style="margin-bottom:14px">
    <div class="card-body" style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
      <div><strong>待发货订单：${pending.length} 单</strong><div class="muted" style="font-size:12px">发货后自动生成物流记录，可填写承运商与追踪号</div></div>
      <button class="btn btn-primary btn-sm" data-go="orders" data-status="待发货">去处理待发货</button>
    </div>
  </div>
  <div class="card">
    <div class="toolbar">
      <div class="seg">${['全部', '运输中', '已签收'].map((s) => `<button class="${f.shipStatus === s ? 'active' : ''}" data-filter="shipStatus" data-value="${s}">${s}</button>`).join('')}</div>
    </div>
    ${table(cols, paginate(list), '暂无发货记录')}
    ${pager(list.length)}
  </div>`;
}

function viewFinance() {
  const orders = validOrders();
  const all = orders.reduce((acc, o) => {
    const x = orderFinance(o);
    acc.revenue += x.revenue; acc.cost += x.cost; acc.commission += x.commission; acc.shipping += x.shipping;
    return acc;
  }, { revenue: 0, cost: 0, commission: 0, shipping: 0 });
  const expense = totalExpense();
  const profit = all.revenue - all.cost - all.commission - all.shipping - expense;
  const margin = all.revenue ? (profit / all.revenue) * 100 : 0;
  const byPlatform = (cfg().platforms || []).map((p) => {
    const ps = orders.filter((o) => o.platform === p);
    const f = ps.reduce((a, o) => { const x = orderFinance(o); a.revenue += x.revenue; a.profit += x.profit; return a; }, { revenue: 0, profit: 0 });
    return { ...f, platform: p, count: ps.length };
  }).filter((x) => x.count > 0).sort((a, b) => b.revenue - a.revenue);
  const expenses = [...(state.data.expenses || [])].reverse();
  return `
  <div class="kpi-grid">
    <div class="card kpi"><div class="kpi-label">累计营收</div><div class="kpi-value num">${money(all.revenue, 0)}</div><div class="kpi-foot">${orders.length} 笔有效订单</div><div class="kpi-icon tone-indigo">${icon('trend')}</div></div>
    <div class="card kpi"><div class="kpi-label">采购成本 + 佣金 + 运费</div><div class="kpi-value num">${money(all.cost + all.commission + all.shipping, 0)}</div><div class="kpi-foot">占营收 ${pct(all.revenue ? (all.cost + all.commission + all.shipping) / all.revenue * 100 : 0)}</div><div class="kpi-icon tone-amber">${icon('box')}</div></div>
    <div class="card kpi"><div class="kpi-label">运营费用</div><div class="kpi-value num">${money(expense, 0)}</div><div class="kpi-foot">${expenses.length} 笔广告 / 仓储等费用</div><div class="kpi-icon tone-blue">${icon('wallet')}</div></div>
    <div class="card kpi"><div class="kpi-label">净利润 / 净利率</div><div class="kpi-value num ${profit >= 0 ? 'text-success' : 'text-danger'}">${money(profit, 0)}</div><div class="kpi-foot">净利率 ${pct(margin)}</div><div class="kpi-icon tone-green">${icon('chart')}</div></div>
  </div>
  <div class="dash-grid">
    <div class="card">
      <div class="card-head"><h3>成本结构</h3><span class="sub">人民币口径</span></div>
      <div class="card-body"><div class="mini-list">
        ${[['商品采购成本', all.cost, 'tone-indigo'], ['平台佣金', all.commission, 'tone-blue'], ['跨境物流费', all.shipping, 'tone-amber'], ['广告与运营费', expense, 'tone-red']]
          .map(([label, val, tone]) => `<div>
            <div class="mini-row" style="margin-bottom:5px"><span class="label">${label}</span><span class="val num">${money(val)} · ${pct(all.revenue ? val / all.revenue * 100 : 0)}</span></div>
            <div class="bar-track"><div class="bar-fill ${tone}" style="width:${Math.min(100, all.revenue ? val / all.revenue * 100 : 0)}%"></div></div></div>`).join('')}
      </div></div>
    </div>
    <div class="card">
      <div class="card-head"><h3>各平台利润贡献</h3></div>
      ${table([
        { label: '平台', render: (x) => badge(x.platform) },
        { label: '订单', render: (x) => x.count },
        { label: '营收', render: (x) => `<span class="num">${money(x.revenue, 0)}</span>` },
        { label: '毛利', render: (x) => `<span class="num fw700 ${x.profit >= 0 ? 'text-success' : 'text-danger'}">${money(x.profit, 0)}</span>` },
      ], byPlatform)}
    </div>
  </div>
  <div class="card" style="margin-top:14px">
    <div class="toolbar"><h3 style="margin:0;font-size:15px">运营费用明细</h3><div class="spacer"></div>
      <button class="btn btn-primary btn-sm" id="addExpense">${icon('plus')} 记一笔费用</button></div>
    ${table([
      { label: '日期', render: (e) => esc(e.date) },
      { label: '费用项', render: (e) => `<strong>${esc(e.title)}</strong>` },
      { label: '类型', render: (e) => badge(e.type) },
      { label: '平台', render: (e) => esc(e.platform || '全部') },
      { label: '金额', render: (e) => `<span class="num">${fmtCur(e.amount, e.currency)} <small class="muted">≈ ${money(cny(e.amount, e.currency))}</small></span>` },
      { label: '操作', render: (e) => `<button class="btn btn-xs btn-danger" data-del="expenses" data-id="${e.id}">删</button>` },
    ], paginate(expenses), '暂无费用记录')}
    ${pager(expenses.length)}
  </div>`;
}

function viewAnalytics() {
  const orders = validOrders();
  const months = [], revs = [], profs = [];
  const base = new Date();
  for (let i = 5; i >= 0; i--) {
    const d = new Date(base.getFullYear(), base.getMonth() - i, 1);
    const key = ym(d);
    months.push(key.slice(5));
    const mo = orders.filter((o) => monthOf(o.created_at) === key);
    revs.push(mo.reduce((s, o) => s + orderFinance(o).revenue, 0));
    profs.push(mo.reduce((s, o) => s + orderFinance(o).profit, 0));
  }
  const prodStats = (state.data.products || []).map((p) => {
    const ps = orders.filter((o) => o.product_id === p.id);
    return { ...p, qty: ps.reduce((s, o) => s + (o.qty || 0), 0),
      rev: ps.reduce((s, o) => s + orderFinance(o).revenue, 0),
      profit: ps.reduce((s, o) => s + orderFinance(o).profit, 0) };
  }).sort((a, b) => b.rev - a.rev);
  const countryMap = {};
  orders.forEach((o) => { const c = o.country || '其他'; countryMap[c] = (countryMap[c] || 0) + orderFinance(o).revenue; });
  const countries = Object.entries(countryMap).map(([label, value]) => ({ label, value })).sort((a, b) => b.value - a.value).slice(0, 6);
  const plat = (cfg().platforms || []).map((p) => ({ label: p, value: orders.filter((o) => o.platform === p).reduce((s, o) => s + orderFinance(o).revenue, 0) }))
    .filter((x) => x.value > 0).sort((a, b) => b.value - a.value);
  return `
  <div class="card">
    <div class="card-head"><div><h3>近 6 个月营收与毛利</h3><div class="sub">折合人民币</div></div>
      <div class="legend"><span><i style="background:var(--primary)"></i>营收</span><span><i style="background:var(--success)"></i>毛利</span></div></div>
    <div class="card-body"><div class="chart-box">${barChart(months, revs, profs)}</div></div>
  </div>
  <div class="dash-grid">
    <div class="card">
      <div class="card-head"><h3>热销商品排行</h3><span class="sub">按销售额</span></div>
      ${table([
        { label: '#', render: (p, i) => `<span class="badge badge-primary">${i + 1}</span>` },
        { label: 'SKU / 商品', render: (p) => `<div class="sku-cell"><strong>${esc(p.name)}</strong><small>${esc(p.sku)}</small></div>` },
        { label: '销量', render: (p) => `<span class="num">${p.qty}</span>` },
        { label: '销售额', render: (p) => `<span class="num fw700">${money(p.rev, 0)}</span>` },
        { label: '毛利', render: (p) => `<span class="num ${p.profit >= 0 ? 'text-success' : 'text-danger'}">${money(p.profit, 0)}</span>` },
      ], prodStats.slice(0, 8))}
    </div>
    <div class="card">
      <div class="card-head"><h3>目的国 / 平台分布</h3></div>
      <div class="card-body">
        <div style="display:flex;justify-content:center">${donutChart(countries)}</div>
        <div class="mini-list" style="margin-top:14px">${countries.map((c, i) => `<div class="mini-row">
          <i style="width:9px;height:9px;border-radius:3px;background:${PALETTE[i % PALETTE.length]}"></i>
          <span class="label">${esc(c.label)}</span><span class="val num">${money(c.value, 0)}</span></div>`).join('')}</div>
        <div style="margin-top:16px;padding-top:12px;border-top:1px solid var(--border);font-size:12px;color:var(--muted)">
          主力平台：<strong class="text-primary">${esc(plat[0]?.label || '—')}</strong>，贡献 ${plat[0] ? pct(orders.length ? (orders.filter((o) => o.platform === plat[0].label).length / orders.length) * 100 : 0) : '0%'} 订单
        </div>
      </div>
    </div>
  </div>`;
}

function amazonPanel() {
  const c = (state.data.amazon_config || [])[0] || { mode: 'mock', endpoint: 'NA', marketplace_id: 'ATVPDKIKX0DER' };
  const real = c.mode === 'real';
  const logs = [...(state.data.sync_logs || [])].sort((a, b) => b.id - a.id).slice(0, 6);
  const markets = [
    ['ATVPDKIKX0DER', '美国站 (ATVPDKIKX0DER)'], ['A1F83G8C2ARO7P', '英国站 (A1F83G8C2ARO7P)'],
    ['A1PA6795UKMFR9', '德国站 (A1PA6795UKMFR9)'], ['AP6VNFYHPZ7TO', '日本站 (AP6VNFYHPZ7TO)'],
    ['A2EUQ1WTGCTBG2', '加拿大站 (A2EUQ1WTGCTBG2)'], ['A39IBJ37TRP1C6', '澳大利亚站 (A39IBJ37TRP1C6)'],
  ];
  return `<div class="card" style="margin-bottom:14px">
    <div class="card-head">
      <div><h3>Amazon 平台接入（SP-API）</h3>
        <div class="sub">订单与 FBA 库存自动同步 · ${c.last_sync_at ? '上次同步：' + esc(c.last_sync_at) : '尚未同步'}</div></div>
      <span class="badge ${real ? (c.has_credentials ? 'badge-success' : 'badge-warning') : 'badge-info'}">${real ? (c.has_credentials ? '真实 SP-API 已配置' : '真实模式 · 待填凭证') : '模拟演示模式'}</span>
    </div>
    <div class="card-body">
      <div class="seg" style="margin-bottom:14px">
        <button class="${!real ? 'active' : ''}" data-amz-mode="mock">模拟演示（免凭证）</button>
        <button class="${real ? 'active' : ''}" data-amz-mode="real">真实 Amazon SP-API</button>
      </div>
      <form id="amzForm" class="form-grid">
        ${real ? `
          <div class="form-field"><label>LWA Client ID</label><input name="client_id" value="${esc(c.client_id)}" placeholder="amzn1.application-oa2-client..."></div>
          <div class="form-field"><label>LWA Client Secret</label><input name="client_secret" type="password" value="${esc(c.client_secret)}" placeholder="已配置则保留原值"></div>
          <div class="form-field"><label>LWA Refresh Token</label><input name="refresh_token" type="password" value="${esc(c.refresh_token)}" placeholder="Atzr|..."></div>
          <div class="form-field"><label>Seller ID（可选）</label><input name="seller_id" value="${esc(c.seller_id)}"></div>
          <div class="form-field"><label>AWS Access Key ID（可选）</label><input name="aws_access_key" type="password" value="${esc(c.aws_access_key)}" placeholder="2023-10 后注册无需填写"></div>
          <div class="form-field"><label>AWS Secret Access Key（可选）</label><input name="aws_secret_key" type="password" value="${esc(c.aws_secret_key)}" placeholder="仅老账号需 SigV4 签名时填写"></div>
        ` : `<div class="form-field full"><div class="form-hint" style="padding:11px 13px;background:var(--card-2);border:1px solid var(--border);border-radius:9px">
            当前为模拟模式：无需亚马逊账号，点击「同步 Amazon 订单」即可生成符合 Amazon Orders API 结构的演示订单并写入 ERP（自动去重、扣减库存、记录同步日志）。填入真实凭证后切换到「真实 Amazon SP-API」即可直连卖家后台。
          </div></div>`}
        <div class="form-field"><label>站点区域 (Endpoint)</label><select name="endpoint">
          ${[['NA', '北美 NA (us-east-1)'], ['EU', '欧洲 EU (eu-west-1)'], ['FE', '远东 FE (us-west-2)']]
            .map(([v, l]) => `<option value="${v}" ${c.endpoint === v ? 'selected' : ''}>${l}</option>`).join('')}
        </select></div>
        <div class="form-field"><label>Marketplace ID</label><select name="marketplace_id">
          ${markets.map(([v, l]) => `<option value="${v}" ${c.marketplace_id === v ? 'selected' : ''}>${l}</option>`).join('')}
        </select></div>
        <div class="form-field full amz-actions">
          <button class="btn btn-primary" type="submit">保存配置</button>
          <button class="btn" type="button" id="amzTest">测试连接</button>
          <button class="btn btn-success" type="button" id="amzSyncOrders">同步 Amazon 订单</button>
          <button class="btn" type="button" id="amzSyncInv">同步 FBA 库存</button>
          ${real ? '<button class="btn btn-danger" type="button" id="amzClear">清除凭证</button>' : ''}
        </div>
        <div class="form-field full"><div class="form-hint">真实接入只需三项 LWA 凭证：Client ID / Client Secret / Refresh Token（在 Seller Central「合作伙伴网络 → 开发应用程序」中创建应用并自我授权获得）；自 2023-10-02 起 SP-API 已不再强制 AWS IAM 签名，AWS 密钥仅老账号可选填写。订单接口会自动申请 RDT，需在开发者资料中开通相应角色。凭证仅保存在服务端且脱敏展示。</div></div>
      </form>
      <div style="margin-top:16px;padding-top:12px;border-top:1px solid var(--border)">
        <strong style="font-size:13px">最近同步日志</strong>
        <div class="mini-list" style="margin-top:10px">
          ${logs.length ? logs.map((l) => `<div class="mini-row"><span class="label">${badge(l.action)} ${esc(l.message)}</span>
            <span class="muted" style="font-size:11px;white-space:nowrap">${String(l.created_at).slice(5, 16)}</span></div>`).join('')
            : '<span class="muted" style="font-size:12px">暂无同步记录</span>'}
        </div>
      </div>
    </div>
  </div>`;
}

function mercadolibrePanel() {
  const c = (state.data.mercadolibre_config || [])[0] || {};
  const real = c.mode === 'real';
  const logs = [...(state.data.sync_logs || [])].filter((l) => l.platform === 'Mercado Libre').sort((a, b) => b.id - a.id).slice(0, 6);
  const sites = [
    ['MLM', '墨西哥 (MLM · MXN)'], ['MLB', '巴西 (MLB · BRL)'], ['MLA', '阿根廷 (MLA · ARS)'],
    ['MLC', '智利 (MLC · CLP)'], ['MCO', '哥伦比亚 (MCO · COP)'], ['MPE', '秘鲁 (MPE · PEN)'],
    ['MLU', '乌拉圭 (MLU · UYU)'], ['MEC', '厄瓜多尔 (MEC · USD)'],
  ];
  return `<div class="card" style="margin-bottom:14px">
    <div class="card-head">
      <div><h3>Mercado Libre 美客多平台接入（OAuth 2.0）</h3>
        <div class="sub">订单与商品库存同步 · ${c.last_sync_at ? '上次同步：' + esc(c.last_sync_at) : '尚未同步'}</div></div>
      <span class="badge ${real ? (c.has_credentials ? 'badge-success' : 'badge-warning') : 'badge-info'}">${real ? (c.has_credentials ? '真实 API 已配置' : '真实模式 · 待授权') : '模拟演示模式'}</span>
    </div>
    <div class="card-body">
      <div class="seg" style="margin-bottom:14px">
        <button class="${!real ? 'active' : ''}" data-ml-mode="mock">模拟演示（免凭证）</button>
        <button class="${real ? 'active' : ''}" data-ml-mode="real">真实美客多 API</button>
      </div>
      <form id="mlForm" class="form-grid">
        ${real ? `
          <div class="form-field"><label>APP ID (Client ID)</label><input name="client_id" value="${esc(c.client_id)}" placeholder="美客多应用 App ID"></div>
          <div class="form-field"><label>Client Secret</label><input name="client_secret" type="password" value="${esc(c.client_secret)}" placeholder="已配置则保留原值"></div>
          <div class="form-field"><label>Access Token（可选）</label><input name="access_token" type="password" value="${esc(c.access_token)}" placeholder="授权后自动获取"></div>
          <div class="form-field"><label>Refresh Token</label><input name="refresh_token" type="password" value="${esc(c.refresh_token)}" placeholder="授权后自动获取"></div>
          <div class="form-field"><label>Seller ID（可选）</label><input name="seller_id" value="${esc(c.seller_id)}" placeholder="留空则自动调用 /users/me 获取"></div>
          <div class="form-field"><label>Redirect URI</label><input name="redirect_uri" value="${esc(c.redirect_uri)}" placeholder="留空使用当前系统回调地址"></div>
        ` : `<div class="form-field full"><div class="form-hint" style="padding:11px 13px;background:var(--card-2);border:1px solid var(--border);border-radius:9px">
            当前为模拟模式：无需美客多账号，点击「同步美客多订单」即可生成符合美客多 Orders API 结构的演示订单（自动去重、扣减对应站点仓库库存、生成物流单与同步日志）。切换到「真实美客多 API」并授权后即可直连店铺。
          </div></div>`}
        <div class="form-field"><label>站点 (Site ID)</label><select name="site_id">
          ${sites.map(([v, l]) => `<option value="${v}" ${c.site_id === v ? 'selected' : ''}>${l}</option>`).join('')}
        </select></div>
        <div class="form-field full amz-actions">
          <button class="btn btn-primary" type="submit">保存配置</button>
          ${real ? '<button class="btn" type="button" id="mlAuthUrl">获取授权链接</button>' : ''}
          <button class="btn" type="button" id="mlTest">测试连接</button>
          <button class="btn btn-success" type="button" id="mlSyncOrders">同步美客多订单</button>
          <button class="btn" type="button" id="mlSyncInv">同步在售库存</button>
          ${real ? '<button class="btn btn-danger" type="button" id="mlClear">清除凭证</button>' : ''}
        </div>
        <div class="form-field full"><div class="form-hint">真实接入：在美客多开发者中心创建应用，勾选 Read / Write / Offline access，填写 Redirect URI 为当前系统回调地址（https 域名 + /api/mercadolibre/callback），填入 APP ID 与 Client Secret 后点「获取授权链接」完成店铺授权，系统自动保存 Access / Refresh Token 并持久化令牌轮换。凭证仅存服务端且脱敏展示。</div></div>
      </form>
      <div style="margin-top:16px;padding-top:12px;border-top:1px solid var(--border)">
        <strong style="font-size:13px">最近同步日志</strong>
        <div class="mini-list" style="margin-top:10px">
          ${logs.length ? logs.map((l) => `<div class="mini-row"><span class="label">${badge(l.action)} ${esc(l.message)}</span>
            <span class="muted" style="font-size:11px;white-space:nowrap">${String(l.created_at).slice(5, 16)}</span></div>`).join('')
            : '<span class="muted" style="font-size:12px">暂无同步记录</span>'}
        </div>
      </div>
    </div>
  </div>`;
}

function viewAgent() {
  const c = (state.data.agent_config || [])[0] || {};
  const history = state.agent.history || { messages: [], actions: [] };
  const msgs = [...(history.messages || [])].sort((a, b) => a.id - b.id);
  const acts = history.actions || [];
  const tab = state.agent.tab || 'chat';
  const llmReady = !!c.llm_ready;
  const quick = ['本月经营概况怎么样？', '哪些 SKU 快断货了？', '哪个平台最赚钱？', '热销商品排行', '给我一份经营诊断建议', '还有多少订单待发货？'];
  return `
  <div class="card" style="margin-bottom:14px">
    <div class="card-head">
      <div><h3><span class="agent-spark">${icon('agent')}</span> AI Agent 运营中心</h3>
        <div class="sub">实时数据诊断 · 自然语言问答 · 一键执行运营动作</div></div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
        <span class="badge ${llmReady ? 'badge-success' : 'badge-info'}">${llmReady ? '大模型已接入' : '内置离线引擎'}</span>
        <button class="btn btn-sm" id="agentRefresh">重新巡检</button>
      </div>
    </div>
    <div class="card-body" style="padding-top:4px">
      <div class="seg" style="margin-bottom:12px">
        <button class="${tab === 'chat' ? 'active' : ''}" data-agent-tab="chat">智能问答</button>
        <button class="${tab === 'config' ? 'active' : ''}" data-agent-tab="config">模型配置与执行记录</button>
      </div>
      ${tab === 'chat' ? `
        <div class="chat-box" id="chatBox">
          ${msgs.length ? msgs.map((m) => `
            <div class="chat-msg user"><div class="chat-bubble">${esc(m.question)}</div></div>
            <div class="chat-msg ai"><div class="chat-bubble">${esc(m.answer).replace(/\n/g, '<br>')}</div>
              <div class="chat-meta">${m.engine === 'llm' ? '大模型' : '内置引擎'} · ${esc(String(m.created_at || '').slice(11, 16))}</div></div>
          `).join('') : `<div class="chat-welcome"><div class="agent-spark big">${icon('agent')}</div>
            <div><strong>你好，我是你的跨境运营 Agent</strong></div>
            <div class="muted" style="font-size:12px;margin-top:6px">我已读取店铺实时订单、库存、平台与财务数据。直接提问，或点击下方快捷问题开始。</div></div>`}
        </div>
        <div class="chat-quick">${quick.map((q) => `<button class="chip" data-agent-ask="${esc(q)}">${esc(q)}</button>`).join('')}</div>
        <div class="chat-input-row">
          <input id="chatInput" placeholder="输入经营问题，例如：本月利润怎么样？哪些商品需要补货？">
          <button class="btn btn-primary" id="chatSend">发送</button>
        </div>
      ` : `
        <form id="agentForm" class="form-grid">
          <div class="form-field"><label>运行模式</label><select name="mode">
            <option value="auto" ${c.mode !== 'local' ? 'selected' : ''}>自动（优先大模型，失败降级内置引擎）</option>
            <option value="local" ${c.mode === 'local' ? 'selected' : ''}>仅内置离线引擎</option>
          </select></div>
          <div class="form-field"><label>模型名称</label><input name="model" value="${esc(c.model)}" placeholder="如 hunyuan-turbo / deepseek-chat"></div>
          <div class="form-field full"><label>API 地址 (OpenAI 兼容)</label><input name="base_url" value="${esc(c.base_url)}" placeholder="如 https://api.hunyuan.cloud.tencent.com/v1 或 https://api.deepseek.com/v1"></div>
          <div class="form-field full"><label>API Key</label><input name="api_key" type="password" value="${esc(c.api_key)}" placeholder="已配置则保留原值"></div>
          <div class="form-field full amz-actions">
            <button class="btn btn-primary" type="submit">保存配置</button>
            <button class="btn" type="button" id="agentTest">测试模型连接</button>
            <button class="btn btn-danger" type="button" id="agentClear">清除密钥</button>
          </div>
          <div class="form-field full"><div class="form-hint">不配置大模型也能完整使用：内置引擎基于 ERP 实时数据回答销售、利润、库存补货、平台排行、待发货与经营诊断等问题。接入任意 OpenAI 兼容接口后，可用自然语言做更深入的分析。API Key 仅保存在服务端且脱敏展示。</div></div>
        </form>
        <div style="margin-top:16px;padding-top:12px;border-top:1px solid var(--border)">
          <strong style="font-size:13px">Agent 执行记录</strong>
          <div class="mini-list" style="margin-top:10px">
            ${acts.length ? acts.map((a) => `<div class="mini-row">
              <span class="label"><span class="badge ${a.status === 'success' ? 'badge-success' : 'badge-danger'}">${a.status === 'success' ? '成功' : '失败'}</span> ${esc(a.result)}</span>
              <span class="muted" style="font-size:11px;white-space:nowrap">${String(a.created_at || '').slice(5, 16)}</span></div>`).join('')
              : '<span class="muted" style="font-size:12px">暂无执行记录</span>'}
          </div>
        </div>
      `}
    </div>
  </div>
  ${agentBriefCard(6)}`;
}

async function askAgent(question) {
  const btn = $('#chatSend');
  if (btn) { btn.disabled = true; btn.textContent = '思考中…'; }
  try {
    await api('/api/agent/chat', { method: 'POST', body: { question } });
    await reload();
    const box = $('#chatBox'); if (box) box.scrollTop = box.scrollHeight;
  } catch (err) { catchErr(err); }
  finally { const b = $('#chatSend'); if (b) { b.disabled = false; b.textContent = '发送'; } }
}

function viewSettings() {
  const fxCfg = cfg().fx || {};
  const platforms = cfg().platforms || [];
  const commissions = cfg().commission || {};
  return `
  ${amazonPanel()}
  ${mercadolibrePanel()}
  <div class="dash-grid">
    <div class="card">
      <div class="card-head"><div><h3>汇率设置</h3><div class="sub">1 单位外币折合人民币（CNY）</div></div></div>
      <div class="card-body"><form id="fxForm" class="form-grid">
        ${Object.entries(fxCfg).map(([k, v]) => `<div class="form-field"><label>${esc(k)}</label><input name="fx_${k}" type="number" step="0.0001" value="${v}"></div>`).join('')}
        <div class="form-field full"><button class="btn btn-primary" type="submit" style="align-self:flex-start">保存汇率</button></div>
      </form></div>
    </div>
    <div class="card">
      <div class="card-head"><div><h3>销售平台与佣金率</h3><div class="sub">新建订单时自动带出默认佣金率</div></div></div>
      <div class="card-body"><form id="platformForm" class="form-grid">
        <div class="form-field full"><label>平台列表（逗号分隔）</label><input name="platforms" value="${esc(platforms.join(', '))}"></div>
        <div class="form-field full"><label>默认佣金率（%）</label>
          ${platforms.map((p) => `<div class="mini-row" style="margin-bottom:6px"><span class="label">${esc(p)}</span>
            <input name="comm_${esc(p)}" type="number" step="0.1" min="0" max="100" value="${fmt((commissions[p] || 0) * 100, 1)}" style="width:90px;text-align:right"></div>`).join('')}
        </div>
        <div class="form-field full"><button class="btn btn-primary" type="submit" style="align-self:flex-start">保存平台设置</button></div>
      </form></div>
    </div>
  </div>
  <div class="card" style="margin-top:14px">
    <div class="card-head"><div><h3>数据管理与备份</h3><div class="sub">数据保存在服务器 SQLite 数据库，支持完整备份与恢复</div></div></div>
    <div class="card-body" style="display:flex;gap:10px;flex-wrap:wrap">
      <button class="btn" id="backupBtn">导出完整备份 (JSON)</button>
      <button class="btn" id="restoreBtn">从备份恢复</button>
      <button class="btn btn-danger" id="resetBtn">恢复演示数据</button>
    </div>
  </div>`;
}

const RENDERERS = {
  dashboard: viewDashboard, agent: viewAgent, orders: viewOrders, products: viewProducts, inventory: viewInventory,
  purchases: viewPurchases, logistics: viewLogistics, finance: viewFinance, analytics: viewAnalytics, settings: viewSettings,
};

function render() {
  const nav = NAV.find((n) => n.id === state.view) || NAV[0];
  $('#pageTitle').textContent = nav.label;
  $('#pageSubtitle').textContent = nav.sub;
  document.title = `${nav.label} · 跨境智造 ERP`;
  $('#sideNav').innerHTML = NAV.map((n) => {
    let badgeHtml = '';
    if (n.id === 'orders') { const c = (state.data.orders || []).filter((o) => o.status === '待发货').length; if (c) badgeHtml = `<span class="nav-badge">${c}</span>`; }
    if (n.id === 'inventory') { const c = lowStockItems().length; if (c) badgeHtml = `<span class="nav-badge">${c}</span>`; }
    return `<button class="nav-item ${state.view === n.id ? 'active' : ''}" data-go="${n.id}">${icon(n.icon)}<span>${n.label}</span>${badgeHtml}</button>`;
  }).join('');
  $('#tabbar').innerHTML = TABS.map((id) => {
    const n = NAV.find((x) => x.id === id);
    return `<button class="tab-btn ${state.view === id ? 'active' : ''}" data-go="${id}">${icon(n.icon)}<span>${n.label}</span></button>`;
  }).join('') + `<button class="tab-btn ${!TABS.includes(state.view) ? 'active' : ''}" id="moreTab">${icon('settings')}<span>更多</span></button>`;
  $('#drawerGrid').innerHTML = NAV.filter((n) => !TABS.includes(n.id)).map((n) =>
    `<button class="drawer-item ${state.view === n.id ? 'active' : ''}" data-go="${n.id}">${icon(n.icon)}<span>${n.label}</span></button>`).join('');
  $('#view').innerHTML = (RENDERERS[state.view] || viewDashboard)();
  bindViewEvents();
  const chatBox = $('#chatBox');
  if (chatBox) chatBox.scrollTop = chatBox.scrollHeight;
}
function go(view, opts = {}) {
  state.view = view; state.page = 1;
  if (opts.status) state.filters.orderStatus = opts.status;
  $('#sidebar').classList.remove('open');
  closeDrawer();
  render();
  window.scrollTo({ top: 0, behavior: 'instant' });
}
async function reload() {
  const [data, brief, history] = await Promise.all([
    api('/api/data'),
    api('/api/agent/briefing', { method: 'POST', body: {} }).catch(() => null),
    api('/api/agent/history').catch(() => ({ messages: [], actions: [] })),
  ]);
  state.data = data;
  state.agent.briefing = brief;
  state.agent.history = history || { messages: [], actions: [] };
  render();
}

/* ---------- 表单定义与业务操作 ---------- */
const productOpts = () => (state.data.products || []).map((p) => ({ value: p.id, label: `${p.sku} · ${p.name}` }));
const warehouseOpts = () => (state.data.warehouses || []).map((w) => ({ value: w.id, label: w.name }));
const supplierOpts = () => (state.data.suppliers || []).map((s) => ({ value: s.id, label: s.name }));

function orderForm(vals = {}) {
  const platforms = cfg().platforms || [];
  const currencies = cfg().currencies || ['CNY', 'USD'];
  const defaults = { platform: platforms[0], currency: 'USD', qty: 1, commission_rate: 0.12,
    shipping_fee: 5, status: '待发货', country: '美国', created_at: today(), warehouse_id: (state.data.warehouses || [])[0]?.id };
  const v = { ...defaults, ...vals };
  openForm(vals.id ? '编辑订单' : '新增订单', [
    { name: 'order_no', label: '订单号', required: true, hint: '留空将自动生成', value: v.order_no },
    { name: 'platform', label: '销售平台', type: 'select', options: platforms, required: true },
    { name: 'buyer', label: '买家姓名', value: v.buyer },
    { name: 'country', label: '目的国家/地区', value: v.country },
    { name: 'product_id', label: '商品 SKU', type: 'select', options: productOpts(), required: true },
    { name: 'warehouse_id', label: '发货仓库', type: 'select', options: warehouseOpts(), required: true },
    { name: 'qty', label: '数量', type: 'number', min: 1, required: true },
    { name: 'unit_price', label: '单价', type: 'number', step: '0.01', required: true },
    { name: 'currency', label: '币种', type: 'select', options: currencies },
    { name: 'shipping_fee', label: '运费（原币）', type: 'number', step: '0.01' },
    { name: 'commission_rate', label: '平台佣金率', type: 'number', step: '0.01', hint: '填小数，如 0.15 表示 15%' },
    { name: 'status', label: '订单状态', type: 'select', options: ['待发货', '已发货', '已完成', '已取消', '退款'] },
    { name: 'tracking_no', label: '物流追踪号', value: v.tracking_no },
    { name: 'carrier', label: '承运商', value: v.carrier },
    { name: 'created_at', label: '下单时间', value: v.created_at },
    { name: 'note', label: '备注', type: 'textarea', full: true },
  ], v, '保存订单', async (payload) => {
    ['qty', 'unit_price', 'shipping_fee', 'commission_rate', 'product_id', 'warehouse_id'].forEach((k) => { if (payload[k] !== '') payload[k] = Number(payload[k]); });
    if (!payload.order_no) delete payload.order_no;
    if (vals.id) await api(`/api/orders/${vals.id}`, { method: 'PUT', body: payload });
    else await api('/api/orders', { method: 'POST', body: payload });
    await reload(); toast('订单已保存', 'success');
  });
  const form = $('#erpForm');
  if (form && !vals.id) {
    form.elements.product_id?.addEventListener('change', (e) => {
      const p = getById('products', e.target.value);
      if (p) { form.elements.unit_price.value = p.price; form.elements.currency.value = p.currency || 'USD'; }
    });
    form.elements.platform?.addEventListener('change', (e) => {
      const rate = (cfg().commission || {})[e.target.value];
      if (rate !== undefined) form.elements.commission_rate.value = rate;
    });
  }
}
function productForm(vals = {}) {
  const v = { currency: 'USD', status: '在售', category: '消费电子', platform: (cfg().platforms || [])[0], ...vals };
  openForm(vals.id ? '编辑商品' : '新增商品', [
    { name: 'sku', label: 'SKU 编码', required: true, value: v.sku },
    { name: 'name', label: '商品名称', required: true, value: v.name },
    { name: 'category', label: '类目', value: v.category },
    { name: 'platform', label: '主销售平台', type: 'select', options: cfg().platforms || [] },
    { name: 'cost', label: '采购成本（人民币 ¥）', type: 'number', step: '0.01', required: true, value: v.cost },
    { name: 'price', label: '销售单价', type: 'number', step: '0.01', required: true, value: v.price },
    { name: 'currency', label: '售价币种', type: 'select', options: cfg().currencies || [] },
    { name: 'weight', label: '重量 (kg)', type: 'number', step: '0.01', value: v.weight },
    { name: 'status', label: '状态', type: 'select', options: ['在售', '下架'] },
  ], v, '保存商品', async (payload) => {
    ['cost', 'price', 'weight'].forEach((k) => { if (payload[k] !== '') payload[k] = Number(payload[k]); });
    if (vals.id) await api(`/api/products/${vals.id}`, { method: 'PUT', body: payload });
    else await api('/api/products', { method: 'POST', body: payload });
    await reload(); toast('商品已保存', 'success');
  });
}
function purchaseForm(vals = {}) {
  const v = { currency: 'CNY', status: '待到货', eta: today(), warehouse_id: (state.data.warehouses || [])[0]?.id, ...vals };
  openForm(vals.id ? '编辑采购单' : '新增采购单', [
    { name: 'order_no', label: '采购单号', hint: '留空自动生成', value: v.order_no },
    { name: 'supplier_id', label: '供应商', type: 'select', options: supplierOpts(), required: true },
    { name: 'product_id', label: '采购商品', type: 'select', options: productOpts(), required: true },
    { name: 'warehouse_id', label: '入库仓库', type: 'select', options: warehouseOpts(), required: true },
    { name: 'qty', label: '采购数量', type: 'number', min: 1, required: true },
    { name: 'unit_cost', label: '采购单价', type: 'number', step: '0.01', required: true },
    { name: 'currency', label: '币种', type: 'select', options: cfg().currencies || [] },
    { name: 'status', label: '状态', type: 'select', options: ['待到货', '运输中', '已入库'] },
    { name: 'eta', label: '预计到货日期', type: 'date' },
  ], v, '保存采购单', async (payload) => {
    ['qty', 'unit_cost', 'supplier_id', 'product_id', 'warehouse_id'].forEach((k) => { if (payload[k] !== '') payload[k] = Number(payload[k]); });
    if (!payload.order_no) delete payload.order_no;
    if (vals.id) await api(`/api/purchases/${vals.id}`, { method: 'PUT', body: payload });
    else await api('/api/purchases', { method: 'POST', body: payload });
    await reload(); toast('采购单已保存', 'success');
  });
}
function expenseForm() {
  openForm('记录运营费用', [
    { name: 'title', label: '费用名称', required: true, placeholder: '如：Amazon 广告投放' },
    { name: 'type', label: '费用类型', type: 'select', options: ['广告费', '仓储费', '物流费', '平台年费', '工具软件费', '其他'] },
    { name: 'platform', label: '关联平台', type: 'select', placeholder: '全部平台', options: cfg().platforms || [] },
    { name: 'amount', label: '金额', type: 'number', step: '0.01', required: true },
    { name: 'currency', label: '币种', type: 'select', options: cfg().currencies || [] },
    { name: 'date', label: '发生日期', type: 'date', value: today() },
    { name: 'note', label: '备注', type: 'textarea', full: true },
  ], {}, '保存费用', async (payload) => {
    payload.amount = Number(payload.amount);
    await api('/api/expenses', { method: 'POST', body: payload });
    await reload(); toast('费用已记录', 'success');
  });
}
function shipDialog(orderId) {
  const o = getById('orders', orderId);
  if (!o) return;
  openForm('订单发货', [
    { name: 'order_no', label: '订单号', value: o.order_no },
    { name: 'product', label: '商品', value: `${productName(o.product_id)} × ${o.qty}`, full: true },
    { name: 'carrier', label: '承运商', type: 'select', options: ['DHL Express', 'FedEx', 'UPS', '4PX 递四方', '燕文物流', 'USPS', '其他物流'] },
    { name: 'tracking_no', label: '追踪号', required: true, placeholder: '留空自动生成', value: o.tracking_no },
    { name: 'shipping_fee', label: '实际运费（原币）', type: 'number', step: '0.01', value: o.shipping_fee },
  ], {}, '确认发货', async (payload) => {
    payload.order_id = o.id;
    payload.shipping_fee = Number(payload.shipping_fee) || 0;
    if (!payload.tracking_no) delete payload.tracking_no;
    const r = await api('/api/action/ship_order', { method: 'POST', body: payload });
    await reload(); toast(`已发货，追踪号 ${r.tracking_no}`, 'success');
  });
}
function adjustDialog(invId, delta) {
  const i = getById('inventory', invId);
  if (!i) return;
  const plus = Number(delta) > 0;
  openForm(plus ? '库存入库' : '库存出库', [
    { name: 'product', label: '商品', value: `${productSku(i.product_id)} · ${productName(i.product_id)}`, full: true },
    { name: 'warehouse', label: '仓库', value: warehouseName(i.warehouse_id), full: true },
    { name: 'current', label: '当前可用', value: i.available, full: true },
    { name: 'qty', label: plus ? '入库数量' : '出库数量', type: 'number', min: 1, required: true, value: 1 },
    { name: 'note', label: '备注', type: 'textarea', full: true, placeholder: plus ? '如：补货 / 盘点盈余' : '如：样品 / 损耗 / 盘点亏缺' },
  ], {}, plus ? '确认入库' : '确认出库', async (payload) => {
    await api('/api/action/stock_move', { method: 'POST', body: {
      product_id: i.product_id, warehouse_id: i.warehouse_id, qty: (plus ? 1 : -1) * Number(payload.qty),
      type: plus ? '手动入库' : '手动出库', note: payload.note,
    }});
    await reload(); toast('库存已更新', 'success');
  });
}
function transferDialog(pid, wid) {
  openForm('仓库调拨', [
    { name: 'product_id', label: '调拨商品', type: 'select', options: productOpts(), required: true, value: pid || '' },
    { name: 'from_warehouse_id', label: '调出仓库', type: 'select', options: warehouseOpts(), required: true, value: wid || '' },
    { name: 'to_warehouse_id', label: '调入仓库', type: 'select', options: warehouseOpts(), required: true },
    { name: 'qty', label: '调拨数量', type: 'number', min: 1, required: true, value: 10 },
    { name: 'note', label: '备注', full: true },
  ], {}, '确认调拨', async (payload) => {
    ['product_id', 'from_warehouse_id', 'to_warehouse_id', 'qty'].forEach((k) => payload[k] = Number(payload[k]));
    await api('/api/action/stock_transfer', { method: 'POST', body: payload });
    await reload(); toast('调拨完成', 'success');
  });
}
function orderDetail(id) {
  const o = getById('orders', id);
  if (!o) return;
  const f = orderFinance(o);
  openModal('订单详情 · ' + o.order_no, `
    <div class="mini-list" style="gap:8px;font-size:13px">
      <div class="mini-row"><span class="label muted">状态</span>${badge(o.status)}</div>
      <div class="mini-row"><span class="label muted">平台 / 国家</span><span class="fw700">${esc(o.platform)} · ${esc(o.country)}</span></div>
      <div class="mini-row"><span class="label muted">买家</span><span>${esc(o.buyer || '—')}</span></div>
      <div class="mini-row"><span class="label muted">商品</span><span>${esc(productSku(o.product_id))} × ${o.qty}</span></div>
      <div class="mini-row"><span class="label muted">发货仓</span><span>${esc(warehouseName(o.warehouse_id))}</span></div>
      <div class="mini-row"><span class="label muted">物流</span><span>${esc(o.carrier || '—')} ${esc(o.tracking_no || '')}</span></div>
      <div class="mini-row"><span class="label muted">下单时间</span><span>${esc(o.created_at)}</span></div>
    </div>
    <div style="margin-top:16px;padding-top:14px;border-top:1px solid var(--border)">
      <strong style="display:block;margin-bottom:10px">利润核算（折合人民币）</strong>
      <div class="mini-list" style="gap:7px">
        <div class="mini-row"><span class="label muted">销售收入 (${esc(o.currency)} ${fmt(o.unit_price * o.qty)} × ${fmt(f.rate, 3)})</span><span class="num fw700">${money(f.revenue)}</span></div>
        <div class="mini-row"><span class="label muted">采购成本</span><span class="num text-danger">- ${money(f.cost)}</span></div>
        <div class="mini-row"><span class="label muted">平台佣金 (${pct((o.commission_rate || 0) * 100)})</span><span class="num text-danger">- ${money(f.commission)}</span></div>
        <div class="mini-row"><span class="label muted">物流运费</span><span class="num text-danger">- ${money(f.shipping)}</span></div>
        <div class="mini-row" style="padding-top:8px;border-top:1px dashed var(--border)"><span class="label fw700">订单净利润</span><span class="num fw700 ${f.profit >= 0 ? 'text-success' : 'text-danger'}" style="font-size:17px">${money(f.profit)} (${pct(f.margin)})</span></div>
      </div>
    </div>`, '');
}

/* ---------- 事件绑定 ---------- */
function bindViewEvents() {
  const bind = (sel, ev, fn) => $$(sel, $('#view')).forEach((el) => el.addEventListener(ev, fn));
  bind('[data-go]', 'click', (e) => go(e.currentTarget.dataset.go, { status: e.currentTarget.dataset.status }));
  bind('[data-filter]', 'click', (e) => {
    state.filters[e.currentTarget.dataset.filter] = e.currentTarget.dataset.value; state.page = 1; render();
  });
  bind('[data-filter]', 'change', (e) => {
    state.filters[e.currentTarget.dataset.filter] = e.target.value; state.page = 1; render();
  });
  bind('[data-filter]', 'input', (e) => {
    if (e.target.tagName === 'SELECT') return;
    const key = e.target.dataset.filter;
    state.filters[key] = e.target.value; state.page = 1;
    const pos = e.target.selectionStart;
    render();
    const again = $(`[data-filter="${key}"]`);
    if (again) { again.focus(); try { again.setSelectionRange(pos, pos); } catch (_) {} }
  });
  bind('[data-page]', 'click', (e) => {
    state.page += e.currentTarget.dataset.page === 'next' ? 1 : -1; render();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });
  bind('[data-ship]', 'click', (e) => shipDialog(Number(e.currentTarget.dataset.ship)));
  bind('[data-detail-order]', 'click', (e) => orderDetail(Number(e.currentTarget.dataset.detailOrder)));
  bind('[data-edit-order]', 'click', (e) => orderForm(getById('orders', e.currentTarget.dataset.editOrder)));
  bind('[data-edit-product]', 'click', (e) => productForm(getById('products', e.currentTarget.dataset.editProduct)));
  bind('[data-edit-purchase]', 'click', (e) => purchaseForm(getById('purchases', e.currentTarget.dataset.editPurchase)));
  bind('[data-adjust]', 'click', (e) => adjustDialog(e.currentTarget.dataset.adjust, Number(e.currentTarget.dataset.delta)));
  bind('[data-transfer]', 'click', (e) => transferDialog(Number(e.currentTarget.dataset.transfer), Number(e.currentTarget.dataset.wid)));
  bind('[data-receive]', 'click', (e) => {
    const p = getById('purchases', e.currentTarget.dataset.receive);
    confirmAction('确认采购入库', `${p.order_no} 入库后将自动增加「${warehouseName(p.warehouse_id)}」可用库存 ${p.qty} 件，是否继续？`, async () => {
      await api(`/api/purchases/${p.id}`, { method: 'PUT', body: { status: '已入库' } });
      await reload(); toast('采购已入库', 'success');
    });
  });
  bind('[data-deliver]', 'click', async (e) => {
    try { await api(`/api/shipments/${e.currentTarget.dataset.deliver}`, { method: 'PUT', body: { status: '已签收', delivered_at: new Date().toISOString().slice(0, 19).replace('T', ' ') } });
      const s = getById('shipments', e.currentTarget.dataset.deliver);
      if (s) await api(`/api/orders/${s.order_id}`, { method: 'PUT', body: { status: '已完成' } });
      await reload(); toast('已标记签收', 'success'); } catch (err) { catchErr(err); }
  });
  bind('[data-del]', 'click', (e) => {
    const { del: table, id } = e.currentTarget.dataset;
    confirmAction('确认删除', '删除后不可恢复，订单或采购单删除会同步回滚关联库存，是否继续？', async () => {
      await api(`/api/${table}/${id}`, { method: 'DELETE' });
      await reload(); toast('已删除', 'success');
    });
  });
  bind('[data-copy]', 'click', async (e) => {
    const v = e.currentTarget.dataset.copy;
    try { await navigator.clipboard.writeText(v); toast('追踪号已复制', 'success'); }
    catch (_) { toast('追踪号：' + v); }
  });

  const click = (id, fn) => { const el = $(id); if (el) el.onclick = fn; };
  const saveAmz = async () => {
    const f = $('#amzForm'); if (!f) return {};
    const p = {};
    new FormData(f).forEach((v, k) => { if (v) p[k] = v; });
    return api('/api/amazon/config', { method: 'POST', body: p });
  };
  click('#syncAmazon', async () => {
    try { const r = await api('/api/amazon/sync', { method: 'POST', body: {} }); await reload(); toast(r.message, 'success'); }
    catch (err) { catchErr(err); }
  });
  bind('[data-amz-mode]', 'click', async (e) => {
    try { await api('/api/amazon/config', { method: 'POST', body: { mode: e.currentTarget.dataset.amzMode } });
      await reload(); toast('已切换 Amazon 接入模式', 'success'); } catch (err) { catchErr(err); }
  });
  const amzForm = $('#amzForm');
  if (amzForm) amzForm.onsubmit = async (e) => {
    e.preventDefault();
    try { await saveAmz(); await reload(); toast('Amazon 配置已保存', 'success'); } catch (err) { catchErr(err); }
  };
  click('#amzTest', async () => {
    try {
      await saveAmz();
      const r = await api('/api/amazon/test', { method: 'POST', body: {} });
      toast(r.ok ? r.message : (r.error || '连接失败'), r.ok ? 'success' : 'error');
      await reload();
    } catch (err) { catchErr(err); }
  });
  click('#amzSyncOrders', async () => {
    try { await saveAmz(); const r = await api('/api/amazon/sync', { method: 'POST', body: {} });
      await reload(); toast(r.message, 'success'); } catch (err) { catchErr(err); }
  });
  click('#amzSyncInv', async () => {
    try { await saveAmz(); const r = await api('/api/amazon/sync_inventory', { method: 'POST', body: {} });
      await reload(); toast(r.message, 'success'); } catch (err) { catchErr(err); }
  });
  click('#amzClear', () => confirmAction('清除 Amazon 凭证', '将删除服务端保存的 LWA 与 AWS 凭证，是否继续？', async () => {
    await api('/api/amazon/config', { method: 'POST', body: { clear_credentials: true } });
    await reload(); toast('凭证已清除', 'success');
  }));

  const saveMl = async () => {
    const f = $('#mlForm'); if (!f) return {};
    const p = {};
    new FormData(f).forEach((v, k) => { if (v) p[k] = v; });
    return api('/api/mercadolibre/config', { method: 'POST', body: p });
  };
  click('#syncMercadoLibre', async () => {
    try { const r = await api('/api/mercadolibre/sync', { method: 'POST', body: {} }); await reload(); toast(r.message, 'success'); }
    catch (err) { catchErr(err); }
  });
  bind('[data-ml-mode]', 'click', async (e) => {
    try { await api('/api/mercadolibre/config', { method: 'POST', body: { mode: e.currentTarget.dataset.mlMode } });
      await reload(); toast('已切换美客多接入模式', 'success'); } catch (err) { catchErr(err); }
  });
  const mlForm = $('#mlForm');
  if (mlForm) mlForm.onsubmit = async (e) => {
    e.preventDefault();
    try { await saveMl(); await reload(); toast('美客多配置已保存', 'success'); } catch (err) { catchErr(err); }
  };
  click('#mlAuthUrl', async () => {
    try {
      await saveMl();
      const r = await api('/api/mercadolibre/auth_url', { method: 'POST', body: {} });
      openModal('美客多 OAuth 授权',
        `<p style="margin:0 0 10px;color:var(--muted);font-size:12px">在浏览器打开下方链接，登录美客多并授权给应用。回调地址需与开发者中心登记的一致：<br><strong>${esc(r.redirect_uri)}</strong></p>
         <input id="mlAuthInput" readonly value="${esc(r.url)}" style="width:100%;padding:9px 11px;border:1px solid var(--border);border-radius:8px;background:var(--card-2);color:var(--foreground);font-size:11px">`,
        `<button class="btn" id="mlAuthCopy">复制链接</button><button class="btn btn-primary" id="mlAuthOpen">前往授权</button><button class="btn" id="mlAuthCancel">关闭</button>`);
      $('#mlAuthCancel').onclick = closeModal;
      $('#mlAuthCopy').onclick = async () => {
        try { await navigator.clipboard.writeText(r.url); toast('授权链接已复制', 'success'); }
        catch (_) { $('#mlAuthInput').select(); toast('请手动复制授权链接'); }
      };
      $('#mlAuthOpen').onclick = () => window.open(r.url, '_blank');
    } catch (err) { catchErr(err); }
  });
  click('#mlTest', async () => {
    try {
      await saveMl();
      const r = await api('/api/mercadolibre/test', { method: 'POST', body: {} });
      toast(r.ok ? r.message : (r.error || '连接失败'), r.ok ? 'success' : 'error');
      await reload();
    } catch (err) { catchErr(err); }
  });
  click('#mlSyncOrders', async () => {
    try { await saveMl(); const r = await api('/api/mercadolibre/sync', { method: 'POST', body: {} });
      await reload(); toast(r.message, 'success'); } catch (err) { catchErr(err); }
  });
  click('#mlSyncInv', async () => {
    try { await saveMl(); const r = await api('/api/mercadolibre/sync_inventory', { method: 'POST', body: {} });
      await reload(); toast(r.message, 'success'); } catch (err) { catchErr(err); }
  });
  click('#mlClear', () => confirmAction('清除美客多凭证', '将删除服务端保存的 App ID、Secret 与 Token，是否继续？', async () => {
    await api('/api/mercadolibre/config', { method: 'POST', body: { clear_credentials: true } });
    await reload(); toast('凭证已清除', 'success');
  }));

  bind('[data-agent-tab]', 'click', (e) => { state.agent.tab = e.currentTarget.dataset.agentTab; render(); });
  bind('[data-agent-ask]', 'click', (e) => askAgent(e.currentTarget.dataset.agentAsk));
  bind('[data-agent-action]', 'click', async (e) => {
    const el = e.currentTarget;
    let payload = {};
    try { payload = JSON.parse(el.dataset.agentPayload || '{}'); } catch (_) {}
    el.disabled = true;
    try {
      const r = await api('/api/agent/action', { method: 'POST', body: { action_type: el.dataset.agentAction, payload } });
      await reload(); toast(r.result, 'success');
    } catch (err) { catchErr(err); el.disabled = false; }
  });
  const sendChat = () => {
    const inp = $('#chatInput'); if (!inp) return;
    const q = inp.value.trim(); if (!q) return;
    inp.value = ''; askAgent(q);
  };
  click('#chatSend', sendChat);
  const chatInput = $('#chatInput');
  if (chatInput) chatInput.onkeydown = (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendChat(); } };
  click('#agentRefresh', async () => { await reload(); toast('已重新巡检经营数据', 'success'); });
  const saveAgent = async () => {
    const f = $('#agentForm'); if (!f) return {};
    const p = {};
    new FormData(f).forEach((v, k) => { if (v) p[k] = v; });
    return api('/api/agent/config', { method: 'POST', body: p });
  };
  const agentForm = $('#agentForm');
  if (agentForm) agentForm.onsubmit = async (e) => {
    e.preventDefault();
    try { await saveAgent(); await reload(); toast('Agent 配置已保存', 'success'); } catch (err) { catchErr(err); }
  };
  click('#agentTest', async () => {
    try {
      await saveAgent();
      const r = await api('/api/agent/test', { method: 'POST', body: {} });
      toast(r.ok ? r.message : (r.error || '连接失败'), r.ok ? 'success' : 'error');
      await reload();
    } catch (err) { catchErr(err); }
  });
  click('#agentClear', () => confirmAction('清除大模型密钥', '将删除服务端保存的 API Key，是否继续？', async () => {
    await api('/api/agent/config', { method: 'POST', body: { clear_credentials: true } });
    await reload(); toast('密钥已清除', 'success');
  }));
  click('#addOrder', () => orderForm());
  click('#addProduct', () => productForm());
  click('#addPurchase', () => purchaseForm());
  click('#addExpense', () => expenseForm());
  click('#invAdjust', () => adjustDialog((state.data.inventory || [])[0]?.id, 1));
  click('#invTransfer', () => transferDialog());
  click('#exportOrders', () => {
    const list = validOrders();
    csvDownload('跨境订单.csv', ['订单号', '平台', '买家', '国家', 'SKU', '商品', '数量', '单价', '币种', '销售额(CNY)', '利润(CNY)', '状态', '追踪号', '下单时间'],
      list.map((o) => [o.order_no, o.platform, o.buyer, o.country, productSku(o.product_id), productName(o.product_id), o.qty, o.unit_price, o.currency,
        fmt(orderFinance(o).revenue), fmt(orderFinance(o).profit), o.status, o.tracking_no, o.created_at]));
  });
  click('#exportProducts', () => {
    csvDownload('商品SKU.csv', ['SKU', '商品名称', '类目', '主平台', '采购成本(CNY)', '售价', '币种', '总库存', '状态'],
      (state.data.products || []).map((p) => [p.sku, p.name, p.category, p.platform, p.cost, p.price, p.currency, productStock(p.id), p.status]));
  });
  const fxForm = $('#fxForm');
  if (fxForm) fxForm.onsubmit = async (e) => {
    e.preventDefault();
    const fxObj = {};
    new FormData(fxForm).forEach((v, k) => { if (k.startsWith('fx_')) fxObj[k.slice(3)] = Number(v); });
    try { await api('/api/settings', { method: 'POST', body: { fx: fxObj } }); await reload(); toast('汇率已保存', 'success'); } catch (err) { catchErr(err); }
  };
  const platformForm = $('#platformForm');
  if (platformForm) platformForm.onsubmit = async (e) => {
    e.preventDefault();
    const fd = new FormData(platformForm);
    const platforms = String(fd.get('platforms') || '').split(/[,，]/).map((s) => s.trim()).filter(Boolean);
    const commission = {};
    platforms.forEach((p) => { const v = fd.get('comm_' + p); if (v !== null) commission[p] = Number(v) / 100; });
    try { await api('/api/settings', { method: 'POST', body: { platforms, commission } }); await reload(); toast('平台设置已保存', 'success'); } catch (err) { catchErr(err); }
  };
  click('#backupBtn', async () => {
    const r = await api('/api/action/backup', { method: 'POST', body: {} });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([JSON.stringify(r, null, 2)], { type: 'application/json' }));
    a.download = `跨境ERP备份-${today()}.json`; a.click();
    toast('备份已导出', 'success');
  });
  click('#restoreBtn', () => {
    const inp = document.createElement('input'); inp.type = 'file'; inp.accept = '.json';
    inp.onchange = async () => {
      const file = inp.files[0]; if (!file) return;
      try {
        const parsed = JSON.parse(await file.text());
        const payload = parsed.data || parsed;
        confirmAction('恢复备份', '当前数据将被备份文件覆盖，是否继续？', async () => {
          const r = await api('/api/action/restore', { method: 'POST', body: { data: payload } });
          state.data = r.data; render(); toast('数据已恢复', 'success');
        });
      } catch (err) { toast('备份文件解析失败', 'error'); }
    };
    inp.click();
  });
  click('#resetBtn', () => confirmAction('恢复演示数据', '所有现有数据将被清除并重新生成演示数据，建议先导出备份。是否继续？', async () => {
    const r = await api('/api/action/reset_demo', { method: 'POST', body: {} });
    state.data = r.data; render(); toast('已恢复演示数据', 'success');
  }));
}

/* ---------- 全局事件 ---------- */
function closeDrawer() { $('#drawer').classList.remove('show'); $('#drawerMask').classList.remove('show'); }

document.addEventListener('DOMContentLoaded', async () => {
  $('#modalClose').onclick = closeModal;
  $('#modalMask').onclick = (e) => { if (e.target === $('#modalMask')) closeModal(); };
  $('#drawerClose').onclick = closeDrawer;
  $('#drawerMask').onclick = closeDrawer;
  $('#menuBtn').onclick = () => $('#sidebar').classList.toggle('open');
  $('#drawerGrid').onclick = (e) => { const b = e.target.closest('[data-go]'); if (b) go(b.dataset.go); };
  $('#sideNav').onclick = (e) => { const b = e.target.closest('[data-go]'); if (b) go(b.dataset.go); };
  $('#tabbar').onclick = (e) => {
    if (e.target.closest('#moreTab')) { $('#drawer').classList.add('show'); $('#drawerMask').classList.add('show'); return; }
    const b = e.target.closest('[data-go]'); if (b) go(b.dataset.go);
  };
  $('#themeBtn').onclick = () => {
    const cur = document.documentElement.dataset.theme;
    const next = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    localStorage.setItem('erp_theme', next);
  };
  $('#quickAddBtn').onclick = () => {
    const map = { orders: orderForm, products: productForm, purchases: purchaseForm, finance: expenseForm, inventory: () => adjustDialog((state.data.inventory || [])[0]?.id, 1) };
    (map[state.view] || orderForm)();
  };
  $('#globalSearch').addEventListener('input', (e) => {
    state.filters.orderSearch = e.target.value;
    if (state.view !== 'orders') go('orders');
    else { state.page = 1; render(); const inp = $('#globalSearch'); inp.focus(); inp.setSelectionRange(e.target.value.length, e.target.value.length); }
  });
  const savedTheme = localStorage.getItem('erp_theme');
  if (savedTheme) document.documentElement.dataset.theme = savedTheme;
  else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) document.documentElement.dataset.theme = 'dark';
  try { await reload(); } catch (e) { $('#view').innerHTML = `<div class="empty-state">加载失败：${esc(e.message)}</div>`; }
});
